"""Tests for RimSort's symbol library.

Fifty-six built-in symbols fill the picker's eight by seven grid: the
glyphs, then the bold letters, then the digits. Every symbol is drawn
on request, so a test can only ask whether something was drawn, whether
the glyphs tell each other apart, and whether the drawing takes the
color it was given.
"""

from __future__ import annotations

from collections.abc import Iterator
from itertools import combinations
from pathlib import Path

import pytest
from PySide6.QtCore import QCoreApplication, QSize
from PySide6.QtGui import QColor, QImage, QPixmap
from PySide6.QtWidgets import QApplication

from app.utils import symbols as module
from app.utils.symbols import (
    BUILT_IN_SYMBOLS,
    CUSTOM_COUNT,
    DIGIT,
    GLYPH,
    GLYPH_ORDER,
    GLYPHS,
    LETTER,
    custom_symbol_path,
    custom_symbols,
    is_symbol,
    remove_custom_symbol,
    save_custom_symbol,
    symbol_icon,
    symbol_kind,
    symbol_label,
)

BLACK = QColor("#000000")
RED = QColor("#c0392b")
BLUE = QColor("#2e86de")
SOLID = ("circle", "square", "triangle", "star", "heart", "bolt", "hexagon")
OUTLINED = ("ring", "frame", "triangle_outline", "diamond_outline", "star_outline")


@pytest.fixture(autouse=True)
def fresh_symbols(qapp: QApplication | QCoreApplication) -> Iterator[None]:
    # Drawing needs the application, and every test starts with an empty
    # icon cache
    module.forget_symbols()
    yield
    module.forget_symbols()


def _image(symbol: str, color: QColor = BLACK, size: int = 20) -> QImage:
    """The symbol's pixels at a plain scale, whatever the screen's own."""
    icon = symbol_icon(symbol, color, size)
    assert icon is not None, symbol
    return icon.pixmap(QSize(size, size), 1.0).toImage()


def _painted(image: QImage) -> list[QColor]:
    """The pixels drawn at full strength, where the color sits exactly."""
    return [
        image.pixelColor(x, y)
        for y in range(image.height())
        for x in range(image.width())
        if image.pixelColor(x, y).alpha() == 255
    ]


def _picture(path: Path, color: QColor, side: int) -> Path:
    picture = QPixmap(side, side)
    picture.fill(color)
    assert picture.save(str(path), "PNG")
    return path


class TestTheBuiltIns:
    def test_fifty_six_fill_the_eight_by_seven_grid(self) -> None:
        assert len(BUILT_IN_SYMBOLS) == 56
        assert len(set(BUILT_IN_SYMBOLS)) == 56

    def test_glyphs_come_first_then_letters_then_digits(self) -> None:
        kinds = [symbol_kind(symbol) for symbol in BUILT_IN_SYMBOLS]
        assert kinds[:24] == [GLYPH] * 24
        assert kinds[24:50] == [LETTER] * 26
        assert kinds[50:] == [DIGIT] * 6
        assert BUILT_IN_SYMBOLS[24] == "letter:A"
        assert BUILT_IN_SYMBOLS[49] == "letter:Z"
        assert BUILT_IN_SYMBOLS[50:] == tuple(f"digit:{n}" for n in range(6))

    def test_every_glyph_is_filled_drawn_as_a_line_or_both(self) -> None:
        for name in GLYPH_ORDER:
            shape = GLYPHS[name]
            assert shape.fill is not None or shape.line is not None, name

    def test_a_share_of_the_glyphs_are_outlines(self) -> None:
        outlined = [name for name in GLYPH_ORDER if GLYPHS[name].line is not None]
        assert len(outlined) >= 8
        assert set(OUTLINED) <= set(outlined)
        assert all(GLYPHS[name].fill is None for name in OUTLINED)

    @pytest.mark.parametrize("symbol", BUILT_IN_SYMBOLS)
    def test_each_one_draws_something(self, symbol: str) -> None:
        assert _painted(_image(symbol))

    def test_the_glyphs_all_look_different_from_each_other(self) -> None:
        images = {name: _image(f"glyph:{name}", size=24) for name in GLYPH_ORDER}
        for first, second in combinations(GLYPH_ORDER, 2):
            assert images[first] != images[second], (first, second)

    @pytest.mark.parametrize("name", OUTLINED)
    def test_an_outline_leaves_its_middle_empty(self, name: str) -> None:
        image = _image(f"glyph:{name}", size=40)
        assert image.pixelColor(20, 20).alpha() == 0
        assert image.pixelColor(20, 20) == image.pixelColor(1, 1)

    @pytest.mark.parametrize("name", SOLID)
    def test_a_solid_shape_fills_its_middle(self, name: str) -> None:
        image = _image(f"glyph:{name}", size=40)
        assert image.pixelColor(20, 20).alpha() == 255

    @pytest.mark.parametrize("name", ["check", "sun", "anchor", "target"])
    def test_a_line_drawn_glyph_draws_its_lines(self, name: str) -> None:
        assert _painted(_image(f"glyph:{name}", size=40))


