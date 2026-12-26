"""Tests for the Modern shell's active-row tint pass.

The tint applies a mod's category color through RimSort's own color
path: hand-picked colors win and the pass only touches geometry, an
uncategorized row loses its stale color, the Default style takes the
plain color, and the Double Gradient style layers a centered fade on top
of the plain application (a gradient is never used alone, since alone it
painted black bars). The 2px nudge reads the row's own geometry, so
repeated passes land on the same spot instead of drifting.
"""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager
from typing import Any, cast
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QWidget

from app.utils.color_vision import correct_color
from app.views.modern import modern_main_content as module
from app.views.modern.modern_main_content import ModernMainContent
from app.views.mods_panel import ModListItemInner

CATEGORY_COLOR = "#ef4444"
DEUTANOPIA = "deuteranopia"
SeenAs = Callable[[str], AbstractContextManager[None]]


class _FakeMetadata:
    """The surface _tint_active_rows reads and writes."""

    def __init__(self, path: str, hand_picked: bool = False) -> None:
        self.path = path
        self.mod_color_hand_picked = hand_picked
        self.mod_color: Any = None
        self.mod_color_plain: Any = None

    def __setitem__(self, key: str, value: Any) -> None:
        setattr(self, key, value)

    def __getitem__(self, key: str) -> Any:
        return getattr(self, key)


class _StubRow(QWidget):
    """A QWidget stand-in for ModListItemInner: the tint pass reads
    .settings, .mod_color and the QWidget style/geometry API from it,
    and has it paint its color with the real row's own method."""

    show_mod_color = ModListItemInner.show_mod_color

    def __init__(self) -> None:
        super().__init__()
        self.settings = MagicMock(color_background_instead_of_text_toggle=False)
        self.mod_color: Any = None


@pytest.fixture()
def stub_row_widget(monkeypatch: pytest.MonkeyPatch) -> type[_StubRow]:
    """Hand the tint pass the stand-in in place of the real row widget."""
    monkeypatch.setattr(module, "ModListItemInner", _StubRow)
    return _StubRow


def _panel(style: str, resolver: Any) -> Any:
    """A shell with only what the tint pass touches: the one instance
    the base class keeps, built without its constructor and holding
    mocks where the pass reads."""
    panel = cast(Any, ModernMainContent.__new__(ModernMainContent))
    panel.settings = MagicMock(modern_ui_active_mod_style=style)
    panel.mods_table = MagicMock()
    panel.mods_table.resolve_category.side_effect = resolver
    list_widget = QListWidget()
    list_widget.resize(400, 400)
    panel.mods_panel = MagicMock(active_mods_list=list_widget)
    return panel


def _add_row(
    panel: Any,
    row_widget_class: type[_StubRow],
    metadata: _FakeMetadata,
) -> tuple[QListWidgetItem, _StubRow]:
    list_widget = panel.mods_panel.active_mods_list
    item = QListWidgetItem(list_widget)
    item.setData(Qt.ItemDataRole.UserRole, metadata)
    widget = row_widget_class()
    list_widget.setItemWidget(item, widget)
    return item, widget


def _category(path: str) -> dict[str, str]:
    if path == "/mods/uncategorized":
        return {"name": "Uncategorized", "color": "#000000"}
    return {"name": "Core", "color": CATEGORY_COLOR}


