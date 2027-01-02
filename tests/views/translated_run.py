"""A stand-in catalog for a translated run, shared by the view tests.

Qt asks its translator for every string a widget shows. The catalog here
answers with the string wrapped in marks that tell which class asked, and
it logs each question, so a test can read what a widget asked for and in
whose name. The fixture that installs it is `dictionary`, in the view
tests' conftest.
"""

from __future__ import annotations

from PySide6.QtCore import QTranslator

# The classes whose strings the Modern views read through their own tr
CLASSIC_CONTEXTS = frozenset(
    {"ModsPanel", "ModListWidget", "ModListItemInner", "ModInfoPanel"}
)


class Dictionary(QTranslator):
    """Stands in for a loaded catalog and logs what was asked of it."""

    def __init__(self) -> None:
        super().__init__()
        self.lookups: list[tuple[str, str]] = []

    def isEmpty(self) -> bool:
        return False

    def translate(
        self,
        context: str | None,
        sourceText: str | None,
        disambiguation: str | None = None,
        n: int = -1,
    ) -> str:
        if not sourceText:
            return ""
        self.lookups.append((context or "", sourceText))
        if context in CLASSIC_CONTEXTS:
            return f"«{sourceText}»"
        return f"‹{sourceText}›"
