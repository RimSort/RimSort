"""Tests for the Modern table's columns, alerts, sorting and row marks.

The alerts column is named for what it shows, and its three sections sit
centered in the column, each a symbol or a rule where a symbol is
missing, every symbol at one size. The mod's version and the game's are
two columns, each showing one thing, the time columns each show one
thing, and a slot saved under an old column's name lands on the column
it became. The header's own arrow carries the sort, with no button of
its own. Panel Customization says whether the panel holds its columns'
width or shrinks and scrolls, and whether the user sizes the columns. A
mod's own color shows on its row over its category's only while Classic
Color Visibility shows it, and an inactive mod's name is italic and
muted.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime
from types import SimpleNamespace
from typing import Any, ClassVar, cast

import pytest
from PySide6.QtCore import QEvent, QPoint, QRect, QSize, QSizeF, Qt
from PySide6.QtGui import (
    QColor,
    QFontMetricsF,
    QHelpEvent,
    QIcon,
    QImage,
    QPainter,
    QPixmap,
)
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QApplication,
    QHeaderView,
    QStyleOptionViewItem,
    QTreeWidget,
)
from pytestqt.qtbot import QtBot

from app.models.metadata.metadata_structure import ModType
from app.models.settings import Settings
from app.utils.categories_utils import DEFAULT_CATEGORIES
from app.views.modern import modern_mods_table as module
from app.views.modern.modern_mods_table import (
    _BRANCH_INSET,
    _CHECK_WIDTH,
    _FOLD_ARROW,
    _MIN_NAME_WIDTH,
    _ROLE_METADATA,
    _SLOT_COLUMN_WIDTH,
    COL_NAME,
    CenteredIconDelegate,
    ModernModsTable,
    TextDelegate,
)
from app.views.modern.modern_theme import current_palette
from app.views.mods_panel import ModListIcons

SPLIT_TIME_COLUMNS = [
    "Mod Version",
    "Modified Time",
    "Workshop Updated",
    "Author",
    "Folder Size",
]
TOUCHED = 1_700_000_000
WORKSHOP = 1_760_000_000
TOUCHED_TEXT = datetime.fromtimestamp(TOUCHED).strftime("%Y-%m-%d %H:%M")  # noqa: DTZ006
WORKSHOP_TEXT = datetime.fromtimestamp(WORKSHOP).strftime("%Y-%m-%d %H:%M")  # noqa: DTZ006
# One of the three sections of the alerts column
_SECTION = CenteredIconDelegate._SLOT_WIDTH


def _mod(uuid: str, **overrides: Any) -> SimpleNamespace:
    fields: dict[str, Any] = {
        "name": uuid.title(),
        "package_id": f"example.{uuid}",
        "mod_type": ModType.LOCAL,
        "mod_version": "2.0.1",
        "supported_versions": {"1.5", "1.6"},
        "authors": ["Ann"],
        "internal_time_touched": TOUCHED,
    }
    fields.update(overrides)
    return SimpleNamespace(**fields)


def _row(table: ModernModsTable, uuid: str) -> Any:
    row = table._uuid_rows[uuid]
    assert row is not None
    return row


def _settled(table: ModernModsTable) -> bool:
    """Whether the header has laid its columns out for the viewport's
    current width: the name column then holds exactly the width the slot
    columns leave."""
    tree = table.tree
    header = tree.header()
    slots = sum(header.sectionSize(column) for column in range(2, header.count()))
    return (
        header.count() >= 3
        and tree.viewport().width() > 0
        and header.sectionSize(COL_NAME)
        == tree.viewport().width() - _CHECK_WIDTH - slots
    )


def _shown(
    modern_table_factory: Callable[..., ModernModsTable],
    qtbot: QtBot,
    mods: Mapping[str, object],
    width: int = 900,
    **kwargs: Any,
) -> ModernModsTable:
    table: ModernModsTable = modern_table_factory(mods, **kwargs)
    table.resize(width, 420)
    table.show()
    # A column's place is read after the layout settles, never off a first-shown header
    qtbot.waitUntil(lambda: _settled(table))
    return table


# One mod for each game version, the older game's carrying the newer mod version
ONE_FOR_EACH_GAME_VERSION: dict[str, object] = {
    "for15": _mod("for15", mod_version="9.9.9", supported_versions={"1.5"}),
    "for16": _mod("for16", mod_version="1.0.0", supported_versions={"1.6"}),
}


def _version_column_shown(
    modern_table_factory: Callable[..., ModernModsTable],
    qtbot: QtBot,
    mods: Mapping[str, object],
    column: str = "Mod Version",
) -> ModernModsTable:
    """A shown table over `mods` with one version column alone, ready for
    its header to be clicked."""
    return _shown(
        modern_table_factory,
        qtbot,
        mods,
        settings={"active_columns": [column]},
    )


def _cell_pixels(table: ModernModsTable, uuid: str, column: int) -> QImage:
    """The pixels of a mod row's cell in `column`, as the viewport shows
    it."""
    tree = table.tree
    header = tree.header()
    # A tree's first paint polishes its rows again, so a row's place is read after a paint
    tree.viewport().grab()
    row_rect = tree.visualItemRect(_row(table, uuid))
    rect = QRect(
        header.sectionViewportPosition(column),
        row_rect.top(),
        header.sectionSize(column),
        row_rect.height(),
    )
    return tree.viewport().grab().toImage().copy(rect)


def _ink_bounds(image: QImage, area: QRect) -> QRect | None:
    """The bounds of the pixels in `area` that differ from the area's
    top-left pixel, which is the cell's background."""
    background = image.pixelColor(area.left(), area.top())
    left = top = 10**6
    right = bottom = -1
    for y in range(area.top(), area.bottom() + 1):
        for x in range(area.left(), area.right() + 1):
            if image.pixelColor(x, y) != background:
                left, right = min(left, x), max(right, x)
                top, bottom = min(top, y), max(bottom, y)
    if right < 0:
        return None
    return QRect(QPoint(left, top), QPoint(right, bottom))


