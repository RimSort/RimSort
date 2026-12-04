"""Tests for the Modern table's refresh, columns and warning-click paths.

A metadata refresh drops the folder-size request and result caches the
moment it starts, so a rescan re-requests every visible folder size and
both the displayed size and size sorting recover without a restart. A
click on a Default column's warning slot reads the row's metadata role,
where a bare path string once sat and made the click crash, and toggles
the warning through the owning list.

A rebuild of the rows brings the view back to the row it showed and keeps
the selected rows selected, as a sort of a column does; a slot that moves
to another column leaves neither its delegate nor its tooltip behind.
"""

from __future__ import annotations

import copy
from collections.abc import Callable
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QModelIndex, QPoint, Qt
from PySide6.QtWidgets import QAbstractItemView, QListWidgetItem
from pytestqt.qtbot import QtBot

from app.views.modern.modern_mods_table import (
    _ROLE_METADATA,
    COL_NAME,
    CenteredIconDelegate,
    ModernModsTable,
)


def _mod(uuid: str) -> SimpleNamespace:
    return SimpleNamespace(
        name=uuid.title(),
        package_id=f"example.{uuid}",
        mod_version="1.0.0",
    )


@pytest.fixture
def table(modern_table_factory: Any, qtbot: QtBot) -> ModernModsTable:
    built: ModernModsTable = modern_table_factory({"a": _mod("a")})
    return built


class TestFolderSizeCachesClearOnRefresh:
    def test_refresh_start_clears_the_result_cache(
        self, table: ModernModsTable
    ) -> None:
        table._folder_sizes["a"] = 642
        table._on_metadata_refresh_starting()
        assert table._folder_sizes == {}

    def test_refresh_start_clears_the_request_cache(
        self, table: ModernModsTable
    ) -> None:
        """A uuid whose size was already requested may be requested
        again: the request guard reads this set."""
        table._folder_size_requested.add("a")
        table._on_metadata_refresh_starting()
        assert table._folder_size_requested == set()


