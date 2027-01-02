"""Color vision correction: the colors shown in place of the stored
ones for a viewer with a color vision deficiency.

A color is first simulated as that viewer sees it. What the simulation
loses is moved toward blue and added back, which is what lets the viewer
tell it apart. Only what is painted changes; nothing stored does."""

from __future__ import annotations

import re
from array import array
from typing import TYPE_CHECKING, TypeIs

from PySide6.QtCore import QT_TRANSLATE_NOOP, QObject, QSize
from PySide6.QtGui import QColor, QIcon, QImage, QPalette, QPixmap

from app.utils.event_bus import EventBus

if TYPE_CHECKING:
    from app.models.settings import Settings

NO_CORRECTION = "none"

# The deficiencies: the label a menu shows and the identifier it stores
DEFICIENCIES: tuple[tuple[str, str], ...] = (
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "None")), NO_CORRECTION),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Protanopia")), "protanopia"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Protanomaly")), "protanomaly"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Deuteranopia")), "deuteranopia"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Deuteranomaly")), "deuteranomaly"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Tritanopia")), "tritanopia"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Tritanomaly")), "tritanomaly"),
)

# Rows from "A Physiologically-based Model for Simulation of Color Vision Deficiency" (2009)
_SIMULATION: dict[str, tuple[tuple[float, float, float], ...]] = {
    "protanopia": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "protanomaly": (
        (0.385450, 0.769005, -0.154455),
        (0.100526, 0.829802, 0.069673),
        (-0.007442, -0.022190, 1.029632),
    ),
    "deuteranopia": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "deuteranomaly": (
        (0.498864, 0.674741, -0.173604),
        (0.205199, 0.754872, 0.039929),
        (-0.011131, 0.030969, 0.980162),
    ),
    "tritanopia": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
    "tritanomaly": (
        (1.104996, -0.046633, -0.058363),
        (-0.032137, 0.971635, 0.060503),
        (0.001336, 0.317922, 0.680742),
    ),
}

# The error transform of "Analysis of Color Blindness" (Stanford Psych 221 write-up, 2005)
_ERROR_TO_VISIBLE = ((0.0, 0.0, 0.0), (0.7, 1.0, 0.0), (0.7, 0.0, 1.0))

_COLORS: dict[tuple[str, int], int] = {}
_TOKENS: dict[tuple[str, str], str] = {}
_ICONS: dict[tuple[int, str], QIcon] = {}

# A stylesheet's colors sit inside its rules, never in its selectors
_BLOCK = re.compile(r"\{([^{}]*)\}", re.DOTALL)
_TOKEN = re.compile(
    r"(?P<skip>/\*.*?\*/|url\([^)]*\)|\"[^\"]*\"|'[^']*')"
    r"|(?P<function>rgba?\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*(?:,\s*(?:\d+\.?\d*|\.\d+)%?)?\s*\))"
    r"|(?P<hex>#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3,4}\b)"
    r"|(?P<name>[A-Za-z]+)",
    re.DOTALL | re.IGNORECASE,
)
_NAMED = frozenset(QColor.colorNames()) - {"transparent"}
_FUNCTION = re.compile(r"rgba?\(", re.IGNORECASE)
_NUMBERS = re.compile(r"\d+(?:\.\d+)?|\.\d+")


def _to_linear(value: float) -> float:
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def _to_srgb(value: float) -> float:
    return 12.92 * value if value <= 0.0031308 else 1.055 * value ** (1 / 2.4) - 0.055


def _clip(value: float) -> float:
    return min(1.0, max(0.0, value))


def _multiply(
    matrix: tuple[tuple[float, float, float], ...],
    red: float,
    green: float,
    blue: float,
) -> tuple[float, float, float]:
    return (
        matrix[0][0] * red + matrix[0][1] * green + matrix[0][2] * blue,
        matrix[1][0] * red + matrix[1][1] * green + matrix[1][2] * blue,
        matrix[2][0] * red + matrix[2][1] * green + matrix[2][2] * blue,
    )


_IDENTITY = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
_LINEAR = tuple(_to_linear(value / 255) for value in range(256))


