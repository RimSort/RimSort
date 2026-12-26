"""Tests for mod symbols in the Classic list.

A mod's symbol is drawn before its name on its row, in the color the
name is drawn in. The menu's symbol actions open the picker once for
the whole selection and store the choice on every selected row. The
row's colors and icons follow the color vision deficiency in effect,
and the Sorting Method and Colored Symbols settings decide which of
color and symbol a row shows.
"""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtCore import QPoint, QSize, Qt
from PySide6.QtGui import (
    QColor,
    QContextMenuEvent,
    QCursor,
    QIcon,
    QImage,
    QPalette,
)
from PySide6.QtWidgets import QAbstractItemView, QListWidget, QMenu
from pytestqt.qtbot import QtBot

from app.models.metadata.metadata_structure import AboutXmlMod, CaseInsensitiveStr
from app.models.settings import Settings
from app.utils.color_vision import correct_color, shown_icon
from app.utils.custom_list_widget_item import CustomListWidgetItem
from app.utils.custom_list_widget_item_metadata import CustomListWidgetItemMetadata
from app.utils.startup_impact import IMPACT_HIGH_THRESHOLD_S, IMPACT_WARN_THRESHOLD_S
from app.utils.symbols import symbol_icon
from app.views import mods_panel as module
from app.views.modern.modern_mods_table import GradientColor
from app.views.mods_panel import ModListItemInner, ModListWidget
from app.views.symbol_dialog import SymbolDialog

if TYPE_CHECKING:
    from app.views.deletion_menu import ModDeletionMenu

MODULE = "app.views.mods_panel"
DEUTANOPIA = "deuteranopia"
RED = QColor("#ff0000")
SeenAs = Callable[[str], AbstractContextManager[None]]


def _mod(path: str) -> AboutXmlMod:
    folder = path.rsplit("/", 1)[-1]
    return AboutXmlMod(
        name=folder.title(),
        _mod_path=Path(path),
        package_id=CaseInsensitiveStr(f"example.{folder}"),
    )


def _metadata(path: str, symbol: str | None = None) -> CustomListWidgetItemMetadata:
    """Row metadata carrying what a repolish and the symbol actions read."""
    data = object.__new__(CustomListWidgetItemMetadata)
    data.path = path
    data.errors = ""
    data.warnings = ""
    data.errors_warnings = ""
    data.warning_toggled = False
    data.alternative = None
    data.mod_tags = []
    data.mod_color = None
    data.filtered = False
    data.list_type = "Active"
    data.mod_symbol = symbol
    data.mod_symbol_hand_picked = symbol is not None
    return data


def _row_item_of(data: CustomListWidgetItemMetadata) -> CustomListWidgetItem:
    """The list item a row's repaint reads."""
    item = CustomListWidgetItem()
    item.setData(Qt.ItemDataRole.UserRole, data)
    return item


def _row_item(path: str, symbol: str | None = None) -> CustomListWidgetItem:
    return _row_item_of(_metadata(path, symbol))


def _list(qtbot: QtBot, datas: list[CustomListWidgetItemMetadata]) -> ModListWidget:
    """A Classic list built without the panel around it, holding one
    row for each piece of metadata."""
    settings = MagicMock(spec=Settings)
    settings.show_save_comparison_indicators = False
    settings.mod_list_updated_indicator = False
    settings.mod_list_startup_impact = False
    settings.text_editor_location = ""
    mods = {data.path: _mod(data.path) for data in datas}
    controller = MagicMock(mods_metadata=mods, settings=settings)
    controller.get_mod.side_effect = mods.get
    controller.is_version_mismatch.return_value = False
    controller.steam_db = None
    widget = ModListWidget.__new__(ModListWidget)
    QListWidget.__init__(widget)
    qtbot.addWidget(widget)
    # The real lists let several rows be selected at once
    widget.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
    widget.metadata_controller = controller
    widget.settings = settings
    widget.paths = [data.path for data in datas]
    widget.ignore_warning_list = []
    widget.list_type = "Active"
    # The menu code only asks the deletion menu for its actions
    widget.deletion_sub_menu = cast("ModDeletionMenu", QMenu())
    for data in datas:
        item = CustomListWidgetItem()
        item.setData(Qt.ItemDataRole.UserRole, data, avoid_emit=True)
        widget.addItem(item)
    return widget


