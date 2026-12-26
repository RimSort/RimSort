"""Tests for which of a mod's marks is drawn."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.utils import mod_marks

SETTINGS = [
    SimpleNamespace(sorting_method="colors", colored_symbols=False),
    SimpleNamespace(sorting_method="symbols", colored_symbols=False),
    SimpleNamespace(sorting_method="both", colored_symbols=False),
    SimpleNamespace(sorting_method="colors", colored_symbols=True),
    SimpleNamespace(sorting_method="symbols", colored_symbols=True),
    SimpleNamespace(sorting_method="both", colored_symbols=True),
]
# (sorting method, colored symbols, has a symbol): color on row, symbol drawn,
# color on symbol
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
