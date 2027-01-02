"""Which of a mod's two marks, its color and its symbol, is drawn, as
the Sorting Method, Colored Symbols and Classic Color Visibility
settings say."""

from __future__ import annotations

from PySide6.QtCore import QT_TRANSLATE_NOOP
from PySide6.QtGui import QColor

from app.utils.constants import CLASSIC_PROFILE, MODERN_PROFILE

COLORS = "colors"
SYMBOLS = "symbols"
BOTH = "both"

# The sorting methods: the label a menu shows and the identifier it stores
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


def classic_colors_are_shown(settings: object) -> bool:
    """Whether a color the user picked for a mod is drawn. The classic
    profile always draws it; the Modern UI draws it while Classic Color
    Visibility is on, and a settings object that names no profile is read
    as the classic one."""
    if getattr(settings, "modern_ui_classic_color_visibility", False) is True:
        return True
    return getattr(settings, "profile_format", CLASSIC_PROFILE) != MODERN_PROFILE


def color_of_the_row(settings: object, data: object) -> QColor | None:
    """The color a row paints for a mod: the mod's own, or, where the
    Modern UI hides that one, the color the Modern UI gave its row. The
    mod's own color stays in the metadata, for the day it is shown."""
    if getattr(data, "mod_color_hand_picked", False) and not classic_colors_are_shown(
        settings
    ):
        row = getattr(data, "mod_color_row", None)
        if not isinstance(row, QColor):
            row = getattr(data, "mod_color_plain", None)
        # The color goes as it is kept: a gradient is a QColor that names a whole gradient
        return row if isinstance(row, QColor) else None
    color = getattr(data, "mod_color", None)
    return color if isinstance(color, QColor) else None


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


def color_on_the_symbol(settings: object, data: object) -> QColor | None:
    """The color a mod's symbol takes where its color moves onto it: the
    color of its row, or the plain color kept beside it when that is a
    gradient, which paints a background and no color of its own. None
    when neither can be drawn."""
    color = color_of_the_row(settings, data)
    if not isinstance(color, QColor) or color.alpha() == 0:
        color = getattr(data, "mod_color_plain", None)
    if isinstance(color, QColor) and color.alpha() > 0:
        return QColor(color)
    return None
