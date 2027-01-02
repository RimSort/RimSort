import subprocess
import sys
from pathlib import Path


def test_native_stubs_match_built_module(tmp_path: Path) -> None:
    """The hand-written ``_native.pyi`` stub matches the compiled module."""
    # stubtest takes the bundled Steamworks library for an extension module
    allowlist = tmp_path / "allowlist.txt"
    allowlist.write_text("rimsort_native\\.libsteam_api\n", encoding="utf-8")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "mypy.stubtest",
            "rimsort_native",
            "--allowlist",
            str(allowlist),
            "--ignore-unused-allowlist",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
