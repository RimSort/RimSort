"""Tests for the symbol picker.

Fifty-six built-in symbols fill an eight by seven grid under the choice
of no symbol, sixteen custom slots sit beneath them, and OK returns the
picked symbol's identifier.
"""

from __future__ import annotations

from pathlib import Path
from typing import cast

import pytest
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtWidgets import QFileDialog, QGridLayout, QMessageBox, QWidget
from pytestqt.qtbot import QtBot

from app.utils import symbols
from app.views.symbol_dialog import CELL, COLUMNS, ICON, SymbolDialog

RED = QColor("#c0392b")
LEFT = Qt.MouseButton.LeftButton


def _dialog(qtbot: QtBot, current: str = "") -> SymbolDialog:
    built = SymbolDialog(current=current)
    qtbot.addWidget(built)
    return built


def _click(qtbot: QtBot, widget: QWidget, button: Qt.MouseButton) -> None:
    qtbot.mouseClick(widget, button)  # type: ignore[no-untyped-call]


def _double_click(qtbot: QtBot, widget: QWidget, button: Qt.MouseButton) -> None:
    qtbot.mouseDClick(widget, button)  # type: ignore[no-untyped-call]


def _position(grid: QGridLayout, widget: QWidget) -> tuple[int, int]:
    index = grid.indexOf(widget)
    assert index >= 0
    position = cast("tuple[int, int, int, int]", grid.getItemPosition(index))
    return position[0], position[1]


def _picture(path: Path) -> Path:
    picture = QPixmap(40, 40)
    picture.fill(RED)
    assert picture.save(str(path), "PNG")
    return path


def _choose_file(monkeypatch: pytest.MonkeyPatch, path: Path | None) -> list[object]:
    """Stand in for the file chooser: it answers with the path, or with
    a cancelled choice when given None, and remembers each time it was
    asked."""
    asked: list[object] = []

    def get_open_file_name(*args: object, **kwargs: object) -> tuple[str, str]:
        asked.append(args)
        return (str(path), "") if path is not None else ("", "")

    monkeypatch.setattr(QFileDialog, "getOpenFileName", get_open_file_name)
    return asked


def _notices(monkeypatch: pytest.MonkeyPatch, name: str) -> list[str]:
    """Collect the text of each message box of the given kind."""
    shown: list[str] = []
    monkeypatch.setattr(
        QMessageBox, name, lambda *args, **kwargs: shown.append(args[2])
    )
    return shown


