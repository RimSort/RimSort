"""Native (Rust) implementations of RimSort internals.

Built from ``crates/rimsort-native``; keep in sync with its exports.
"""

from os import PathLike

def dir_size(path: str | PathLike[str]) -> int:
    """Return the total size in bytes of all files under ``path``.

    Links and junctions are neither followed nor counted, and unreadable
    entries are skipped, so a missing ``path`` measures 0. Releases the GIL.
    """
