"""RimSort's mod symbols.

A symbol marks a mod beside its name where a color alone would have to
do. A symbol is stored by its identifier: a drawn glyph, a bold letter,
a digit, or an image the user imported into one of sixteen slots. The
built-in symbols are shapes drawn at whatever size and color a row asks
for, so they stay sharp on every display and follow every theme.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QGuiApplication,
    QIcon,
    QPainter,
    QPainterPath,
    QPalette,
    QPen,
    QPixmap,
    QTransform,
)

from app.utils.app_info import AppInfo

GLYPH = "glyph"
LETTER = "letter"
DIGIT = "digit"
CUSTOM = "custom"

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITS = "012345"
CUSTOM_COUNT = 16

# The glyph identifiers in the order the picker shows them: three rows
# of eight, each shape beside its outline where it has one
GLYPH_ORDER: tuple[str, ...] = (
    "circle",
    "ring",
    "square",
    "frame",
    "triangle",
    "triangle_outline",
    "diamond",
    "diamond_outline",
    "star",
    "star_outline",
    "heart",
    "moon",
    "sun",
    "bolt",
    "cross",
    "check",
    "drop",
    "leaf",
    "flag",
    "arrow",
    "hexagon",
    "target",
    "clover",
    "anchor",
)

# Every built-in symbol: the glyphs, then the bold letters, then the
# digits. Fifty-six fill the picker's eight by seven grid.
BUILT_IN_SYMBOLS: tuple[str, ...] = (
    *(f"{GLYPH}:{name}" for name in GLYPH_ORDER),
    *(f"{LETTER}:{letter}" for letter in LETTERS),
    *(f"{DIGIT}:{digit}" for digit in DIGITS),
)


@dataclass(frozen=True, eq=False)
class _Shape:
    """A drawn glyph in a 100 by 100 box: the part filled with the color,
    and the part drawn as a line of the given width."""

    name: str
    fill: QPainterPath | None = None
    line: QPainterPath | None = None
    line_width: float = 9.0


def _circle(radius: float, cx: float = 50, cy: float = 50) -> QPainterPath:
    path = QPainterPath()
    path.addEllipse(QRectF(cx - radius, cy - radius, radius * 2, radius * 2))
    return path


def _rectangle(x0: float, y0: float, x1: float, y1: float) -> QPainterPath:
    path = QPainterPath()
    path.addRect(QRectF(x0, y0, x1 - x0, y1 - y0))
    return path


def _rounded(x0: float, y0: float, x1: float, y1: float) -> QPainterPath:
    path = QPainterPath()
    path.addRoundedRect(QRectF(x0, y0, x1 - x0, y1 - y0), 8, 8)
    return path


def _polygon(*points: tuple[float, float]) -> QPainterPath:
    path = QPainterPath()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    path.closeSubpath()
    return path


def _open_line(*points: tuple[float, float]) -> QPainterPath:
    """A line through the points, left open at both ends."""
    path = QPainterPath()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    return path


def _regular(sides: int, radius: float) -> QPainterPath:
    points = []
    for index in range(sides):
        angle = math.radians(-90 + index * 360 / sides)
        points.append((50 + radius * math.cos(angle), 50 + radius * math.sin(angle)))
    return _polygon(*points)


def _star(points: int = 5, outer: float = 47, inner: float = 20) -> QPainterPath:
    corners = []
    for index in range(points * 2):
        angle = math.radians(-90 + index * 180 / points)
        radius = outer if index % 2 == 0 else inner
        corners.append((50 + radius * math.cos(angle), 50 + radius * math.sin(angle)))
    return _polygon(*corners)


def _heart() -> QPainterPath:
    path = QPainterPath()
    path.moveTo(50, 88)
    path.cubicTo(14, 62, 6, 40, 12, 26)
    path.cubicTo(20, 8, 44, 10, 50, 26)
    path.cubicTo(56, 10, 80, 8, 88, 26)
    path.cubicTo(94, 40, 86, 62, 50, 88)
    path.closeSubpath()
    return path


def _drop() -> QPainterPath:
    path = QPainterPath()
    path.moveTo(50, 5)
    path.quadTo(76, 44, 84, 67)
    path.arcTo(QRectF(15, 32, 70, 70), 0, -180)
    path.quadTo(24, 44, 50, 5)
    path.closeSubpath()
    return path


def _leaf() -> QPainterPath:
    path = QPainterPath()
    path.moveTo(15, 85)
    path.quadTo(8, 22, 87, 13)
    path.quadTo(78, 92, 15, 85)
    path.closeSubpath()
    return path


def _clover() -> QPainterPath:
    path = _circle(22, 50, 27) | _circle(22, 29, 57) | _circle(22, 71, 57)
    return path | _polygon((43, 66), (57, 66), (52, 94), (48, 94))


def _sun() -> QPainterPath:
    path = _circle(21)
    for index in range(8):
        angle = math.radians(index * 45)
        path.moveTo(50 + 30 * math.cos(angle), 50 + 30 * math.sin(angle))
        path.lineTo(50 + 45 * math.cos(angle), 50 + 45 * math.sin(angle))
    return path


def _anchor() -> QPainterPath:
    path = QPainterPath()
    path.moveTo(50, 22)
    path.lineTo(50, 92)
    path.addEllipse(QRectF(41, 5, 18, 18))
    path.moveTo(29, 38)
    path.lineTo(71, 38)
    path.arcMoveTo(QRectF(17, 27, 66, 66), 200)
    path.arcTo(QRectF(17, 27, 66, 66), 200, 140)
    return path


_SHAPES: tuple[_Shape, ...] = (
    _Shape("circle", fill=_circle(40)),
    _Shape("ring", line=_circle(38)),
    _Shape("square", fill=_rounded(13, 13, 87, 87)),
    _Shape("frame", line=_rounded(16, 16, 84, 84)),
    _Shape("triangle", fill=_polygon((50, 9), (91, 85), (9, 85))),
    _Shape("triangle_outline", line=_polygon((50, 12), (88, 84), (12, 84))),
    _Shape("diamond", fill=_polygon((50, 4), (93, 50), (50, 96), (7, 50))),
    _Shape("diamond_outline", line=_polygon((50, 10), (88, 50), (50, 90), (12, 50))),
    _Shape("star", fill=_star()),
    _Shape("star_outline", line=_star(outer=45, inner=21), line_width=8.0),
    _Shape("heart", fill=_heart()),
    _Shape("moon", fill=_circle(40) - _circle(33, 66, 40)),
    _Shape("sun", line=_sun(), line_width=8.0),
    _Shape(
        "bolt",
        fill=_polygon(
            (58, 3), (20, 56), (45, 56), (38, 97), (80, 42), (53, 42), (64, 3)
        ),
    ),
    _Shape("cross", fill=_rectangle(39, 8, 61, 92) | _rectangle(8, 39, 92, 61)),
    _Shape("check", line=_open_line((14, 55), (42, 82), (87, 20)), line_width=15.0),
    _Shape("drop", fill=_drop()),
    _Shape("leaf", fill=_leaf()),
    _Shape(
        "flag",
        fill=_rectangle(17, 7, 26, 94) | _polygon((26, 9), (87, 26), (26, 45)),
    ),
    _Shape(
        "arrow",
        fill=_polygon(
            (6, 40), (52, 40), (52, 18), (94, 50), (52, 82), (52, 60), (6, 60)
        ),
    ),
    _Shape("hexagon", fill=_regular(6, 45)),
    _Shape("target", fill=_circle(13), line=_circle(38)),
    _Shape("clover", fill=_clover()),
    _Shape("anchor", line=_anchor(), line_width=8.0),
)


GLYPHS: dict[str, _Shape] = {shape.name: shape for shape in _SHAPES}


def _glyph_name(name: str) -> str:
    """A glyph's name as read by a person."""
    return {
        "circle": QCoreApplication.translate("Symbols", "Circle"),
        "ring": QCoreApplication.translate("Symbols", "Ring"),
        "square": QCoreApplication.translate("Symbols", "Square"),
        "frame": QCoreApplication.translate("Symbols", "Frame"),
        "triangle": QCoreApplication.translate("Symbols", "Triangle"),
        "triangle_outline": QCoreApplication.translate("Symbols", "Triangle outline"),
        "diamond": QCoreApplication.translate("Symbols", "Diamond"),
        "diamond_outline": QCoreApplication.translate("Symbols", "Diamond outline"),
        "star": QCoreApplication.translate("Symbols", "Star"),
        "star_outline": QCoreApplication.translate("Symbols", "Star outline"),
        "heart": QCoreApplication.translate("Symbols", "Heart"),
        "moon": QCoreApplication.translate("Symbols", "Moon"),
        "sun": QCoreApplication.translate("Symbols", "Sun"),
        "bolt": QCoreApplication.translate("Symbols", "Bolt"),
        "cross": QCoreApplication.translate("Symbols", "Cross"),
        "check": QCoreApplication.translate("Symbols", "Check"),
        "drop": QCoreApplication.translate("Symbols", "Drop"),
        "leaf": QCoreApplication.translate("Symbols", "Leaf"),
        "flag": QCoreApplication.translate("Symbols", "Flag"),
        "arrow": QCoreApplication.translate("Symbols", "Arrow"),
        "hexagon": QCoreApplication.translate("Symbols", "Hexagon"),
        "target": QCoreApplication.translate("Symbols", "Target"),
        "clover": QCoreApplication.translate("Symbols", "Clover"),
        "anchor": QCoreApplication.translate("Symbols", "Anchor"),
    }[name]


