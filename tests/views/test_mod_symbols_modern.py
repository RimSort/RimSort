"""Tests for mod symbols in the Modern table.

A mod's symbol leads the icons beside its name, a category's symbol
sits on its divider before the name, and the category symbol actions
give every member its category's symbol unless it carries one of its
own. The table's colors and icons follow the color vision deficiency
in effect, and the Sorting Method and Colored Symbols settings decide
which of color and symbol a divider and a row show.
"""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtGui import (
    QAction,
    QBrush,
    QColor,
    QFont,
    QIcon,
    QImage,
    QPainter,
)
from PySide6.QtWidgets import QMenu, QStyleOptionViewItem
from pytestqt.qtbot import QtBot

from app.models.metadata.metadata_structure import ModType
from app.utils.color_vision import correct_color, shown_color, shown_icon
from app.utils.symbols import symbol_icon
from app.views.modern import modern_mods_table as module
from app.views.modern.modern_mods_table import (
    _DIVIDER_GAP,
    _DIVIDER_SYMBOL,
    _ROLE_GROUP_INK,
    _ROLE_GROUP_SYMBOL,
    _ROLE_METADATA,
    COL_NAME,
    GradientColor,
    ModernModsTable,
    _draw_label,
    _neutral_block,
    muted_category_color,
)
from app.views.modern.modern_theme import current_palette
from app.views.mods_panel import (
    DELETION_ACTION_PREFIX,
    ContextAction,
    ModListIcons,
)
from app.views.symbol_dialog import SymbolDialog

DEUTANOPIA = "deuteranopia"
CORE_COLOR = QColor("#ef4444")
# The Modern profile's double gradient, as a row's color carries it
GRADIENT = (
    "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(255, 0, 0, 0),"
    " stop:0.5 rgba(255, 0, 0, 60), stop:1 rgba(255, 0, 0, 0))"
)
SeenAs = Callable[[str], AbstractContextManager[None]]


def _core() -> dict[str, Any]:
    """A fresh category each time: the actions change the category they
    are given."""
    return {
        "name": "Core",
        "color": "#ef4444",
        "symbol": "glyph:star",
        "mods": ["example.a", "example.b"],
    }


def _mod(uuid: str) -> SimpleNamespace:
    return SimpleNamespace(
        name=uuid.title(), package_id=f"example.{uuid}", mod_version="1.0.0"
    )


def _group(table: ModernModsTable, name: str) -> Any:
    for top in range(table.tree.topLevelItemCount()):
        item = table.tree.topLevelItem(top)
        if (
            item is not None
            and item.data(COL_NAME, Qt.ItemDataRole.UserRole + 1) == name
        ):
            return item
    raise AssertionError(f"no divider named {name!r}")


def _rows(table: ModernModsTable) -> dict[str, Any]:
    """The mod rows by uuid, from every divider."""
    rows: dict[str, Any] = {}
    for top in range(table.tree.topLevelItemCount()):
        group = table.tree.topLevelItem(top)
        if group is None:
            continue
        for index in range(group.childCount()):
            child = group.child(index)
            if child is not None:
                rows[str(child.data(COL_NAME, Qt.ItemDataRole.UserRole))] = child
    return rows


def _data(table: ModernModsTable, uuid: str) -> Any:
    return _rows(table)[uuid].data(COL_NAME, _ROLE_METADATA)


def _ink(image: QImage) -> QRect | None:
    """The bounds of everything drawn, or None for a blank image."""
    bounds: list[QPoint] = [
        QPoint(x, y)
        for y in range(image.height())
        for x in range(image.width())
        if image.pixelColor(x, y).alpha() > 0
    ]
    if not bounds:
        return None
    return QRect(
        min(point.x() for point in bounds),
        min(point.y() for point in bounds),
        max(point.x() for point in bounds) - min(point.x() for point in bounds) + 1,
        max(point.y() for point in bounds) - min(point.y() for point in bounds) + 1,
    )


def _render(size: tuple[int, int], draw: Any, font: QFont | None = None) -> QImage:
    image = QImage(*size, QImage.Format.Format_ARGB32)
    image.fill(QColor(0, 0, 0, 0))
    painter = QPainter(image)
    painter.setPen(QColor("#000000"))
    if font is not None:
        painter.setFont(font)
    draw(painter)
    painter.end()
    return image


