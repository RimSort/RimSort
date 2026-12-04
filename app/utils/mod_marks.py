"""Which of a mod's two marks, its color and its symbol, is drawn, as
the Sorting Method and Colored Symbols settings say."""

from __future__ import annotations

from PySide6.QtCore import QT_TRANSLATE_NOOP

COLORS = "colors"
SYMBOLS = "symbols"
BOTH = "both"

# The sorting methods: the label a menu shows and the identifier it
# stores. The labels are marked for the translation tool; the settings
# dialog translates them
SORTING_METHODS: tuple[tuple[str, str], ...] = (
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Colors")), COLORS),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Symbols")), SYMBOLS),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Both")), BOTH),
)


def sorting_method(settings: object) -> str:
    """The sorting method a settings object names; anything else reads
    as Both."""
    method = getattr(settings, "sorting_method", BOTH)
    if isinstance(method, str) and method in (COLORS, SYMBOLS):
        return method
    return BOTH


def colors_are_shown(settings: object) -> bool:
    return sorting_method(settings) != SYMBOLS


def symbols_are_shown(settings: object) -> bool:
    return sorting_method(settings) != COLORS


def colors_move_to_symbols(settings: object) -> bool:
    """Whether a mod's color is to live on its symbol alone."""
    return getattr(settings, "colored_symbols", False) is True


def color_stays_on_the_row(settings: object, has_symbol: bool) -> bool:
    """Whether a mod's color is painted on its row itself. Symbols hides
    it, and Colored Symbols moves it onto the symbol when there is one."""
    return colors_are_shown(settings) and not color_moves_to_the_symbol(
        settings, has_symbol
    )


def color_moves_to_the_symbol(settings: object, has_symbol: bool) -> bool:
    """Whether a mod's color is painted on its symbol: Colored Symbols
    moves it there, onto a symbol that is drawn to carry it."""
    return (
        has_symbol and symbols_are_shown(settings) and colors_move_to_symbols(settings)
    )