class TestTheDrawing:
    def test_it_takes_the_color_it_is_given(self) -> None:
        painted = _painted(_image("glyph:circle", RED, 40))
        assert painted
        assert all(color.name() == "#c0392b" for color in painted)

    def test_it_is_drawn_twice_as_large_for_sharp_screens(self) -> None:
        icon = symbol_icon("glyph:circle", BLACK, 20)
        assert icon is not None
        sharp = icon.pixmap(QSize(20, 20), 2.0)
        assert sharp.width() == 40
        assert abs(sharp.devicePixelRatio() - 2.0) < 0.01
        plain = icon.pixmap(QSize(20, 20), 1.0)
        assert plain.width() == 20
        assert plain.deviceIndependentSize().width() == 20

    def test_the_same_request_is_answered_from_the_cache(self) -> None:
        first = symbol_icon("glyph:star", BLACK, 20)
        assert symbol_icon("glyph:star", BLACK, 20) is first
        assert symbol_icon("glyph:star", RED, 20) is not first

    def test_nothing_is_drawn_for_no_symbol_or_an_unknown_one(self) -> None:
        assert symbol_icon("") is None
        assert symbol_icon("glyph:nonsense") is None
        assert symbol_icon("letter:a") is None
        assert symbol_icon("custom:3") is None

    def test_no_symbol_gets_its_own_mark(self) -> None:
        icon = module.no_symbol_icon(BLACK, 20)
        image = icon.pixmap(QSize(20, 20), 1.0).toImage()
        assert _painted(image)
        assert image.pixelColor(19, 19).alpha() == 0

    def test_the_letters_tell_each_other_apart_where_fonts_exist(self) -> None:
        first = _image("letter:I")
        second = _image("letter:O")
        if first == second:
            # The offscreen test platform may carry no font at all
            pytest.skip("this platform has no font to draw letters with")
        images = {letter: _image(f"letter:{letter}", size=24) for letter in "ABHIO"}
        for left, right in combinations(images, 2):
            assert images[left] != images[right], (left, right)
        digits = {digit: _image(f"digit:{digit}", size=24) for digit in "0135"}
        for left, right in combinations(digits, 2):
            assert digits[left] != digits[right], (left, right)


class TestIdentifiers:
    @pytest.mark.parametrize(
        "symbol", ["glyph:star", "letter:A", "digit:3", "custom:0", "custom:15"]
    )
    def test_the_well_formed_ones_are_known(self, symbol: str) -> None:
        assert is_symbol(symbol)

    @pytest.mark.parametrize(
        "symbol",
        [
            "",
            "star",
            "glyph:nonsense",
            "glyph:Star",
            "letter:a",
            "letter:AB",
            "letter:1",
            "digit:6",
            "digit:a",
            "custom:16",
            "custom:-1",
            "custom:01",
            "custom:1.0",
            "custom:",
        ],
    )
    def test_the_rest_are_not_symbols(self, symbol: str) -> None:
        assert not is_symbol(symbol)
        assert symbol_kind(symbol) == ""