def _right_click(
    widget: ModListWidget, item: CustomListWidgetItem, choose: str
) -> list[str]:
    """Open the list's menu the way a right-click on the row does, pick
    the action by its label, and return the labels the menu showed."""
    shown: list[str] = []

    def exec_(menu: QMenu, *_args: object) -> Any:
        shown.extend(action.text() for action in menu.actions())
        return next(
            (action for action in menu.actions() if action.text() == choose), None
        )

    # The Modern table points the handler at a row the same way
    widget.itemAt = lambda _pos: item  # type: ignore[method-assign,assignment]
    try:
        with patch.object(QMenu, "exec_", exec_):
            event = QContextMenuEvent(
                QContextMenuEvent.Reason.Mouse, QPoint(0, 0), QCursor.pos()
            )
            widget.eventFilter(widget, event)
    finally:
        del widget.itemAt
    return shown


def _one_selected_row(
    qtbot: QtBot, symbol: str | None = None
) -> tuple[ModListWidget, CustomListWidgetItem]:
    """A list holding one selected row, and that row. The test keeps the
    list for as long as it reads the row, since the test bot holds only a
    weak reference to a registered widget."""
    widget = _list(qtbot, [_metadata("/mods/a", symbol)])
    item = widget.item(0)
    assert item is not None
    item.setSelected(True)
    return widget, item


