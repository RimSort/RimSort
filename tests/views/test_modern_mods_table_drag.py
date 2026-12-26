"""The central panel's rows move by drag, as in the classic lists.

A drag that starts on a mod carries the selected mods. Dropped on a
category divider they join that category and the categories file is
saved once; dropped between the rows of their own group they take that
place, in memory only. A drag that starts on empty space carries nothing,
so it stays what it was, a way to select.

Mouse and drop events are built by hand and sent the way the window
system would. Only booleans and actions come back out of them: a failed
assertion that shows a drag event itself takes the whole run down.
"""

from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

import pytest
from PySide6.QtCore import QEvent, QMimeData, QPoint, QPointF, QRect, Qt
from PySide6.QtGui import (
    QColor,
    QDrag,
    QDragLeaveEvent,
    QDragMoveEvent,
    QDropEvent,
    QMouseEvent,
)
from PySide6.QtWidgets import QApplication, QTreeWidgetItem
from pytestqt.qtbot import QtBot

from app.models.metadata.metadata_structure import ModType
from app.views.modern import modern_mods_table as module
from app.views.modern.modern_mods_table import (
    _DRAG_FORMAT,
    _DRAG_ROWS_SHOWN,
    _DRAG_STACK_OFFSET,
    COL_NAME,
    ModernModsTable,
    ModernModsTree,
    _row_uuid,
)
from app.views.modern.modern_theme import current_palette

GROUP_ROLE = Qt.ItemDataRole.UserRole + 1
# A couple of pixels inside a row's top edge
TOP_DEPTH = 2
_STARTING_CATEGORIES: dict[str, Any] = {
    "categories": [
        {"name": "Core", "color": "#5500ff", "mods": ["example.core"]},
        {"name": "Hugs", "color": "#aaff00", "mods": ["example.hugs"]},
    ]
}


def _categories() -> dict[str, Any]:
    """Fresh categories for each test, since drops rewrite memberships."""
    return deepcopy(_STARTING_CATEGORIES)


def _mod(uuid: str) -> SimpleNamespace:
    return SimpleNamespace(
        name=uuid.title(),
        package_id=f"example.{uuid}",
        mod_type=ModType.LOCAL,
        mod_version="1.0.0",
        supported_versions={"1.5"},
        authors=["Author"],
        published_file_id="",
        mod_path=Path(uuid),
        c_sharp_mod=False,
    )


def _shown(
    qtbot: QtBot,
    factory: Callable[..., ModernModsTable],
    names: str,
    with_categories: bool = False,
) -> tuple[ModernModsTable, dict[str, Any]]:
    """A shown table, its rows laid out on screen, and its categories.
    The mods are named by their initials."""
    categories = _categories()
    mods = {name: _mod(name) for name in names.split()}
    table = factory(mods, categories=categories if with_categories else None)
    table.resize(760, 760)
    table.show()
    qtbot.waitUntil(lambda: table.tree.viewport().height() > 200)
    return table, categories


def _group_row(table: ModernModsTable, name: str) -> QTreeWidgetItem:
    tree = table.tree
    for index in range(tree.topLevelItemCount()):
        group = tree.topLevelItem(index)
        if group is not None and group.data(COL_NAME, GROUP_ROLE) == name:
            return group
    raise AssertionError(f"no group named {name}")


def _group_order(table: ModernModsTable, name: str) -> list[str]:
    """The uuids of a category group's rows, top to bottom."""
    group = _group_row(table, name)
    return [_row_uuid(group.child(row)) for row in range(group.childCount())]


def _mime(*uuids: str) -> QMimeData:
    mime = QMimeData()
    mime.setData(_DRAG_FORMAT, "\n".join(uuids).encode("utf-8"))
    return mime


def _uuids_of(mime: QMimeData) -> set[str]:
    raw = bytes(mime.data(_DRAG_FORMAT).data()).decode("utf-8")
    return set(raw.split("\n"))


def _bottom_of(tree: ModernModsTree, row: QTreeWidgetItem) -> int:
    return tree.visualItemRect(row).height() - 2


def _middle_of(tree: ModernModsTree, row: QTreeWidgetItem) -> int:
    return tree.visualItemRect(row).height() // 2


