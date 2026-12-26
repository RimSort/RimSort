from pathlib import Path
from unittest.mock import MagicMock

import psutil
import pytest

from app.utils.steam import availability, snap
from app.utils.steam.steamworks import wrapper
from app.utils.steam.webapi import wrapper as webapi

NATIVE_PID = 100
SNAP_PID = 200
UNITY_CONFIG = "unity3d/Ludeon Studios/RimWorld by Ludeon Studios/Config"


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr(snap.sys, "platform", "linux")
    return tmp_path


@pytest.fixture
def processes(monkeypatch: pytest.MonkeyPatch) -> dict[int, str]:
    names: dict[int, str] = {}

    def fake_process(pid: int) -> MagicMock:
        if pid not in names:
            raise psutil.NoSuchProcess(pid)
        process = MagicMock()
        process.name.return_value = names[pid]
        return process

    monkeypatch.setattr(snap.psutil, "Process", fake_process)
    return names


def _install_steam(home: Path, pid: int) -> None:
    (home / ".steam").mkdir(parents=True)
    (home / ".steam" / "steam.pid").write_text(f"{pid}\n", encoding="utf-8")


@pytest.mark.parametrize(
    ("native", "snap_installed", "running", "expect_snap"),
    [
        pytest.param(False, True, {SNAP_PID: "steam"}, True, id="snap-only"),
        pytest.param(False, True, {}, True, id="snap-only-stopped"),
        pytest.param(True, True, {SNAP_PID: "steam"}, True, id="both-snap-running"),
        pytest.param(
            True, True, {NATIVE_PID: "steam"}, False, id="both-native-running"
        ),
        pytest.param(True, True, {}, False, id="both-stopped"),
        pytest.param(True, True, {SNAP_PID: "bash"}, False, id="snap-pid-reused"),
        pytest.param(True, False, {NATIVE_PID: "steam"}, False, id="native-only"),
        pytest.param(False, False, {}, False, id="no-steam"),
    ],
)
def test_snap_steam_home(
    home: Path,
    processes: dict[int, str],
    native: bool,
    snap_installed: bool,
    running: dict[int, str],
    expect_snap: bool,
) -> None:
    snap_home = home / "snap" / "steam" / "common"
    if native:
        _install_steam(home, NATIVE_PID)
    if snap_installed:
        _install_steam(snap_home, SNAP_PID)
    processes.update(running)

    assert snap.get_snap_steam_home() == (snap_home if expect_snap else None)


def test_no_snap_steam_home_outside_linux(
    home: Path, processes: dict[int, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    _install_steam(home / "snap" / "steam" / "common", SNAP_PID)
    monkeypatch.setattr(snap.sys, "platform", "win32")

    assert snap.get_snap_steam_home() is None


@pytest.mark.parametrize(
    ("config", "session_config_home", "expected"),
    [
        pytest.param(
            f"snap/steam/common/.config/{UNITY_CONFIG}",
            None,
            "snap/steam/common/.config",
            id="snap",
        ),
        pytest.param(f".config/{UNITY_CONFIG}", None, ".config", id="outside-snap"),
        pytest.param(f"drive/cfg/{UNITY_CONFIG}", None, "drive/cfg", id="other-drive"),
        pytest.param(
            f".config/{UNITY_CONFIG}", "session", ".config", id="configured-folder-wins"
        ),
        pytest.param(
            "drive/compatdata/294100/pfx/Ludeon Studios/"
            "RimWorld by Ludeon Studios/Config",
            None,
            ".config",
            id="proton",
        ),
        pytest.param("custom/Config", "session", "session", id="custom-keeps-session"),
    ],
)
def test_game_launch_env_keeps_config_folder(
    home: Path,
    processes: dict[int, str],
    monkeypatch: pytest.MonkeyPatch,
    config: str,
    session_config_home: str | None,
    expected: str,
) -> None:
    snap_home = home / "snap" / "steam" / "common"
    _install_steam(snap_home, SNAP_PID)
    processes[SNAP_PID] = "steam"
    if session_config_home is None:
        monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    else:
        monkeypatch.setenv("XDG_CONFIG_HOME", str(home / session_config_home))

    assert snap.get_game_launch_env(str(home / config)) == {
        "HOME": str(snap_home),
        "XDG_CONFIG_HOME": str(home / expected),
    }


def test_snap_steam_does_not_block_steamworks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(availability, "SNAP_STEAM_PATH", tmp_path)
    monkeypatch.setattr(availability, "_is_steam_running", lambda: True)

    assert availability.check_steam_available("libs")


@pytest.mark.parametrize("entry_point", ["subscription", "game_launch", "pool"])
def test_home_is_set_before_steamworks_init(
    entry_point: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    steam_home = Path("/snap-home")
    homes: list[str] = []

    def fake_interface(**kwargs: object) -> MagicMock:
        homes.append(wrapper.os.environ["HOME"])
        return MagicMock(steam_not_running=True)

    monkeypatch.setenv("HOME", "/home")
    monkeypatch.setenv("SWPY_PATH", "")
    monkeypatch.setattr(wrapper, "SteamworksInterface", fake_interface)
    monkeypatch.setattr(wrapper, "launch_game_process", MagicMock())

    if entry_point == "subscription":
        wrapper.SteamworksSubscriptionHandler(
            "subscribe", 1, steam_home=steam_home
        ).run()
    elif entry_point == "game_launch":
        env = {"HOME": str(steam_home)}
        wrapper.SteamworksGameLaunch("game", env=env).run()
    else:
        cwd = str(Path.cwd())
        wrapper._pool_init_worker(cwd, "libs", MagicMock(), steam_home)

    assert homes == [str(steam_home)]


@pytest.mark.parametrize("use_snap_steam", [True, False])
def test_dependency_query_respects_snap_preference(
    use_snap_steam: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    steam_home = Path("/snap-home")
    pool = MagicMock()
    monkeypatch.setattr(webapi, "check_steam_available", lambda *a, **kw: True)
    monkeypatch.setattr(webapi, "get_snap_steam_home", lambda: steam_home)
    monkeypatch.setattr(webapi, "Pool", pool)
    query = webapi.DynamicQuery(
        "", 294100, get_appid_deps=True, use_snap_steam=use_snap_steam
    )

    query.ISteamUGC_GetAppDependencies(["1"], {"database": {"1": {}}})

    expected = steam_home if use_snap_steam else None
    assert pool.call_args.kwargs["initargs"][-1] == expected