@pytest.fixture()
def picker(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """Stand in for the symbol picker."""
    state: dict[str, Any] = {"answer": "letter:B", "asked": 0}

    def get_symbol(*args: object, **kwargs: object) -> str | None:
        state["asked"] += 1
        return state["answer"]

    monkeypatch.setattr(SymbolDialog, "get_symbol", staticmethod(get_symbol))
    return state


@pytest.fixture()
def saved(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """Stand in for the categories file writer, which always succeeds."""
    writes: list[dict[str, Any]] = []

    def save_categories(path: str, data: dict[str, Any]) -> bool:
        writes.append(data)
        return True

    monkeypatch.setattr(module, "save_categories", save_categories)
    return writes


@pytest.fixture()
def aux_writes(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, str | None]]:
    writes: list[dict[str, str | None]] = []
    monkeypatch.setattr(
        module, "auxdb_update_mod_symbols", lambda s, m: writes.append(m)
    )
    return writes


class TestTheRowIcon:
    def test_a_mod_with_a_symbol_leads_its_row_with_it(
        self, modern_table_factory: Any, qtbot: QtBot
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, symbols={"a": "glyph:star"}
        )
        row = _rows(table)["a"]
        assert not row.icon(COL_NAME).isNull()
        # One 20-pixel icon: the symbol, with no type icons beside it
        assert row.icon(COL_NAME).actualSize(QSize(200, 200)).width() == 20
        assert row.data(COL_NAME, Qt.ItemDataRole.UserRole + 3) == ["Symbol: Star"]

    def test_a_mod_without_a_symbol_has_no_leading_icon(
        self, modern_table_factory: Any, qtbot: QtBot
    ) -> None:
        table: ModernModsTable = modern_table_factory({"a": _mod("a")})
        row = _rows(table)["a"]
        assert row.icon(COL_NAME).isNull()
        assert row.data(COL_NAME, Qt.ItemDataRole.UserRole + 3) == []

    @pytest.mark.parametrize("symbol", ["custom:9", "glyph:nonsense"])
    def test_a_symbol_that_cannot_be_drawn_adds_nothing(
        self, modern_table_factory: Any, qtbot: QtBot, symbol: str
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, symbols={"a": symbol}
        )
        row = _rows(table)["a"]
        assert row.icon(COL_NAME).isNull()
        assert row.data(COL_NAME, Qt.ItemDataRole.UserRole + 3) == []

    def test_the_symbol_is_drawn_in_the_theme_s_text_color(
        self, modern_table_factory: Any, qtbot: QtBot
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, symbols={"a": "glyph:circle"}
        )
        row = _rows(table)["a"]
        drawn = row.icon(COL_NAME).pixmap(20, 20).toImage()
        expected = symbol_icon("glyph:circle", QColor(current_palette().text), 20)
        assert expected is not None
        assert drawn == expected.pixmap(20, 20).toImage()

    def test_another_pass_over_the_row_keeps_the_symbol(
        self, modern_table_factory: Any, qtbot: QtBot
    ) -> None:
        # The type scan repaints a row from the roles it already carries
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, symbols={"a": "digit:2"}
        )
        row = _rows(table)["a"]
        table._apply_type_indicators(row, "a", _mod("a"))
        assert not row.icon(COL_NAME).isNull()
        assert row.data(COL_NAME, Qt.ItemDataRole.UserRole + 3) == ["Symbol: Digit 2"]


