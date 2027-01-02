"""The issues a mod can carry in RimSort's lists, each one a user may
ignore on its own: the keys the lists' recalculation fills for it."""

from __future__ import annotations

from typing import NamedTuple

from PySide6.QtCore import QT_TRANSLATE_NOOP

# The kind the Game Version column holds
VERSION_ISSUE = "version"


class IssueKind(NamedTuple):
    """One kind of issue: its identifier as it is kept, the recalculation's
    keys that make it up, and its label marked for the translators."""

    identifier: str
    keys: tuple[str, ...]
    label: str


ISSUE_KINDS: tuple[IssueKind, ...] = (
    IssueKind(
        VERSION_ISSUE,
        ("version_mismatch",),
        str(QT_TRANSLATE_NOOP("ModernModsTable", "Version mismatch")),
    ),
    IssueKind(
        "dependencies",
        ("missing_dependencies", "alternative_dependencies"),
        str(QT_TRANSLATE_NOOP("ModernModsTable", "Missing dependencies")),
    ),
    IssueKind(
        "incompatibilities",
        ("conflicting_incompatibilities", "reverse_incompatibilities"),
        str(QT_TRANSLATE_NOOP("ModernModsTable", "Incompatibilities")),
    ),
    IssueKind(
        "load_order",
        ("load_before_violations", "load_after_violations"),
        str(QT_TRANSLATE_NOOP("ModernModsTable", "Load order")),
    ),
    IssueKind(
        "alternative",
        ("use_this_instead",),
        str(QT_TRANSLATE_NOOP("ModernModsTable", "Use this instead")),
    ),
)


def kind_of(identifier: str) -> IssueKind | None:
    """The kind kept under `identifier`."""
    return next((kind for kind in ISSUE_KINDS if kind.identifier == identifier), None)
