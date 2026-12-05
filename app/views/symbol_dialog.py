"""The symbol picker.

It opens the way the color dialog does: a small modal window where a
click picks a symbol and OK confirms. The built-in symbols fill an eight
by seven grid, three rows of glyphs over four rows of bold letters and
digits, and sixteen custom slots sit under them for images of the user's
own.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QEvent, QObject, QSize
from PySide6.QtGui import QColor, QIcon, QPalette
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.utils.symbols import (
    BUILT_IN_SYMBOLS,
    CUSTOM,
    CUSTOM_COUNT,
    GLYPH_ORDER,
    custom_symbols,
    empty_slot_icon,
    forget_symbols,
    is_symbol,
    no_symbol_icon,
    remove_custom_symbol,
    save_custom_symbol,
    symbol_icon,
    symbol_kind,
    symbol_label,
)

COLUMNS = 8
CELL = 38
ICON = 28

IMAGE_FILTER = "*.png *.PNG *.jpg *.jpeg *.JPG *.JPEG *.gif *.bmp *.webp *.svg *.ico"


class SymbolDialog(QDialog):
    """A grid of symbols where one is picked, and OK returns it."""

    def __init__(self, parent: QWidget | None = None, current: str = "") -> None:
        super().__init__(parent)
        self.setWindowTitle(self.tr("Select Symbol"))
        self.selected_symbol = ""
        self._color = self._text_color()
        self._cells: dict[str, QToolButton] = {}
        self._slots: list[QToolButton] = []
        self._symbols_of: dict[QToolButton, str] = {}

        layout = QVBoxLayout(self)

        top = QHBoxLayout()
        layout.addLayout(top)
        self._none_button = self._cell()
        self._none_button.clicked.connect(lambda: self._choose(""))
        top.addWidget(self._none_button)
        top.addStretch()
        self._chosen = QLabel()
        top.addWidget(self._chosen)

        self._built_in_grid = QGridLayout()
        self._built_in_grid.setSpacing(4)
        layout.addLayout(self._built_in_grid)
        for index, symbol in enumerate(BUILT_IN_SYMBOLS):
            row = index // COLUMNS
            self._built_in_grid.addWidget(
                self._make_cell(symbol),
                row + (1 if row >= len(GLYPH_ORDER) // COLUMNS else 0),
                index % COLUMNS,
            )
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        self._built_in_grid.addWidget(line, len(GLYPH_ORDER) // COLUMNS, 0, 1, COLUMNS)

        layout.addWidget(QLabel(self.tr("Custom symbols")))
        self._custom_grid = QGridLayout()
        self._custom_grid.setSpacing(4)
        layout.addLayout(self._custom_grid)
        for index in range(CUSTOM_COUNT):
            button = self._cell()
            # clicked hands its checked state over first
            button.clicked.connect(
                lambda _checked=False, index=index: self._slot_clicked(index)
            )
            self._slots.append(button)
            self._custom_grid.addWidget(button, index // COLUMNS, index % COLUMNS)

        button_row = QHBoxLayout()
        layout.addLayout(button_row)
        self._import_button = QPushButton(self.tr("Import symbol..."))
        self._import_button.clicked.connect(self._import_into_empty_slot)
        self._remove_button = QPushButton(self.tr("Remove symbol"))
        self._remove_button.clicked.connect(self._remove_selected)
        button_row.addWidget(self._import_button)
        button_row.addWidget(self._remove_button)
        button_row.addStretch()
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        button_row.addWidget(buttons)

        self._refresh_icons()
        wanted = current if is_symbol(current) else ""
        if wanted and symbol_icon(wanted, self._color, ICON) is None:
            wanted = ""
        self._choose(wanted)

    @staticmethod
    def get_symbol(parent: QWidget | None = None, current: str = "") -> str | None:
        """The symbol picked in the dialog: its identifier, an empty
        string for no symbol, or None when the dialog was cancelled."""
        dialog = SymbolDialog(parent, current)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return None
        return dialog.selected_symbol

    def _cell(self) -> QToolButton:
        button = QToolButton(self)
        button.setCheckable(True)
        button.setFixedSize(CELL, CELL)
        button.setIconSize(QSize(ICON, ICON))
        # A double-click on a picked cell confirms the choice
        button.installEventFilter(self)
        return button

    def _make_cell(self, symbol: str) -> QToolButton:
        button = self._cell()
        button.clicked.connect(
            lambda _checked=False, symbol=symbol: self._choose(symbol)
        )
        self._cells[symbol] = button
        return button

    def _text_color(self) -> QColor:
        """The color the theme gives text here, which the symbols are drawn
        in."""
        probe = QLabel(self)
        probe.ensurePolished()
        return probe.palette().color(QPalette.ColorRole.WindowText)

    @staticmethod
    def _describe(button: QToolButton, text: str) -> None:
        button.setToolTip(text)
        button.setAccessibleName(text)

    def _refresh_icons(self) -> None:
        """Draw every cell again, so an imported or removed custom symbol
        shows as it now is, and remember which cells hold a symbol, for
        a double-click on them."""
        self._symbols_of = {self._none_button: ""}
        self._none_button.setIcon(no_symbol_icon(self._color, ICON))
        self._describe(self._none_button, self.tr("No symbol"))
        for symbol, button in self._cells.items():
            self._symbols_of[button] = symbol
            icon = symbol_icon(symbol, self._color, ICON)
            button.setIcon(icon if icon is not None else QIcon())
            self._describe(button, symbol_label(symbol))
        for index, button in enumerate(self._slots):
            symbol = f"{CUSTOM}:{index}"
            icon = symbol_icon(symbol, self._color, ICON)
            if icon is None:
                icon = empty_slot_icon(self._color, ICON)
                self._describe(
                    button,
                    self.tr("Import a symbol into slot {number}").format(
                        number=index + 1
                    ),
                )
            else:
                self._symbols_of[button] = symbol
                self._describe(button, symbol_label(symbol))
            button.setIcon(icon)

    def _choose(self, symbol: str) -> None:
        """Mark one choice and clear every other."""
        self.selected_symbol = symbol
        self._none_button.setChecked(symbol == "")
        for other, button in self._cells.items():
            button.setChecked(other == symbol)
        for index, button in enumerate(self._slots):
            button.setChecked(symbol == f"{CUSTOM}:{index}")
        self._remove_button.setEnabled(symbol_kind(symbol) == CUSTOM)
        self._chosen.setText(
            self.tr("Selected: {name}").format(name=symbol_label(symbol))
        )

    def _slot_clicked(self, index: int) -> None:
        if index in self._occupied():
            self._choose(f"{CUSTOM}:{index}")
        else:
            self._import(index)

    @staticmethod
    def _occupied() -> set[int]:
        return {index for index, filled in enumerate(custom_symbols()) if filled}

    def _import(self, index: int) -> None:
        """Ask for an image and copy it into one custom slot."""
        path, _filter = QFileDialog.getOpenFileName(
            self,
            self.tr("Import symbol"),
            "",
            self.tr("Images") + f" ({IMAGE_FILTER})",
        )
        if not path:
            return
        if save_custom_symbol(index, Path(path)):
            forget_symbols()
            self._refresh_icons()
            self._choose(f"{CUSTOM}:{index}")
        else:
            QMessageBox.warning(
                self,
                self.tr("Import symbol"),
                self.tr("That file could not be read as an image."),
            )

    def _import_into_empty_slot(self) -> None:
        empty = [
            index for index in range(CUSTOM_COUNT) if index not in self._occupied()
        ]
        if not empty:
            QMessageBox.information(
                self,
                self.tr("Import symbol"),
                self.tr("All sixteen custom slots hold a symbol. Remove one first."),
            )
            return
        self._import(empty[0])

    def _remove_selected(self) -> None:
        if symbol_kind(self.selected_symbol) != CUSTOM:
            return
        remove_custom_symbol(int(self.selected_symbol.partition(":")[2]))
        forget_symbols()
        self._refresh_icons()
        self._choose("")

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        # A double-click on a symbol picks it and confirms the choice, as a
        # double-click does on a color in the color dialog
        if event.type() == QEvent.Type.MouseButtonDblClick:
            symbol = (
                self._symbols_of.get(watched)
                if isinstance(watched, QToolButton)
                else None
            )
            if symbol is not None:
                self._choose(symbol)
                self.accept()
                return True
        return super().eventFilter(watched, event)