@pytest.fixture()
def picker(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """Stand in for the symbol picker: it answers with `answer` and
    remembers what it was opened on."""
    state: dict[str, Any] = {"answer": "glyph:star", "asked": []}

    def get_symbol(*args: object, **kwargs: object) -> str | None:
        state["asked"].append(kwargs.get("current"))
        return state["answer"]

    monkeypatch.setattr(SymbolDialog, "get_symbol", staticmethod(get_symbol))
    return state


@pytest.fixture()
def stored(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """Stand in for the auxiliary database's symbol writer."""
    writes: list[dict[str, str | None]] = []
    monkeypatch.setattr(
        module, "auxdb_update_mod_symbols", lambda s, m: writes.append(m)
    )
    return {"writes": writes}


@pytest.fixture()
def category_symbol(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """The symbol the mod's category would give it."""
    state: dict[str, Any] = {"symbol": None}
    monkeypatch.setattr(
        module, "_category_symbol_for", lambda settings, uuid: state["symbol"]
    )
    return state


@pytest.fixture()
def row(qtbot: QtBot) -> ModListItemInner:
    settings = MagicMock(spec=Settings)
    settings.mod_type_filter = False
    settings.show_save_comparison_indicators = False
    settings.mod_list_updated_indicator = False
    settings.mod_list_startup_impact = False
    settings.color_background_instead_of_text_toggle = False
    controller = MagicMock()
    controller.get_mod.return_value = None
    with patch(f"{MODULE}.auxdb_get_mod_tags", return_value=[]):
        built = ModListItemInner(
            settings=settings,
            path="/mods/a",
            mod_color=None,  # type: ignore[arg-type]
            metadata_controller=controller,
            errors="",
            warnings="",
            errors_warnings="",
            filtered=False,
            invalid=False,
            mismatch=False,
            alternative=False,
        )
    qtbot.addWidget(built)
    return built


class TestTheRowSymbol:
    def test_a_mod_with_a_symbol_shows_it_first_on_the_row(
        self, row: ModListItemInner
    ) -> None:
        assert row.symbol_label.isHidden()

        row.repolish(_row_item("/mods/a", "glyph:star"))

        assert not row.symbol_label.isHidden()
        pixmap = row.symbol_label.pixmap()
        assert pixmap is not None
        assert not pixmap.isNull()
        assert pixmap.deviceIndependentSize().width() == 20
        assert row.symbol_label.toolTip() == "Star"
        layout = row.main_item_layout
        first = layout.itemAt(0)
        assert first is not None and first.widget() is row.symbol_label
        assert first.widget() is not row.main_label

    def test_a_mod_without_a_symbol_shows_nothing(self, row: ModListItemInner) -> None:
        row.repolish(_row_item("/mods/a", "glyph:star"))

        row.repolish(_row_item("/mods/a", None))

        assert row.symbol_label.isHidden()

    def test_an_older_row_without_the_field_shows_nothing(
        self, row: ModListItemInner
    ) -> None:
        data = _metadata("/mods/a", "glyph:star")
        del data.mod_symbol

        row.repolish(_row_item_of(data))

        assert row.symbol_label.isHidden()

    @pytest.mark.parametrize("symbol", ["custom:7", "glyph:nonsense", ""])
    def test_a_symbol_that_cannot_be_drawn_shows_nothing(
        self, row: ModListItemInner, symbol: str
    ) -> None:
        row.repolish(_row_item("/mods/a", "glyph:star"))

        row.repolish(_row_item("/mods/a", symbol))

        assert row.symbol_label.isHidden()

    def test_the_symbol_is_counted_with_the_row_icons(
        self, row: ModListItemInner
    ) -> None:
        before = row.count_icons(row)

        row.repolish(_row_item("/mods/a", "letter:B"))
        with_symbol = row.count_icons(row)

        assert with_symbol == before + 1

    def test_it_is_drawn_in_the_color_of_a_colored_name(
        self, row: ModListItemInner
    ) -> None:
        row.mod_color = QColor("#c0392b")

        assert row._symbol_color().name() == "#c0392b"

    def test_it_is_drawn_in_the_theme_s_text_color_otherwise(
        self, row: ModListItemInner
    ) -> None:
        row.setStyleSheet("QLabel { color: #123456; }")

        # Qt copies a stylesheet's color into a polished widget's palette
        assert row._symbol_color().name() == "#123456"

    def test_a_colored_background_leaves_the_symbol_in_the_text_color(
        self, row: ModListItemInner
    ) -> None:
        row.mod_color = QColor("#c0392b")
        row.settings.color_background_instead_of_text_toggle = True
        plain = row._symbol_color().name()
        row.settings.color_background_instead_of_text_toggle = False

        assert plain != "#c0392b"
        assert row._symbol_color().name() == "#c0392b"

    def test_the_label_is_named_for_themes(self, row: ModListItemInner) -> None:
        assert row.symbol_label.objectName() == "listItemSymbol"


class TestTheMenuActions:
    def test_the_menu_offers_the_symbol_actions_after_the_color_ones(
        self, qtbot: QtBot, picker: dict[str, Any], stored: dict[str, Any]
    ) -> None:
        picker["answer"] = None
        widget, item = _one_selected_row(qtbot)
        shown = _right_click(widget, item, "Change mod symbol")

        assert shown.index("Change mod symbol") == shown.index("Reset mod color") + 1
        assert shown.index("Reset mod symbol") == shown.index("Change mod symbol") + 1

    def test_a_picked_symbol_is_stored_on_the_row_as_hand_picked(
        self,
        qtbot: QtBot,
        picker: dict[str, Any],
        stored: dict[str, Any],
        category_symbol: dict[str, Any],
    ) -> None:
        category_symbol["symbol"] = "glyph:moon"
        picker["answer"] = "glyph:star"
        widget, item = _one_selected_row(qtbot)
        _right_click(widget, item, "Change mod symbol")

        data = item.data(Qt.ItemDataRole.UserRole)
        assert data.mod_symbol == "glyph:star"
        assert data.mod_symbol_hand_picked is True
        assert stored["writes"] == [{"/mods/a": "glyph:star"}]

    def test_the_picker_opens_on_the_mod_s_current_symbol(
        self, qtbot: QtBot, picker: dict[str, Any], stored: dict[str, Any]
    ) -> None:
        widget, item = _one_selected_row(qtbot, "letter:M")
        _right_click(widget, item, "Change mod symbol")

        assert picker["asked"] == ["letter:M"]

    def test_cancelling_the_picker_changes_nothing(
        self, qtbot: QtBot, picker: dict[str, Any], stored: dict[str, Any]
    ) -> None:
        picker["answer"] = None
        widget, item = _one_selected_row(qtbot, "letter:M")
        _right_click(widget, item, "Change mod symbol")

        assert item.data(Qt.ItemDataRole.UserRole).mod_symbol == "letter:M"
        assert stored["writes"] == []

    def test_picking_no_symbol_clears_the_row_and_the_category_symbol_returns(
        self,
        qtbot: QtBot,
        picker: dict[str, Any],
        stored: dict[str, Any],
        category_symbol: dict[str, Any],
    ) -> None:
        category_symbol["symbol"] = "letter:B"
        picker["answer"] = ""
        widget, item = _one_selected_row(qtbot, "letter:M")
        _right_click(widget, item, "Change mod symbol")

        data = item.data(Qt.ItemDataRole.UserRole)
        assert data.mod_symbol == "letter:B"
        assert data.mod_symbol_hand_picked is False
        assert stored["writes"] == [{"/mods/a": None}]

    def test_resetting_drops_the_mod_s_own_symbol(
        self,
        qtbot: QtBot,
        picker: dict[str, Any],
        stored: dict[str, Any],
        category_symbol: dict[str, Any],
    ) -> None:
        category_symbol["symbol"] = None
        widget, item = _one_selected_row(qtbot, "letter:M")
        _right_click(widget, item, "Reset mod symbol")

        data = item.data(Qt.ItemDataRole.UserRole)
        assert data.mod_symbol is None
        assert data.mod_symbol_hand_picked is False
        assert stored["writes"] == [{"/mods/a": None}]
        # Resetting asks for nothing
        assert picker["asked"] == []

    def test_a_multi_selection_is_asked_once_and_every_mod_changes(
        self, qtbot: QtBot, picker: dict[str, Any], stored: dict[str, Any]
    ) -> None:
        widget = _list(qtbot, [_metadata("/mods/a"), _metadata("/mods/b")])
        first, second = widget.item(0), widget.item(1)
        assert first is not None and second is not None
        first.setSelected(True)
        second.setSelected(True)
        picker["answer"] = "digit:3"

        shown = _right_click(widget, second, "Change mod symbols")

        assert "Change mod symbols" in shown
        assert "Reset mod symbols" in shown
        assert "Change mod symbol" not in shown
        assert first.data(Qt.ItemDataRole.UserRole).mod_symbol == "digit:3"
        assert second.data(Qt.ItemDataRole.UserRole).mod_symbol == "digit:3"
        # A selection has no single current symbol to open on
        assert picker["asked"] == [""]
        assert stored["writes"] == [{"/mods/a": "digit:3", "/mods/b": "digit:3"}]

    def test_a_multi_selection_can_be_reset_too(
        self, qtbot: QtBot, picker: dict[str, Any], stored: dict[str, Any]
    ) -> None:
        widget = _list(
            qtbot,
            [_metadata("/mods/a", "glyph:star"), _metadata("/mods/b", "letter:C")],
        )
        first, second = widget.item(0), widget.item(1)
        assert first is not None and second is not None
        first.setSelected(True)
        second.setSelected(True)

        _right_click(widget, second, "Reset mod symbols")

        assert first.data(Qt.ItemDataRole.UserRole).mod_symbol is None
        assert second.data(Qt.ItemDataRole.UserRole).mod_symbol is None
        assert stored["writes"] == [{"/mods/a": None, "/mods/b": None}]


def _symbol_image(color: QColor) -> QImage:
    """The row's symbol as it is drawn in `color`."""
    icon = symbol_icon("glyph:star", color, 20)
    assert icon is not None
    return icon.pixmap(QSize(20, 20)).toImage()


class TestTheRowUnderAColorVisionDeficiency:
    def test_a_mod_s_color_is_shown_corrected(
        self, row: ModListItemInner, seen_as: SeenAs
    ) -> None:
        with seen_as(DEUTANOPIA):
            row.show_mod_color(QColor(RED))

        assert row.styleSheet() == "color: #ff70b4;"
        # The row keeps the color the mod was given
        assert row.mod_color == RED

    def test_without_a_deficiency_the_color_is_shown_as_it_is(
        self, row: ModListItemInner
    ) -> None:
        row.show_mod_color(QColor(RED))

        assert row.styleSheet() == "color: #ff0000;"

    def test_a_background_color_is_shown_corrected(
        self, row: ModListItemInner, seen_as: SeenAs
    ) -> None:
        row.settings.color_background_instead_of_text_toggle = True

        with seen_as(DEUTANOPIA):
            row.show_mod_color(QColor(RED))

        assert row.styleSheet() == "background: #ff70b4;"

    @pytest.mark.parametrize(
        ("seconds", "stored"),
        [
            (IMPACT_HIGH_THRESHOLD_S, "#d9534f"),
            (IMPACT_WARN_THRESHOLD_S, "#f0ad4e"),
            (0.1, "#5cb85c"),
        ],
    )
    def test_the_startup_impact_colors_are_shown_corrected(
        self, row: ModListItemInner, seen_as: SeenAs, seconds: float, stored: str
    ) -> None:
        row.settings.mod_list_startup_impact = True
        data = _metadata("/mods/a")
        data.startup_impact_s = seconds
        row.repolish(_row_item_of(data))
        assert row.startup_impact_label.styleSheet() == f"color: {stored};"

        with seen_as(DEUTANOPIA):
            row.repolish(_row_item_of(data))

        shown = correct_color(QColor(stored), DEUTANOPIA).name()
        assert row.startup_impact_label.styleSheet() == f"color: {shown};"

    def test_status_icons_are_shown_corrected(
        self, row: ModListItemInner, status_icons: QIcon, seen_as: SeenAs
    ) -> None:
        data = _metadata("/mods/a")
        data.errors = "broken"
        raw = status_icons.pixmap(QSize(20, 20)).toImage()

        with seen_as(DEUTANOPIA):
            row.repolish(_row_item_of(data))
            expected_image = shown_icon(status_icons).pixmap(QSize(20, 20)).toImage()

        shown = row.error_icon_label.pixmap()
        assert shown is not None
        assert shown.toImage() != raw
        assert shown.toImage() == expected_image

    def test_the_icons_follow_a_deficiency_set_after_the_row_was_built(
        self, row: ModListItemInner, status_icons: QIcon, seen_as: SeenAs
    ) -> None:
        """A row built before the setting changed repaints its icons from
        the deficiency in effect, and back."""
        data = _metadata("/mods/a")
        data.errors = "broken"
        row.repolish(_row_item_of(data))
        plain = row.error_icon_label.pixmap()
        assert plain is not None
        plain_image = plain.toImage()
        assert plain_image == status_icons.pixmap(QSize(20, 20)).toImage()

        with seen_as(DEUTANOPIA):
            row.refresh_indicator_icons()
            shown = row.error_icon_label.pixmap()
            assert shown is not None
            assert shown.toImage() != plain_image

        row.refresh_indicator_icons()
        again = row.error_icon_label.pixmap()
        assert again is not None
        assert again.toImage() == plain_image


class TestTheRowUnderTheSortingMethod:
    def test_symbols_only_keeps_the_symbol_and_takes_the_color_off_the_row(
        self, row: ModListItemInner
    ) -> None:
        row.settings.sorting_method = "symbols"

        row.show_mod_color(QColor(RED), has_symbol=True)
        row.show_symbol("glyph:star")

        assert row.styleSheet() == ""
        assert not row.symbol_label.isHidden()

    def test_colors_only_keeps_the_color_and_hides_the_symbol(
        self, row: ModListItemInner
    ) -> None:
        row.settings.sorting_method = "colors"

        row.show_mod_color(QColor(RED), has_symbol=True)
        row.show_symbol("glyph:star")

        assert row.styleSheet() == "color: #ff0000;"
        assert row.symbol_label.isHidden()

    def test_both_shows_the_color_and_the_symbol(self, row: ModListItemInner) -> None:
        row.settings.sorting_method = "both"

        row.show_mod_color(QColor(RED), has_symbol=True)
        row.show_symbol("glyph:star")

        assert row.styleSheet() == "color: #ff0000;"
        assert not row.symbol_label.isHidden()


class TestTheRowUnderColoredSymbols:
    def test_the_color_moves_from_the_name_onto_the_symbol(
        self, row: ModListItemInner
    ) -> None:
        row.settings.colored_symbols = True

        row.show_mod_color(QColor(RED), has_symbol=True)
        row.show_symbol("glyph:star")

        assert row.styleSheet() == ""
        pixmap = row.symbol_label.pixmap()
        assert pixmap is not None
        assert pixmap.toImage() == _symbol_image(RED)

    def test_a_mod_without_a_symbol_keeps_its_color_on_the_row(
        self, row: ModListItemInner
    ) -> None:
        row.settings.colored_symbols = True

        row.show_mod_color(QColor(RED))
        row.show_symbol(None)

        assert row.styleSheet() == "color: #ff0000;"

    def test_with_symbols_hidden_the_color_stays_on_the_row(
        self, row: ModListItemInner
    ) -> None:
        row.settings.colored_symbols = True
        row.settings.sorting_method = "colors"

        row.show_mod_color(QColor(RED), has_symbol=True)

        assert row.styleSheet() == "color: #ff0000;"

    def test_the_symbol_takes_the_color_shown_corrected(
        self, row: ModListItemInner, seen_as: SeenAs
    ) -> None:
        row.settings.colored_symbols = True

        with seen_as(DEUTANOPIA):
            row.show_mod_color(QColor(RED), has_symbol=True)
            row.show_symbol("glyph:star")

        pixmap = row.symbol_label.pixmap()
        assert pixmap is not None
        assert pixmap.toImage() == _symbol_image(correct_color(RED, DEUTANOPIA))

    def test_a_repolish_reads_the_symbol_from_the_row_s_item(
        self, row: ModListItemInner
    ) -> None:
        """The color moves on a repolish alone: the row reads the symbol
        from its item."""
        row.settings.colored_symbols = True
        data = _metadata("/mods/a", "glyph:star")
        data.mod_color = RED

        row.repolish(_row_item_of(data))

        assert row.styleSheet() == ""
        assert not row.symbol_label.isHidden()
        pixmap = row.symbol_label.pixmap()
        assert pixmap is not None
        assert pixmap.toImage() == _symbol_image(RED)


class TestTheRowWithAGradient:
    """The Modern profile's double gradient gives a row a color that
    paints a background and no color of its own."""

    GRADIENT = (
        "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(255, 0, 0, 0),"
        " stop:0.5 rgba(255, 0, 0, 60), stop:1 rgba(255, 0, 0, 0))"
    )

    def test_a_gradient_leaves_the_symbol_in_the_color_of_the_name(
        self, row: ModListItemInner
    ) -> None:
        """A symbol that took its color from a gradient would paint
        nothing, since a gradient's own color is fully transparent."""
        row.mod_color = GradientColor(self.GRADIENT)

        row.show_symbol("glyph:star")

        name_color = row.main_label.palette().color(QPalette.ColorRole.WindowText)
        assert row._symbol_color() == name_color
        assert row._symbol_color().alpha() == 255

    def test_a_repolish_moves_the_plain_color_beside_the_gradient_onto_the_symbol(
        self, row: ModListItemInner
    ) -> None:
        row.settings.colored_symbols = True
        data = _metadata("/mods/a", "glyph:star")
        data.mod_color = GradientColor(self.GRADIENT)
        # The Modern profile's tint pass leaves the plain color here
        data["mod_color_plain"] = RED

        row.repolish(_row_item_of(data))

        assert row.styleSheet() == ""
        pixmap = row.symbol_label.pixmap()
        assert pixmap is not None
        assert pixmap.toImage() == _symbol_image(RED)

    def test_a_stylesheet_from_elsewhere_is_corrected_once(
        self, row: ModListItemInner, seen_as: SeenAs
    ) -> None:
        """A gradient built from the stored colors is corrected whole,
        and its color was not corrected beforehand."""
        red = correct_color(RED, DEUTANOPIA)

        with seen_as(DEUTANOPIA):
            row.show_mod_color(
                QColor(RED),
                stylesheet=f"background: {self.GRADIENT};",
            )

        stops = f"rgba({red.red()}, {red.green()}, {red.blue()}"
        assert row.styleSheet() == (
            "background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0"
            f" {stops}, 0), stop:0.5 {stops}, 60), stop:1 {stops}, 0));"
        )