class TestTheDivider:
    def test_a_category_carries_its_symbol_to_its_divider(
        self, modern_table_factory: Any, qtbot: QtBot
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, categories={"categories": [_core()]}
        )
        assert _group(table, "Core").data(COL_NAME, _ROLE_GROUP_SYMBOL) == "glyph:star"
        assert table._ordered_categories()[0]["symbol"] == "glyph:star"

    def test_a_divider_without_a_symbol_says_so(
        self, modern_table_factory: Any, qtbot: QtBot
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            categories={
                "categories": [{"name": "Core", "color": "#ef4444", "mods": []}]
            },
        )
        assert _group(table, "Core").data(COL_NAME, _ROLE_GROUP_SYMBOL) == ""
        assert _group(table, "Uncategorized").data(COL_NAME, _ROLE_GROUP_SYMBOL) == ""

    @pytest.mark.parametrize(
        "align",
        [
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            Qt.AlignmentFlag.AlignCenter,
        ],
        ids=["left", "right", "centre"],
    )
    def test_without_a_symbol_the_name_is_drawn_as_it_always_was(
        self, qapp: Any, align: Qt.AlignmentFlag
    ) -> None:
        rect = QRect(0, 0, 200, 30)
        plain = _render((200, 30), lambda p: p.drawText(rect, align, "Core  (2)"))
        through = _render(
            (200, 30), lambda p: _draw_label(p, rect, align, None, "Core  (2)")
        )
        assert through == plain

    def test_the_symbol_sits_before_a_left_aligned_name(self, qapp: Any) -> None:
        rect = QRect(0, 0, 200, 30)
        align = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        plain = _render((200, 30), lambda p: p.drawText(rect, align, "Core  (2)"))
        lead = symbol_icon("glyph:star", QColor("#000000"), _DIVIDER_SYMBOL)
        assert lead is not None
        labelled = _render(
            (200, 30), lambda p: _draw_label(p, rect, align, lead, "Core  (2)")
        )
        name = _ink(plain)
        assert name is not None
        # The name moved right by exactly the symbol and the gap after it
        shift = _DIVIDER_SYMBOL + _DIVIDER_GAP
        moved = QRect(name.x() + shift, name.y(), name.width(), name.height())
        assert labelled.copy(moved) == plain.copy(name)
        # The symbol's own box has ink
        top = rect.center().y() - _DIVIDER_SYMBOL // 2
        assert _ink(labelled.copy(0, top, _DIVIDER_SYMBOL, _DIVIDER_SYMBOL)) is not None

    def test_symbol_and_name_stay_right_aligned_together(self, qapp: Any) -> None:
        rect = QRect(0, 0, 200, 30)
        align = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        plain = _ink(_render((200, 30), lambda p: p.drawText(rect, align, "Core  (2)")))
        lead = symbol_icon("glyph:star", QColor("#000000"), _DIVIDER_SYMBOL)
        assert lead is not None
        labelled = _ink(
            _render(
                (200, 30),
                lambda p: _draw_label(p, rect, align, lead, "Core  (2)"),
            )
        )
        assert plain is not None and labelled is not None
        assert labelled.right() == plain.right()
        assert labelled.left() < plain.left()

    @pytest.mark.parametrize("point_size", [8, 9, 11])
    def test_a_right_aligned_name_is_the_same_drawing_as_a_name_without_a_symbol(
        self, qapp: Any, point_size: int
    ) -> None:
        """Letter spacing makes a font's widths come out in fractions.
        The name is then placed by the same call that places a name
        without a symbol, and so lands on the same pixels."""
        rect = QRect(0, 0, 200, 30)
        align = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        font = QFont()
        font.setPointSize(point_size)
        font.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 101.0)
        lead = symbol_icon("glyph:star", QColor("#000000"), _DIVIDER_SYMBOL)
        assert lead is not None

        def drawn(leading: QIcon | None) -> QImage:
            return _render(
                (200, 30),
                lambda p: _draw_label(p, rect, align, leading, "Core  (2)"),
                font,
            )

        plain, labelled = drawn(None), drawn(lead)
        name = _ink(plain)
        assert name is not None
        # From the name's first inked column on, only the name is drawn
        strip = QRect(name.left() - 1, 0, 200 - name.left() + 1, 30)

        assert labelled.copy(strip) == plain.copy(strip)

    def test_symbol_and_name_are_centered_together(self, qapp: Any) -> None:
        rect = QRect(0, 0, 200, 30)
        align = Qt.AlignmentFlag.AlignCenter
        lead = symbol_icon("glyph:star", QColor("#000000"), _DIVIDER_SYMBOL)
        assert lead is not None
        labelled = _ink(
            _render(
                (200, 30),
                lambda p: _draw_label(p, rect, align, lead, "Core  (2)"),
            )
        )
        assert labelled is not None
        centre = (labelled.left() + labelled.right()) / 2
        assert abs(centre - rect.center().x()) <= 1


