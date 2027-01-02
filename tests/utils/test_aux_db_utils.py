"""Tests for the aux DB color paths.

The color writers are upserts: a mod without an existing entry gets one
created, so Match colors and membership colors persist for inactive mods
too (an update on a missing row used to be a silent no-op). The loader
and both writers accept only solid colors: gradient CSS that once leaked
into the database rendered as black bars on every affected row.
"""

from collections.abc import Generator
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from PySide6.QtGui import QColor

from app.controllers.metadata_db_controller import AuxMetadataController
from app.utils.aux_db_utils import (
    auxdb_get_ignored_issues,
    auxdb_get_mod_color,
    auxdb_update_all_mod_colors,
    auxdb_update_ignored_issues,
    auxdb_update_mod_color,
)

GRADIENT_CSS = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff0000)"


@pytest.fixture()
def temp_db(tmp_path: Path) -> Generator[AuxMetadataController]:
    db_path = tmp_path / "aux_test.db"
    # Created before the engine connects: creating it inside sqlite's open stalls at times
    import sqlite3

    sqlite3.connect(str(db_path)).close()
    controller = AuxMetadataController(db_path)
    yield controller


def _gradient_like_color() -> Any:
    """A QColor-like object whose name() is gradient CSS, the way a
    GradientColor leaks into the writers."""
    fake = MagicMock()
    fake.name.return_value = GRADIENT_CSS
    return fake


class TestGetModColor:
    def test_solid_color_loads(self, temp_db: AuxMetadataController) -> None:
        auxdb_update_mod_color(MagicMock(), "/mods/a", QColor("#10b981"), temp_db)
        loaded = auxdb_get_mod_color(MagicMock(), "/mods/a", temp_db)
        assert loaded == QColor("#10b981")

    def test_gradient_css_never_loads(self, temp_db: AuxMetadataController) -> None:
        """A leaked gradient value reads back as None instead of painting
        black bars on the row."""
        with temp_db.Session() as session:
            entry = temp_db.get_or_create(session, "/mods/a")
            entry.color_hex = GRADIENT_CSS
            session.commit()
        assert auxdb_get_mod_color(MagicMock(), "/mods/a", temp_db) is None

    def test_missing_entry_returns_none(self, temp_db: AuxMetadataController) -> None:
        assert auxdb_get_mod_color(MagicMock(), "/mods/missing", temp_db) is None

    def test_null_color_returns_none(self, temp_db: AuxMetadataController) -> None:
        auxdb_update_mod_color(MagicMock(), "/mods/a", None, temp_db)
        assert auxdb_get_mod_color(MagicMock(), "/mods/a", temp_db) is None


class TestUpdateModColor:
    def test_write_creates_a_missing_entry(
        self, temp_db: AuxMetadataController
    ) -> None:
        """The upsert: a mod with no row gets one, its color persists."""
        auxdb_update_mod_color(MagicMock(), "/mods/new", QColor("#ef4444"), temp_db)
        assert auxdb_get_mod_color(MagicMock(), "/mods/new", temp_db) == QColor(
            "#ef4444"
        )

    def test_write_updates_an_existing_entry(
        self, temp_db: AuxMetadataController
    ) -> None:
        auxdb_update_mod_color(MagicMock(), "/mods/a", QColor("#ef4444"), temp_db)
        auxdb_update_mod_color(MagicMock(), "/mods/a", QColor("#3b82f6"), temp_db)
        assert auxdb_get_mod_color(MagicMock(), "/mods/a", temp_db) == QColor("#3b82f6")

    def test_none_clears_the_color(self, temp_db: AuxMetadataController) -> None:
        auxdb_update_mod_color(MagicMock(), "/mods/a", QColor("#ef4444"), temp_db)
        auxdb_update_mod_color(MagicMock(), "/mods/a", None, temp_db)
        assert auxdb_get_mod_color(MagicMock(), "/mods/a", temp_db) is None

    def test_gradient_color_is_rejected(self, temp_db: AuxMetadataController) -> None:
        """A gradient-named color stores nothing: only solid colors
        persist."""
        auxdb_update_mod_color(MagicMock(), "/mods/a", _gradient_like_color(), temp_db)
        assert auxdb_get_mod_color(MagicMock(), "/mods/a", temp_db) is None


class TestUpdateAllModColors:
    def test_missing_rows_are_inserted_not_lost(
        self, temp_db: AuxMetadataController
    ) -> None:
        """bulk_update_mappings touches only existing rows; the missing
        mods are inserted first so their colors survive."""
        auxdb_update_mod_color(
            MagicMock(), "/mods/existing", QColor("#111111"), temp_db
        )
        auxdb_update_all_mod_colors(
            MagicMock(),
            {
                "/mods/existing": QColor("#222222"),
                "/mods/brand_new": QColor("#333333"),
            },
            temp_db,
        )
        assert auxdb_get_mod_color(MagicMock(), "/mods/existing", temp_db) == QColor(
            "#222222"
        )
        assert auxdb_get_mod_color(MagicMock(), "/mods/brand_new", temp_db) == QColor(
            "#333333"
        )

    def test_gradient_values_store_nothing(
        self, temp_db: AuxMetadataController
    ) -> None:
        auxdb_update_all_mod_colors(
            MagicMock(),
            {"/mods/a": _gradient_like_color(), "/mods/b": QColor("#10b981")},
            temp_db,
        )
        assert auxdb_get_mod_color(MagicMock(), "/mods/a", temp_db) is None
        assert auxdb_get_mod_color(MagicMock(), "/mods/b", temp_db) == QColor("#10b981")

    def test_none_clears_every_listed_color(
        self, temp_db: AuxMetadataController
    ) -> None:
        auxdb_update_mod_color(MagicMock(), "/mods/a", QColor("#ef4444"), temp_db)
        auxdb_update_all_mod_colors(MagicMock(), {"/mods/a": None}, temp_db)
        assert auxdb_get_mod_color(MagicMock(), "/mods/a", temp_db) is None


class TestIgnoredIssues:
    def test_a_mod_s_ignored_issues_are_kept_and_read_back(
        self, temp_db: AuxMetadataController
    ) -> None:
        auxdb_update_ignored_issues(
            MagicMock(), "/mods/a", {"version", "load_order"}, temp_db
        )

        assert auxdb_get_ignored_issues(MagicMock(), "/mods/a", temp_db) == {
            "version",
            "load_order",
        }

    def test_a_mod_without_a_row_has_none_and_gets_one_when_it_is_given(
        self, temp_db: AuxMetadataController
    ) -> None:
        assert auxdb_get_ignored_issues(MagicMock(), "/mods/never", temp_db) == set()

        auxdb_update_ignored_issues(MagicMock(), "/mods/new", {"version"}, temp_db)

        assert auxdb_get_ignored_issues(MagicMock(), "/mods/new", temp_db) == {
            "version"
        }
        auxdb_update_ignored_issues(MagicMock(), "/mods/new", set(), temp_db)
        assert auxdb_get_ignored_issues(MagicMock(), "/mods/new", temp_db) == set()