class TestNames:
    def test_every_built_in_is_named_and_the_names_differ(self) -> None:
        names = [symbol_label(symbol) for symbol in BUILT_IN_SYMBOLS]
        assert len(set(names)) == len(BUILT_IN_SYMBOLS)
        assert all(names)

    def test_the_names_follow_the_kinds(self) -> None:
        assert symbol_label("glyph:ring") == "Ring"
        assert symbol_label("glyph:star_outline") == "Star outline"
        assert symbol_label("letter:A") == "Letter A"
        assert symbol_label("digit:3") == "Digit 3"
        # People count custom slots from one
        assert symbol_label("custom:0") == "Custom symbol 1"
        assert symbol_label("custom:15") == "Custom symbol 16"

    def test_no_symbol_is_named_too(self) -> None:
        assert symbol_label("") == "No symbol"
        assert symbol_label("glyph:nonsense") == "No symbol"


class TestCustomSymbols:
    def test_all_sixteen_slots_start_empty(self) -> None:
        assert CUSTOM_COUNT == 16
        assert custom_symbols() == (False,) * 16

    def test_an_imported_image_fills_its_slot_and_draws(self, tmp_path: Path) -> None:
        source = _picture(tmp_path / "face.png", RED, 64)
        assert save_custom_symbol(3, source)
        assert custom_symbols()[3] is True
        assert custom_symbol_path(3).exists()
        assert custom_symbol_path(3).parent.name == "symbols"
        centre = _image("custom:3", BLACK, 20).pixelColor(10, 10)
        assert centre.alpha() == 255
        assert centre.name() == "#c0392b"

    def test_a_large_image_is_shrunk(self, tmp_path: Path) -> None:
        source = _picture(tmp_path / "big.png", BLUE, 2048)
        assert save_custom_symbol(0, source)
        stored = QPixmap(str(custom_symbol_path(0)))
        assert max(stored.width(), stored.height()) == 256

    def test_an_unreadable_file_is_refused(self, tmp_path: Path) -> None:
        source = tmp_path / "broken.png"
        source.write_bytes(b"not an image")
        assert not save_custom_symbol(5, source)
        assert custom_symbols() == (False,) * 16
        assert symbol_icon("custom:5") is None

    @pytest.mark.parametrize("index", [-1, 16, 99])
    def test_a_slot_outside_the_sixteen_is_refused(
        self, tmp_path: Path, index: int
    ) -> None:
        source = _picture(tmp_path / "face.png", RED, 32)
        assert not save_custom_symbol(index, source)
        assert custom_symbols() == (False,) * 16

    def test_removing_empties_the_slot(self, tmp_path: Path) -> None:
        save_custom_symbol(2, _picture(tmp_path / "face.png", RED, 32))
        assert symbol_icon("custom:2") is not None
        remove_custom_symbol(2)
        assert custom_symbols()[2] is False
        assert symbol_icon("custom:2") is None
        # Removing an empty slot is harmless
        remove_custom_symbol(2)

    def test_a_replaced_image_is_drawn_fresh(self, tmp_path: Path) -> None:
        save_custom_symbol(4, _picture(tmp_path / "first.png", RED, 200))
        assert _image("custom:4", size=40).pixelColor(20, 20).name() == "#c0392b"
        save_custom_symbol(4, _picture(tmp_path / "second.png", BLUE, 150))
        assert _image("custom:4", size=40).pixelColor(20, 20).name() == "#2e86de"

    def test_an_image_keeps_its_shape(self, tmp_path: Path) -> None:
        source = tmp_path / "wide.png"
        wide = QPixmap(120, 40)
        wide.fill(RED)
        assert wide.save(str(source), "PNG")
        assert save_custom_symbol(1, source)
        image = _image("custom:1", size=40)
        # Three times as wide as tall, so it fills the width and leaves
        # the rows above and below it empty
        assert image.pixelColor(20, 20).alpha() == 255
        assert image.pixelColor(20, 39).alpha() == 0
