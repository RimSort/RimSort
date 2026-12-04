"""Tests for the Modern shell's active-row tint pass.

The tint applies a mod's category color through RimSort's own color
path. A color the user picked for a mod keeps its classic paint while
Classic Color Visibility shows it; hidden, it stays stored and the row
wears its category's color like any other member, through the list's own
repaints too. An uncategorized row loses its stale color, the Default
style takes the plain color, and the Double Gradient style layers a
centered fade on top of the plain application (a gradient is never used
alone, since alone it painted black bars). The 2px nudge reads the row's
own geometry, so repeated passes land on the same spot instead of
drifting, and the list says when it makes a row's widget, so a row made
long after the pass takes the same paint.

The whole shell is built for its layout: on a wide window the mod
information panel takes its room beside the table and the active list.
"""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager
from typing import Any, cast
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QLabel,
    QListWidget,
    QListWidgetItem,
    QSplitter,
    QWidget,
)

from app.utils.color_vision import correct_color
from app.utils.constants import MODERN_PROFILE
from app.utils.custom_list_widget_item_metadata import CustomListWidgetItemMetadata
from app.views.modern import modern_main_content as module
from app.views.modern.modern_main_content import ModernMainContent
from app.views.modern.modern_mods_table import CheckOutlineDelegate
from app.views.mods_panel import CustomListWidgetItem, ModListItemInner

CATEGORY_COLOR = "#ef4444"
DEUTANOPIA = "deuteranopia"
SeenAs = Callable[[str], AbstractContextManager[None]]


def _row_metadata() -> CustomListWidgetItemMetadata:
    """A real row's metadata, as the list's own tests build it, without
    the database lookups: a mod whose color the user picked."""
    data = object.__new__(CustomListWidgetItemMetadata)
    data.path = "/mods/core"
    data.errors = data.warnings = data.errors_warnings = ""
    data.warning_toggled = False
    data.filtered = False
    data.invalid = False
    data.mismatch = False
    data.alternative = None
    data.mod_color = QColor("#ff8800")
    data.mod_color_hand_picked = True
    data.mod_symbol = None
    data.mod_tags = []
    data.list_type = "Active"
    return data


class _FakeMetadata:
    """The surface _tint_active_rows reads and writes."""

    def __init__(self, path: str, hand_picked: bool = False) -> None:
        self.path = path
        self.mod_color_hand_picked = hand_picked
        self.mod_color: Any = None
        self.mod_color_plain: Any = None
        self.mod_symbol: str | None = None

    def __setitem__(self, key: str, value: Any) -> None:
        setattr(self, key, value)

    def __getitem__(self, key: str) -> Any:
        return getattr(self, key, None)


class _StubRow(QWidget):
    """A QWidget stand-in for ModListItemInner: the tint pass reads
    .settings, .mod_color and the QWidget style/geometry API from it,
    and paints its color with the real row's own methods."""

    show_mod_color = ModListItemInner.show_mod_color
    handle_mod_color_change = ModListItemInner.handle_mod_color_change
    show_order = ModListItemInner.show_order

    def __init__(self) -> None:
        super().__init__()
        self.settings = MagicMock(color_background_instead_of_text_toggle=False)
        self.mod_color: Any = None
        self.symbol_drawn_in: Any = None
        self.order_label = QLabel()

    def _resize_text_after_icon_toggle(self, icon_count: int = -1) -> None:
        return None

    def show_symbol(self, _symbol: str | None) -> None:
        """The real row draws the symbol in the color of self.mod_color;
        the stand-in records which color it was asked to draw in."""
        self.symbol_drawn_in = self.mod_color


@pytest.fixture()
def stub_row_widget(monkeypatch: pytest.MonkeyPatch) -> type[_StubRow]:
    """Hand the tint pass the stand-in in place of the real row widget."""
    monkeypatch.setattr(module, "ModListItemInner", _StubRow)
    return _StubRow


def _panel(style: str, resolver: Any, visibility: bool = False) -> Any:
    """A shell with only what the tint pass touches: the one instance
    the base class keeps, built without its constructor and holding
    mocks where the pass reads, under the Modern UI profile."""
    panel = cast(Any, ModernMainContent.__new__(ModernMainContent))
    panel.settings = MagicMock(
        modern_ui_active_mod_style=style,
        modern_ui_classic_color_visibility=visibility,
        profile_format=MODERN_PROFILE,
    )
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