class TestChangingACategorySymbol:
    def _table(
        self, modern_table_factory: Any, qtbot: QtBot, **symbols: str
    ) -> ModernModsTable:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a"), "b": _mod("b"), "c": _mod("c")},
            categories={"categories": [_core()]},
            symbols=symbols or None,
        )
        qtbot.addWidget(table)
        return table

    def test_the_category_saves_its_symbol_and_its_members_take_it(
        self,
        modern_table_factory: Any,
        qtbot: QtBot,
        picker: dict[str, Any],
        saved: list[dict[str, Any]],
    ) -> None:
        table = self._table(modern_table_factory, qtbot)
        refresh = Mock()
        table.refresh = refresh  # type: ignore[method-assign]
        categories = table.categories
        picker["answer"] = "glyph:star"

        table._change_category_symbol("Core")

        assert categories["categories"][0]["symbol"] == "glyph:star"
        assert saved == [categories]
        assert _data(table, "a").mod_symbol == "glyph:star"
        assert _data(table, "b").mod_symbol == "glyph:star"
        assert _data(table, "c").mod_symbol is None
        refresh.assert_called_once()

    def test_a_member_with_a_symbol_of_its_own_keeps_it(
        self,
        modern_table_factory: Any,
        qtbot: QtBot,
        picker: dict[str, Any],
        saved: list[dict[str, Any]],
    ) -> None:
        table = self._table(modern_table_factory, qtbot, a="letter:M")

        table._change_category_symbol("Core")

        assert _data(table, "a").mod_symbol == "letter:M"
        assert _data(table, "a").mod_symbol_hand_picked is True
        assert _data(table, "b").mod_symbol == "letter:B"

    def test_choosing_no_symbol_takes_the_category_s_away(
        self,
        modern_table_factory: Any,
        qtbot: QtBot,
        picker: dict[str, Any],
        saved: list[dict[str, Any]],
    ) -> None:
        table = self._table(modern_table_factory, qtbot)
        # The members carry their category's symbol, as they do once the lists have been filled
        table._sweep_category_symbol("Core", "glyph:star")
        picker["answer"] = ""

        table._change_category_symbol("Core")

        assert "symbol" not in table.categories["categories"][0]
        assert _data(table, "a").mod_symbol is None
        assert _data(table, "b").mod_symbol is None

    def test_cancelling_the_picker_changes_nothing(
        self,
        modern_table_factory: Any,
        qtbot: QtBot,
        picker: dict[str, Any],
        saved: list[dict[str, Any]],
    ) -> None:
        table = self._table(modern_table_factory, qtbot)
        table._sweep_category_symbol("Core", "glyph:star")
        picker["answer"] = None

        table._change_category_symbol("Core")

        assert saved == []
        assert table.categories["categories"][0]["symbol"] == "glyph:star"
        assert _data(table, "a").mod_symbol == "glyph:star"

    def test_the_fallback_group_takes_no_symbol(
        self,
        modern_table_factory: Any,
        qtbot: QtBot,
        picker: dict[str, Any],
        saved: list[dict[str, Any]],
    ) -> None:
        table = self._table(modern_table_factory, qtbot)

        table._change_category_symbol("Uncategorized")
        table._change_category_symbol(None)

        assert picker["asked"] == 0
        assert saved == []


class TestMatchingSymbolsToCategories:
    def test_every_mod_takes_its_category_s_symbol_and_own_ones_are_released(
        self,
        modern_table_factory: Any,
        qtbot: QtBot,
        aux_writes: list[dict[str, str | None]],
    ) -> None:
        ui = {
            "name": "UI",
            "color": "#10b981",
            "symbol": "letter:B",
            "mods": ["example.c"],
        }
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a"), "b": _mod("b"), "c": _mod("c"), "d": _mod("d")},
            categories={"categories": [_core(), ui]},
            symbols={"a": "digit:1"},
        )
        qtbot.addWidget(table)

        table._match_symbols_to_categories()

        a = _data(table, "a")
        assert a.mod_symbol == "glyph:star"
        assert a.mod_symbol_hand_picked is False
        assert _data(table, "b").mod_symbol == "glyph:star"
        assert _data(table, "c").mod_symbol == "letter:B"
        # Outside every category: no symbol
        assert _data(table, "d").mod_symbol is None
        assert aux_writes == [{"a": None}]

    def test_a_category_without_a_symbol_leaves_its_members_plain(
        self,
        modern_table_factory: Any,
        qtbot: QtBot,
        aux_writes: list[dict[str, str | None]],
    ) -> None:
        plain = {"name": "Core", "color": "#ef4444", "mods": ["example.a"]}
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, categories={"categories": [plain]}
        )
        qtbot.addWidget(table)

        table._match_symbols_to_categories()

        assert _data(table, "a").mod_symbol is None
        assert aux_writes == []


class _HandMenu:
    """Stands in for a divider's menu: it remembers its actions and
    answers with the one named. Qt's own menu call cannot be stood in
    for, since a call on a menu reaches Qt's method whatever the class
    attribute says, so the table is handed this menu in its place."""

    def __init__(self, answer: str) -> None:
        self._answer = answer
        self.actions: list[QAction] = []

    def addAction(self, text: str) -> QAction:
        action = QAction(text)
        self.actions.append(action)
        return action

    def exec(self, _position: QPoint) -> QAction | None:
        return next(
            (action for action in self.actions if action.text() == self._answer), None
        )


