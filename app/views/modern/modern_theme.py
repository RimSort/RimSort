"""Colors for the Modern UI profile.

The Modern UI paints with the theme the rest of RimSort is showing, so
it follows the bundled dark themes and a light or dark system palette
alike. Qt copies a stylesheet's colors into a polished widget's
palette, so the live colors are read from real widgets that every theme
styles; with themes disabled the same widgets carry the system palette.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from string import Template

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPalette
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QStyle,
    QStyleOptionViewItem,
    QWidget,
)

_TEMPLATE_PATH = Path(__file__).parent / "modern.qss"

# The two inks a colored block can carry; the clearer one wins
_INK_LIGHT = QColor("#f4f7fb")
_INK_DARK = QColor("#11151c")


def _luminance(color: QColor) -> float:
    """Relative luminance (WCAG): 0 for black, 1 for white."""

    def channel(value: int) -> float:
        srgb = value / 255
        return srgb / 12.92 if srgb <= 0.04045 else ((srgb + 0.055) / 1.055) ** 2.4

    return (
        0.2126 * channel(color.red())
        + 0.7152 * channel(color.green())
        + 0.0722 * channel(color.blue())
    )


def contrast(first: QColor, second: QColor) -> float:
    """How far apart two colors are, from 1 (the same) to 21 (black on
    white)."""
    lighter = max(_luminance(first), _luminance(second))
    darker = min(_luminance(first), _luminance(second))
    return (lighter + 0.05) / (darker + 0.05)


def readable_on(background: QColor) -> QColor:
    """Light or dark ink, whichever reads better on a background."""
    if contrast(_INK_DARK, background) > contrast(_INK_LIGHT, background):
        return QColor(_INK_DARK)
    return QColor(_INK_LIGHT)


def is_light(color: QColor) -> bool:
    """Whether a color sits on the light side, by the rule that picks ink."""
    return readable_on(color) == _INK_DARK


def mix(from_color: QColor, to_color: QColor, amount: float) -> QColor:
    """A color `amount` of the way from one color to another (0 to 1)."""
    return QColor(
        _channel(from_color.red(), to_color.red(), amount),
        _channel(from_color.green(), to_color.green(), amount),
        _channel(from_color.blue(), to_color.blue(), amount),
    )


def _channel(from_value: int, to_value: int, amount: float) -> int:
    return round(from_value + (to_value - from_value) * amount)


@dataclass(frozen=True)
class ModernPalette:
    """The colors the Modern UI paints with.

    `window` is the main window's background, `surface` the background
    of lists and inputs, `text` the theme's label text and
    `surface_text` its input text. `selection` and `selection_active`
    are the colors of a selected row while its list is unfocused and
    focused; the rest is derived, stepping toward the light on a dark
    theme and toward the dark on a light one.
    """

    window: QColor
    surface: QColor
    surface_text: QColor
    text: QColor
    border: QColor
    selection: QColor
    selection_active: QColor

    @property
    def is_dark(self) -> bool:
        return _luminance(self.window) < 0.5

    @property
    def panel(self) -> QColor:
        """A side panel: a card standing a little off the window."""
        if self.is_dark:
            return mix(self.window, self.text, 0.06)
        return mix(self.window, self.surface, 0.65)

    @property
    def card(self) -> QColor:
        """A section card inside a panel."""
        if self.is_dark:
            return mix(self.window, self.text, 0.09)
        return self.surface

    @property
    def muted(self) -> QColor:
        """Secondary text: the theme's text, faded toward the surface."""
        return mix(self.text, self.surface, 0.42)

    @property
    def stripe(self) -> QColor:
        """Alternate rows: a small step off the surface."""
        return mix(self.surface, self.text, 0.045 if self.is_dark else 0.03)

    @property
    def hover(self) -> QColor:
        """A row under the mouse: a visible step off the surface in either
        mode, whichever way the selection is shaded."""
        return mix(self.surface, self.text, 0.10 if self.is_dark else 0.09)

    @property
    def on_selection(self) -> QColor:
        return readable_on(self.selection)

    @property
    def on_selection_active(self) -> QColor:
        return readable_on(self.selection_active)

    def tokens(self) -> dict[str, str]:
        """Every color the stylesheet template names, as CSS text."""
        return {
            "window": self.window.name(),
            "panel": self.panel.name(),
            "card": self.card.name(),
            "surface": self.surface.name(),
            "surface_text": self.surface_text.name(),
            "text": self.text.name(),
            "muted": self.muted.name(),
            "border": self.border.name(),
            "stripe": self.stripe.name(),
            "hover": self.hover.name(),
            "selection": self.selection.name(),
            "on_selection": self.on_selection.name(),
            "selection_active": self.selection_active.name(),
            "on_selection_active": self.on_selection_active.name(),
        }

    def stylesheet(self, template: str | None = None) -> str:
        """The Modern UI stylesheet for this palette."""
        if template is None:
            template = _TEMPLATE_PATH.read_text(encoding="utf-8")
        return Template(template).substitute(self.tokens())