def _confirmations(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Collect the symbol picked each time the dialog confirms itself."""
    confirmed: list[str] = []
    monkeypatch.setattr(
        SymbolDialog, "accept", lambda self: confirmed.append(self.selected_symbol)
    )
    return confirmed


@pytest.fixture(autouse=True)
def clean_symbols() -> None:
    symbols.forget_symbols()


class TestTheGrid:
    def test_builtin_cells_fill_seven_full_rows(self, qtbot: QtBot) -> None:
        dialog = _dialog(qtbot)
        positions = [
            _position(dialog._built_in_grid, button)
            for button in dialog._cells.values()
        ]
        assert len(positions) == 56
        # The third row is the line between the glyphs and the letters
        assert sorted({row for row, _column in positions}) == [0, 1, 2, 4, 5, 6, 7]
        for row in (0, 1, 2, 4, 5, 6, 7):
            assert sum(1 for found, _column in positions if found == row) == COLUMNS
        assert sorted({column for _row, column in positions}) == list(range(COLUMNS))

    def test_glyphs_sit_above_the_line_and_letters_and_digits_below(
        self, qtbot: QtBot
    ) -> None:
        dialog = _dialog(qtbot)
        grid = dialog._built_in_grid
        assert _position(grid, dialog._cells["glyph:circle"]) == (0, 0)
        assert _position(grid, dialog._cells["glyph:anchor"]) == (2, 7)
        assert _position(grid, dialog._cells["letter:A"]) == (4, 0)
        assert _position(grid, dialog._cells["letter:Z"]) == (7, 1)
        assert _position(grid, dialog._cells["digit:0"]) == (7, 2)
        assert _position(grid, dialog._cells["digit:5"]) == (7, 7)

    def test_every_cell_is_one_size_and_names_its_symbol(self, qtbot: QtBot) -> None:
        dialog = _dialog(qtbot)
        for symbol, button in dialog._cells.items():
            assert button.minimumSize() == QSize(CELL, CELL)
            assert button.maximumSize() == QSize(CELL, CELL)
            assert not button.icon().isNull(), symbol
            name = symbols.symbol_label(symbol)
            assert button.accessibleName() == name
            assert button.toolTip() == name

    def test_no_symbol_sits_above_the_grid_and_is_picked_to_start(
        self, qtbot: QtBot
    ) -> None:
        dialog = _dialog(qtbot)
        assert not dialog._none_button.icon().isNull()
        assert dialog._none_button.accessibleName() == "No symbol"
        assert dialog._none_button.isChecked()
        assert dialog._chosen.text() == "Selected: No symbol"

    def test_sixteen_custom_slots_sit_in_two_rows_of_eight(self, qtbot: QtBot) -> None:
        dialog = _dialog(qtbot)
        positions = [_position(dialog._custom_grid, slot) for slot in dialog._slots]
        assert len(positions) == 16
        assert sorted(positions) == [
            (row, column) for row in range(2) for column in range(COLUMNS)
        ]

    def test_an_empty_slot_offers_to_import_into_it(self, qtbot: QtBot) -> None:
        dialog = _dialog(qtbot)
        assert dialog._slots[5].accessibleName() == "Import a symbol into slot 6"
        assert not dialog._slots[5].icon().isNull()


class TestChoosing:
    def test_clicking_a_cell_picks_it_alone(self, qtbot: QtBot) -> None:
        dialog = _dialog(qtbot)

        _click(qtbot, dialog._cells["glyph:star"], LEFT)

        assert dialog.selected_symbol == "glyph:star"
        assert [s for s, button in dialog._cells.items() if button.isChecked()] == [
            "glyph:star"
        ]
        assert not dialog._none_button.isChecked()
        assert dialog._chosen.text() == "Selected: Star"

        _click(qtbot, dialog._cells["letter:A"], LEFT)

        assert dialog.selected_symbol == "letter:A"
        assert not dialog._cells["glyph:star"].isChecked()
        assert dialog._chosen.text() == "Selected: Letter A"

    def test_no_symbol_clears_the_choice(self, qtbot: QtBot) -> None:
        dialog = _dialog(qtbot, current="digit:3")
        assert dialog.selected_symbol == "digit:3"

        _click(qtbot, dialog._none_button, LEFT)

        assert dialog.selected_symbol == ""
        assert dialog._none_button.isChecked()
        assert not any(button.isChecked() for button in dialog._cells.values())
        assert dialog._chosen.text() == "Selected: No symbol"

    @pytest.mark.parametrize(
        ("current", "picked"),
        [
            ("glyph:ring", "glyph:ring"),
            ("letter:M", "letter:M"),
            ("digit:1", "digit:1"),
            ("nonsense", ""),
            ("custom:9", ""),
        ],
    )
    def test_it_opens_on_the_current_symbol(
        self, qtbot: QtBot, current: str, picked: str
    ) -> None:
        dialog = _dialog(qtbot, current=current)
        assert dialog.selected_symbol == picked
        # Exactly one of the cells is picked when there is a choice, and
        # only "No symbol" when there is none
        every = (dialog._none_button, *dialog._cells.values(), *dialog._slots)
        assert [button for button in every if button.isChecked()] == (
            [dialog._cells[picked]] if picked else [dialog._none_button]
        )

    def test_a_double_click_on_a_symbol_cell_confirms(
        self, qtbot: QtBot, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        dialog = _dialog(qtbot)
        confirmed = _confirmations(monkeypatch)

        # As a mouse sends it: the click that picks, then the double-click
        _click(qtbot, dialog._cells["glyph:heart"], LEFT)
        _double_click(qtbot, dialog._cells["glyph:heart"], LEFT)

        assert confirmed == ["glyph:heart"]
        assert dialog._cells["glyph:heart"].isChecked()

    def test_a_double_click_on_no_symbol_confirms_that(
        self, qtbot: QtBot, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        dialog = _dialog(qtbot, current="glyph:star")
        confirmed = _confirmations(monkeypatch)

        _double_click(qtbot, dialog._none_button, LEFT)

        assert confirmed == [""]
        assert dialog._none_button.isChecked()

    def test_a_double_click_on_an_empty_slot_confirms_nothing(
        self, qtbot: QtBot, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        dialog = _dialog(qtbot)
        confirmed = _confirmations(monkeypatch)
        asked = _choose_file(monkeypatch, None)

        _click(qtbot, dialog._slots[0], LEFT)
        _double_click(qtbot, dialog._slots[0], LEFT)

        assert confirmed == []
        # The click asked for an image once, and the cancelled choice
        # picked nothing
        assert len(asked) == 1
        assert dialog.selected_symbol == ""


class TestTheAnswer:
    def test_ok_returns_the_picked_symbol(
        self, qtbot: QtBot, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        held: list[SymbolDialog] = []

        def pick_then_ok(dialog: SymbolDialog) -> int:
            held.append(dialog)
            dialog._choose("digit:3")
            return 1

        monkeypatch.setattr(SymbolDialog, "exec", pick_then_ok)

        assert SymbolDialog.get_symbol() == "digit:3"
        for dialog in held:
            qtbot.addWidget(dialog)

    def test_cancel_returns_nothing(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(SymbolDialog, "exec", lambda dialog: 0)
        assert SymbolDialog.get_symbol(current="glyph:star") is None

    def test_ok_with_no_symbol_picked_returns_an_empty_string(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(SymbolDialog, "exec", lambda dialog: 1)
        assert SymbolDialog.get_symbol() == ""


class TestCustomSymbols:
    def test_an_imported_image_fills_its_slot_and_is_picked(
        self, qtbot: QtBot, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        dialog = _dialog(qtbot)
        empty_mark = symbols.empty_slot_icon(dialog._color, ICON).pixmap(ICON).toImage()
        assert dialog._slots[3].icon().pixmap(ICON).toImage() == empty_mark
        _choose_file(monkeypatch, _picture(tmp_path / "face.png"))

        _click(qtbot, dialog._slots[3], LEFT)

        assert dialog.selected_symbol == "custom:3"
        assert symbols.custom_symbols()[3] is True
        assert dialog._slots[3].accessibleName() == "Custom symbol 4"
        assert dialog._slots[3].icon().pixmap(ICON).toImage() != empty_mark

    def test_the_import_button_fills_the_first_empty_slot(
        self, qtbot: QtBot, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        assert symbols.save_custom_symbol(0, _picture(tmp_path / "first.png"))
        symbols.forget_symbols()
        dialog = _dialog(qtbot)
        _choose_file(monkeypatch, _picture(tmp_path / "second.png"))

        _click(qtbot, dialog._import_button, LEFT)

        assert dialog.selected_symbol == "custom:1"

    def test_an_image_that_cannot_be_read_is_refused_with_a_notice(
        self, qtbot: QtBot, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        dialog = _dialog(qtbot)
        broken = tmp_path / "broken.png"
        broken.write_bytes(b"not an image")
        _choose_file(monkeypatch, broken)
        warnings = _notices(monkeypatch, "warning")

        _click(qtbot, dialog._slots[2], LEFT)

        assert warnings == ["That file could not be read as an image."]
        assert dialog.selected_symbol == ""
        assert symbols.custom_symbols() == (False,) * 16

    def test_cancelling_the_file_chooser_changes_nothing(
        self, qtbot: QtBot, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        dialog = _dialog(qtbot)
        _choose_file(monkeypatch, None)

        _click(qtbot, dialog._slots[7], LEFT)

        assert dialog.selected_symbol == ""
        assert symbols.custom_symbols() == (False,) * 16

    def test_removing_empties_the_picked_slot_and_clears_the_choice(
        self, qtbot: QtBot, tmp_path: Path
    ) -> None:
        assert symbols.save_custom_symbol(4, _picture(tmp_path / "face.png"))
        symbols.forget_symbols()
        dialog = _dialog(qtbot, current="custom:4")
        assert dialog._remove_button.isEnabled()

        _click(qtbot, dialog._remove_button, LEFT)

        assert dialog.selected_symbol == ""
        assert symbols.custom_symbols()[4] is False
        assert dialog._slots[4].accessibleName() == "Import a symbol into slot 5"
        assert not dialog._remove_button.isEnabled()

    def test_the_remove_button_rests_unless_a_custom_symbol_is_picked(
        self, qtbot: QtBot
    ) -> None:
        dialog = _dialog(qtbot)
        assert not dialog._remove_button.isEnabled()

        dialog._choose("glyph:star")

        assert not dialog._remove_button.isEnabled()

    def test_the_import_button_explains_when_every_slot_is_full(
        self, qtbot: QtBot, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        picture = _picture(tmp_path / "face.png")
        for index in range(symbols.CUSTOM_COUNT):
            assert symbols.save_custom_symbol(index, picture)
        symbols.forget_symbols()
        dialog = _dialog(qtbot)
        asked = _choose_file(monkeypatch, picture)
        informations = _notices(monkeypatch, "information")

        _click(qtbot, dialog._import_button, LEFT)

        assert informations == [
            "All sixteen custom slots hold a symbol. Remove one first."
        ]
        assert asked == []
        assert all(
            slot.accessibleName().startswith("Custom symbol ") for slot in dialog._slots
        )