class TestTheMenus:
    def _table_with_core(self, modern_table_factory: Any) -> ModernModsTable:
        return modern_table_factory(
            {"a": _mod("a")}, categories={"categories": [_core()]}
        )

    def _right_click_divider(
        self,
        table: ModernModsTable,
        name: str,
        answer: str,
        monkeypatch: pytest.MonkeyPatch,
    ) -> _HandMenu:
        table.show()
        table.tree.expandAll()
        table.tree.viewport().repaint()
        rect = table.tree.visualItemRect(_group(table, name))
        assert rect.isValid()
        menu = _HandMenu(answer)
        monkeypatch.setattr(module, "QMenu", lambda: menu)
        table._on_context_menu(rect.center())
        return menu

    def test_a_divider_s_menu_offers_the_symbol_actions_beside_the_color_ones(
        self, modern_table_factory: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        table = self._table_with_core(modern_table_factory)

        menu = self._right_click_divider(table, "Core", "", monkeypatch)

        assert [action.text() for action in menu.actions] == [
            "Add category divider",
            "Change category divider color",
            "Match colors to categories",
            "Change category symbol",
            "Match symbols to categories",
        ]

    def test_choosing_change_symbol_on_a_divider_runs_it_for_that_category(
        self, modern_table_factory: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        table = self._table_with_core(modern_table_factory)
        change = Mock()
        monkeypatch.setattr(table, "_change_category_symbol", change)

        self._right_click_divider(table, "Core", "Change category symbol", monkeypatch)

        change.assert_called_once_with("Core")

    def test_choosing_match_symbols_on_a_divider_runs_it(
        self, modern_table_factory: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        table = self._table_with_core(modern_table_factory)
        match = Mock()
        monkeypatch.setattr(table, "_match_symbols_to_categories", match)

        self._right_click_divider(
            table, "Core", "Match symbols to categories", monkeypatch
        )

        match.assert_called_once_with()

    def test_closing_a_divider_s_menu_runs_nothing(
        self, modern_table_factory: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        table = self._table_with_core(modern_table_factory)
        runs = Mock()
        monkeypatch.setattr(table, "_run_category_action", runs)

        self._right_click_divider(table, "Core", "nothing of that name", monkeypatch)

        runs.assert_not_called()

    def test_the_fallback_divider_rests_both_change_actions(
        self, modern_table_factory: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        table: ModernModsTable = modern_table_factory({"a": _mod("a")})

        menu = self._right_click_divider(table, "Uncategorized", "", monkeypatch)

        states = {action.text(): action.isEnabled() for action in menu.actions}
        assert states["Change category divider color"] is False
        assert states["Change category symbol"] is False
        assert states["Match symbols to categories"] is True
        assert states["Add category divider"] is True

    def test_a_mod_row_s_menu_offers_them_in_a_categories_menu(
        self, modern_table_factory: Any
    ) -> None:
        table = self._table_with_core(modern_table_factory)
        menu = QMenu()

        actions = table._append_center_actions(menu, "Core", ([], set()))

        added = menu.actions()
        assert added[0].isSeparator()
        assert added[1].text() == "Categories"
        categories_menu = added[1].menu()
        assert isinstance(categories_menu, QMenu)
        offered = categories_menu.actions()
        assert [action.text() for action in offered if action.text()] == [
            "Add mod to category",
            "Add category divider",
            "Change category divider color",
            "Match colors to categories",
            "Change category symbol",
            "Match symbols to categories",
        ]
        assert actions[offered[-2]] == ("symbol", "Core")
        assert actions[offered[-1]] == ("match_symbols", None)
        assign = offered[0].menu()
        assert isinstance(assign, QMenu)
        assert [action.text() for action in assign.actions()] == ["Core"]
        assert actions[assign.actions()[0]] == ("assign", "Core")

    def test_on_the_fallback_divider_the_categories_menu_rests_the_change_actions(
        self, modern_table_factory: Any
    ) -> None:
        table: ModernModsTable = modern_table_factory({"a": _mod("a")})
        menu = QMenu()

        table._append_center_actions(menu, "Uncategorized", ([], set()))

        categories_menu = menu.actions()[1].menu()
        assert isinstance(categories_menu, QMenu)
        states = {
            action.text(): action.isEnabled() for action in categories_menu.actions()
        }
        assert states["Change category divider color"] is False
        assert states["Change category symbol"] is False
        assert states["Match colors to categories"] is True

    def test_the_classic_actions_are_known_by_ids_that_no_language_changes(
        self,
    ) -> None:
        assert ContextAction.CHANGE_SYMBOL == "change_symbol"
        assert ContextAction.CHANGE_COLOR not in (
            ContextAction.CHANGE_SYMBOL,
            ContextAction.RESET_COLOR,
        )
        assert f"{DELETION_ACTION_PREFIX}delete_mod_completely".startswith(
            DELETION_ACTION_PREFIX
        )


def _shown_tree(qtbot: QtBot, table: ModernModsTable) -> tuple[Any, QImage]:
    """The table's tree shown and laid out, and a grab of its viewport."""
    table.resize(700, 500)
    table.show()
    qtbot.waitExposed(table.tree.viewport())
    tree = table.tree
    tree.expandAll()
    return tree, tree.viewport().grab().toImage()


def _block_pixel(qtbot: QtBot, table: ModernModsTable, name: str) -> QColor:
    """The color of a divider's block, at the row's right end where
    nothing is drawn over it."""
    tree, image = _shown_tree(qtbot, table)
    rect = tree.visualRect(tree.indexFromItem(_group(table, name), 0))
    assert rect.isValid()
    ratio = image.devicePixelRatio() or 1.0
    return image.pixelColor(
        round((tree.viewport().width() - 9) * ratio), round(rect.center().y() * ratio)
    )


def _default_cell(qtbot: QtBot, table: ModernModsTable, uuid: str) -> QImage:
    """The Default column's cell of one row, as it is painted."""
    tree, image = _shown_tree(qtbot, table)
    row = _rows(table)[uuid]
    rect = tree.visualRect(tree.indexFromItem(row, table._default_columns[0]))
    assert rect.isValid()
    ratio = image.devicePixelRatio() or 1.0
    return image.copy(
        round(rect.left() * ratio),
        round(rect.top() * ratio),
        round(rect.width() * ratio),
        round(rect.height() * ratio),
    )


def _symbol_inks(monkeypatch: pytest.MonkeyPatch) -> list[QColor | None]:
    """Collect the colors the divider painters ask for a symbol in."""
    asked: list[QColor | None] = []
    real = module.symbol_icon

    def spy(symbol: str, color: QColor | None = None, size: int = 20) -> QIcon | None:
        asked.append(color)
        return real(symbol, color, size)

    monkeypatch.setattr(module, "symbol_icon", spy)
    return asked


def _symbol_image(symbol: str, color: QColor) -> QImage:
    """A symbol as it is drawn in `color`."""
    icon = symbol_icon(symbol, color, 20)
    assert icon is not None
    return icon.pixmap(20, 20).toImage()


class TestTheDividerUnderAColorVisionDeficiency:
    def test_the_block_is_the_toned_down_color_shown_corrected(
        self, modern_table_factory: Any, qtbot: QtBot, seen_as: SeenAs
    ) -> None:
        """The divider keeps the color the category gave it. Its block is
        that color toned down, and the correction comes after the toning
        down, which keeps a color where the correction put it."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a"), "b": _mod("b")}, categories={"categories": [_core()]}
        )
        group = _group(table, "Core")
        assert group.data(COL_NAME, Qt.ItemDataRole.UserRole + 4) == CORE_COLOR
        toned = muted_category_color(CORE_COLOR)
        assert _block_pixel(qtbot, table, "Core").name() == toned.name()

        with seen_as(DEUTANOPIA):
            shown = _block_pixel(qtbot, table, "Core").name()
            expected = shown_color(toned).name()

        assert shown != toned.name()
        assert shown == expected
        assert (
            expected
            != muted_category_color(correct_color(CORE_COLOR, DEUTANOPIA)).name()
        )


class TestTheDividerUnderColoredSymbols:
    def test_the_block_goes_neutral_and_the_symbol_takes_the_color(
        self,
        modern_table_factory: Any,
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """The category's color moves off the block onto its symbol, and
        the overlay draws the symbol in it."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            categories={"categories": [_core()]},
            settings={"colored_symbols": True},
        )
        group = _group(table, "Core")
        assert group.data(COL_NAME, Qt.ItemDataRole.UserRole + 4) != CORE_COLOR
        assert group.data(COL_NAME, _ROLE_GROUP_INK) == CORE_COLOR
        asked = _symbol_inks(monkeypatch)

        block = _block_pixel(qtbot, table, "Core")

        assert CORE_COLOR in asked
        assert block.name() == muted_category_color(_neutral_block(CORE_COLOR)).name()

    def test_without_the_setting_the_symbol_takes_the_ink_of_the_block(
        self,
        modern_table_factory: Any,
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, categories={"categories": [_core()]}
        )
        assert _group(table, "Core").data(COL_NAME, _ROLE_GROUP_INK) is None
        asked = _symbol_inks(monkeypatch)

        assert (
            _block_pixel(qtbot, table, "Core").name()
            == muted_category_color(CORE_COLOR).name()
        )

        assert asked and CORE_COLOR not in asked

    @pytest.mark.parametrize(
        ("ink", "lighter"),
        [("#ffff00", False), ("#ef4444", False), ("#000080", True), ("#111111", True)],
        ids=["yellow", "red", "navy", "near black"],
    )
    def test_a_light_color_sits_on_the_dark_block_and_a_dark_one_on_the_light(
        self, ink: str, lighter: bool
    ) -> None:
        block = _neutral_block(QColor(ink))

        assert (block.lightness() > QColor("#5e6f88").lightness()) is lighter

    def test_a_neon_divider_draws_its_symbol_in_the_moved_color(
        self, qapp: Any
    ) -> None:
        delegate = module.ModernNameDelegate(
            None, SimpleNamespace(modern_ui_category_style="neon")
        )

        def drawn(ink: QColor | None) -> QImage:
            image = QImage(300, 40, QImage.Format.Format_ARGB32)
            image.fill(QColor("#3b82f6"))
            painter = QPainter(image)
            option = QStyleOptionViewItem()
            option.rect = QRect(24, 0, 270, 40)
            delegate._paint_neon_chip(
                painter, option, "Core", QColor("#3b82f6"), 2, "glyph:star", ink
            )
            painter.end()
            return image

        assert drawn(CORE_COLOR) != drawn(None)
        assert drawn(CORE_COLOR) != drawn(QColor("#00ff00"))


class TestTheCategoryColumnUnderTheSettings:
    def _foreground(
        self,
        modern_table_factory: Any,
        category: dict[str, Any] | None = None,
        **settings: Any,
    ) -> QBrush:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            categories={"categories": [category or _core()]},
            settings={"active_columns": ["Default", "Category"], **settings},
        )
        return _rows(table)["a"].foreground(table._slot_col_index["Category"])

    def test_the_category_s_name_is_written_in_its_color(
        self, modern_table_factory: Any
    ) -> None:
        assert self._foreground(modern_table_factory).color() == CORE_COLOR

    def test_the_color_is_shown_corrected(
        self, modern_table_factory: Any, seen_as: SeenAs
    ) -> None:
        with seen_as(DEUTANOPIA):
            shown = self._foreground(modern_table_factory).color()

        assert shown == correct_color(CORE_COLOR, DEUTANOPIA)

    @pytest.mark.parametrize(
        "settings",
        [{"sorting_method": "symbols"}, {"colored_symbols": True}],
        ids=["symbols only", "colored symbols"],
    )
    def test_the_color_leaves_the_name_when_symbols_carry_it(
        self, modern_table_factory: Any, settings: dict[str, Any]
    ) -> None:
        """A brush that was never set is the name's own color again."""
        assert self._foreground(modern_table_factory, **settings).style() == (
            Qt.BrushStyle.NoBrush
        )

    def test_a_category_without_a_symbol_keeps_its_color(
        self, modern_table_factory: Any
    ) -> None:
        bare = {"name": "Core", "color": "#ef4444", "mods": ["example.a"]}

        shown = self._foreground(modern_table_factory, bare, colored_symbols=True)

        assert shown.color() == CORE_COLOR


class TestTheRowIconUnderColoredSymbols:
    RED = QColor("#ff0000")

    def _row(self, modern_table_factory: Any, **settings: Any) -> Any:
        """The row of a mod with a symbol and a color of its own."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, symbols={"a": "glyph:circle"}, settings=settings
        )
        data = _data(table, "a")
        data.mod_color = self.RED
        row = _rows(table)["a"]
        table._apply_type_indicators(row, "a", _mod("a"), data)
        return row

    def test_the_symbol_takes_the_mod_s_color(self, modern_table_factory: Any) -> None:
        row = self._row(modern_table_factory, colored_symbols=True)

        image = row.icon(COL_NAME).pixmap(20, 20).toImage()
        assert image == _symbol_image("glyph:circle", self.RED)

    def test_without_it_the_symbol_keeps_the_color_of_the_name(
        self, modern_table_factory: Any
    ) -> None:
        """The center table never writes a mod's color on its name."""
        row = self._row(modern_table_factory)

        image = row.icon(COL_NAME).pixmap(20, 20).toImage()
        assert image == _symbol_image("glyph:circle", QColor(current_palette().text))

    def test_the_symbol_takes_the_color_shown_corrected(
        self, modern_table_factory: Any, seen_as: SeenAs
    ) -> None:
        with seen_as(DEUTANOPIA):
            row = self._row(modern_table_factory, colored_symbols=True)
            expected = _symbol_image(
                "glyph:circle", correct_color(self.RED, DEUTANOPIA)
            )

        assert row.icon(COL_NAME).pixmap(20, 20).toImage() == expected

    def test_with_symbols_hidden_the_row_leads_with_no_symbol(
        self, modern_table_factory: Any
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            symbols={"a": "glyph:circle"},
            settings={"sorting_method": "colors", "colored_symbols": True},
        )

        assert _rows(table)["a"].icon(COL_NAME).isNull()

    def test_a_gradient_s_color_leaves_the_symbol_in_the_plain_color_beside_it(
        self, modern_table_factory: Any
    ) -> None:
        """The double gradient's color paints a background and nothing of
        its own, so a symbol drawn in it would be invisible; it takes the
        plain color the tint pass keeps beside it."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            symbols={"a": "glyph:circle"},
            settings={"colored_symbols": True},
        )
        data = _data(table, "a")
        data.mod_color = GradientColor(GRADIENT)
        data.mod_color_plain = self.RED

        assert table._symbol_color(data, "a") == self.RED

    def test_a_drawable_color_is_kept_though_a_plain_one_sits_beside_it(
        self, modern_table_factory: Any
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            symbols={"a": "glyph:circle"},
            settings={"colored_symbols": True},
        )
        data = _data(table, "a")
        data.mod_color = QColor("#00ff00")
        data.mod_color_plain = self.RED

        assert table._symbol_color(data, "a") == QColor("#00ff00")


class TestTheStatusIconsUnderAColorVisionDeficiency:
    def test_the_type_icons_are_shown_corrected(
        self,
        modern_table_factory: Any,
        qtbot: QtBot,
        status_icons: QIcon,
        seen_as: SeenAs,
    ) -> None:
        mod = SimpleNamespace(
            name="A",
            package_id="example.a",
            mod_version="1.0.0",
            mod_type=ModType.LOCAL,
        )
        table: ModernModsTable = modern_table_factory({"a": mod})
        local = ModListIcons.local_icon()
        raw = local.pixmap(20, 20).toImage()

        with seen_as(DEUTANOPIA):
            icons, _tooltips = table._type_indicators("a", mod)
            expected = shown_icon(local).pixmap(20, 20).toImage()

        image = icons[0].pixmap(20, 20).toImage()
        assert image != raw
        assert image == expected

    def test_the_row_s_warning_pair_is_shown_corrected(
        self, modern_table_factory: Any, status_icons: QIcon, seen_as: SeenAs
    ) -> None:
        table: ModernModsTable = modern_table_factory({"a": _mod("a")})
        row = _rows(table)["a"]
        data = _data(table, "a")
        data.warnings = "out of date"
        column = table._default_columns[0]

        with seen_as(DEUTANOPIA):
            table._apply_status_icons(row, data)
            expected = module.ModernModsTable._combine_icons(
                [shown_icon(ModListIcons.warning_icon())]
            )

        image = row.icon(column).pixmap(40, 20).toImage()
        assert image == expected.pixmap(40, 20).toImage()

    def test_the_default_column_s_painted_indicators_follow_the_correction(
        self,
        modern_table_factory: Any,
        qtbot: QtBot,
        status_icons: QIcon,
        seen_as: SeenAs,
    ) -> None:
        """The Default column paints its indicators itself."""
        table: ModernModsTable = modern_table_factory({"a": _mod("a")})
        data = _data(table, "a")
        data.errors = "broken"
        data.is_recently_updated = True
        data.updated_timestamp = "2026-01-01T00:00:00"
        plain = _default_cell(qtbot, table, "a")

        with seen_as(DEUTANOPIA):
            shown = _default_cell(qtbot, table, "a")

        assert shown != plain