def symbol_kind(symbol: str) -> str:
    """Which kind of symbol an identifier names, or an empty string for
    no symbol or one this build does not know."""
    kind, _, value = symbol.partition(":")
    if kind == GLYPH and value in GLYPHS:
        return GLYPH
    if kind == LETTER and len(value) == 1 and value in LETTERS:
        return LETTER
    if kind == DIGIT and len(value) == 1 and value in DIGITS:
        return DIGIT
    if (
        kind == CUSTOM
        and value.isdigit()
        and 0 <= int(value) < CUSTOM_COUNT
        and value == str(int(value))
    ):
        return CUSTOM
    return ""


def is_symbol(symbol: str) -> bool:
    return bool(symbol_kind(symbol))


def symbol_label(symbol: str) -> str:
    """A symbol's name as read by a person: "Ring", "Letter A",
    "Digit 3", "Custom symbol 4"."""
    kind = symbol_kind(symbol)
    _, _, value = symbol.partition(":")
    if kind == GLYPH:
        return _glyph_name(value)
    if kind == LETTER:
        return QCoreApplication.translate("Symbols", "Letter {letter}").format(
            letter=value
        )
    if kind == DIGIT:
        return QCoreApplication.translate("Symbols", "Digit {digit}").format(
            digit=value
        )
    if kind == CUSTOM:
        return QCoreApplication.translate("Symbols", "Custom symbol {number}").format(
            number=int(value) + 1
        )
    return QCoreApplication.translate("Symbols", "No symbol")


