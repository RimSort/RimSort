"""The guide beside each search field of the Modern UI: what a prefix
names and how a term is matched."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import QT_TRANSLATE_NOOP, QCoreApplication, Qt
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QLabel,
    QToolButton,
    QVBoxLayout,
)

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget

# The question button's side: a round button beside a search field
_SIDE = 22

# Each field once: the prefixes that name it, and its line marked for the translators
_ENTRIES: tuple[tuple[str, str], ...] = (
    ("name:", str(QT_TRANSLATE_NOOP("SearchGuide", "The mod's name"))),
    (
        "packageid:",
        str(QT_TRANSLATE_NOOP("SearchGuide", "The mod's package id")),
    ),
    ("tags:", str(QT_TRANSLATE_NOOP("SearchGuide", "The tags you gave the mod"))),
    (
        "author:  authors:",
        str(QT_TRANSLATE_NOOP("SearchGuide", "The mod's authors")),
    ),
    (
        "id:  publishedfileid:",
        str(QT_TRANSLATE_NOOP("SearchGuide", "The mod's Workshop id")),
    ),
    ("version:", str(QT_TRANSLATE_NOOP("SearchGuide", "The mod's own version"))),
    (
        "gameversion:",
        str(QT_TRANSLATE_NOOP("SearchGuide", "The game versions the mod supports")),
    ),
    (
        "notes:",
        str(QT_TRANSLATE_NOOP("SearchGuide", "The notes you wrote for the mod")),
    ),
)


class SearchGuide(QDialog):
    """What a search field takes: a word finds a name, a prefix names
    another field, and a term forgives a typo."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        # RimSort's themes paint a window by its name, and every one paints the settings window's
        self.setObjectName("settingsPanel")
        self.setWindowTitle(self.tr("Search guide"))
        self.setMinimumWidth(380)
        layout = QVBoxLayout(self)
        intro = QLabel(
            self.tr(
                "A word finds a mod whose name holds it, and every term has to "
                "hold. A word with a prefix searches that field instead. Quotes "
                "keep a phrase together, and a term forgives a typo or letters "
                "skipped in order."
            )
        )
        intro.setWordWrap(True)
        layout.addWidget(intro)
        for prefixes, holds in _ENTRIES:
            line = QLabel(f"<b>{prefixes}</b>&nbsp;&nbsp;{self.tr(holds)}")
            layout.addWidget(line)
        examples = QLabel(
            self.tr("Examples:")
            + ' <b>harmony</b>, <b>author:ann tags:ui</b>, <b>name:"red army"</b>'
        )
        layout.addWidget(examples)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)


def make_search_guide_button(parent: QWidget | None = None) -> QToolButton:
    """A small round question that opens the guide beside its field; a
    press while the guide stands open brings that one forward."""
    button = QToolButton(parent)
    button.setObjectName("ModernSearchGuideButton")
    button.setText("?")
    button.setToolTip(QCoreApplication.translate("SearchGuide", "How to search"))
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setFixedSize(_SIDE, _SIDE)

    def _show_guide(*_args: object) -> None:
        # One guide stands at a time, whichever field asked for it
        for widget in QApplication.topLevelWidgets():
            if isinstance(widget, SearchGuide) and widget.isVisible():
                widget.raise_()
                widget.activateWindow()
                return
        SearchGuide(button.window()).show()

    button.clicked.connect(_show_guide)
    return button
