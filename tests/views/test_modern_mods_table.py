"""Tests for the Modern mods table's module-level helpers and rows.

Covers the source/type filter matching (the popup must honor the same
rules as the classic lists), the live-source-item guard that keeps
paint and interaction paths away from deleted list items, the checkbox
that moves a whole selection at once, and the stack of icons beside a
name, drawn at the screen's density and never squeezed.
"""

from __future__ import annotations

from collections.abc import Callable
from types import SimpleNamespace
from typing import Any, cast

import pytest
from PySide6.QtCore import QRect, QSize, QSizeF, Qt
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QTreeWidget

from app.models.filter_state import FilterState
from app.models.metadata.metadata_structure import ModType
from app.views.modern.modern_mods_table import (
    COL_CHECK,
    COL_NAME,
    CheckOutlineDelegate,
    ModernModsTable,
    _live_source_item,
    _source_filter_fails,
    _type_filter_fails,
    check_ink,
)
from app.views.mods_panel import ModListIcons
from tests.views.conftest import ring_of


class _FakeMod:
    """The two attributes the filter helpers read from a mod."""

    def __init__(self, mod_type: ModType, c_sharp: bool = False) -> None:
        self.mod_type = mod_type
        self.c_sharp_mod = c_sharp


class TestSourceFilter:
    """Git and SteamCMD mods must be reachable through their own source
    keys, not only through local."""

    def test_steamcmd_only_selection_shows_steamcmd_mod(self) -> None:
        state = FilterState(sources={"steamcmd"})
        assert _source_filter_fails(_FakeMod(ModType.STEAM_CMD), state) is False

    def test_git_only_selection_shows_git_mod(self) -> None:
        state = FilterState(sources={"git_repo"})
        assert _source_filter_fails(_FakeMod(ModType.GIT), state) is False

    def test_local_selection_still_includes_git_and_steamcmd(self) -> None:
        state = FilterState(sources={"local"})
        assert _source_filter_fails(_FakeMod(ModType.GIT), state) is False
        assert _source_filter_fails(_FakeMod(ModType.STEAM_CMD), state) is False

    def test_local_selection_hides_workshop_mod(self) -> None:
        state = FilterState(sources={"local"})
        assert _source_filter_fails(_FakeMod(ModType.STEAM_WORKSHOP), state) is True

    def test_steamcmd_selection_hides_plain_local_mod(self) -> None:
        state = FilterState(sources={"steamcmd"})
        assert _source_filter_fails(_FakeMod(ModType.LOCAL), state) is True

    def test_all_sources_show_everything(self) -> None:
        state = FilterState()
        assert _source_filter_fails(_FakeMod(ModType.LUDEON), state) is False


class TestTypeFilter:
    """The popup's C# Mods / XML-only constraint hides the other kind."""

    def test_csharp_selection_hides_xml_mod(self) -> None:
        state = FilterState(mod_type="csharp")
        assert _type_filter_fails(_FakeMod(ModType.LOCAL, c_sharp=False), state) is True

    def test_csharp_selection_shows_csharp_mod(self) -> None:
        state = FilterState(mod_type="csharp")
        assert _type_filter_fails(_FakeMod(ModType.LOCAL, c_sharp=True), state) is False

    def test_xml_selection_hides_csharp_mod(self) -> None:
        state = FilterState(mod_type="xml")
        assert _type_filter_fails(_FakeMod(ModType.LOCAL, c_sharp=True), state) is True

    def test_xml_selection_shows_xml_mod(self) -> None:
        state = FilterState(mod_type="xml")
        assert (
            _type_filter_fails(_FakeMod(ModType.LOCAL, c_sharp=False), state) is False
        )

    def test_all_shows_every_mod(self) -> None:
        state = FilterState(mod_type="all")
        assert _type_filter_fails(_FakeMod(ModType.LOCAL, c_sharp=True), state) is False


class TestLiveSourceItem:
    """Rows keep source-item references across list rebuilds; the guard
    refuses wrappers whose C++ object a rebuild already deleted."""

    def test_none_and_strings_are_not_items(self) -> None:
        assert _live_source_item(None) is None
        assert _live_source_item("group name") is None

    def test_live_item_is_returned(self, qtbot: Any) -> None:
        widget = QListWidget()
        qtbot.addWidget(widget)
        item = QListWidgetItem(widget)
        assert _live_source_item(item) is item

    def test_deleted_item_is_reported_dead(self, qtbot: Any) -> None:
        widget = QListWidget()
        qtbot.addWidget(widget)
        item = QListWidgetItem(widget)
        widget.clear()
        assert _live_source_item(item) is None


class TestTheCheckboxOverASelection:
    def test_a_large_selection_moves_without_a_chain_of_changes(
        self, modern_table_factory: Any
    ) -> None:
        """Checking one row of a large selection moves every selected row.
        Each checkbox set announced a change of its own and came back into
        the handler, and the chain of them ran the stack out."""
        count = 1500
        table: ModernModsTable = modern_table_factory(
            {
                f"m{number:04d}": SimpleNamespace(
                    name=f"M{number:04d}",
                    package_id=f"example.m{number:04d}",
                    mod_version="1.0.0",
                )
                for number in range(count)
            }
        )
        tree = table.tree
        tree.selectAll()

        table._uuid_rows["m0000"].setCheckState(COL_CHECK, Qt.CheckState.Checked)

        active = cast(Any, table.mods_panel.active_mods_list)
        inactive = cast(Any, table.mods_panel.inactive_mods_list)
        assert (active.widget.count(), inactive.widget.count()) == (count, 0)
        assert len(active.paths) == count and inactive.paths == []
        assert all(
            row.checkState(COL_CHECK) == Qt.CheckState.Checked
            for row in table._uuid_rows.values()
        )


