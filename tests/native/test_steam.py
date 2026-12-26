"""Tests for ``rimsort_native.steam`` that do not need a running Steam client."""

import subprocess
import sys
from pathlib import Path

import pytest
from rimsort_native.steam import SteamError, SteamInitError

CONNECT = """
from rimsort_native.steam import SteamClient, SteamInitError
for _ in range(2):
    try:
        SteamClient()
    except SteamInitError as e:
        print("refused:", e)
"""


def test_connecting_without_steam_raises(tmp_path: Path) -> None:
    """Failing to connect is an exception, and does not prevent a retry.

    Runs in a subprocess, with no home directory to find a Steam client through
    and no app ID, so that it never connects to a developer's own Steam.
    """
    if sys.platform != "linux":
        pytest.skip("Steam is only located through HOME on Linux")
    result = subprocess.run(
        [sys.executable, "-c", CONNECT],
        cwd=tmp_path,
        env={"HOME": str(tmp_path)},
        capture_output=True,
        text=True,
        check=True,
    )
    lines = [line for line in result.stdout.splitlines() if line.startswith("refused:")]
    assert len(lines) == 2
    assert not any("already connected" in line for line in lines)


def test_errors_share_a_base_class() -> None:
    assert issubclass(SteamInitError, SteamError)
    assert issubclass(SteamError, RuntimeError)
