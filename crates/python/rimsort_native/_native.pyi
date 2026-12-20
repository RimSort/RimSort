"""The compiled ``rimsort-native`` crate.

Keep in sync with its exports; ``tests/native/test_stubs.py`` runs stubtest
against the built module.
"""

from os import PathLike

__all__ = ["CircularDependencyError", "dir_size", "find_cycles", "topo_levels"]

class CircularDependencyError(ValueError):
    """The dependency graph has a cycle, so it cannot be sorted."""

def dir_size(path: str | PathLike[str]) -> int:
    """Return the total size in bytes of all files under ``path``.

    Links and junctions are neither followed nor counted, and unreadable
    entries are skipped, so a missing ``path`` measures 0. Releases the GIL.
    """

def topo_levels(graph: dict[str, set[str]]) -> list[list[str]]:
    """Group the items of a dependency graph into topological levels.

    ``graph`` maps each item to the items it depends on. The first level holds
    the items with no dependencies; each later level holds the items whose
    dependencies are all in earlier levels. Items that appear only as
    dependencies are included, self-dependencies are ignored, and each level is
    in ascending order. Releases the GIL.

    :raises CircularDependencyError: If the graph has a dependency cycle.
    """

def find_cycles(graph: dict[str, set[str]]) -> list[list[str]]:
    """Return one dependency cycle per group of items that depend on each other.

    Each cycle lists items in dependency order, starting at the group's first
    item in ascending order, without repeating it; the last item depends on the
    first. Breaking every cycle reported may still leave others in the same
    group. Releases the GIL.
    """
