import subprocess
import sys


def test_native_stubs_match_built_module() -> None:
    """The hand-written ``_native.pyi`` stub matches the compiled module."""
    result = subprocess.run(
        [sys.executable, "-m", "mypy.stubtest", "rimsort_native"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
