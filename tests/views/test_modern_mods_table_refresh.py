"""Tests for the Modern table's refresh and warning-click paths.

A metadata refresh drops the folder-size request and result caches the
moment it starts, so a rescan re-requests every visible folder size and
both the displayed size and size sorting recover without a restart. A
click on a Default column's warning slot reads the row's metadata role,
where a bare path string once sat and made the click crash, and toggles
the warning through the owning list.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QModelIndex
from pytestqt.qtbot import QtBot

from app.views.modern.modern_mods_table import (
    _ROLE_METADATA,
    COL_NAME,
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
