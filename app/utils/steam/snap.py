import os
import sys
from pathlib import Path

import psutil

_UNITY_CONFIG = Path("unity3d/Ludeon Studios/RimWorld by Ludeon Studios/Config")


def _is_steam_running_in(home: Path) -> bool:
    """Check whether the Steam client using the given home directory is running.

    :param home: Home directory the Steam client runs with
    :return: True if the PID Steam recorded there belongs to a live Steam process
    """
    try:
        pid = int((home / ".steam" / "steam.pid").read_text(encoding="utf-8"))
        return psutil.Process(pid).name() == "steam"
    except OSError, ValueError, psutil.Error:
        return False


def get_snap_steam_home() -> Path | None:
    """Get the Steam snap's home directory if that is the Steam client in use.

    The Steamworks API finds the client through ``$HOME/.steam``, but the Steam
    snap runs with its own home directory. A running client wins over one that is only
    installed, and a regular install wins over Snap.

    :return: The Steam snap's home directory, or None if another client is in use
    """
    if not sys.platform.startswith("linux"):
        return None

    home = Path.home()
    snap_home = home / "snap" / "steam" / "common"
    if not (snap_home / ".steam").is_dir() or _is_steam_running_in(home):
        return None

    if _is_steam_running_in(snap_home) or not (home / ".steam").exists():
        return snap_home
    return None


def get_game_launch_env(config_folder: str) -> dict[str, str] | None:
    """Get the environment a directly launched game needs to use the Steam snap.

    ``HOME`` also decides which config folder the game reads, so that is set
    separately. The game then keeps using the folder RimSort is configured with.

    :param config_folder: RimWorld config folder of the current instance
    :return: Environment variables for the game, or None if none are needed
    """
    snap_home = get_snap_steam_home()
    if snap_home is None:
        return None

    config = Path(config_folder)
    if config.parts[-len(_UNITY_CONFIG.parts) :] == _UNITY_CONFIG.parts:
        config_home = str(config.parents[len(_UNITY_CONFIG.parts) - 1])
    else:
        # Custom or Proton folder: keep what the game would use without the snap.
        config_home = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return {"HOME": str(snap_home), "XDG_CONFIG_HOME": config_home}