class TestWarningClickReadsTheRow:
    def test_the_click_toggles_through_the_owning_list(
        self,
        table: ModernModsTable,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        inactive = table.mods_panel.inactive_mods_list
        recorder = Mock()
        monkeypatch.setattr(inactive, "toggle_warning", recorder)
        active = table.mods_panel.active_mods_list
        active_recorder = Mock()
        monkeypatch.setattr(active, "toggle_warning", active_recorder)

        tree = table.tree
        index = QModelIndex()
        for top in range(tree.topLevelItemCount()):
            group = tree.topLevelItem(top)
            # The metadata is stamped on the Name column's index
            child = group.child(0) if group is not None else None
            if child is not None:
                index = tree.indexFromItem(child, COL_NAME)
                break
        assert index.data(_ROLE_METADATA) is not None

        table._on_default_warning_clicked(index)

        recorder.assert_called_once_with("example.a", "a")
        active_recorder.assert_not_called()
        table.schedule_refresh()

    def test_an_index_without_metadata_is_ignored(
        self,
        table: ModernModsTable,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        inactive = table.mods_panel.inactive_mods_list
        recorder = Mock()
        monkeypatch.setattr(inactive, "toggle_warning", recorder)

        table._on_default_warning_clicked(QModelIndex())

        recorder.assert_not_called()


class TestTheSlotColumns:
    def test_a_slot_that_moved_leaves_neither_delegate_nor_tooltip_behind(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        """The Default slot's icon delegate and header tooltip belong to
        the column that holds Default now, not to the column that held it
        before the slots changed."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, settings={"active_columns": ["Default", "Category"]}
        )
        tree = table.tree
        assert isinstance(tree.itemDelegateForColumn(2), CenteredIconDelegate)
        assert tree.headerItem().toolTip(2)

        table.settings.active_columns = ["Category", "Default"]
        table.refresh()

        assert [tree.headerItem().text(column) for column in (2, 3)] == [
            "Category",
            "Alerts",
        ]
        assert not isinstance(tree.itemDelegateForColumn(2), CenteredIconDelegate)
        assert tree.headerItem().toolTip(2) == ""
        assert isinstance(tree.itemDelegateForColumn(3), CenteredIconDelegate)
        assert tree.headerItem().toolTip(3)


def _shown_table(
    modern_table_factory: Callable[..., ModernModsTable], qtbot: QtBot, count: int
) -> ModernModsTable:
    """A table over `count` mods in one group, shown in a window short
    enough to scroll."""
    table: ModernModsTable = modern_table_factory(
        {f"m{number:02d}": _mod(f"m{number:02d}") for number in range(count)}
    )
    table.resize(640, 260)
    table.show()
    qtbot.waitUntil(lambda: table.tree.viewport().height() > 0)
    return table


def _top_row(table: ModernModsTable) -> tuple[str, int]:
    """The row at the top of the viewport, by the uuid a mod row carries or
    by its name for a group row, and how far its top edge sits below the
    viewport's."""
    tree = table.tree
    item = tree.itemFromIndex(tree.indexAt(QPoint(0, 0)))
    assert item is not None
    if item.data(COL_NAME, Qt.ItemDataRole.UserRole) == "group":
        key = str(item.data(COL_NAME, Qt.ItemDataRole.UserRole + 1))
    else:
        key = str(item.data(COL_NAME, Qt.ItemDataRole.UserRole))
    return key, tree.visualItemRect(item).top()


def _selected(table: ModernModsTable) -> list[str]:
    return sorted(uuid for _row, uuid, _source in table._selected_center_rows())


def _order(table: ModernModsTable) -> list[str]:
    group = table.tree.topLevelItem(0)
    assert group is not None
    uuids: list[str] = []
    for index in range(group.childCount()):
        child = group.child(index)
        assert child is not None
        uuids.append(str(child.data(COL_NAME, Qt.ItemDataRole.UserRole)))
    return uuids


class TestTheViewKeepsItsPlace:
    def test_the_view_stays_on_the_row_it_showed_when_rows_are_added_above(
        self, modern_table_factory: Callable[..., ModernModsTable], qtbot: QtBot
    ) -> None:
        """The tree scrolls by whole rows, so the row at the top of the
        viewport is the view's place. Mods that sort in above it would move
        that row down; the view stays on it."""
        table = _shown_table(modern_table_factory, qtbot, 60)
        tree = table.tree
        tree.scrollToItem(
            table._uuid_rows["m30"], QAbstractItemView.ScrollHint.PositionAtTop
        )
        before = _top_row(table)
        assert before[0] == "m30"
        holder = cast(Any, table.mods_panel.inactive_mods_list)
        for uuid in ("a0", "a1"):
            row = QListWidgetItem("Inactive")
            data = copy.copy(holder.widget.item(0).data(Qt.ItemDataRole.UserRole))
            data.path = uuid
            row.setData(Qt.ItemDataRole.UserRole, data)
            holder.addItem(row)

        table.refresh()

        assert _order(table)[:3] == ["a0", "a1", "m00"]
        assert _top_row(table) == before

    def test_the_view_is_brought_back_to_the_row_the_anchor_names(
        self, modern_table_factory: Callable[..., ModernModsTable], qtbot: QtBot
    ) -> None:
        table = _shown_table(modern_table_factory, qtbot, 60)
        tree = table.tree
        at_top = table._view_anchor()
        assert at_top[0] == ("group", "Uncategorized") and at_top[2] == 0
        tree.scrollToItem(
            table._uuid_rows["m30"], QAbstractItemView.ScrollHint.PositionAtTop
        )
        anchor = table._view_anchor()
        assert anchor[:2] == (("mod", "m30"), 0) and anchor[2] > 0
        tree.scrollToTop()
        assert _top_row(table)[0] == "Uncategorized"

        table._restore_view(anchor[0], anchor[1], anchor[2], table._current_groups)

        assert _top_row(table) == ("m30", 0)

    def test_a_row_that_is_gone_leaves_the_scrollbar_where_it_was(
        self, modern_table_factory: Callable[..., ModernModsTable], qtbot: QtBot
    ) -> None:
        table = _shown_table(modern_table_factory, qtbot, 60)
        tree = table.tree

        table._restore_view(("mod", "deleted"), 0, 12, table._current_groups)

        assert tree.verticalScrollBar().value() == 12


class TestTheSelectionSurvives:
    def test_a_rebuild_keeps_the_rows_selected(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a"), "b": _mod("b"), "c": _mod("c")}
        )
        for uuid in ("a", "c"):
            table._uuid_rows[uuid].setSelected(True)

        table.refresh()

        assert _selected(table) == ["a", "c"]

    def test_a_sort_of_a_column_keeps_the_rows_selected(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {uuid: _mod(uuid) for uuid in ("a", "b", "c", "d")}
        )
        for uuid in ("b", "d"):
            table._uuid_rows[uuid].setSelected(True)
        assert _order(table) == ["a", "b", "c", "d"]

        table._on_header_clicked(4)
        table._on_header_clicked(4)

        assert _order(table) == ["d", "c", "b", "a"]
        assert _selected(table) == ["b", "d"]