# The Modern UI's navy, used only when there is no application to read
# a theme from
FALLBACK = ModernPalette(
    window=QColor("#0b1320"),
    surface=QColor("#162234"),
    surface_text=QColor("#e6edf6"),
    text=QColor("#e6edf6"),
    border=QColor("#23324a"),
    selection=QColor("#23324a"),
    selection_active=QColor("#2e405a"),
)


def _rendered(widget: QWidget) -> QImage:
    widget.ensurePolished()
    image = QImage(widget.size(), QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    widget.render(image)
    return image


def _solid(color: QColor) -> bool:
    """Whether a rendered pixel is a color the theme actually painted."""
    return color.isValid() and color.alpha() == 0xFF


def _border_color(line_edit: QLineEdit) -> QColor | None:
    """The theme's border color, read off a rendered line edit's left
    edge (halfway down, clear of any rounded corner)."""
    line_edit.resize(120, 24)
    color = _rendered(line_edit).pixelColor(0, 12)
    return color if _solid(color) else None


def _selection_color(list_widget: QListWidget, active: bool) -> QColor | None:
    """The color of a selected row, painted by the list's own style
    for a selected item. The active state is set explicitly, so the
    reading does not depend on which window has focus."""
    list_widget.ensurePolished()
    option = QStyleOptionViewItem()
    option.state = QStyle.StateFlag.State_Enabled | QStyle.StateFlag.State_Selected
    if active:
        option.state |= QStyle.StateFlag.State_Active
    option.rect = QRect(0, 0, 40, 20)
    image = QImage(option.rect.size(), QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    list_widget.style().drawPrimitive(
        QStyle.PrimitiveElement.PE_PanelItemViewItem, option, painter, list_widget
    )
    painter.end()
    color = image.pixelColor(20, 10)
    return color if _solid(color) else None


def probe_palette() -> ModernPalette:
    """Read the theme in effect from widgets every theme styles: Qt
    copies a stylesheet's colors into a polished widget's palette, and
    the border and selection are read off rendered widgets."""
    app = QApplication.instance()
    if not isinstance(app, QApplication):
        return FALLBACK
    system = app.palette()
    window = QMainWindow()
    line_edit = QLineEdit()
    label = QLabel("row")
    list_widget = QListWidget()
    try:
        for widget in (window, line_edit, label):
            widget.ensurePolished()
        line_palette = line_edit.palette()
        surface = line_palette.color(QPalette.ColorRole.Base)
        surface_text = line_palette.color(QPalette.ColorRole.Text)
        text = label.palette().color(QPalette.ColorRole.WindowText)
        if app.styleSheet():
            # A theme is in effect and styles the line edit, so its
            # frame is the theme's own border
            border = _border_color(line_edit) or mix(surface, text, 0.35)
        else:
            # Without a theme the system frame is a near-black outline,
            # so the palette's mid tone makes the clearer border
            border = system.color(QPalette.ColorRole.Mid)
        highlight = system.color(QPalette.ColorRole.Highlight)
        selection = _selection_color(list_widget, active=False) or highlight
        selection_active = _selection_color(list_widget, active=True) or highlight
        if contrast(selection, surface) < 1.2:
            # Some styles fade an unfocused selection until it is barely
            # a step off the surface; a selected row has to stay visible
            selection = selection_active
        return ModernPalette(
            window=window.palette().color(QPalette.ColorRole.Window),
            surface=surface,
            surface_text=surface_text,
            text=text,
            border=border,
            selection=selection,
            selection_active=selection_active,
        )
    finally:
        for probe in (window, line_edit, label, list_widget):
            probe.deleteLater()


_probed: ModernPalette | None = None


def current_palette() -> ModernPalette:
    """The palette for the theme in effect, probed once per theme."""
    global _probed
    if _probed is None:
        _probed = probe_palette()
    return _probed


def forget_palette() -> None:
    """Drop the cached palette so the next reader probes the new theme."""
    global _probed
    _probed = None


__all__ = [
    "FALLBACK",
    "ModernPalette",
    "contrast",
    "current_palette",
    "forget_palette",
    "mix",
    "probe_palette",
    "readable_on",
]
