"""The compiled ``rimsort-native`` crate.

Keep in sync with its exports; ``tests/native/test_stubs.py`` runs stubtest
against the built module.
"""

from os import PathLike

__all__ = ["dir_size"]

def dir_size(path: str | PathLike[str]) -> int:
    """Return the total size in bytes of all files under ``path``.

    Links and junctions are neither followed nor counted, and unreadable
    entries are skipped, so a missing ``path`` measures 0. Releases the GIL.
    """
