"""Exercise the Windows updater's logging block without running the update."""

import os
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.skipif(sys.platform != "win32", reason="Requires cmd.exe")
@pytest.mark.parametrize("log_path", ["", "update.log"])
def test_update_log_with_parenthesized_weekday(tmp_path: Path, log_path: str) -> None:
    updater = Path(__file__).resolve().parents[2] / "update.bat"
    script = updater.read_text(encoding="utf-8")
    setup = next(
        line for line in script.splitlines() if line.lower().startswith("setlocal ")
    )
    log_start = script.split("REM Log start\n", 1)[1].split("\n\n", 1)[0]
    probe = tmp_path / "log.bat"
    probe.write_text(f"@echo off\n{setup}\n{log_start}\n", encoding="ascii")

    date = "2026/12/04 (木)"
    time = "21:28:52.78"
    result = subprocess.run(
        ["cmd.exe", "/d", "/u", "/c", probe.name],
        cwd=tmp_path,
        env={**os.environ, "DATE": date, "TIME": time, "LOG_PATH": log_path},
        capture_output=True,
        check=True,
    )

    output = (tmp_path / log_path).read_bytes() if log_path else result.stdout
    assert f"[{date} {time}] INFO: Starting RimSort update process" in output.decode(
        "utf-16-le"
    )
