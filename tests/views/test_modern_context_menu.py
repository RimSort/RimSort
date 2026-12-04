"""Tests for the Modern table's context menu.

The center shows the clicked row's list's own menu, without its divider
entry and with the category actions in a submenu, and nothing on Qt or on
the lists is patched while the menu is open. A chosen classic action is
asked for once over the whole center selection and run on each list's
part of it.
"""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QAbstractItemView,
    QColorDialog,
    QListWidget,
    QListWidgetItem,
    QMenu,
)

from app.models.metadata.metadata_structure import AboutXmlMod, CaseInsensitiveStr
from app.utils.custom_list_widget_item import CustomListWidgetItem
from app.views.modern import modern_mods_table as module
from app.views.modern.modern_mods_table import COL_NAME, ModernModsTable
from app.views.mods_panel import (
    DELETION_ACTION_PREFIX,
    ContextAction,
    ModListWidget,
    TagEditDialog,
)

CORE = {"name": "Core", "color": "#3b82f6", "mods": []}

# What the old menu patched while it was open
QT_MEMBERS = (
    (QMenu, "exec"),
    (QMenu, "exec_"),
    (QColorDialog, "getColor"),
    (TagEditDialog, "exec"),
    (TagEditDialog, "selected_tags"),
    (ModListWidget, "toggle_warning"),
    (ModListWidget, "itemAt"),
    (ModListWidget, "get_common_selected_tags"),
)


def _mod(uuid: str) -> AboutXmlMod:
    return AboutXmlMod(
        name=uuid.upper(),
        _mod_path=Path(f"/mods/{uuid}"),
        package_id=CaseInsensitiveStr(f"example.{uuid}"),
    )


class _HandMenu(QMenu):
    """A menu that shows nothing and answers with the action named."""

    def __init__(self, answer: str) -> None:
        super().__init__()
        self.answer = answer

    def exec(  # type: ignore[override]
        self, *args: object, at: QAction | None = None
    ) -> QAction | None:
        return self._named(self)

    def _named(self, menu: QMenu) -> QAction | None:
        for action in menu.actions():
            # An empty answer closes the menu; a separator has that text too
            if self.answer and action.text() == self.answer:
                return action
            submenu = action.menu()
            if isinstance(submenu, QMenu):
                found = self._named(submenu)
                if found is not None:
                    return found
        return None


def _classic_menu(
    answer: str, divider_label: str = "Add divider here"
) -> tuple[_HandMenu, dict[QAction, str]]:
    """What a list hands the center: its menu and the id of each action."""
    menu = _HandMenu(answer)
    ids = {
        menu.addAction("Change mod color"): ContextAction.CHANGE_COLOR,
        menu.addAction("Toggle warning(s)"): ContextAction.TOGGLE_WARNING,
        menu.addAction("Delete mod completely"): (
            f"{DELETION_ACTION_PREFIX}delete_mod_completely"
        ),
        menu.addAction(divider_label): ContextAction.ADD_DIVIDER,
    }
    return menu, ids


def _shell(
    name: str, holder: QListWidget, controller: SimpleNamespace
) -> tuple[ModListWidget, dict[str, CustomListWidgetItem]]:
    """A real list of the panel's class holding the given widget's rows on
    items of the panel's own item class, built without the panel around it.
    The items are given back by uuid, so a table's rows can point at them."""
    shell = ModListWidget.__new__(ModListWidget)
    QListWidget.__init__(shell)
    shell.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
    shell.list_type = name
    cast(Any, shell).metadata_controller = controller
    items: dict[str, CustomListWidgetItem] = {}
    while holder.count():
        old = holder.takeItem(0)
        item = CustomListWidgetItem()
        item.setData(Qt.ItemDataRole.UserRole, _data(old), avoid_emit=True)
        shell.addItem(item)
        items[str(_data(old).path)] = item
    return shell, items


def _data(item: QListWidgetItem | None) -> Any:
    assert item is not None
    return item.data(Qt.ItemDataRole.UserRole)