class TestTheTintPass:
    def test_a_hand_picked_row_keeps_its_color(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        panel = _panel("default", _category)
        metadata = _FakeMetadata("/mods/core", hand_picked=True)
        _item, widget = _add_row(panel, stub_row_widget, metadata)
        widget.setStyleSheet("color: #ffd700;")

        panel._tint_active_rows()

        assert metadata.mod_color is None
        assert widget.styleSheet() == "color: #ffd700;"

    def test_an_uncategorized_row_loses_its_stale_color(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        panel = _panel("default", _category)
        metadata = _FakeMetadata("/mods/uncategorized")
        _item, widget = _add_row(panel, stub_row_widget, metadata)
        widget.setStyleSheet("color: #123456;")

        panel._tint_active_rows()

        assert metadata["mod_color"] is None
        assert widget.mod_color is None
        assert widget.styleSheet() == ""

    def test_the_default_style_applies_the_plain_color(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        panel = _panel("default", _category)
        metadata = _FakeMetadata("/mods/core")
        _item, widget = _add_row(panel, stub_row_widget, metadata)

        panel._tint_active_rows()

        color = metadata.mod_color_plain
        assert color is not None and color.name() == CATEGORY_COLOR
        assert metadata["mod_color"] == color
        assert widget.mod_color == color
        assert widget.styleSheet() == f"color: {CATEGORY_COLOR};"

    def test_the_background_toggle_styles_the_background(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        panel = _panel("default", _category)
        metadata = _FakeMetadata("/mods/core")
        _item, widget = _add_row(panel, stub_row_widget, metadata)
        widget.settings.color_background_instead_of_text_toggle = True

        panel._tint_active_rows()

        assert widget.styleSheet() == f"background: {CATEGORY_COLOR};"

    def test_the_double_gradient_style_layers_a_fade_on_the_plain_color(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        panel = _panel("double_gradient", _category)
        metadata = _FakeMetadata("/mods/core")
        _item, widget = _add_row(panel, stub_row_widget, metadata)

        panel._tint_active_rows()

        stylesheet = widget.styleSheet()
        # The plain application rides along; the fade is layered on top
        assert "qlineargradient" in stylesheet
        assert metadata.mod_color_plain is not None
        # The fade is built from the same color, muted: saturation drains
        # below the category color's own
        _, sat, _, _ = metadata.mod_color_plain.getHsvF()
        # The Qt stubs type getHsvF as a bare object
        _, original_sat, _, _ = cast(
            "tuple[float, float, float, float]", QColor(CATEGORY_COLOR).getHsvF()
        )
        assert sat <= original_sat

    def test_repeated_passes_land_on_the_same_spot(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        """The nudge derives from the row's own geometry: twelve rebuilds
        leave the widget where the first one put it."""
        panel = _panel("default", _category)
        metadata = _FakeMetadata("/mods/core")
        item, widget = _add_row(panel, stub_row_widget, metadata)

        panel._tint_active_rows()
        first_x = widget.x()
        for _ in range(12):
            panel._tint_active_rows()

        assert first_x == widget.x()
        # And the place is fixed: the row's rect, two pixels to the left
        assert (
            widget.x()
            == panel.mods_panel.active_mods_list.visualItemRect(item).left() - 2
        )

    def test_the_color_is_corrected_once_for_a_color_vision_deficiency(
        self, qtbot: Any, stub_row_widget: type[_StubRow], seen_as: SeenAs
    ) -> None:
        """The category keeps its stored color; the row shows the
        corrected form of it."""
        shown = correct_color(QColor(CATEGORY_COLOR), DEUTANOPIA).name()
        assert shown != CATEGORY_COLOR

        with seen_as(DEUTANOPIA):
            panel = _panel("default", _category)
            metadata = _FakeMetadata("/mods/core")
            _item, widget = _add_row(panel, stub_row_widget, metadata)

            panel._tint_active_rows()

        assert widget.styleSheet() == f"color: {shown};"
        assert metadata.mod_color.name() == CATEGORY_COLOR

    def test_a_double_gradient_row_keeps_the_gradient_as_its_color(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        """The gradient rides every repaint through the row's own color."""
        panel = _panel("double_gradient", _category)
        metadata = _FakeMetadata("/mods/core")
        _item, widget = _add_row(panel, stub_row_widget, metadata)

        panel._tint_active_rows()

        assert isinstance(metadata["mod_color"], module.GradientColor)
        assert widget.mod_color == metadata["mod_color"]

    def test_a_double_gradient_row_with_a_symbol_keeps_its_plain_color(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        """With Colored Symbols the color moves onto the symbol: the row
        paints no gradient and keeps the plain color for the symbol."""
        panel = _panel("double_gradient", _category)
        panel.settings.colored_symbols = True
        metadata = _FakeMetadata("/mods/core")
        metadata["mod_symbol"] = "glyph:star"
        _item, widget = _add_row(panel, stub_row_widget, metadata)
        # A real row reads the same settings object its panel does
        widget.settings.colored_symbols = True

        panel._tint_active_rows()

        assert widget.styleSheet() == ""
        assert widget.mod_color == metadata.mod_color_plain
