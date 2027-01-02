"""Tests for the Steamworks API processes, run in-process against a fake client."""

import os
import sys
from collections.abc import Callable, Generator
from datetime import timedelta
from multiprocessing import Event, Pipe
from multiprocessing.connection import Connection
from pathlib import Path
from unittest.mock import Mock

import pytest
from loguru import logger
from rimsort_native.steam import SteamClient, SteamError, SteamInitError

from app.utils.steam.steamworks import wrapper
from app.utils.steam.steamworks.wrapper import (
    SteamworksAppDependenciesQuery,
    SteamworksGameLaunch,
    SteamworksSubscriptionHandler,
    SubscriptionEvent,
    WorkshopCleanup,
    run_subscription_action,
)

OnEvent = Callable[[str, str, int, str | None], object]


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """The client that every connection attempt returns."""
    client = Mock(spec=SteamClient)
    client.run_subscriptions.return_value = []
    monkeypatch.setattr(wrapper, "SteamClient", Mock(return_value=client))
    return client


@pytest.fixture
def no_steam(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every connection attempt fail."""
    monkeypatch.setattr(
        wrapper, "SteamClient", Mock(side_effect=SteamInitError("not running"))
    )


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

    def test_sends_events(self, client: Mock) -> None:
        def run(
            _action: str,
            _ids: list[int],
            on_event: OnEvent,
            on_progress: Callable[[int, int, int], object],
            _should_stop: object,
            **_: object,
        ) -> list[object]:
            on_event("finished", "download", 1, "stalled")
            on_progress(2, 5, 10)
            return []

        client.run_subscriptions.side_effect = run
        events = Mock()
        SteamworksSubscriptionHandler("resubscribe", [1, 2], events).run()
        assert [call.args[0] for call in events.send.call_args_list] == [
            SubscriptionEvent("finished", "download", 1, "stalled"),
            SubscriptionEvent("progress", "download", 2, downloaded=5, total=10),
        ]

    @pytest.mark.parametrize("stopped", [True, False])
    def test_responds_whenever_it_checks_whether_to_stop(
        self, client: Mock, stopped: bool
    ) -> None:
        stop, responding = Event(), Event()
        if stopped:
            stop.set()
        SteamworksSubscriptionHandler(
            "subscribe", [1], stop=stop, responding=responding
        ).run()
        assert not responding.is_set()
        assert client.run_subscriptions.call_args.args[4]() is stopped
        assert responding.is_set()

    @pytest.mark.parametrize("pfid", [123, "123"])
    def test_accepts_a_single_mod(self, client: Mock, pfid: int | str) -> None:
        SteamworksSubscriptionHandler("subscribe", pfid).run()
        assert client.run_subscriptions.call_args.args[1] == [123]

    def test_logs_failures_per_mod(self, client: Mock, logs: list[str]) -> None:
        def run(
            action: str, ids: list[int], on_event: OnEvent, *_: object, **__: object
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


@pytest.mark.parametrize("stopped", [True, False])
def test_passes_on_events_until_the_process_ends(
    monkeypatch: pytest.MonkeyPatch, stopped: bool
) -> None:
    process = Mock()

    def create(
        _action: str, _pfids: list[int], sender: Connection, stop: Mock, *_: object
    ) -> Mock:
        process.stop = stop
        for pfid in (1, 2):
            sender.send(SubscriptionEvent("requested", "subscribe", pfid))
        return process

    monkeypatch.setattr(wrapper, "SteamworksSubscriptionHandler", create)
    on_event = Mock()
    run_subscription_action("resubscribe", ["1", 2], on_event, lambda: stopped)
    assert [call.args[0].pfid for call in on_event.call_args_list] == [1, 2]
    assert process.stop.is_set() is stopped
    process.kill.assert_not_called()
    process.join.assert_called_once_with()


@pytest.mark.parametrize(
    ("stopped", "responds", "operation", "killed"),
    [
        (True, False, "download", True),
        (False, False, "download", False),
        (True, True, "download", False),
        (True, False, "delete", False),
    ],
)
def test_kills_a_stuck_process_once_stopped(
    monkeypatch: pytest.MonkeyPatch,
    stopped: bool,
    responds: bool,
    operation: str,
    killed: bool,
) -> None:
    receiver, sender = Pipe(duplex=False)
    process = Mock()
    process.kill.side_effect = sender.close
    checks = 0

    def create(
        _action: str,
        _pfids: list[int],
        _sender: Mock,
        _stop: Mock,
        responding: Mock,
        *_: object,
    ) -> Mock:
        process.responding = responding
        sender.send(SubscriptionEvent("requested", operation, 1))
        return process

    def is_stopped() -> bool:
        nonlocal checks
        checks += 1
        if responds:
            process.responding.set()
        # The process ends by itself long after it would have been killed
        if checks == 6:
            sender.close()
        return stopped

    monkeypatch.setattr(wrapper, "Pipe", Mock(return_value=(receiver, Mock())))
    monkeypatch.setattr(wrapper, "SteamworksSubscriptionHandler", create)
    monkeypatch.setattr(wrapper, "UNRESPONSIVE_TIMEOUT", 0.3)
    run_subscription_action("resubscribe", [1], is_stopped=is_stopped)
    assert process.kill.called is killed
    process.join.assert_called_once_with()


@pytest.mark.parametrize(
    ("cleanup", "expected"),
    [
        (None, (None, None)),
        (WorkshopCleanup(Path("mods"), keep_dds=False), (Path("mods"), None)),
        (WorkshopCleanup(Path("mods"), keep_dds=True), (Path("mods"), "dds")),
    ],
)
def test_passes_on_which_files_to_delete(
    client: Mock,
    cleanup: WorkshopCleanup | None,
    expected: tuple[Path | None, str | None],
) -> None:
    journal = Path("journal")
    SteamworksSubscriptionHandler(
        "resubscribe", [1], cleanup=cleanup, journal=journal
    ).run()
    options = client.run_subscriptions.call_args.kwargs
    assert (options["delete_from"], options["keep_extension"]) == expected
    assert options["journal"] == journal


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
    def test_sends_each_result(
        self, client: Mock, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(Path.cwd())  # restored afterwards
        sent = [(1, [1149640], None), (2, [], "timeout")]

        def query(ids: list[int], *options: object) -> None:
            on_result, on_pause = options[-2:]
            assert callable(on_result) and callable(on_pause)
            for result in sent:
                on_result(*result)
            on_pause(timedelta(seconds=5))

        client.app_dependencies.side_effect = query
        results = Mock()
        SteamworksAppDependenciesQuery([1, 2], results, str(tmp_path), 4).run()
        received = [call.args[0] for call in results.send.call_args_list]
        assert received == [*sent, timedelta(seconds=5)]
        assert client.app_dependencies.call_args.args[:2] == ([1, 2], 4)
        assert Path.cwd() == tmp_path
        client.shutdown.assert_called_once_with()

    @pytest.mark.parametrize("error", [BrokenPipeError(), SteamError("stopped")])
    def test_disconnects_when_stopped_early(
        self, client: Mock, error: Exception
    ) -> None:
        client.app_dependencies.side_effect = error
        SteamworksAppDependenciesQuery([1], Mock(), ".").run()
        client.shutdown.assert_called_once_with()

    @pytest.mark.skipif(sys.platform == "win32", reason="duplicates a file descriptor")
    def test_yields_results_until_the_process_ends(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Results sent before the process stops are kept, however it stops."""

        class FakeProcess:
            def __init__(self, pfids: list[int], results: Connection, *_: object):
                self.pfids = pfids
                # The process gets its own handle, which closes when it ends
                self.results = Connection(os.dup(results.fileno()))
                self.joined = False
                processes.append(self)

            def start(self) -> None:
                for pfid in self.pfids[:2]:
                    self.results.send((pfid, [], None))
                self.results.close()

            def join(self) -> None:
                self.joined = True

        processes: list[FakeProcess] = []
        monkeypatch.setattr(wrapper, "SteamworksAppDependenciesQuery", FakeProcess)
        results = list(wrapper.query_app_dependencies([1, 2, 3], "."))
        assert results == [(1, [], None), (2, [], None)]
        assert processes[0].joined

    @pytest.mark.skipif(sys.platform != "linux", reason="isolates Steam through HOME")
    def test_real_process_ends_without_steam(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # Steam is located through HOME, so this cannot reach a running client
        monkeypatch.setenv("HOME", str(tmp_path))
        assert list(wrapper.query_app_dependencies([1], str(tmp_path))) == []