def _correction_matrix(
    simulation: tuple[tuple[float, float, float], ...],
) -> tuple[tuple[float, float, float], ...]:
    """The correction as one matrix: what is shown is the color plus its
    loss moved into what the viewer still sees."""
    lost = tuple(
        tuple(have - seen for have, seen in zip(mine, theirs))
        for mine, theirs in zip(_IDENTITY, simulation)
    )
    moved = tuple(
        _multiply(_ERROR_TO_VISIBLE, *(row[column] for row in lost))
        for column in range(3)
    )
    return tuple(
        (mine[0] + moved[0][row], mine[1] + moved[1][row], mine[2] + moved[2][row])
        for row, mine in enumerate(_IDENTITY)
    )


_CORRECTION = {name: _correction_matrix(matrix) for name, matrix in _SIMULATION.items()}


def _corrected_rgba(deficiency: str, rgba: int) -> int:
    """One color's corrected 0xAARRGGBB, worked out in linear light."""
    first, second, third = _CORRECTION[deficiency]
    red, green, blue = (_LINEAR[(rgba >> shift) & 0xFF] for shift in (16, 8, 0))
    shown = (
        first[0] * red + first[1] * green + first[2] * blue,
        second[0] * red + second[1] * green + second[2] * blue,
        third[0] * red + third[1] * green + third[2] * blue,
    )
    red, green, blue = (round(255 * _to_srgb(_clip(value))) for value in shown)
    return (rgba & 0xFF000000) | (red << 16) | (green << 8) | blue


def is_deficiency(value: object) -> TypeIs[str]:
    return isinstance(value, str) and value in _SIMULATION


def _rgba_as_shown(deficiency: str, rgba: int) -> int:
    """One 0xAARRGGBB color as shown, worked out once and remembered."""
    key = (deficiency, rgba)
    shown = _COLORS.get(key)
    if shown is None:
        shown = _corrected_rgba(deficiency, rgba)
        _COLORS[key] = shown
    return shown


def correct_color(color: QColor, deficiency: str) -> QColor:
    """The color to show in place of `color`; `color` itself when no
    deficiency is set or the correction leaves it as it is."""
    if not is_deficiency(deficiency) or not color.isValid():
        return color
    rgba = color.rgba()
    shown = _rgba_as_shown(deficiency, rgba)
    return color if shown == rgba else QColor.fromRgba(shown)


def _token_color(text: str) -> QColor:
    """The color a stylesheet token names. Qt reads hex forms and names
    itself; rgb() and rgba() are read here."""
    if not _FUNCTION.match(text):
        return QColor(text)
    numbers = [float(value) for value in _NUMBERS.findall(text)]
    alpha_text = text.rsplit(",", 1)[-1]
    if len(numbers) == 3:
        alpha = 255
    elif "%" in alpha_text:
        alpha = round(numbers[3] * 255 / 100)
    elif "." in alpha_text:
        alpha = round(numbers[3] * 255)
    else:
        alpha = round(numbers[3])
    return QColor(int(numbers[0]), int(numbers[1]), int(numbers[2]), alpha)


def _as_stylesheet_color(color: QColor, spelling: str) -> str:
    """A corrected color written the way the token it replaces was."""
    red, green, blue = color.red(), color.green(), color.blue()
    if _FUNCTION.match(spelling):
        if spelling[3:4] == "(":
            return f"rgb({red}, {green}, {blue})"
        return f"rgba({red}, {green}, {blue}, {color.alpha()})"
    if color.alpha() == 0xFF:
        return color.name()
    return f"rgba({red}, {green}, {blue}, {color.alpha()})"


def _shown_token(match: re.Match[str], deficiency: str) -> str:
    text = match.group(0)
    group = match.lastgroup
    if group is None or group == "skip":
        return text
    if group == "name" and text.lower() not in _NAMED:
        return text
    key = (deficiency, text)
    shown = _TOKENS.get(key)
    if shown is None:
        color = _token_color(text)
        corrected = correct_color(color, deficiency) if color.isValid() else color
        shown = text if corrected is color else _as_stylesheet_color(corrected, text)
        _TOKENS[key] = shown
    return shown


def correct_stylesheet(stylesheet: str, deficiency: str) -> str:
    """A stylesheet with every color inside its rules corrected; the
    selectors, comments and file links are left as they are. Text
    without braces is a widget's own declarations, corrected whole."""
    if not is_deficiency(deficiency) or not stylesheet:
        return stylesheet
    if "{" not in stylesheet:
        return _TOKEN.sub(lambda token: _shown_token(token, deficiency), stylesheet)
    return _BLOCK.sub(
        lambda block: (
            "{"
            + _TOKEN.sub(lambda token: _shown_token(token, deficiency), block.group(1))
            + "}"
        ),
        stylesheet,
    )