def _mod(uuid: str) -> SimpleNamespace:
    return SimpleNamespace(
        name=uuid.title(),
        package_id=f"example.{uuid}",
        mod_type=ModType.LOCAL,
        mod_version="1.0.0",
        supported_versions={"1.5", "1.6"},
    )


class TestTheCheckboxOutline:
    """A row's checkbox wears an outline in the clearest ink the list's
    surface allows, drawn over the box and the mark the platform gives
    it: on a dark theme the platform's own outline is the row's color."""

    def _ring_in(
        self, widget: QTreeWidget | QListWidget, item: Any, width: int
    ) -> QRect | None:
        """The outline drawn round `item`'s checkbox in `widget`."""
        widget.viewport().grab()
        image = widget.viewport().grab().toImage()
        rect = widget.visualItemRect(item)
        area = QRect(rect.left(), rect.top(), width, rect.height())
        return ring_of(image, area, check_ink())

    def test_the_tree_s_checkbox_wears_it_checked_and_unchecked(
        self, modern_table_factory: Callable[..., ModernModsTable], qtbot: Any
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a"), "b": _mod("b")}, list_type="Active"
        )
        table._uuid_rows["b"].setCheckState(COL_CHECK, Qt.CheckState.Unchecked)
        # The Modern shell's rows are this tall; a bare table's are shorter than a checkbox
        table.tree.setStyleSheet("QTreeWidget::item { min-height: 24px; }")
        table.resize(520, 200)
        table.show()
        qtbot.waitUntil(lambda: table.tree.viewport().width() > 0)
        for uuid in ("a", "b"):
            # A tree's first paint polishes its rows again, so the ring is read after it
            qtbot.waitUntil(
                lambda uuid=uuid: (
                    self._ring_in(table.tree, table._uuid_rows[uuid], 34) is not None
                )
            )
            ring = self._ring_in(table.tree, table._uuid_rows[uuid], 34)
            assert ring is not None, uuid
            assert ring.width() == ring.height()

    def test_the_active_list_s_delegate_draws_the_same_ring(self, qtbot: Any) -> None:
        """The active list is RimSort's own, drawn by the default delegate;
        the Modern profile gives it this one, which draws the item as
        before and the outline over it."""
        widget = QListWidget()
        qtbot.addWidget(widget)
        widget.setItemDelegate(CheckOutlineDelegate(widget))
        item = QListWidgetItem("Mod")
        item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Checked)
        widget.addItem(item)
        widget.resize(240, 120)
        widget.show()
        qtbot.waitUntil(lambda: self._ring_in(widget, item, 26) is not None)

        ring = self._ring_in(widget, item, 26)
        assert ring is not None and ring.width() == ring.height()


class TestTheRowIcons:
    """The icons beside a name are drawn at the screen's own density, as
    the active list's are, and the name leaves room for the whole stack,
    so no row's icons are squeezed into the width of two."""

    def test_a_stack_is_built_at_the_screen_s_density(self, status_icons: Any) -> None:
        """On a screen that draws a pixel and a half to a point, a stack of
        two icons is rendered sixty by thirty and marked with that ratio,
        so it draws at forty by twenty without blur."""
        stack = ModernModsTable._combine_icons(
            [ModListIcons.git_icon(), ModListIcons.csharp_icon()], ratio=1.5
        )

        # Asked as a screen of that density asks: forty by twenty at one and a half
        pixmap = stack.pixmap(QSize(40, 20), 1.5)
        assert pixmap.devicePixelRatio() == 1.5
        assert pixmap.size() == QSize(60, 30)
        assert pixmap.deviceIndependentSize() == QSizeF(40, 20)

    def test_a_row_s_stack_is_built_for_the_screen_it_shows_on(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        monkeypatch: pytest.MonkeyPatch,
        status_icons: Any,
    ) -> None:
        """The active list draws each icon from a picture at the screen's
        density; the center's row built one flat picture per point and the
        screen stretched it."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            symbols={"a": "glyph:star"},
            settings={"mod_type_filter": True},
        )
        monkeypatch.setattr(table, "_screen_ratio", lambda: 1.5)
        table._csharp_flags["a"] = True
        table.refresh()

        stack = table._uuid_rows["a"].icon(COL_NAME)
        pixmap = stack.pixmap(QSize(60, 20), 1.5)
        assert pixmap.devicePixelRatio() == 1.5
        assert pixmap.size() == QSize(90, 30)

    def test_the_name_leaves_room_for_the_widest_stack(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        """A symbol, a source icon and a C# icon are three: the name starts
        after all three, at every row."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a"), "b": _mod("b")},
            symbols={"a": "glyph:star"},
            settings={"mod_type_filter": True},
        )
        table._csharp_flags["a"] = True
        table._csharp_flags["b"] = True

        table.refresh()

        assert table.tree.iconSize() == QSize(60, 20)

    def test_two_icons_keep_the_classic_pair_s_room(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        table: ModernModsTable = modern_table_factory({"a": _mod("a")})

        table.refresh()

        assert table.tree.iconSize() == QSize(40, 20)