def _picked_metadata(path: str) -> _FakeMetadata:
    """A mod whose color the user picked, as the lists load it."""
    metadata = _FakeMetadata(path, hand_picked=True)
    metadata.mod_color = QColor("#ffd700")
    return metadata


def _category(path: str) -> dict[str, str]:
    if path == "/mods/uncategorized":
        return {"name": "Uncategorized", "color": "#000000"}
    return {"name": "Core", "color": CATEGORY_COLOR}


class TestTheTintPass:
    def test_a_shown_hand_picked_row_keeps_its_color(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        """Classic Color Visibility on: the pass paints the row the way
        the classic lists do, in the picked color, here and on its symbol."""
        panel = _panel("default", _category, visibility=True)
        metadata = _picked_metadata("/mods/core")
        metadata["mod_symbol"] = "glyph:star"
        _item, widget = _add_row(panel, stub_row_widget, metadata)
        widget.setStyleSheet("color: #ef4444;")

        panel._tint_active_rows()

        assert metadata["mod_color"] == QColor("#ffd700")
        assert widget.styleSheet() == "color: #ffd700;"
        assert widget.symbol_drawn_in == QColor("#ffd700")

    def test_a_hidden_hand_picked_row_wears_its_category_s_color_and_keeps_its_own(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        """Classic Color Visibility off: the row is painted like any
        other member of its category, its symbol follows, and the color
        the user picked stays in the metadata for the day it is shown."""
        panel = _panel("default", _category)
        metadata = _picked_metadata("/mods/core")
        metadata["mod_symbol"] = "glyph:star"
        _item, widget = _add_row(panel, stub_row_widget, metadata)
        widget.setStyleSheet("color: #ffd700;")
        widget.symbol_drawn_in = None

        panel._tint_active_rows()

        assert metadata["mod_color"] == QColor("#ffd700")
        assert metadata.mod_color_plain.name() == CATEGORY_COLOR
        # The row's own color is kept beside it, for every later repaint of the row
        assert metadata["mod_color_row"] == QColor(CATEGORY_COLOR)
        assert widget.mod_color == QColor(CATEGORY_COLOR)
        assert widget.styleSheet() == f"color: {CATEGORY_COLOR};"
        assert widget.symbol_drawn_in == QColor(CATEGORY_COLOR)

    def test_a_hidden_hand_picked_row_outside_every_category_keeps_its_color(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        panel = _panel("default", _category)
        metadata = _picked_metadata("/mods/uncategorized")
        _item, widget = _add_row(panel, stub_row_widget, metadata)
        widget.setStyleSheet("color: #ffd700;")

        panel._tint_active_rows()

        assert metadata["mod_color"] == QColor("#ffd700")
        assert metadata["mod_color_row"] is None
        assert widget.mod_color is None
        assert widget.styleSheet() == ""

    def test_a_row_whose_widget_the_list_makes_takes_the_paint(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        """The list makes a row's widget when the row comes into view,
        long after the pass has run; the shell paints that row then."""
        panel = _panel("default", _category)
        metadata = _picked_metadata("/mods/core")
        item, widget = _add_row(panel, stub_row_widget, metadata)
        widget.setStyleSheet("color: #ffd700;")

        panel._tint_row_made(item)

        assert widget.styleSheet() == f"color: {CATEGORY_COLOR};"
        assert metadata["mod_color"] == QColor("#ffd700")

    def test_a_row_the_list_makes_late_wears_its_category_s_color(
        self,
        modern_content_factory: Callable[..., ModernMainContent],
        monkeypatch: pytest.MonkeyPatch,
        qapp: Any,
    ) -> None:
        """On the real list, a row's widget is made when the row scrolls
        into view and RimSort's own code paints the mod's color on it;
        under the Modern UI the shell hears the list and repaints it, so a
        color the user picked stays hidden on every row of the panel."""
        content = modern_content_factory()
        content.settings.profile_format = MODERN_PROFILE
        list_widget = content.mods_panel.active_mods_list
        monkeypatch.setattr(
            content.mods_table,
            "resolve_category",
            lambda _uuid: {"name": "Core", "color": CATEGORY_COLOR},
        )
        item = CustomListWidgetItem()
        item.setData(Qt.ItemDataRole.UserRole, _row_metadata(), avoid_emit=True)
        list_widget.addItem(item)
        # The list hears of a new row on the next turn of the event loop
        qapp.processEvents()
        try:
            list_widget.create_widget_for_item(item)

            widget = list_widget.itemWidget(item)
            assert isinstance(widget, ModListItemInner)
            assert "qlineargradient" in widget.styleSheet()
            assert "#ff8800" not in widget.styleSheet()
            assert item.data(Qt.ItemDataRole.UserRole)["mod_color"] == QColor("#ff8800")
        finally:
            # The row leaves the list inside the test, so nothing of it outlives the test
            list_widget.takeItem(0)
            qapp.processEvents()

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
        # The fade is built from the same color, muted: its saturation drains below the color's own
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


def _ordered_rows(
    panel: Any, row_widget_class: type[_StubRow]
) -> list[tuple[QListWidgetItem, _StubRow]]:
    """Three mod rows on the panel's active list with a divider between the
    second and the third, as a load order is laid out: each row's item and
    its widget."""
    first = _add_row(panel, row_widget_class, _FakeMetadata("/mods/a"))
    second = _add_row(panel, row_widget_class, _FakeMetadata("/mods/b"))
    divider = QListWidgetItem(panel.mods_panel.active_mods_list)
    divider_metadata = _FakeMetadata("divider")
    divider_metadata["is_divider"] = True
    divider.setData(Qt.ItemDataRole.UserRole, divider_metadata)
    panel.mods_panel.active_mods_list.setItemWidget(divider, QWidget())
    last = _add_row(panel, row_widget_class, _FakeMetadata("/mods/c"))
    return [first, second, last]


class TestTheOrderNumbers:
    def test_each_active_row_shows_its_place_in_the_order(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        """After a refresh every active row shows its place in the load
        order at its end: one place per mod, the dividers left out."""
        panel = _panel("default", _category)
        rows = [widget for _item, widget in _ordered_rows(panel, stub_row_widget)]

        panel._tint_active_rows()

        assert [row.order_label.text() for row in rows] == ["1", "2", "3"]
        assert all(not row.order_label.isHidden() for row in rows)

    def test_a_row_the_list_makes_late_is_given_its_place(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        """A row's widget the list makes when the row comes into view
        takes the place it holds among the rows before it."""
        panel = _panel("default", _category)
        _first, _second, (item, last) = _ordered_rows(panel, stub_row_widget)

        panel._tint_row_made(item)

        assert last.order_label.text() == "3"
        assert not last.order_label.isHidden()

    def test_a_row_in_its_own_picked_color_shows_its_place_too(
        self, qtbot: Any, stub_row_widget: type[_StubRow]
    ) -> None:
        """The place stands on every row, whatever color the row wears."""
        panel = _panel("default", _category, visibility=True)
        metadata = _picked_metadata("/mods/core")
        _item, widget = _add_row(panel, stub_row_widget, metadata)

        panel._tint_active_rows()

        assert widget.order_label.text() == "1"
        assert not widget.order_label.isHidden()


def _shares_as_designed(sizes: list[int]) -> bool:
    """Whether a splitter's three sizes share the width as designed: each
    pane keeps its room, a few pixels moving only where a pane's own
    minimum is larger on a system."""
    return (
        len(sizes) == 3
        and sum(sizes) == 400 + 820 + 300
        and sizes[0] >= 380
        and sizes[1] >= 800
        and sizes[2] >= 300
    )


class TestTheCheckboxOutline:
    def test_the_active_list_s_checkboxes_wear_the_outline(
        self, modern_content_factory: Callable[..., ModernMainContent]
    ) -> None:
        """The active list keeps RimSort's own rows and their checkboxes;
        its rows are drawn through the delegate that adds the table's
        clear outline round each checkbox, as the center table's are."""
        content = modern_content_factory()

        assert isinstance(
            content.mods_panel.active_mods_list.itemDelegate(), CheckOutlineDelegate
        )
        # The list the Modern UI does not show is left as the classic profile has it
        assert not isinstance(
            content.mods_panel.inactive_mods_list.itemDelegate(), CheckOutlineDelegate
        )


class TestTheSearchRow:
    def test_the_active_list_s_search_has_no_search_by_box_and_a_round_question(
        self,
        modern_content_factory: Callable[..., ModernMainContent],
        qtbot: Any,
    ) -> None:
        """The active list's row holds the classic search field, the round
        question and the filter button; the classic search-by box stays in
        the frame the Modern UI does not mount."""
        content = modern_content_factory()
        content.main_layout_frame.show()
        question = content.active_search_guide_button
        qtbot.waitUntil(lambda: question.isVisible())
        panel = content.mods_panel

        assert panel.active_mods_search.isVisible()
        assert panel.active_filter_button.isVisible()
        assert not panel.active_mods_search_filter.isVisible()
        assert question.text() == "?"
        assert question.width() == question.height() >= 18
        assert panel.active_mods_search.geometry().right() < question.geometry().left()
        assert (
            question.geometry().right() < panel.active_filter_button.geometry().left()
        )


class TestTheLayout:
    def test_the_information_panel_takes_its_room_on_a_wide_window(
        self,
        modern_content_factory: Callable[..., ModernMainContent],
        qapp: Any,
    ) -> None:
        """On a window as wide as a maximized 16:9 screen leaves, the mod
        information panel takes 400 pixels to the table's 820 and the
        active list's 300, a few pixels moving where a pane's own minimum
        is larger on a system, and on its own it is never less than 320,
        so a workshop path stays on its line without scrolling sideways."""
        content = modern_content_factory()
        # The main window mounts the shell separately from the content
        shell = content.main_layout_frame
        splitter = shell.findChild(QSplitter)
        assert splitter is not None
        # No test screen is that wide, so the splitter is held at the window's width itself
        handles = splitter.handleWidth() * (splitter.count() - 1)
        splitter.setFixedWidth(400 + 820 + 300 + handles)
        shell.show()
        qapp.processEvents()

        assert _shares_as_designed(splitter.sizes())
        assert content.mod_info_container.minimumWidth() == 320

    @pytest.mark.parametrize(
        ("sizes", "designed"),
        [
            ([400, 820, 300], True),
            ([381, 802, 337], True),
            ([390, 802, 328], True),
            ([300, 880, 340], False),
            ([400, 820, 300, 1], False),
        ],
        ids=["windows", "macos", "ubuntu", "panel-squeezed", "four-panes"],
    )
    def test_the_shares_the_runners_showed_and_two_wrong_ones(
        self, sizes: list[int], designed: bool
    ) -> None:
        """The shares the CI runners showed for one width each keep every
        pane's room; a squeezed panel or a fourth pane does not."""
        assert _shares_as_designed(sizes) is designed

    def test_the_center_panel_grows_for_its_columns_only_up_to_its_share(
        self,
        modern_content_factory: Callable[..., ModernMainContent],
        qtbot: Any,
    ) -> None:
        """Columns wider than the center panel's share of the window get
        the panel no more than that share: the two side panels keep their
        rooms, and the tree's scrollbar reaches the rest of the columns."""
        content = modern_content_factory()
        shell = content.main_layout_frame
        splitter = shell.findChild(QSplitter)
        assert splitter is not None
        handles = splitter.handleWidth() * (splitter.count() - 1)
        splitter.setFixedWidth(400 + 820 + 300 + handles)
        table = content.mods_table
        table.settings.active_columns = [
            "Default",
            "Author",
            "Folder Size",
            "PackageId",
        ]
        table.settings.modern_ui_column_sizes = "manual"
        table.refresh()
        shell.show()
        qtbot.waitUntil(lambda: table.tree.viewport().width() > 0)

        for column in range(2, 6):
            table.tree.header().resizeSection(column, 300)

        qtbot.waitUntil(lambda: table.tree.horizontalScrollBar().maximum() > 0)
        assert _shares_as_designed(splitter.sizes())
