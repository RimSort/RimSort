"""Tests for ``rimsort_native.fs``, the Python face of ``rimsort-core``'s fs module."""

import os
import sys
from pathlib import Path

import pytest
from rimsort_native.fs import dir_size

# ---------------------------------------------------------------------------
# dir_size -- real filesystem via tmp_path
# ---------------------------------------------------------------------------


class TestDirSize:
    def test_empty_directory(self, tmp_path: Path) -> None:
        assert dir_size(str(tmp_path)) == 0

    def test_single_file(self, tmp_path: Path) -> None:
        f = tmp_path / "file.txt"
        f.write_bytes(b"hello")
        assert dir_size(str(tmp_path)) == 5

    def test_multiple_files(self, tmp_path: Path) -> None:
        (tmp_path / "a.txt").write_bytes(b"aaa")
        (tmp_path / "b.txt").write_bytes(b"bb")
        assert dir_size(str(tmp_path)) == 5

    def test_nested_directories(self, tmp_path: Path) -> None:
        sub = tmp_path / "sub"
        sub.mkdir()
        (tmp_path / "top.txt").write_bytes(b"top")
        (sub / "nested.txt").write_bytes(b"nested")
        assert dir_size(str(tmp_path)) == 9

    def test_deeply_nested(self, tmp_path: Path) -> None:
        deep = tmp_path / "a" / "b" / "c"
        deep.mkdir(parents=True)
        (deep / "deep.txt").write_bytes(b"deep")
        assert dir_size(str(tmp_path)) == 4

    def test_missing_directory(self, tmp_path: Path) -> None:
        assert dir_size(str(tmp_path / "missing")) == 0

    def test_accepts_path_objects(self, tmp_path: Path) -> None:
        (tmp_path / "file.txt").write_bytes(b"abc")
        assert dir_size(tmp_path) == 3


def _make_dir_link(link: Path, target: Path) -> None:
    """Create a directory junction (Windows) or directory symlink (POSIX).

    :param link: The link/junction path to create.
    :param target: The directory the link points to.
    """
    if sys.platform == "win32":
        from _winapi import CreateJunction

        CreateJunction(str(target), str(link))
    else:
        os.symlink(str(target), str(link), target_is_directory=True)


# ---------------------------------------------------------------------------
# dir_size -- link/junction cycle handling
# ---------------------------------------------------------------------------


class TestDirSizeLinkHandling:
    def test_junction_cycle_terminates(self, tmp_path: Path) -> None:
        mod = tmp_path / "mod"
        mod.mkdir()
        (mod / "file.txt").write_bytes(b"abc")
        _make_dir_link(mod / "loop", mod)
        assert dir_size(str(mod)) == 3

    def test_linked_directory_not_traversed(self, tmp_path: Path) -> None:
        outside = tmp_path / "outside"
        outside.mkdir()
        (outside / "big.bin").write_bytes(b"x" * 100)
        mod = tmp_path / "mod"
        mod.mkdir()
        (mod / "own.txt").write_bytes(b"own")
        _make_dir_link(mod / "link", outside)
        assert dir_size(str(mod)) == 3

    @pytest.mark.skipif(
        sys.platform == "win32", reason="file symlinks require elevated privileges"
    )
    def test_symlinked_file_not_followed(self, tmp_path: Path) -> None:
        real = tmp_path / "real.txt"
        real.write_bytes(b"x" * 50)
        os.symlink(real, tmp_path / "link.txt")
        assert dir_size(str(tmp_path)) == 50