def _first_section_ink(table: ModernModsTable, uuid: str) -> tuple[QRect, QRect]:
    """The alerts cell's first section, and the ink drawn inside it."""
    image = _cell_pixels(table, uuid, 2)
    slot = QRect((image.width() - 3 * _SECTION) // 2, 0, _SECTION, image.height())
    bounds = _ink_bounds(image, slot)
    assert bounds is not None
    return slot, bounds


def _flat_icon(color: QColor) -> QIcon:
    pixmap = QPixmap(20, 20)
    pixmap.fill(color)
    return QIcon(pixmap)


def _paints_of(image: QImage, color: QColor) -> int:
    """How many pixels of `image` are exactly `color`."""
    return sum(
        image.pixelColor(x, y) == color
        for y in range(image.height())
        for x in range(image.width())
    )


def _colors(image: QImage, area: QRect) -> set[str]:
    """The colors `image` shows inside `area`."""
    return {
        image.pixelColor(x, y).name()
        for y in range(area.top(), area.bottom() + 1)
        for x in range(area.left(), area.right() + 1)
    }


def _divider_start(tree: Any, band: QRect) -> QImage:
    """The checkbox column's width at a divider row, as the viewport shows
    it."""
    return (
        tree.viewport()
        .grab()
        .toImage()
        .copy(QRect(0, band.top(), _CHECK_WIDTH, band.height()))
    )


class TestTheAlertsColumn:
    def test_the_bundled_alerts_are_named_for_what_they_show(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        """The slot keeps the identifier the settings saved, "Default",
        and its header says what stands under it."""
        table: ModernModsTable = modern_table_factory({"a": _mod("a")})
        header = table.tree.headerItem()
        assert header.text(2) == "Alerts"
        assert "Default column" not in header.toolTip(2)
        assert header.textAlignment(2) & Qt.AlignmentFlag.AlignHCenter

    def test_a_symbol_sits_in_the_middle_of_its_section(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        status_icons: Any,
    ) -> None:
        """A row in the latest save draws RimSort's indicator for it,
        centered on the first of the three sections, whatever the column's
        width."""
        table = _shown(modern_table_factory, qtbot, {"a": _mod("a")})
        _row_data(table, "a").in_save = True
        table.refresh()
        slot, bounds = _first_section_ink(table, "a")
        assert abs(bounds.center().x() - slot.center().x()) <= 1
        assert abs(bounds.center().y() - slot.center().y()) <= 1

    def test_an_empty_section_is_a_rule_on_the_middle_line(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        status_icons: Any,
    ) -> None:
        """Where no symbol stands, a short rule is drawn on the section's
        middle line, so the three sections of every row line up with each
        other and with a row of symbols."""
        table = _shown(modern_table_factory, qtbot, {"a": _mod("a")})
        slot, bounds = _first_section_ink(table, "a")
        # One line of ink, eleven pixels long, centered
        assert bounds.top() == bounds.bottom() == slot.center().y()
        assert bounds.left() == slot.center().x() - 5
        assert bounds.right() == slot.center().x() + 5

    def test_a_symbol_is_asked_for_at_the_screen_s_density(
        self, status_icons: Any, qtbot: QtBot
    ) -> None:
        """On a screen where a pixel is two device pixels, the symbol is
        rendered at forty and marked with that ratio, so it draws at
        twenty logical pixels without blur."""
        canvas = QPixmap(80, 80)
        canvas.setDevicePixelRatio(2.0)
        painter = QPainter(canvas)
        pixmap = CenteredIconDelegate._sharp(
            ModListIcons.warning_icon(), painter, side=20
        )
        painter.end()
        assert pixmap.devicePixelRatio() == 2.0
        assert pixmap.deviceIndependentSize() == QSizeF(20, 20)
        assert pixmap.size() == QSize(40, 40)

    def test_every_symbol_comes_out_at_the_one_size(
        self, status_icons: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The muted warning is made from one small picture, and on a
        screen that draws a pixel and a half it came out smaller than the
        warning and the error beside it."""
        monkeypatch.setattr(ModListIcons, "_soft_warning_icon", None)
        canvas = QPixmap(80, 80)
        canvas.setDevicePixelRatio(1.5)
        painter = QPainter(canvas)
        sizes = {
            name: CenteredIconDelegate._sharp(icon(), painter, side=20)
            .deviceIndependentSize()
            .width()
            for name, icon in (
                ("error", ModListIcons.error_icon),
                ("warning", ModListIcons.warning_icon),
                ("soft warning", ModListIcons.soft_warning_icon),
            )
        }
        painter.end()

        assert sizes == {"error": 20, "warning": 20, "soft warning": 20}

    def test_a_symbol_stays_inside_a_row_shorter_than_itself(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """On a theme whose rows are shorter than twenty pixels, a row's
        symbol shrinks to the row and never runs into the row above it."""
        monkeypatch.setattr(
            ModListIcons,
            "warning_icon",
            staticmethod(lambda: _flat_icon(QColor(255, 0, 0))),
        )
        table = _shown(modern_table_factory, qtbot, {"b": _mod("b"), "a": _mod("a")})
        _row_data(table, "a").mismatch = True
        table.refresh()
        red = QColor(255, 0, 0)
        # "a" sorts under "b": its symbol would run up into b's cell
        qtbot.waitUntil(lambda: _paints_of(_cell_pixels(table, "a", 2), red) > 0)

        assert _paints_of(_cell_pixels(table, "b", 2), red) == 0

    def test_a_lone_soft_version_mismatch_shows_the_muted_warning(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """The classic rows mark a mismatch RimSort's compatibility stubs
        cover with a grayscale warning; the alerts column draws the same
        one for it, and the full warning for any other."""
        hard = _flat_icon(QColor(255, 0, 0))
        soft = _flat_icon(QColor(0, 0, 255))
        monkeypatch.setattr(ModListIcons, "warning_icon", staticmethod(lambda: hard))
        monkeypatch.setattr(
            ModListIcons, "soft_warning_icon", staticmethod(lambda: soft)
        )
        mods = {"soft": _mod("soft"), "hard": _mod("hard")}
        table = _shown(
            modern_table_factory,
            qtbot,
            mods,
            settings={"active_columns": ["Default", "Version", "PackageId"]},
        )
        for uuid in mods:
            _row_data(table, uuid).mismatch = True
        _row_data(table, "soft").soft_warning = True
        table.refresh()
        red = QColor(255, 0, 0)
        blue = QColor(0, 0, 255)
        qtbot.waitUntil(lambda: _paints_of(_cell_pixels(table, "hard", 2), red) > 0)

        soft_image = _cell_pixels(table, "soft", 2)
        hard_image = _cell_pixels(table, "hard", 2)
        assert _paints_of(soft_image, blue) > 0
        assert _paints_of(hard_image, red) > 0
        assert _paints_of(soft_image, red) == 0
        assert _paints_of(hard_image, blue) == 0

    def test_a_warning_switched_off_leaves_its_section_empty(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """The classic toggle hides a warning on the classic row; the
        alerts column hides the same warning, as its tooltip already
        does."""
        monkeypatch.setattr(
            ModListIcons,
            "warning_icon",
            staticmethod(lambda: _flat_icon(QColor(255, 0, 0))),
        )
        table = _shown(modern_table_factory, qtbot, {"a": _mod("a"), "b": _mod("b")})
        _row_data(table, "a").mismatch = True
        _row_data(table, "a").warning_toggled = True
        _row_data(table, "b").mismatch = True
        table.refresh()
        qtbot.waitUntil(
            lambda: _paints_of(_cell_pixels(table, "b", 2), QColor(255, 0, 0)) > 0
        )

        # The same column draws the warning for the mod whose warning is on
        assert _paints_of(_cell_pixels(table, "a", 2), QColor(255, 0, 0)) == 0


def _row_data(table: ModernModsTable, uuid: str) -> Any:
    return _row(table, uuid).data(COL_NAME, _ROLE_METADATA)


class TestTheGameVersionColumn:
    """The Game Version column shows, at its right edge, RimSort's own
    warning for a mod made for another game version: the full one, the
    muted one where the compatibility stubs cover a 1.6 mod on 1.7, and
    none where the user switched the warning off."""

    RED = QColor(255, 0, 0)
    BLUE = QColor(0, 0, 255)

    def _shown_with_warnings(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
        mods: dict[str, Any],
    ) -> ModernModsTable:
        hard = _flat_icon(self.RED)
        soft = _flat_icon(self.BLUE)
        monkeypatch.setattr(ModListIcons, "warning_icon", staticmethod(lambda: hard))
        monkeypatch.setattr(
            ModListIcons, "soft_warning_icon", staticmethod(lambda: soft)
        )
        table = _shown(
            modern_table_factory,
            qtbot,
            mods,
            settings={"active_columns": ["Game Version"]},
        )
        for uuid in mods:
            _row_data(table, uuid).mismatch = False
        table.refresh()
        return table

    def test_a_version_mismatch_shows_its_warning_beside_the_version(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        mods = {"a": _mod("a"), "b": _mod("b")}
        table = self._shown_with_warnings(
            modern_table_factory, qtbot, monkeypatch, mods
        )
        _row_data(table, "a").mismatch = True
        table.refresh()
        qtbot.waitUntil(lambda: _paints_of(_cell_pixels(table, "a", 2), self.RED) > 0)

        # The version itself stays in the cell, and a mod made for this game shows no warning
        assert _row(table, "a").text(2) == "1.6"
        assert _paints_of(_cell_pixels(table, "b", 2), self.RED) == 0
        assert "mismatch" in _row(table, "a").toolTip(2).casefold()

    def test_a_mismatch_the_stubs_cover_shows_the_muted_warning(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """The classic rows mark a mod made for 1.6 that RimSort's stubs
        carry on 1.7 with a grayscale warning; the column draws the same
        one for it."""
        mods = {"a": _mod("a")}
        table = self._shown_with_warnings(
            modern_table_factory, qtbot, monkeypatch, mods
        )
        _row_data(table, "a").mismatch = True
        _row_data(table, "a").soft_warning = True
        table.refresh()
        qtbot.waitUntil(lambda: _paints_of(_cell_pixels(table, "a", 2), self.BLUE) > 0)

        assert _paints_of(_cell_pixels(table, "a", 2), self.RED) == 0

    def test_a_warning_switched_off_shows_none(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        mods = {"a": _mod("a")}
        table = self._shown_with_warnings(
            modern_table_factory, qtbot, monkeypatch, mods
        )
        _row_data(table, "a").mismatch = True
        _row_data(table, "a").warning_toggled = True
        table.refresh()
        table.tree.viewport().grab()

        assert _paints_of(_cell_pixels(table, "a", 2), self.RED) == 0
        assert _paints_of(_cell_pixels(table, "a", 2), self.BLUE) == 0
        assert "mismatch" not in _row(table, "a").toolTip(2).casefold()


class TestTheColumns:
    def test_the_mod_version_and_the_game_version_are_two_columns(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        """Each version has its own column, showing one thing: the mod's
        version and the game's it was made for."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            settings={"active_columns": ["Mod Version", "Game Version"]},
        )
        row = _row(table, "a")
        header = table.tree.headerItem()
        assert [header.text(column) for column in (2, 3)] == [
            "Mod Version",
            "Game Version",
        ]
        assert row.text(2) == "2.0.1"
        assert row.text(3) == "1.6"

    def test_a_slot_saved_under_either_old_name_lands_on_its_own_column(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        """A slot saved under a split name from an earlier build shows
        that version alone, and two such slots are two columns."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            settings={"active_columns": ["Version", "Game Version", "Author"]},
        )
        header = table.tree.headerItem()
        assert [header.text(column) for column in (2, 3, 4)] == [
            "Mod Version",
            "Game Version",
            "Author",
        ]
        assert _row(table, "a").text(2) == "2.0.1"
        assert _row(table, "a").text(3) == "1.6"

    def test_a_slot_saved_under_the_joined_name_lands_on_the_mod_s_version(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        """A build under review showed both versions in one column; its
        saved slot keeps a working column, the mod's own version."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, settings={"active_columns": ["Mod/Game Version"]}
        )
        header = table.tree.headerItem()
        assert table.tree.columnCount() == 3
        assert header.text(2) == "Mod Version"
        assert _row(table, "a").text(2) == "2.0.1"

    def test_a_slot_set_twice_still_shows_twice(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        """A user may set the same column in two slots on purpose; only
        an old name that falls on a column already standing is dropped."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            settings={"active_columns": ["Author", "Author"]},
        )
        header = table.tree.headerItem()
        assert [header.text(column) for column in (2, 3)] == ["Author", "Author"]
        assert _row(table, "a").text(2) == _row(table, "a").text(3) == "Ann"

    def test_the_game_version_column_sorts_by_the_game_version(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        """The Game Version column sorts by the game's version alone: a
        mod for 1.5 stands above one for 1.6, whatever their own versions
        say, lowest first, and a second click reverses it."""
        table = _version_column_shown(
            modern_table_factory, qtbot, ONE_FOR_EACH_GAME_VERSION, "Game Version"
        )
        TestTheSortArrow._click(qtbot, table, 2)

        assert TestTheSortArrow._names(table) == ["For15", "For16"]

        TestTheSortArrow._click(qtbot, table, 2)
        assert TestTheSortArrow._names(table) == ["For16", "For15"]

    def test_the_mod_version_column_sorts_by_the_mod_s_own(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        """The Mod Version column sorts by the mod's version alone, lowest
        first: 1.0.0 before 9.9.9, and 1.9 before 1.10."""
        table = _version_column_shown(
            modern_table_factory,
            qtbot,
            {
                "tenth": _mod("tenth", mod_version="1.10"),
                "ninth": _mod("ninth", mod_version="1.9"),
                "first": _mod("first", mod_version="1.0.0"),
            },
            "Mod Version",
        )
        TestTheSortArrow._click(qtbot, table, 2)

        assert TestTheSortArrow._names(table) == ["First", "Ninth", "Tenth"]

    def test_the_newest_supported_version_is_shown(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        """Of the versions a mod was made for, the newest stands in the
        column, by number and not as words."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a", supported_versions={"1.9", "1.10", "1.6"})},
            settings={"active_columns": ["Game Version"]},
        )
        assert _row(table, "a").text(2) == "1.10"

    def test_a_mod_naming_no_version_shows_a_dash(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a", mod_version="", supported_versions=set())},
            settings={"active_columns": ["Mod Version", "Game Version"]},
        )
        row = _row(table, "a")
        assert row.text(2) == "-"
        assert row.text(3) == "-"

    def test_each_time_column_shows_one_thing(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, settings={"active_columns": SPLIT_TIME_COLUMNS}
        )
        _row_data(table, "a").updated_timestamp = WORKSHOP
        table.refresh()
        row = _row(table, "a")
        header = table.tree.headerItem()
        assert [header.text(column) for column in range(2, 7)] == [
            "Mod Version",
            "Modified Time",
            "Workshop Updated",
            "Author",
            "Folder Size",
        ]
        assert row.text(2) == "2.0.1"
        assert row.text(3) == TOUCHED_TEXT
        assert row.text(4) == WORKSHOP_TEXT
        assert row.text(5) == "Ann"
        assert row.data(3, Qt.ItemDataRole.UserRole + 2) == TOUCHED
        assert row.data(4, Qt.ItemDataRole.UserRole + 2) == WORKSHOP

    def test_a_mod_without_workshop_time_shows_no_workshop_update(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        """A local mod's folder time is not a Workshop update; the two
        columns no longer stand in for each other."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            settings={"active_columns": ["Modified Time", "Workshop Updated"]},
        )
        row = _row(table, "a")
        assert row.text(3) == "-"
        assert row.data(3, Qt.ItemDataRole.UserRole + 2) == -1

    def test_a_slot_saved_under_an_old_name_lands_on_its_column(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            settings={
                "active_columns": [
                    "Modified Time/Workshop Updated",
                    "Mod/Game Version",
                ]
            },
        )
        header = table.tree.headerItem()
        assert [header.text(column) for column in (2, 3)] == [
            "Modified Time",
            "Mod Version",
        ]


class TestTheSortArrow:
    SLOTS: ClassVar[list[str]] = ["Default", "Category", "Mod Version", "Author"]

    def test_a_click_on_the_sorted_header_flips_the_arrow(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        """The header's own arrow shows which column sorts and which way,
        with no button beside the search box."""
        table = _shown(
            modern_table_factory,
            qtbot,
            {"b": _mod("b"), "a": _mod("a")},
            settings={"active_columns": self.SLOTS},
        )
        assert not hasattr(table, "sort_button")
        header = table.tree.header()
        assert header.isSortIndicatorShown()
        assert (header.sortIndicatorSection(), header.sortIndicatorOrder()) == (
            COL_NAME,
            Qt.SortOrder.AscendingOrder,
        )

        self._click(qtbot, table, 4)
        assert header.sortIndicatorSection() == 4
        assert header.sortIndicatorOrder() == Qt.SortOrder.AscendingOrder
        # One pair of versions for both rows: the sort leaves their names in place
        assert self._names(table) == ["A", "B"]

        self._click(qtbot, table, 4)
        assert table._sort_descending is True
        assert header.sortIndicatorOrder() == Qt.SortOrder.DescendingOrder

        self._click(qtbot, table, COL_NAME)
        assert header.sortIndicatorSection() == COL_NAME
        assert header.sortIndicatorOrder() == Qt.SortOrder.AscendingOrder
        assert self._names(table) == ["A", "B"]

    def test_a_click_on_an_unsortable_header_moves_no_arrow(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a"), "b": _mod("b")},
            settings={"active_columns": self.SLOTS},
        )
        header = table.tree.header()

        self._click(qtbot, table, 4)
        self._click(qtbot, table, 2)
        self._click(qtbot, table, 3)

        assert table._sort_column == 4
        assert header.sortIndicatorSection() == 4

    @staticmethod
    def _click(qtbot: QtBot, table: ModernModsTable, column: int) -> None:
        header = table.tree.header()
        point = QPoint(
            header.sectionViewportPosition(column) + header.sectionSize(column) // 2,
            header.height() // 2,
        )
        QTest.mouseClick(
            header.viewport(),
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
            point,
        )
        qtbot.wait(10)

    @staticmethod
    def _names(table: ModernModsTable) -> list[str]:
        group = table.tree.topLevelItem(0)
        assert group is not None
        names: list[str] = []
        for index in range(group.childCount()):
            child = group.child(index)
            assert child is not None
            names.append(str(child.text(COL_NAME)))
        return names


def _drag_the_edge_of(header: QHeaderView, column: int, by: int) -> None:
    """Drag a column's right edge in the header, as the mouse does."""
    view = header.viewport()
    edge = header.sectionViewportPosition(column) + header.sectionSize(column) - 1
    start = QPoint(edge, view.height() // 2)
    QTest.mousePress(
        view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start
    )
    QTest.mouseMove(view, QPoint(edge + by // 2, start.y()))
    QTest.mouseMove(view, QPoint(edge + by, start.y()))
    QTest.mouseRelease(
        view,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        QPoint(edge + by, start.y()),
    )


class TestPanelCustomization:
    """Panel Width and Column Sizes as their own words say. Every column
    is the user's to drag, the name included. Panel Width on Fixed or
    Both lets the panel grow to hold its columns, only as far as the
    share of the window the shell gives it: beyond the share Both brings
    the scrollbar and Fixed keeps it out. On Horizontal Scrollbar the
    panel may shrink to a checkbox column and a name, and the scrollbar
    reaches the rest."""

    SLOTS: ClassVar[list[str]] = ["Default", "Author", "Folder Size", "PackageId"]
    # What the columns take when the name is at its least
    CONTENT: ClassVar[int] = _CHECK_WIDTH + _MIN_NAME_WIDTH + 4 * _SLOT_COLUMN_WIDTH
    # A share of the window that leaves the panel less than its columns take
    SHARE: ClassVar[int] = 600

    def test_the_name_resizes_like_the_other_columns(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        """The name column is dragged by its edge as any column is.
        Dragged wider than the room the viewport leaves, it keeps the
        width it was dragged to, and the scrollbar reaches what it pushed
        out."""
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a")},
            settings={"active_columns": self.SLOTS},
        )
        header = table.tree.header()
        assert header.sectionResizeMode(COL_NAME) == QHeaderView.ResizeMode.Interactive
        named = header.sectionSize(COL_NAME)

        _drag_the_edge_of(header, COL_NAME, 300)

        assert header.sectionSize(COL_NAME) == named + 300
        bar = table.tree.horizontalScrollBar()
        qtbot.waitUntil(lambda: bar.maximum() > 0 and bar.isVisible())

    def test_a_column_dragged_wider_takes_its_room_out_of_the_name(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        """Under Automatic a dragged column is given the room the name
        had, as it was when the name was Qt's own stretch section, down
        to the name's least; past that the scrollbar comes."""
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a")},
            settings={"active_columns": self.SLOTS},
        )
        # A shell bounds the panel: a column dragged past the bound is reached by scrolling
        table.set_panel_limit(table.width())
        header = table.tree.header()
        named = header.sectionSize(COL_NAME)

        _drag_the_edge_of(header, 2, 100)

        assert header.sectionSize(2) == _SLOT_COLUMN_WIDTH + 100
        assert header.sectionSize(COL_NAME) == named - 100
        assert table.tree.horizontalScrollBar().maximum() == 0

        _drag_the_edge_of(header, 2, named - _MIN_NAME_WIDTH + 60)

        assert header.sectionSize(COL_NAME) == _MIN_NAME_WIDTH
        qtbot.waitUntil(lambda: table.tree.horizontalScrollBar().maximum() > 0)

    def test_the_panel_holds_its_columns_and_shows_the_scrollbar_only_past_them(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        """Panel Width on Both, with no shell to give a share: the panel
        is never let below what its columns take. Narrowed, the name
        stops at its least and the slots keep their widths, with no
        scrollbar."""
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a")},
            settings={"active_columns": self.SLOTS},
            width=1000,
        )
        assert (
            table.tree.horizontalScrollBarPolicy()
            == Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        table.resize(400, 420)
        # The panel stops where the columns fill the viewport; the scrollbar learns it later
        qtbot.waitUntil(lambda: table.tree.viewport().width() == self.CONTENT)
        qtbot.waitUntil(lambda: table.tree.horizontalScrollBar().maximum() == 0)

        header = table.tree.header()
        assert header.sectionSize(COL_NAME) == _MIN_NAME_WIDTH
        assert [header.sectionSize(column) for column in range(2, 6)] == [
            _SLOT_COLUMN_WIDTH
        ] * 4

    def test_the_panel_grows_for_its_columns_only_up_to_its_share(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        """With a share told by the shell, Panel Width on Both lets the
        panel hold its columns only as far as that share. Past it the
        panel stays at the share and the scrollbar reaches the rest."""
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a")},
            settings={"active_columns": self.SLOTS},
            width=1000,
        )

        table.set_panel_limit(self.SHARE)
        # A window of its own takes a moment to take its new floor
        qtbot.waitUntil(lambda: table.windowHandle().minimumWidth() == self.SHARE)
        table.resize(400, 420)
        qtbot.waitUntil(lambda: table.width() == self.SHARE)

        bar = table.tree.horizontalScrollBar()
        qtbot.waitUntil(lambda: bar.maximum() > 0 and bar.isVisible())

    def test_fixed_holds_the_columns_up_to_the_same_share_without_a_scrollbar(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        """Panel Width on Fixed: the panel keeps its columns' width up to
        the share as on Both, and the scrollbar is kept out."""
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a")},
            settings={
                "active_columns": self.SLOTS,
                "modern_ui_panel_width": "fixed",
            },
            width=1000,
        )
        assert (
            table.tree.horizontalScrollBarPolicy()
            == Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        table.set_panel_limit(self.SHARE)
        qtbot.waitUntil(lambda: table.windowHandle().minimumWidth() == self.SHARE)
        table.resize(400, 420)
        qtbot.waitUntil(lambda: table.width() == self.SHARE)

        assert not table.tree.horizontalScrollBar().isVisible()

    def test_a_scrolling_panel_shrinks_and_the_name_keeps_its_least(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        """Panel Width on Horizontal Scrollbar: the panel may shrink to a
        checkbox column and a name. Wide, the name fills what the slots
        leave; narrow, it stops at its least and a scrollbar reaches the
        slots, which keep their widths."""
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a")},
            settings={
                "active_columns": self.SLOTS,
                "modern_ui_panel_width": "horizontal_scrollbar",
            },
        )
        header = table.tree.header()
        assert header.sectionResizeMode(COL_NAME) == QHeaderView.ResizeMode.Interactive
        viewport = table.tree.viewport().width()
        assert (
            header.sectionSize(COL_NAME)
            == viewport - _CHECK_WIDTH - 4 * _SLOT_COLUMN_WIDTH
        )

        table.resize(420, 420)
        qtbot.waitUntil(lambda: table.tree.viewport().width() < 440)

        assert [header.sectionSize(column) for column in range(2, 6)] == [
            _SLOT_COLUMN_WIDTH
        ] * 4
        assert header.sectionSize(COL_NAME) == _MIN_NAME_WIDTH
        assert table.tree.horizontalScrollBar().maximum() > 0

    def test_manual_leaves_the_widths_to_the_user(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        """Column Sizes on Manual: the name starts with the room the first
        viewport leaves and then stands; a wider window changes nothing,
        a dragged column keeps its width, and the panel's least width
        follows the columns."""
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a")},
            settings={
                "active_columns": self.SLOTS,
                "modern_ui_column_sizes": "manual",
            },
        )
        header = table.tree.header()
        assert header.sectionResizeMode(COL_NAME) == QHeaderView.ResizeMode.Interactive
        viewport = table.tree.viewport().width()
        named = header.sectionSize(COL_NAME)
        assert named == viewport - _CHECK_WIDTH - 4 * _SLOT_COLUMN_WIDTH

        table.resize(1200, 420)
        qtbot.waitUntil(lambda: table.tree.viewport().width() > 1100)
        assert header.sectionSize(COL_NAME) == named

        header.resizeSection(3, 240)
        assert header.sectionSize(3) == 240
        # Narrowed, the panel stops where every column still fits
        table.resize(300, 420)
        qtbot.waitUntil(lambda: table.tree.viewport().width() == viewport + 130)
        assert header.sectionSize(3) == 240
        assert header.sectionSize(COL_NAME) == named
        assert table.tree.horizontalScrollBar().maximum() == 0

    def test_a_saved_change_lays_the_columns_out_again(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a")},
            settings={"active_columns": self.SLOTS},
            width=1000,
        )
        assert table.tree.minimumWidth() > self.CONTENT

        table.settings.modern_ui_panel_width = "horizontal_scrollbar"
        table.refresh()

        # The panel may now shrink below its columns
        assert table.tree.minimumWidth() == _CHECK_WIDTH + _MIN_NAME_WIDTH


@pytest.fixture
def tooltips_shown(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Every tooltip the table asks Qt to show, in order."""
    shown: list[str] = []
    # Qt's showText takes the place before the text
    monkeypatch.setattr(
        module,
        "QToolTip",
        SimpleNamespace(showText=lambda _pos, text, *_args: shown.append(text)),
    )
    return shown


def _ask_for_a_tooltip(tree: QTreeWidget, cell: QRect) -> None:
    """Let the mouse rest over the middle of `cell`, asking for a tooltip."""
    point = cell.center()
    event = QHelpEvent(QEvent.Type.ToolTip, point, tree.viewport().mapToGlobal(point))
    QApplication.sendEvent(tree.viewport(), event)


def _cell_of(table: ModernModsTable, uuid: str, column: int) -> QRect:
    return table.tree.visualRect(table.tree.indexFromItem(_row(table, uuid), column))


class TestTheCellTooltips:
    """A cell too narrow for its text shows the whole text under the
    mouse, where the style would cut it to an ellipsis. A cell whose text
    fits shows nothing of the kind, and a cut cell keeps its own tooltip
    beneath the whole text."""

    def test_a_text_too_wide_for_its_column_shows_whole_under_the_mouse(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        tooltips_shown: list[str],
    ) -> None:
        package_id = "a.package.identifier.far.too.long.for.any.column.to.hold"
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a", package_id=package_id)},
            settings={"active_columns": ["PackageId"]},
        )
        cell = _cell_of(table, "a", table._slot_col_index["PackageId"])
        assert cell.width() < QFontMetricsF(table.tree.font()).horizontalAdvance(
            package_id
        )

        _ask_for_a_tooltip(table.tree, cell)

        assert tooltips_shown == [package_id]

    def test_a_text_that_fits_shows_nothing(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        tooltips_shown: list[str],
    ) -> None:
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a", package_id="short.id")},
            settings={"active_columns": ["PackageId"]},
        )
        cell = _cell_of(table, "a", table._slot_col_index["PackageId"])
        assert (
            QFontMetricsF(table.tree.font()).horizontalAdvance("short.id")
            < cell.width()
        )

        _ask_for_a_tooltip(table.tree, cell)

        assert tooltips_shown == []

    def test_a_name_too_wide_for_its_column_shows_whole(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        tooltips_shown: list[str],
    ) -> None:
        """The name's room is what is left after its icons, in the two
        pixels the column is shifted by, and sized by the row's own
        font. The mod's details, which the name cell always carries under
        the mouse, follow the whole name."""
        name = (
            "A mod whose name runs on and on, far past the room a narrow column leaves"
        )
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a", name=name)},
            settings={"active_columns": ["PackageId"]},
        )
        table.tree.header().resizeSection(COL_NAME, 240)
        cell = _cell_of(table, "a", COL_NAME)

        _ask_for_a_tooltip(table.tree, cell)

        assert len(tooltips_shown) == 1
        whole, details = tooltips_shown[0].split("\n\n")
        assert whole == name
        assert details.startswith("Mod: ")

    def test_a_cut_cell_keeps_its_own_tooltip_beneath_the_whole_text(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        tooltips_shown: list[str],
    ) -> None:
        """The Game Version cell carries the versions a mod was made for
        under the mouse; where its own text is cut, the whole text comes
        first and its tooltip after it."""
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a", supported_versions={"1.6"})},
            settings={"active_columns": ["Game Version"]},
        )
        column = table._slot_col_index["Game Version"]
        header = table.tree.header()
        # The column is narrowed until its text no longer fits beside the warning's place
        for width in range(header.minimumSectionSize(), 200):
            header.resizeSection(column, width)
            tooltips_shown.clear()
            _ask_for_a_tooltip(table.tree, _cell_of(table, "a", column))
            if tooltips_shown:
                break

        assert len(tooltips_shown) == 1
        whole, own = tooltips_shown[0].split("\n\n")
        assert whole == "1.6"
        assert own == "Supported Versions: 1.6"

    def test_a_name_is_measured_in_the_font_it_is_drawn_in(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
    ) -> None:
        """An inactive mod's name is drawn in italics, which run a little
        wider than the plain name: a column with room for the plain name
        and not for the italic one still shows the whole name."""
        name = (
            "An inactive mod with a long name, drawn in italics and so a little wider"
        )
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a", name=name)},
            settings={"active_columns": ["PackageId"]},
        )
        row = _row(table, "a")
        delegate = cast(TextDelegate, table.tree.itemDelegateForColumn(COL_NAME))
        index = table.tree.indexFromItem(row, COL_NAME)
        plain = QFontMetricsF(table.tree.font()).horizontalAdvance(name)
        italic = QFontMetricsF(row.font(COL_NAME)).horizontalAdvance(name)
        if italic == plain:
            pytest.skip("this machine draws italics as wide as its plain text")
        assert italic > plain

        # The first column width whose room takes the plain name
        option = QStyleOptionViewItem()
        for width in range(200, 600):
            option.rect = QRect(0, 0, width, 24)
            if delegate.text_room(option).width() >= plain:
                break

        assert plain <= delegate.text_room(option).width() < italic
        assert delegate.cut_text(option, index) == name


class TestTheFoldArrow:
    @pytest.mark.parametrize("style", ["neon", "solid"])
    def test_a_divider_s_arrow_sits_in_from_the_edge(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        qtbot: QtBot,
        style: str,
    ) -> None:
        """A category's fold arrow keeps clear of the tree's left border
        and of what follows it, the neon band or the solid block's text:
        only the surface or the block stands before and after it."""
        categories = {
            "categories": [{"name": "Core", "color": "#3b82f6", "mods": ["example.a"]}]
        }
        table = _shown(
            modern_table_factory,
            qtbot,
            {"a": _mod("a")},
            categories=categories,
            settings={"modern_ui_category_style": style},
        )
        tree = table.tree
        group = tree.topLevelItem(0)
        assert group is not None
        band = tree.visualItemRect(group)
        image = _divider_start(tree, band)
        before = _colors(image, QRect(0, 0, _BRANCH_INSET, image.height()))
        arrow = _colors(image, QRect(_BRANCH_INSET, 0, _FOLD_ARROW, image.height()))
        after = _colors(image, QRect(_BRANCH_INSET + _FOLD_ARROW, 0, 4, image.height()))
        assert arrow - before, "the arrow's ink is its own"
        assert after <= before, "nothing but the surface or the block follows"

        # The arrow follows the fold: a folded divider shows another one
        group.setExpanded(False)
        assert _divider_start(tree, tree.visualItemRect(group)) != image


class TestTheRowMarks:
    CORE: ClassVar[dict[str, Any]] = {
        "categories": [
            {"name": "Core", "color": "#3b82f6", "mods": ["example.a", "example.b"]}
        ]
    }

    def test_an_inactive_mod_s_name_is_italic_and_muted(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, list_type="Inactive"
        )
        row = _row(table, "a")
        assert row.font(COL_NAME).italic() is True
        assert row.foreground(COL_NAME).color() == current_palette().muted

    def test_an_active_mod_s_name_stands_as_it_is(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")}, list_type="Active"
        )
        row = _row(table, "a")
        assert row.font(COL_NAME).italic() is False
        assert row.foreground(COL_NAME).style() == Qt.BrushStyle.NoBrush

    def test_a_color_the_user_picked_colors_the_name_over_the_category(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        """Classic Color Visibility on: the picked color colors the name
        and stands over the category's in the Category column."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a"), "b": _mod("b")},
            categories=self.CORE,
            list_type="Active",
            settings={
                "active_columns": ["Default", "Category", "Mod Version"],
                "modern_ui_classic_color_visibility": True,
            },
        )
        _row_data(table, "a").mod_color_hand_picked = True
        _row_data(table, "a").mod_color = QColor("#ff8800")
        table.refresh()
        picked = _row(table, "a")
        other = _row(table, "b")
        assert picked.foreground(COL_NAME).color() == QColor("#ff8800")
        # The category's color, where the mod has none of its own
        assert picked.foreground(3).color() == QColor("#ff8800")
        assert other.foreground(3).color() == QColor("#3b82f6")
        assert other.foreground(COL_NAME).style() == Qt.BrushStyle.NoBrush

    @pytest.mark.parametrize("list_type", ["Active", "Inactive"])
    def test_a_picked_color_stays_hidden_until_it_is_shown(
        self, modern_table_factory: Callable[..., ModernModsTable], list_type: str
    ) -> None:
        """Classic Color Visibility off: the row reads as any member of
        its category, the picked color among the others in the list."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a"), "b": _mod("b")},
            categories=self.CORE,
            list_type=list_type,
            settings={"active_columns": ["Default", "Category", "Mod Version"]},
        )
        picked = _row_data(table, "a")
        picked.mod_color_hand_picked = True
        picked.mod_color = QColor("#ff8800")
        # An active row carries the colors the Modern UI painted it in, kept beside the picked one
        picked.mod_color_plain = QColor("#5e6f88")
        picked.mod_color_row = QColor(255, 255, 255, 0)
        table.refresh()
        hidden = _row(table, "a")
        other = _row(table, "b")
        # An inactive mod's name is italic and muted, as any other's
        assert hidden.foreground(COL_NAME).color() == other.foreground(COL_NAME).color()
        assert hidden.font(COL_NAME).italic() == other.font(COL_NAME).italic()
        assert hidden.foreground(3).color() == QColor("#3b82f6")
        assert hidden.foreground(3).color() == other.foreground(3).color()
        # The color is kept, for the day the setting shows it
        assert _row_data(table, "a").mod_color == QColor("#ff8800")

    @pytest.mark.parametrize("shown", [False, True])
    def test_a_picked_color_reaches_the_symbol_only_when_it_is_shown(
        self, modern_table_factory: Callable[..., ModernModsTable], shown: bool
    ) -> None:
        """Under Colored Symbols a mod's color lives on its symbol: a
        hidden one leaves the symbol to the row's category."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            categories=self.CORE,
            list_type="Inactive",
            symbols={"a": "glyph:star"},
            settings={
                "colored_symbols": True,
                "modern_ui_classic_color_visibility": shown,
            },
        )
        _row_data(table, "a").mod_color_hand_picked = True
        _row_data(table, "a").mod_color = QColor("#ff8800")
        table.refresh()

        color = table._symbol_color(_row_data(table, "a"), "a")

        assert color == (QColor("#ff8800") if shown else QColor("#3b82f6"))

    def test_a_picked_color_moves_onto_the_symbol_with_the_others(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        """Under Colored Symbols a mod's color lives on its symbol; a
        picked one follows the same rule and leaves the name alone."""
        table: ModernModsTable = modern_table_factory(
            {"a": _mod("a")},
            list_type="Active",
            symbols={"a": "glyph:star"},
            settings={
                "colored_symbols": True,
                "modern_ui_classic_color_visibility": True,
            },
        )
        _row_data(table, "a").mod_color_hand_picked = True
        _row_data(table, "a").mod_color = QColor("#ff8800")
        table.refresh()
        row = _row(table, "a")
        assert row.foreground(COL_NAME).style() == Qt.BrushStyle.NoBrush
        assert table._symbol_color(_row_data(table, "a"), "a") == QColor("#ff8800")


class TestCoreHoldsTheExpansions:
    def test_an_official_expansion_sits_with_core_by_default(
        self, modern_table_factory: Callable[..., ModernModsTable]
    ) -> None:
        table: ModernModsTable = modern_table_factory(
            {
                "rimworld": _mod(
                    "rimworld",
                    name="RimWorld",
                    package_id="ludeon.rimworld",
                    mod_type=ModType.LUDEON,
                ),
                "biotech": _mod(
                    "biotech",
                    name="Biotech",
                    package_id="ludeon.rimworld.biotech",
                    mod_type=ModType.LUDEON,
                ),
                "hat": _mod("hat"),
            },
            categories=DEFAULT_CATEGORIES,
        )
        group_of = {
            uuid: _row(table, uuid)
            .parent()
            .data(COL_NAME, Qt.ItemDataRole.UserRole + 1)
            for uuid in ("rimworld", "biotech", "hat")
        }
        assert group_of == {
            "rimworld": "Core",
            "biotech": "Core",
            "hat": "Uncategorized",
        }


class TestTheDefaults:
    def test_rows_are_striped_until_the_user_says_otherwise(self) -> None:
        """Alternating rows tell neighbors apart and sit under a mod's
        color, so they are on from the start; the setting turns them off."""
        assert Settings().modern_ui_striped_rows is True
