"""Tests for which of a mod's marks is drawn."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from PySide6.QtGui import QColor

from app.utils import mod_marks
from app.utils.constants import CLASSIC_PROFILE, MODERN_PROFILE

SETTINGS = [
    SimpleNamespace(sorting_method="colors", colored_symbols=False),
    SimpleNamespace(sorting_method="symbols", colored_symbols=False),
    SimpleNamespace(sorting_method="both", colored_symbols=False),
    SimpleNamespace(sorting_method="colors", colored_symbols=True),
    SimpleNamespace(sorting_method="symbols", colored_symbols=True),
    SimpleNamespace(sorting_method="both", colored_symbols=True),
]
# (sorting method, colored symbols, has a symbol): color on row, symbol drawn, color on symbol
OUTCOMES = {
    ("colors", False, False): (True, False, False),
    ("colors", False, True): (True, False, False),
    ("colors", True, False): (True, False, False),
    ("colors", True, True): (True, False, False),
    ("symbols", False, False): (False, True, False),
    ("symbols", False, True): (False, True, False),
    ("symbols", True, False): (False, True, False),
    ("symbols", True, True): (False, True, True),
    ("both", False, False): (True, True, False),
    ("both", False, True): (True, True, False),
    ("both", True, False): (True, True, False),
    ("both", True, True): (False, True, True),
}


@pytest.mark.parametrize(
    "settings", SETTINGS, ids=lambda s: f"{s.sorting_method}-{s.colored_symbols}"
)
@pytest.mark.parametrize("has_symbol", [False, True])
def test_each_setting_draws_the_marks_it_should(
    settings: SimpleNamespace, has_symbol: bool
) -> None:
    expected = OUTCOMES[(settings.sorting_method, settings.colored_symbols, has_symbol)]

    shown = (
        mod_marks.color_stays_on_the_row(settings, has_symbol),
        mod_marks.symbols_are_shown(settings),
        mod_marks.color_moves_to_the_symbol(settings, has_symbol),
    )

    assert shown == expected


def test_colors_are_shown_unless_the_method_is_symbols() -> None:
    assert mod_marks.colors_are_shown(SETTINGS[0])
    assert mod_marks.colors_are_shown(SETTINGS[2])
    assert not mod_marks.colors_are_shown(SETTINGS[1])


@pytest.mark.parametrize(
    "settings",
    [SimpleNamespace(), {}, None, MagicMock(), SimpleNamespace(sorting_method="plain")],
)
def test_settings_that_name_no_method_read_as_both(settings: object) -> None:
    assert mod_marks.sorting_method(settings) == "both"
    assert mod_marks.symbols_are_shown(settings)
    assert mod_marks.colors_are_shown(settings)
    assert not mod_marks.colors_move_to_symbols(settings)


def test_the_menu_lists_the_methods_with_their_identifiers() -> None:
    assert mod_marks.SORTING_METHODS == (
        ("Colors", "colors"),
        ("Symbols", "symbols"),
        ("Both", "both"),
    )


RED = QColor("#ff0000")
BLUE = QColor("#0000ff")

CLASSIC = SimpleNamespace(profile_format=CLASSIC_PROFILE)
MODERN = SimpleNamespace(
    profile_format=MODERN_PROFILE, modern_ui_classic_color_visibility=False
)
MODERN_SHOWN = SimpleNamespace(
    profile_format=MODERN_PROFILE, modern_ui_classic_color_visibility=True
)


def _paints_nothing() -> QColor:
    """A color that paints a background and has no color of its own, as
    the double gradient's."""
    return QColor(255, 255, 255, 0)


def _picked(**fields: object) -> SimpleNamespace:
    """A mod whose color the user picked, over the fields a test names."""
    base: dict[str, object] = {
        "mod_color": RED,
        "mod_color_hand_picked": True,
        "mod_color_plain": BLUE,
        "mod_color_row": _paints_nothing(),
    }
    return SimpleNamespace(**{**base, **fields})