# Custom symbols

_CUSTOM_LIMIT = 256


def custom_symbol_folder() -> Path:
    """Where imported symbols live, beside RimSort's other storage."""
    return AppInfo().app_storage_folder / "symbols"


def custom_symbol_path(index: int) -> Path:
    return custom_symbol_folder() / f"custom-{index}.png"


def custom_symbols() -> tuple[bool, ...]:
    """Which of the sixteen custom slots hold an image."""
    return tuple(custom_symbol_path(index).exists() for index in range(CUSTOM_COUNT))


def save_custom_symbol(index: int, source: Path) -> bool:
    """Copy an imported image into a custom slot as a PNG no larger than
    256 pixels on a side; False when the image could not be read or
    written."""
    if not 0 <= index < CUSTOM_COUNT:
        return False
    image = QPixmap(str(source))
    if image.isNull():
        return False
    if max(image.width(), image.height()) > _CUSTOM_LIMIT:
        image = image.scaled(
            _CUSTOM_LIMIT,
            _CUSTOM_LIMIT,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
    try:
        custom_symbol_folder().mkdir(parents=True, exist_ok=True)
        return image.save(str(custom_symbol_path(index)), "PNG")
    except OSError:
        return False


def remove_custom_symbol(index: int) -> None:
    """Empty a custom slot; an already empty slot stays as it is."""
    try:
        custom_symbol_path(index).unlink(missing_ok=True)
    except OSError:
        pass


# Drawing

# Icons are drawn at twice their size so they stay sharp on high-density
# displays
_SCALE = 2

_ICONS: dict[tuple[str, int, int, tuple[int, int]], QIcon | None] = {}


def forget_symbols() -> None:
    """Drop every drawn icon, so an imported or removed custom symbol
    shows on its next use."""
    _ICONS.clear()


def _default_color() -> QColor:
    app = QGuiApplication.instance()
    if not isinstance(app, QGuiApplication):
        return QColor(Qt.GlobalColor.black)
    return app.palette().color(QPalette.ColorRole.WindowText)


def _text_path(text: str) -> QPainterPath:
    """A bold letter or digit, centered in the 100 by 100 box and scaled to
    fill it."""
    font = QFont()
    font.setBold(True)
    font.setPixelSize(100)
    path = QPainterPath()
    path.addText(0, 0, font, text)
    bounds = path.boundingRect()
    center = bounds.center()
    scale = 86 / max(bounds.width(), bounds.height())
    transform = QTransform()
    transform.translate(50, 50)
    transform.scale(scale, scale)
    transform.translate(-center.x(), -center.y())
    return transform.map(path)


def _paint(
    path: QPainterPath, painter: QPainter, color: QColor, line_width: float = 0.0
) -> None:
    if line_width:
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(
            QPen(
                color,
                line_width,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )
        )
    else:
        painter.setBrush(color)
        painter.setPen(Qt.PenStyle.NoPen)
    painter.drawPath(path)


def _render(symbol: str, color: QColor, size: int) -> QPixmap | None:
    """The symbol drawn on a transparent square, or None where nothing
    can be drawn for it."""
    pixels = max(1, size) * _SCALE
    pixmap = QPixmap(pixels, pixels)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    kind = symbol_kind(symbol)
    _, _, value = symbol.partition(":")
    try:
        if kind == CUSTOM:
            image = QPixmap(str(custom_symbol_path(int(value))))
            if image.isNull():
                return None
            image = image.scaled(
                pixels,
                pixels,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            painter.drawPixmap(
                (pixels - image.width()) // 2, (pixels - image.height()) // 2, image
            )
            return pixmap
        # Shapes need no application, but reading the font for a letter
        # or digit does
        if QGuiApplication.instance() is None and kind != GLYPH:
            return None
        painter.scale(pixels / 100, pixels / 100)
        if kind == GLYPH:
            shape = GLYPHS[value]
            if shape.fill is not None:
                _paint(shape.fill, painter, color)
            if shape.line is not None:
                _paint(shape.line, painter, color, shape.line_width)
        elif kind in (LETTER, DIGIT):
            _paint(_text_path(value), painter, color)
        else:
            return None
        return pixmap
    finally:
        painter.end()


def _stamp(symbol: str) -> tuple[int, int]:
    """When a custom symbol's image last changed and how large it is, so
    a replaced image is drawn afresh."""
    if symbol_kind(symbol) != CUSTOM:
        return (0, 0)
    try:
        stat = custom_symbol_path(int(symbol.partition(":")[2])).stat()
    except OSError:
        return (0, 0)
    return (stat.st_mtime_ns, stat.st_size)


def symbol_icon(
    symbol: str, color: QColor | None = None, size: int = 20
) -> QIcon | None:
    """The symbol as an icon in the given color, which defaults to the
    theme's text color. None for no symbol, an unknown one, or a custom
    slot that holds no image."""
    if not symbol_kind(symbol):
        return None
    if color is None:
        color = _default_color()
    key = (symbol, color.rgba(), max(1, size), _stamp(symbol))
    if key not in _ICONS:
        if len(_ICONS) > 4096:
            _ICONS.clear()
        pixmap = _render(symbol, color, max(1, size))
        if pixmap is None:
            _ICONS[key] = None
        else:
            pixmap.setDevicePixelRatio(_SCALE)
            _ICONS[key] = QIcon(pixmap)
    return _ICONS[key]


def _icon_of_drawing(size: int, draw: Callable[[QPainter], None]) -> QIcon:
    """An icon from a drawing made in the 100 by 100 box."""
    pixmap = QPixmap(size * _SCALE, size * _SCALE)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.scale(size * _SCALE / 100, size * _SCALE / 100)
    draw(painter)
    painter.end()
    pixmap.setDevicePixelRatio(_SCALE)
    return QIcon(pixmap)


def no_symbol_icon(color: QColor | None = None, size: int = 20) -> QIcon:
    """A circle with a slash through it: the picker's choice of no
    symbol."""
    color = color or _default_color()

    def draw(painter: QPainter) -> None:
        _paint(_circle(38), painter, color, 9.0)
        _paint(_open_line((23, 77), (77, 23)), painter, color, 9.0)

    return _icon_of_drawing(size, draw)


def empty_slot_icon(color: QColor | None = None, size: int = 20) -> QIcon:
    """A faint dashed square with a cross inside: a custom slot that
    holds no image yet, waiting for one."""
    color = QColor(color or _default_color())
    color.setAlpha(150)

    def draw(painter: QPainter) -> None:
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(color, 5.0, Qt.PenStyle.DashLine))
        painter.drawPath(_rounded(7, 7, 93, 93))
        _paint(
            _rectangle(30, 46, 70, 54) | _rectangle(46, 30, 54, 70),
            painter,
            color,
        )

    return _icon_of_drawing(size, draw)


__all__ = [
    "BUILT_IN_SYMBOLS",
    "CUSTOM",
    "CUSTOM_COUNT",
    "DIGIT",
    "DIGITS",
    "GLYPH",
    "GLYPH_ORDER",
    "LETTER",
    "LETTERS",
    "custom_symbol_folder",
    "custom_symbol_path",
    "custom_symbols",
    "empty_slot_icon",
    "forget_symbols",
    "is_symbol",
    "no_symbol_icon",
    "remove_custom_symbol",
    "save_custom_symbol",
    "symbol_icon",
    "symbol_kind",
    "symbol_label",
]