def _drop(
    tree: ModernModsTree, mime: QMimeData, row: QTreeWidgetItem, depth: int
) -> Qt.DropAction:
    """Drop ``mime`` on ``row``, ``depth`` pixels below its top edge, and
    return the action the drop ended with."""
    pos = tree.visualItemRect(row).topLeft() + QPoint(30, depth)
    event = QDropEvent(
        QPointF(pos),
        Qt.DropAction.MoveAction,
        mime,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    tree.dropEvent(event)
    return event.dropAction()


def _hover(
    tree: ModernModsTree, mime: QMimeData, row: QTreeWidgetItem, depth: int
) -> bool:
    """Whether the tree takes a hover at that spot."""
    pos = tree.visualItemRect(row).topLeft() + QPoint(30, depth)
    event = QDragMoveEvent(
        QPointF(pos),
        Qt.DropAction.MoveAction,
        mime,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    tree.dragMoveEvent(event)
    return event.isAccepted()


def _mouse(
    tree: ModernModsTree,
    kind: QEvent.Type,
    pos: QPoint,
    button: Qt.MouseButton,
    buttons: Qt.MouseButton,
) -> None:
    """Send one mouse event the way the window system would."""
    viewport = tree.viewport()
    event = QMouseEvent(
        kind,
        QPointF(pos),
        QPointF(viewport.mapToGlobal(pos)),
        button,
        buttons,
        Qt.KeyboardModifier.NoModifier,
    )
    QApplication.sendEvent(viewport, event)


def _press_and_move(tree: ModernModsTree, start: QPoint, end: QPoint) -> None:
    """Press at ``start``, move to ``end`` with the button held, release."""
    left = Qt.MouseButton.LeftButton
    _mouse(tree, QEvent.Type.MouseButtonPress, start, left, left)
    _mouse(tree, QEvent.Type.MouseMove, end, Qt.MouseButton.NoButton, left)
    _mouse(tree, QEvent.Type.MouseButtonRelease, end, left, left)


@pytest.fixture
def drags(monkeypatch: pytest.MonkeyPatch) -> list[QMimeData]:
    """What each drag carried. No real drag loop runs."""
    started: list[QMimeData] = []

    def record(drag: QDrag, *_args: object, **_kwargs: object) -> Qt.DropAction:
        started.append(drag.mimeData())
        return Qt.DropAction.MoveAction

    monkeypatch.setattr(QDrag, "exec", record)
    return started


Factory = Callable[..., ModernModsTable]


class TestWhereADragStarts:
    def test_a_press_and_move_on_a_row_drags_the_selected_mods(
        self, qtbot: QtBot, modern_table_factory: Factory, drags: list[QMimeData]
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1 m2 m3 m4 m5 m6 m7")
        tree = table.tree
        rows = table._uuid_rows
        # Setting the current row resets the selection, so it goes first
        tree.setCurrentItem(rows["m0"])
        rows["m0"].setSelected(True)
        rows["m1"].setSelected(True)

        _press_and_move(
            tree,
            tree.visualItemRect(rows["m0"]).center(),
            tree.visualItemRect(rows["m5"]).center(),
        )

        assert len(drags) == 1
        assert _uuids_of(drags[0]) == {"m0", "m1"}

    def test_a_press_and_move_from_empty_space_drags_nothing(
        self, qtbot: QtBot, modern_table_factory: Factory, drags: list[QMimeData]
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1 m2")
        tree = table.tree
        below_every_row = tree.viewport().rect().bottomLeft() + QPoint(40, -30)

        _press_and_move(tree, below_every_row, below_every_row - QPoint(0, 60))

        assert drags == []

    def test_only_mod_rows_are_draggable_and_only_dividers_take_a_drop(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1", with_categories=True)
        row = table._uuid_rows["m0"]
        core = _group_row(table, "Core")

        assert row.flags() & Qt.ItemFlag.ItemIsDragEnabled
        assert not row.flags() & Qt.ItemFlag.ItemIsDropEnabled
        assert core.flags() & Qt.ItemFlag.ItemIsDropEnabled
        assert not core.flags() & Qt.ItemFlag.ItemIsDragEnabled
        # A drag never carries a divider, even when one is handed in
        assert _uuids_of(table.tree.mimeData([core, row])) == {"m0"}


class TestDropsOnADivider:
    def test_mods_join_the_category_and_the_file_is_saved_once(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, categories = _shown(
            qtbot, modern_table_factory, "core hugs x y", with_categories=True
        )
        core = _group_row(table, "Core")

        with patch.object(module, "save_categories", return_value=True) as save:
            action = _drop(
                table.tree, _mime("x", "y"), core, _middle_of(table.tree, core)
            )

        assert action == Qt.DropAction.MoveAction
        assert save.call_count == 1
        core_data = next(c for c in categories["categories"] if c["name"] == "Core")
        assert core_data["mods"] == ["example.core", "example.x", "example.y"]
        assert _group_order(table, "Core") == ["core", "x", "y"]
        assert _group_order(table, "Uncategorized") == []

    def test_the_uncategorized_divider_takes_mods_out_of_their_category(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, categories = _shown(
            qtbot, modern_table_factory, "core hugs", with_categories=True
        )
        divider = _group_row(table, "Uncategorized")

        with patch.object(module, "save_categories", return_value=True) as save:
            _drop(table.tree, _mime("core"), divider, _middle_of(table.tree, divider))

        assert save.call_count == 1
        core_data = next(c for c in categories["categories"] if c["name"] == "Core")
        assert core_data["mods"] == []
        assert _group_order(table, "Uncategorized") == ["core"]

    def test_a_hover_on_a_divider_is_taken_only_for_another_category(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "core x", with_categories=True)
        core = _group_row(table, "Core")
        depth = _middle_of(table.tree, core)

        taken = _hover(table.tree, _mime("x"), core, depth)
        refused = _hover(table.tree, _mime("core"), core, depth)

        assert taken is True
        assert refused is False


class TestDropsBetweenRows:
    def test_the_rows_take_the_place_and_nothing_is_written(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1 m2 m3 m4")
        tree, rows = table.tree, table._uuid_rows
        divider = _group_row(table, "Uncategorized")

        with patch.object(module, "save_categories", return_value=True) as save:
            _drop(tree, _mime("m4"), rows["m1"], TOP_DEPTH)
            assert _group_order(table, "Uncategorized") == [
                "m0",
                "m4",
                "m1",
                "m2",
                "m3",
            ]

            _drop(tree, _mime("m3", "m4"), rows["m0"], _bottom_of(tree, rows["m0"]))
            assert _group_order(table, "Uncategorized") == [
                "m0",
                "m3",
                "m4",
                "m1",
                "m2",
            ]

            # Just above the divider puts a row at the top of the group
            _drop(tree, _mime("m1"), divider, TOP_DEPTH)
            assert _group_order(table, "Uncategorized") == [
                "m1",
                "m0",
                "m3",
                "m4",
                "m2",
            ]

        assert save.call_count == 0

    def test_the_place_holds_across_a_rebuild_and_until_a_sort(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1 m2")
        tree = table.tree

        _drop(tree, _mime("m2"), table._uuid_rows["m0"], TOP_DEPTH)
        assert _group_order(table, "Uncategorized") == ["m2", "m0", "m1"]

        table.refresh()
        assert _group_order(table, "Uncategorized") == ["m2", "m0", "m1"]

        # A click on the Name header sorts by name; the first click flips
        # the direction it was already in
        tree.header().sectionClicked.emit(COL_NAME)
        assert _group_order(table, "Uncategorized") == ["m2", "m1", "m0"]
        tree.header().sectionClicked.emit(COL_NAME)
        assert _group_order(table, "Uncategorized") == ["m0", "m1", "m2"]
        assert table._manual_order == {}

    def test_a_drop_next_to_another_groups_rows_changes_nothing(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "core x", with_categories=True)
        core = table._uuid_rows["core"]

        taken = _hover(table.tree, _mime("x"), core, TOP_DEPTH)
        with patch.object(module, "save_categories", return_value=True) as save:
            _drop(table.tree, _mime("x"), core, TOP_DEPTH)

        assert taken is False
        assert save.call_count == 0
        assert _group_order(table, "Core") == ["core"]
        assert _group_order(table, "Uncategorized") == ["x"]

    def test_rows_dropped_on_themselves_keep_their_place(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1 m2")
        tree = table.tree

        _drop(tree, _mime("m0", "m1"), table._uuid_rows["m1"], TOP_DEPTH)

        assert _group_order(table, "Uncategorized") == ["m0", "m1", "m2"]
        assert table._manual_order == {}


def _pixel(tree: ModernModsTree, x: int, y: int) -> QColor:
    """The color at a point of the viewport, in the screen's own pixels."""
    image = tree.viewport().grab().toImage()
    ratio = image.devicePixelRatio()
    return image.pixelColor(int(x * ratio), int(y * ratio))


def _apart(first: QColor, second: QColor) -> int:
    """How far apart two colors are, squared."""
    return sum(
        (one - other) ** 2
        for one, other in zip(_channels(first), _channels(second), strict=True)
    )


def _channels(color: QColor) -> tuple[int, int, int]:
    return color.red(), color.green(), color.blue()


class TestTheDropMark:
    def test_an_accepted_hover_marks_the_edge_the_rows_land_at(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1 m2", with_categories=True)
        tree, row = table.tree, table._uuid_rows["m1"]
        width = tree.viewport().width()
        assert tree.drop_mark_rect() == QRect()

        assert _hover(tree, _mime("m2"), row, TOP_DEPTH) is True
        above = QRect(0, tree.visualItemRect(row).top() - 1, width, 2)
        assert tree.drop_mark_rect() == above

        assert _hover(tree, _mime("m2"), row, _bottom_of(tree, row)) is True
        below = QRect(0, tree.visualItemRect(row).bottom(), width, 2)
        assert tree.drop_mark_rect() == below

    def test_a_hover_on_a_divider_marks_the_whole_divider(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "core x", with_categories=True)
        tree, core = table.tree, _group_row(table, "Core")

        _hover(tree, _mime("x"), core, _middle_of(tree, core))

        rect = tree.visualItemRect(core)
        whole_divider = QRect(0, rect.top(), tree.viewport().width(), rect.height())
        assert tree.drop_mark_rect() == whole_divider

    def test_a_refused_hover_leaves_no_mark(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "core x", with_categories=True)
        tree, core = table.tree, _group_row(table, "Core")

        assert _hover(tree, _mime("x"), table._uuid_rows["x"], TOP_DEPTH) is False
        assert tree.drop_mark_rect() == QRect()
        assert _hover(tree, _mime("core"), core, _middle_of(tree, core)) is False
        assert tree.drop_mark_rect() == QRect()

    def test_the_mark_ends_when_the_drag_leaves_or_drops(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1 m2")
        tree, row = table.tree, table._uuid_rows["m1"]

        _hover(tree, _mime("m2"), row, TOP_DEPTH)
        assert not tree.drop_mark_rect().isEmpty()

        tree.dragLeaveEvent(QDragLeaveEvent())
        assert tree.drop_mark_rect() == QRect()

        _hover(tree, _mime("m2"), row, TOP_DEPTH)
        _drop(tree, _mime("m2"), row, TOP_DEPTH)
        assert tree.drop_mark_rect() == QRect()

    def test_the_mark_is_painted_as_a_faint_line(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1 m2")
        tree, row = table.tree, table._uuid_rows["m1"]
        point = (tree.viewport().width() // 2, tree.visualItemRect(row).top())
        before = _pixel(tree, *point)

        _hover(tree, _mime("m2"), row, TOP_DEPTH)

        after = _pixel(tree, *point)
        accent = current_palette().selection
        assert after != before
        assert _apart(after, accent) < _apart(before, accent)


class TestTheDragImage:
    def _rows(self, table: ModernModsTable, *names: str) -> list[QTreeWidgetItem]:
        """The named rows, with the first one current and pressed in its
        middle, as a drag starts."""
        rows = [table._uuid_rows[name] for name in names]
        table.tree.setCurrentItem(rows[0])
        table.tree._press_pos = table.tree.visualItemRect(rows[0]).center()
        return rows

    def test_one_row_drags_its_own_image(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1")
        rows = self._rows(table, "m0")
        rect = table.tree.visualItemRect(rows[0])

        pixmap, hotspot = table.tree._drag_pixmap(rows)
        size = pixmap.deviceIndependentSize()

        assert (round(size.width()), round(size.height())) == (
            rect.width(),
            rect.height(),
        )
        assert hotspot == rect.center() - rect.topLeft()

    def test_several_rows_are_stacked_so_their_number_shows(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1 m2")
        rows = self._rows(table, "m0", "m1", "m2")
        rect = table.tree.visualItemRect(rows[0])

        pixmap, _hotspot = table.tree._drag_pixmap(rows)
        size = pixmap.deviceIndependentSize()

        assert round(size.width()) == rect.width() + 2 * _DRAG_STACK_OFFSET
        assert round(size.height()) == rect.height() + 2 * _DRAG_STACK_OFFSET

    def test_at_most_five_rows_are_drawn(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1 m2 m3 m4 m5 m6 m7")
        rows = self._rows(table, "m0", "m1", "m2", "m3", "m4", "m5", "m6", "m7")
        rect = table.tree.visualItemRect(rows[0])

        pixmap, _hotspot = table.tree._drag_pixmap(rows)
        size = pixmap.deviceIndependentSize()

        assert round(size.height()) == (
            rect.height() + (_DRAG_ROWS_SHOWN - 1) * _DRAG_STACK_OFFSET
        )

    def test_the_stack_and_its_count_are_painted(
        self, qtbot: QtBot, modern_table_factory: Factory
    ) -> None:
        table, _ = _shown(qtbot, modern_table_factory, "m0 m1 m2")
        rows = self._rows(table, "m0", "m1", "m2")

        pixmap, _hotspot = table.tree._drag_pixmap(rows)

        image = pixmap.toImage()
        ratio = image.devicePixelRatio()
        size = pixmap.deviceIndependentSize()
        # Only the last row of the stack reaches this corner
        corner = image.pixelColor(
            int((size.width() - 2) * ratio), int((size.height() - 2) * ratio)
        )
        assert corner.alpha() > 0
        # The count sits opaque at the top right of the stack
        count = image.pixelColor(int((size.width() - 8) * ratio), int(8 * ratio))
        assert count.alpha() == 255