@pytest.fixture()
def laid_out(
    request: pytest.FixtureRequest,
    modern_table_factory: Any,
    monkeypatch: pytest.MonkeyPatch,
) -> dict[str, Any]:
    """A Modern table over two real lists: the mod "a" is active and the
    mod "b" is not. Each list's menu methods are stands-in that remember
    what they were asked. A test may name the slot columns through the
    fixture's parameter."""
    columns = getattr(request, "param", None)
    table: ModernModsTable = modern_table_factory(
        {"a": _mod("a"), "b": _mod("b")},
        list_type="Active",
        settings={"active_columns": columns} if columns else None,
        categories={"categories": [dict(CORE)]},
        symbols={"a": "letter:A", "b": "letter:B"},
    )
    mods_panel = cast(Any, table.mods_panel)
    # The factory's lists keep their rows in a plain widget of their own
    holders = {
        name: held.widget
        for name, held in (
            ("Active", mods_panel.active_mods_list),
            ("Inactive", mods_panel.inactive_mods_list),
        )
    }
    # The factory puts every mod in one list; "b" moves to the other
    holders["Inactive"].addItem(holders["Active"].takeItem(1))
    controller: Any = SimpleNamespace(
        get_mod={"a": _mod("a"), "b": _mod("b")}.get, steam_db=None
    )
    active, of_active = _shell("Active", holders["Active"], controller)
    inactive, of_inactive = _shell("Inactive", holders["Inactive"], controller)
    mods_panel.active_mods_list = active
    mods_panel.inactive_mods_list = inactive
    mods_panel.metadata_controller = controller
    for uuid, item in {**of_active, **of_inactive}.items():
        table._uuid_rows[uuid].setData(COL_NAME, Qt.ItemDataRole.UserRole + 1, item)
    for shell in (active, inactive):
        shell.toggle_warning = Mock()  # type: ignore[method-assign]
        shell.build_context_menu = Mock()  # type: ignore[method-assign]
        shell.ask_context_action = Mock()  # type: ignore[method-assign]
        shell.run_context_action = Mock(return_value=True)  # type: ignore[method-assign]
    saved: list[dict[str, Any]] = []

    def _save(_path: object, data: dict[str, Any]) -> bool:
        saved.append(data)
        return True

    monkeypatch.setattr(module, "save_categories", _save)
    table.show()
    table.tree.expandAll()
    table.tree.viewport().repaint()
    return {
        "table": table,
        "active": active,
        "inactive": inactive,
        "a": active.item(0),
        "b": inactive.item(0),
        "saved": saved,
    }


def _right_click(laid: dict[str, Any], label: str, on: str, *also: str) -> _HandMenu:
    """Select the named rows, right-click the first, and choose `label` in
    the menu the lists hand the center."""
    table: ModernModsTable = laid["table"]
    menu, ids = _classic_menu(label)
    laid["active"].build_context_menu.return_value = (menu, ids)
    table.tree.clearSelection()
    for uuid in (on, *also):
        table._uuid_rows[uuid].setSelected(True)
    rect = table.tree.visualItemRect(table._uuid_rows[on])
    assert rect.isValid()
    table._on_context_menu(rect.center())
    return menu


def _nothing_ran(laid: dict[str, Any]) -> None:
    laid["active"].ask_context_action.assert_not_called()
    laid["active"].run_context_action.assert_not_called()
    laid["inactive"].run_context_action.assert_not_called()
    assert laid["saved"] == []


