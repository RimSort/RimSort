"""Tests for the Steamworks API processes, run in-process against a fake client."""

from collections.abc import Callable, Generator
from datetime import timedelta
from pathlib import Path
from threading import Lock
from unittest.mock import Mock

import pytest
from loguru import logger
from rimsort_native.steam import SteamClient, SteamError, SteamInitError

from app.utils.steam.steamworks import wrapper
from app.utils.steam.steamworks.wrapper import (
    SteamworksAppDependenciesQuery,
    SteamworksGameLaunch,
    SteamworksSubscriptionHandler,
)

OnEvent = Callable[[str, str, int, str | None], object]


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """The client that every connection attempt returns."""
    client = Mock(spec=SteamClient)
    client.run_subscriptions.return_value = []
    monkeypatch.setattr(wrapper, "SteamClient", Mock(return_value=client))
    monkeypatch.setattr(wrapper, "_worker_client", None)
    return client


@pytest.fixture
def no_steam(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every connection attempt fail."""
    monkeypatch.setattr(
        wrapper, "SteamClient", Mock(side_effect=SteamInitError("not running"))
    )
    monkeypatch.setattr(wrapper, "_worker_client", None)


@pytest.fixture
def logs() -> Generator[list[str]]:
    """Log messages of level warning and above."""
    messages: list[str] = []
    handler = logger.add(lambda m: messages.append(str(m)), level="WARNING")
    yield messages
    logger.remove(handler)


class TestSubscriptionHandler:
    @pytest.mark.parametrize("action", wrapper.SUBSCRIPTION_ACTIONS)
    def test_runs_action_and_disconnects(
        self, client: Mock, action: wrapper.SubscriptionAction
    ) -> None:
        SteamworksSubscriptionHandler(action, ["1", 2]).run()
        assert client.run_subscriptions.call_args.args[:2] == (action, [1, 2])
        client.shutdown.assert_called_once_with()

    @pytest.mark.parametrize("pfid", [123, "123"])
    def test_accepts_a_single_mod(self, client: Mock, pfid: int | str) -> None:
        SteamworksSubscriptionHandler("subscribe", pfid).run()
        assert client.run_subscriptions.call_args.args[1] == [123]

    def test_logs_failures_per_mod(self, client: Mock, logs: list[str]) -> None:
        def run(
            action: str, ids: list[int], on_event: OnEvent
        ) -> list[tuple[str, int, str | None]]:
            on_event("requested", "subscribe", 1, None)
            on_event("finished", "subscribe", 1, None)
            on_event("finished", "subscribe", 2, "Access denied")
            return [("subscribe", 1, None), ("subscribe", 2, "Access denied")]

        client.run_subscriptions.side_effect = run
        SteamworksSubscriptionHandler("subscribe", [1, 2]).run()
        assert len(logs) == 2
        assert "Subscribe failed for 2: Access denied" in logs[0]
        assert "2 operation(s), 1 failed" in logs[1]

    @pytest.mark.parametrize("pfids", [[1], ["not a number"]])
    def test_errors_are_logged_and_disconnect(
        self, client: Mock, logs: list[str], pfids: list[int | str]
    ) -> None:
        client.run_subscriptions.side_effect = SteamError("lost connection")
        SteamworksSubscriptionHandler("subscribe", pfids).run()
        assert "Error during subscription action subscribe" in logs[0]
        client.shutdown.assert_called_once_with()

    @pytest.mark.usefixtures("no_steam")
    def test_gives_up_without_steam(self, logs: list[str]) -> None:
        SteamworksSubscriptionHandler("subscribe", [1]).run()
        assert "not running" in logs[0]
        assert "Aborting subscribe" in logs[-1]

    def test_rejects_unknown_actions(self) -> None:
        with pytest.raises(ValueError, match="Invalid action"):
            SteamworksSubscriptionHandler("explode", [1])  # type: ignore[arg-type]


class TestGameLaunch:
    @pytest.fixture
    def launch(self, monkeypatch: pytest.MonkeyPatch) -> Mock:
        launch = Mock()
        monkeypatch.setattr(wrapper, "launch_game_process", launch)
        return launch

    def test_launches_while_connected(self, client: Mock, launch: Mock) -> None:
        launch.side_effect = lambda **_: client.shutdown.assert_not_called()
        SteamworksGameLaunch("/game", "-log").run()
        launch.assert_called_once_with(game_install_path=Path("/game"), run_args="-log")
        client.shutdown.assert_called_once_with()

    @pytest.mark.usefixtures("no_steam")
    def test_launches_without_steam(self, launch: Mock) -> None:
        SteamworksGameLaunch("/game").run()
        launch.assert_called_once_with(game_install_path=Path("/game"), run_args="")

    def test_disconnects_if_the_launch_fails(self, client: Mock, launch: Mock) -> None:
        launch.side_effect = OSError
        with pytest.raises(OSError):
            SteamworksGameLaunch("/game").run()
        client.shutdown.assert_called_once_with()


class TestAppDependenciesQuery:
    def test_keeps_only_mods_with_dependencies(
        self, client: Mock, logs: list[str]
    ) -> None:
        client.app_dependencies.side_effect = [[1149640], [], SteamError("timeout")]
        assert SteamworksAppDependenciesQuery([1, 2, 3], 0.2).run() == {1: [1149640]}
        client.app_dependencies.assert_called_with(
            3, timedelta(seconds=20), timedelta(seconds=0.2)
        )
        assert len(logs) == 1
        assert "failed for 3: timeout" in logs[0]

    def test_queries_share_a_connection(self, client: Mock) -> None:
        client.app_dependencies.return_value = []
        SteamworksAppDependenciesQuery(1).run()
        SteamworksAppDependenciesQuery(2).run()
        assert isinstance(wrapper.SteamClient, Mock)
        wrapper.SteamClient.assert_called_once_with()

    @pytest.mark.usefixtures("no_steam")
    def test_returns_none_without_steam(self) -> None:
        assert SteamworksAppDependenciesQuery(1).run() is None

    def test_worker_connects_from_the_project_root(
        self, client: Mock, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(Path.cwd())  # restored afterwards
        wrapper._pool_init_worker(str(tmp_path), Lock())  # type: ignore[arg-type]
        assert Path.cwd() == tmp_path
        assert wrapper._worker_client is client