def correct_image(image: QImage, deficiency: str) -> QImage:
    """A copy of the image with every pixel's color corrected."""
    if not is_deficiency(deficiency) or image.isNull():
        return image
    plain = (
        image
        if image.format() == QImage.Format.Format_ARGB32
        else image.convertToFormat(QImage.Format.Format_ARGB32)
    )
    pixels = array("I")
    pixels.frombytes(plain.constBits())
    # An image holds far fewer colors than pixels, so each color is worked out once
    shown = {
        pixel: _corrected_rgba(deficiency, pixel)
        for pixel in set(pixels)
        if pixel >> 24
    }
    corrected = array("I", map(shown.get, pixels, pixels))
    return QImage(
        corrected.tobytes(), plain.width(), plain.height(), plain.format()
    ).copy()


def correct_icon(icon: QIcon, deficiency: str) -> QIcon:
    """An icon with every size it carries corrected; `icon` itself when
    no deficiency is set."""
    if not is_deficiency(deficiency) or icon.isNull():
        return icon
    key = (icon.cacheKey(), deficiency)
    corrected = _ICONS.get(key)
    if corrected is None:
        corrected = QIcon()
        sizes = icon.availableSizes() or [QSize(64, 64)]
        for size in sizes:
            pixmap = icon.pixmap(size)
            corrected.addPixmap(
                QPixmap.fromImage(correct_image(pixmap.toImage(), deficiency))
            )
        if corrected.isNull():
            corrected = icon
        _ICONS[key] = corrected
    return corrected


_COLOR_ROLES = tuple(
    role
    for role in QPalette.ColorRole
    if role not in (QPalette.ColorRole.NoRole, QPalette.ColorRole.NColorRoles)
)
_COLOR_GROUPS = (
    QPalette.ColorGroup.Disabled,
    QPalette.ColorGroup.Active,
    QPalette.ColorGroup.Inactive,
)


def correct_palette(palette: QPalette, deficiency: str) -> QPalette:
    """A palette with every color corrected; `palette` itself when no
    deficiency is set."""
    if not is_deficiency(deficiency):
        return palette
    corrected = QPalette(palette)
    for group in _COLOR_GROUPS:
        for role in _COLOR_ROLES:
            corrected.setColor(
                group, role, correct_color(palette.color(group, role), deficiency)
            )
    return corrected


def explicit_palette(palette: QPalette) -> QPalette:
    """A copy of `palette` with every color marked as set, so that a style
    adds none of its own when it is applied."""
    explicit = QPalette(palette)
    for group in _COLOR_GROUPS:
        for role in _COLOR_ROLES:
            explicit.setColor(group, role, palette.color(group, role))
    return explicit


_current = NO_CORRECTION


def set_current(deficiency: object) -> None:
    """Make `deficiency` the one the short forms correct for; anything
    that is not a deficiency switches the correction off."""
    global _current
    _current = deficiency if is_deficiency(deficiency) else NO_CORRECTION


def current() -> str:
    """The deficiency the short forms correct for."""
    return _current


def shown_color(color: QColor) -> QColor:
    """`color` corrected for the deficiency in effect."""
    return correct_color(color, _current)


def shown_stylesheet(stylesheet: str) -> str:
    """`stylesheet` corrected for the deficiency in effect."""
    return correct_stylesheet(stylesheet, _current)


def shown_icon(icon: QIcon) -> QIcon:
    """`icon` corrected for the deficiency in effect."""
    return correct_icon(icon, _current)


class _SettingsFollower(QObject):
    """Keeps the correction in effect in step with a settings object."""

    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self._settings = settings
        self.follow()
        EventBus().settings_have_changed.connect(self.follow)

    def follow(self) -> None:
        set_current(getattr(self._settings, "color_vision_deficiency", NO_CORRECTION))


def install_color_vision(settings: Settings) -> _SettingsFollower:
    """Follow the settings' color vision deficiency for as long as the
    returned object lives."""
    return _SettingsFollower(settings)