class TestTheMenu:
    def test_the_menu_is_the_clicked_row_s_list_s_own_without_the_divider_entry(
        self, laid_out: dict[str, Any]
    ) -> None:
        menu = _right_click(laid_out, "", "a")

        offered = [action.text() for action in menu.actions()]
        assert "Add divider here" not in offered
        assert "Change mod color" in offered
        assert offered[-1] == "Categories"
        laid_out["active"].build_context_menu.assert_called_once_with([laid_out["a"]])
        _nothing_ran(laid_out)

    def test_the_divider_entry_is_taken_out_whatever_its_label_says(
        self, laid_out: dict[str, Any]
    ) -> None:
        menu, ids = _classic_menu("", divider_label="«Ajouter un séparateur ici»")
        laid_out["active"].build_context_menu.return_value = (menu, ids)
        table: ModernModsTable = laid_out["table"]
        table.tree.clearSelection()
        table._uuid_rows["a"].setSelected(True)
        rect = table.tree.visualItemRect(table._uuid_rows["a"])
        assert rect.isValid()

        table._on_context_menu(rect.center())

        assert [action.text() for action in menu.actions()] == [
            "Change mod color",
            "Toggle warning(s)",
            "Delete mod completely",
            "",
            "Categories",
        ]
        _nothing_ran(laid_out)

    def test_the_lists_selections_mirror_the_center_s_before_the_menu_is_built(
        self, laid_out: dict[str, Any]
    ) -> None:
        seen: dict[str, list[str]] = {}
        menu, ids = _classic_menu("")

        def build(items: list[QListWidgetItem]) -> tuple[QMenu, dict[QAction, str]]:
            seen["active"] = [
                _data(item).path for item in laid_out["active"].selectedItems()
            ]
            seen["inactive"] = [
                _data(item).path for item in laid_out["inactive"].selectedItems()
            ]
            return menu, ids

        laid_out["active"].build_context_menu.side_effect = build

        _right_click(laid_out, "", "a", "b")

        assert seen == {"active": ["a"], "inactive": ["b"]}

    def test_nothing_on_qt_is_patched_while_the_menu_is_open(
        self, laid_out: dict[str, Any]
    ) -> None:
        before = [repr(getattr(owner, name)) for owner, name in QT_MEMBERS]

        _right_click(laid_out, "", "a", "b")

        assert [repr(getattr(owner, name)) for owner, name in QT_MEMBERS] == before

    def test_a_classic_action_is_asked_once_over_the_whole_selection(
        self, laid_out: dict[str, Any]
    ) -> None:
        active: Any = laid_out["active"]
        inactive: Any = laid_out["inactive"]
        active.ask_context_action.return_value = "#ff0000"

        _right_click(laid_out, "Change mod color", "a", "b")

        active.ask_context_action.assert_called_once_with(
            ContextAction.CHANGE_COLOR, [laid_out["a"], laid_out["b"]]
        )
        active.run_context_action.assert_called_once_with(
            ContextAction.CHANGE_COLOR, [laid_out["a"]], "#ff0000"
        )
        inactive.run_context_action.assert_called_once_with(
            ContextAction.CHANGE_COLOR, [laid_out["b"]], "#ff0000"
        )

    def test_the_toggle_flips_the_same_way_over_both_lists(
        self, laid_out: dict[str, Any], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # The real plan and runner, with only the lists' own toggle standing in for the database
        for shell in (laid_out["active"], laid_out["inactive"]):
            monkeypatch.delattr(shell, "ask_context_action")
            monkeypatch.delattr(shell, "run_context_action")
        _data(laid_out["a"]).warning_toggled = True
        _data(laid_out["b"]).warning_toggled = False

        _right_click(laid_out, "Toggle warning(s)", "a", "b")

        # "a" has its warning off and "b" does not: the plan turns "b" off
        laid_out["active"].toggle_warning.assert_not_called()
        laid_out["inactive"].toggle_warning.assert_called_once_with("example.b", "b")

    def test_a_deletion_runs_on_the_other_list_s_part_the_same_way(
        self, laid_out: dict[str, Any]
    ) -> None:
        _right_click(laid_out, "Delete mod completely", "a", "b")

        laid_out["active"].run_context_action.assert_not_called()
        laid_out["active"].ask_context_action.assert_not_called()
        laid_out["inactive"].run_context_action.assert_called_once_with(
            f"{DELETION_ACTION_PREFIX}delete_mod_completely", [laid_out["b"]]
        )

    def test_a_mod_row_s_category_action_moves_every_selected_mod(
        self, laid_out: dict[str, Any]
    ) -> None:
        _right_click(laid_out, "Core", "a", "b")

        assert laid_out["saved"][-1]["categories"][0]["mods"] == [
            "example.a",
            "example.b",
        ]
        laid_out["active"].ask_context_action.assert_not_called()

    def test_closing_the_menu_runs_nothing(self, laid_out: dict[str, Any]) -> None:
        _right_click(laid_out, "nothing of that name", "a", "b")

        _nothing_ran(laid_out)


def _issues_menu(menu: QMenu) -> QMenu:
    entry = next(
        action for action in menu.actions() if action.text() == "Ignore an issue"
    )
    issues = entry.menu()
    assert isinstance(issues, QMenu)
    return issues


class TestIgnoringOneIssue:
    def test_the_menu_offers_the_clicked_mod_s_issues_to_ignore_alone(
        self, laid_out: dict[str, Any]
    ) -> None:
        """Beside the toggle of all a mod's issues, the menu offers each
        issue the clicked mod carries; one chosen is ignored on that mod
        alone, through the list that owns the row."""
        _data(laid_out["a"]).issues = {"version", "load_order"}
        _data(laid_out["a"]).ignored_issues = set()
        laid_out["active"].ignore_issue = Mock()

        menu = _right_click(laid_out, "", "a")

        offered = [action.text() for action in _issues_menu(menu).actions()]
        assert offered == ["Version mismatch", "Load order"]
        assert "Toggle warning(s)" in [action.text() for action in menu.actions()]
        laid_out["active"].ignore_issue.assert_not_called()

        _right_click(laid_out, "Load order", "a")

        laid_out["active"].ignore_issue.assert_called_once_with("a", "load_order", True)

    def test_an_ignored_issue_is_marked_and_choosing_it_stops_the_ignoring(
        self, laid_out: dict[str, Any]
    ) -> None:
        _data(laid_out["a"]).issues = {"version"}
        _data(laid_out["a"]).ignored_issues = {"version"}
        laid_out["active"].ignore_issue = Mock()

        menu = _right_click(laid_out, "", "a")
        marked = next(
            action
            for action in _issues_menu(menu).actions()
            if action.text() == "Version mismatch"
        )
        assert marked.isChecked()
        _right_click(laid_out, "Version mismatch", "a")

        laid_out["active"].ignore_issue.assert_called_once_with("a", "version", False)

    def test_a_mod_without_issues_is_offered_no_entry(
        self, laid_out: dict[str, Any]
    ) -> None:
        _data(laid_out["a"]).issues = set()

        menu = _right_click(laid_out, "", "a")

        assert "Ignore an issue" not in [action.text() for action in menu.actions()]

    def test_every_selected_mod_s_issues_are_offered_and_set_on_each(
        self, laid_out: dict[str, Any]
    ) -> None:
        _data(laid_out["a"]).issues = {"version"}
        _data(laid_out["b"]).issues = {"load_order"}
        for list_widget in (laid_out["active"], laid_out["inactive"]):
            list_widget.ignore_issue = Mock()

        menu = _right_click(laid_out, "", "a", "b")

        offered = [action.text() for action in _issues_menu(menu).actions()]
        assert offered == ["Version mismatch", "Load order"]

        _right_click(laid_out, "Load order", "a", "b")

        laid_out["active"].ignore_issue.assert_called_once_with("a", "load_order", True)
        laid_out["inactive"].ignore_issue.assert_called_once_with(
            "b", "load_order", True
        )

    @pytest.mark.parametrize("laid_out", [["Default", "Game Version"]], indirect=True)
    def test_a_click_on_the_game_version_column_offers_the_version_issue_alone(
        self, laid_out: dict[str, Any]
    ) -> None:
        """The column clicked names the issue: the Game Version column
        holds the version warning, so only that one is offered there."""
        table: ModernModsTable = laid_out["table"]
        _data(laid_out["a"]).issues = {"version", "load_order"}
        laid_out["active"].ignore_issue = Mock()
        menu, ids = _classic_menu("")
        laid_out["active"].build_context_menu.return_value = (menu, ids)
        table.tree.clearSelection()
        table._uuid_rows["a"].setSelected(True)
        column = table._slot_col_index["Game Version"]
        header = table.tree.header()
        rect = table.tree.visualItemRect(table._uuid_rows["a"])
        point = QPoint(header.sectionViewportPosition(column) + 8, rect.center().y())

        table._on_context_menu(point)

        offered = [action.text() for action in _issues_menu(menu).actions()]
        assert offered == ["Version mismatch"]