class TestClassicColorVisibility:
    @pytest.mark.parametrize(
        "settings", [CLASSIC, SimpleNamespace(), {}, None, MagicMock()]
    )
    def test_the_classic_profile_and_an_unnamed_one_always_show_a_picked_color(
        self, settings: object
    ) -> None:
        """A settings object that names no profile, or a mock, is read as
        the classic one: its lists always drew a color the user picked."""
        assert mod_marks.classic_colors_are_shown(settings)

    def test_the_modern_ui_shows_it_only_while_the_setting_is_on(self) -> None:
        assert not mod_marks.classic_colors_are_shown(MODERN)
        assert mod_marks.classic_colors_are_shown(MODERN_SHOWN)

    def test_a_picked_color_hidden_leaves_the_row_its_own_color(self) -> None:
        """Under the Modern UI with the setting off the row paints the
        color the Modern UI gave it; the picked one stays in the metadata."""
        data = _picked()

        assert mod_marks.color_of_the_row(MODERN, data) is data.mod_color_row
        assert data.mod_color == RED

    def test_the_modern_ui_shows_the_picked_color_when_the_setting_is_on(self) -> None:
        data = _picked()

        assert mod_marks.color_of_the_row(MODERN_SHOWN, data) is RED

    def test_the_classic_profile_paints_the_picked_color(self) -> None:
        data = _picked()

        assert mod_marks.color_of_the_row(CLASSIC, data) is RED

    def test_the_plain_color_stands_in_where_no_row_color_was_kept(self) -> None:
        data = _picked(mod_color_row=None)

        assert mod_marks.color_of_the_row(MODERN, data) is BLUE

    def test_nothing_is_painted_where_neither_color_is_kept(self) -> None:
        data = _picked(mod_color_row=None, mod_color_plain=None)

        assert mod_marks.color_of_the_row(MODERN, data) is None

    def test_a_mod_that_never_had_a_picked_color_paints_its_own(self) -> None:
        """A member of a category carries its color as any mod does."""
        data = SimpleNamespace(mod_color=BLUE, mod_color_hand_picked=False)

        assert mod_marks.color_of_the_row(MODERN, data) is BLUE


class TestTheColorOnTheSymbol:
    def test_the_mod_s_own_color_is_taken(self) -> None:
        data = SimpleNamespace(mod_color=RED)

        assert mod_marks.color_on_the_symbol(CLASSIC, data) == RED

    def test_a_color_that_paints_nothing_leaves_the_plain_one_beside_it(
        self,
    ) -> None:
        """A gradient's own color is fully transparent; the plain color the
        tint pass keeps beside it is what the symbol can be drawn in."""
        data = SimpleNamespace(mod_color=_paints_nothing(), mod_color_plain=BLUE)

        assert mod_marks.color_on_the_symbol(CLASSIC, data) == BLUE

    def test_a_drawable_color_is_kept_though_a_plain_one_sits_beside_it(
        self,
    ) -> None:
        data = SimpleNamespace(mod_color=RED, mod_color_plain=BLUE)

        assert mod_marks.color_on_the_symbol(CLASSIC, data) == RED

    def test_nothing_is_taken_where_neither_color_can_be_drawn(self) -> None:
        empty = SimpleNamespace(mod_color=None, mod_color_plain=None)
        transparent = SimpleNamespace(
            mod_color=_paints_nothing(), mod_color_plain=_paints_nothing()
        )

        assert mod_marks.color_on_the_symbol(CLASSIC, empty) is None
        assert mod_marks.color_on_the_symbol(CLASSIC, transparent) is None

    def test_a_mod_carrying_no_color_at_all_gives_none(self) -> None:
        assert mod_marks.color_on_the_symbol(CLASSIC, object()) is None

    def test_the_color_handed_back_leaves_the_mod_s_own_as_it_was(self) -> None:
        """The symbol's painter corrects the color it is given."""
        data = SimpleNamespace(mod_color=RED)
        shown = mod_marks.color_on_the_symbol(CLASSIC, data)

        assert shown is not None
        shown.setAlpha(0)

        assert data.mod_color.alpha() == 255

    def test_a_hidden_picked_color_leaves_the_symbol_its_row_s_plain_color(
        self,
    ) -> None:
        """The row's color is the double gradient's, which paints nothing
        of its own, so the symbol takes the plain color beside it."""
        data = _picked()

        assert mod_marks.color_on_the_symbol(MODERN, data) == BLUE
        assert mod_marks.color_on_the_symbol(MODERN_SHOWN, data) == RED
