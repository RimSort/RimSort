"""Tests for where a mod's symbol is stored and how it is resolved.

A hand-picked symbol lives in the auxiliary database and wins; a mod
without one takes the symbol of its category. Databases written before
symbols existed gain the column when they are opened.
"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Generator
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from app.controllers.metadata_db_controller import AuxMetadataController
from app.models.metadata.metadata_db import AuxMetadataEntry
from app.utils.aux_db_utils import (
    auxdb_get_mod_color,
    auxdb_get_mod_symbol,
    auxdb_update_mod_symbols,
)
from app.utils.custom_list_widget_item_metadata import (
    _CATEGORY_COLOR_CACHE,
    CustomListWidgetItemMetadata,
    _category_color_for,
    _category_symbol_for,
)

MODULE = "app.utils.custom_list_widget_item_metadata"

# The auxiliary table as a RimSort from before symbols wrote it
LEGACY_TABLE = (
    "CREATE TABLE auxiliary_metadata ("
    "  path TEXT PRIMARY KEY, "
    "  type TEXT, "
    "  published_file_id TEXT, "
    "  acf_time_touched INTEGER, "
    "  acf_time_updated INTEGER, "
    "  external_time_created INTEGER, "
    "  external_time_updated INTEGER, "
    "  user_notes TEXT, "
    "  color_hex TEXT, "
    "  ignore_warnings BOOLEAN, "
    "  outdated BOOLEAN, "
    "  db_time_touched DATETIME"
    ")"
)

Database = tuple[AuxMetadataController, Path]


def _columns(db_path: Path) -> set[str]:
    connection = sqlite3.connect(db_path)
    try:
        table_info = connection.execute("PRAGMA table_info(auxiliary_metadata)")
        return {str(row[1]) for row in table_info}
    finally:
        connection.close()


def _settings(
    controller: AuxMetadataController, categories_file: str = ""
) -> MagicMock:
    return MagicMock(
        categories_file=categories_file,
        mod_list_updated_indicator=False,
        aux_db_controller=controller,
    )


def _write_categories(tmp_path: Path, content: dict[str, Any]) -> str:
    target = tmp_path / "categories.json"
    target.write_text(json.dumps(content), encoding="utf-8")
    return str(target)


def _mod(package_id: str = "", name: str = "") -> MagicMock:
    mod = MagicMock()
    mod.package_id = package_id
    mod.name = name
    return mod


@pytest.fixture()
def database(tmp_path: Path) -> Generator[Database]:
    db_path = tmp_path / "symbols.db"
    yield AuxMetadataController(db_path), db_path


@pytest.fixture(autouse=True)
def _clean_category_cache() -> Generator[None]:
    _CATEGORY_COLOR_CACHE.clear()
    yield
    _CATEGORY_COLOR_CACHE.clear()


class TestTheColumn:
    def test_a_new_database_has_the_symbol_column(self, database: Database) -> None:
        _controller, db_path = database
        assert "symbol" in _columns(db_path)

    def test_a_database_from_before_symbols_gains_the_column(
        self, tmp_path: Path
    ) -> None:
        db_path = tmp_path / "legacy.db"
        connection = sqlite3.connect(db_path)
        connection.execute(LEGACY_TABLE)
        connection.execute(
            "INSERT INTO auxiliary_metadata (path, color_hex, user_notes) "
            "VALUES (?, ?, ?)",
            ("/mods/old", "#ef4444", "kept"),
        )
        connection.commit()
        connection.close()
        assert "symbol" not in _columns(db_path)

        reopened = AuxMetadataController(db_path)

        assert "symbol" in _columns(db_path)
        with reopened.Session() as session:
            old = reopened.get(session, "/mods/old")
            assert old is not None
            # What the older RimSort wrote is still there
            assert old.color_hex == "#ef4444"
            assert old.user_notes == "kept"
            assert old.symbol is None
            old.symbol = "glyph:star"
            session.commit()
        with reopened.Session() as session:
            again = reopened.get(session, "/mods/old")
            assert again is not None
            assert again.symbol == "glyph:star"

    def test_opening_twice_changes_nothing(self, tmp_path: Path) -> None:
        db_path = tmp_path / "twice.db"
        AuxMetadataController(db_path)
        first = _columns(db_path)
        AuxMetadataController(db_path)
        assert _columns(db_path) == first


class TestTheAuxHelpers:
    def test_a_mod_without_a_row_carries_no_symbol(self, database: Database) -> None:
        controller, _db_path = database
        assert (
            auxdb_get_mod_symbol(_settings(controller), "/mods/none", controller)
            is None
        )

    def test_a_stored_symbol_reads_back(self, database: Database) -> None:
        controller, _db_path = database
        settings = _settings(controller)
        auxdb_update_mod_symbols(
            settings, {"/mods/a": "glyph:star", "/mods/b": "letter:B"}, controller
        )
        assert auxdb_get_mod_symbol(settings, "/mods/a", controller) == "glyph:star"
        assert auxdb_get_mod_symbol(settings, "/mods/b", controller) == "letter:B"

    def test_the_symbols_leave_the_colors_alone(self, database: Database) -> None:
        controller, _db_path = database
        settings = _settings(controller)
        with controller.Session() as session:
            controller.get_or_create(session, "/mods/a").color_hex = "#10b981"
            session.commit()
        auxdb_update_mod_symbols(settings, {"/mods/a": "digit:3"}, controller)
        color = auxdb_get_mod_color(settings, "/mods/a", controller)
        assert color is not None
        assert color.name() == "#10b981"

    def test_an_identifier_this_build_does_not_know_reads_as_no_symbol(
        self, database: Database
    ) -> None:
        controller, _db_path = database
        settings = _settings(controller)
        with controller.Session() as session:
            controller.get_or_create(session, "/mods/a").symbol = "glyph:nonsense"
            session.commit()
        assert auxdb_get_mod_symbol(settings, "/mods/a", controller) is None

    def test_none_clears_a_symbol_and_so_does_an_unknown_value(
        self, database: Database
    ) -> None:
        controller, _db_path = database
        settings = _settings(controller)
        auxdb_update_mod_symbols(
            settings, {"/mods/a": "glyph:star", "/mods/b": "glyph:star"}, controller
        )
        auxdb_update_mod_symbols(
            settings, {"/mods/a": None, "/mods/b": "not a symbol"}, controller
        )
        assert auxdb_get_mod_symbol(settings, "/mods/a", controller) is None
        assert auxdb_get_mod_symbol(settings, "/mods/b", controller) is None
        with controller.Session() as session:
            rows = session.query(AuxMetadataEntry).all()
            assert sorted(row.path for row in rows) == ["/mods/a", "/mods/b"]

    def test_a_custom_slot_is_kept_even_while_it_holds_no_image(
        self, database: Database
    ) -> None:
        # The image may be imported later; the choice stays
        controller, _db_path = database
        settings = _settings(controller)
        auxdb_update_mod_symbols(settings, {"/mods/a": "custom:7"}, controller)
        assert auxdb_get_mod_symbol(settings, "/mods/a", controller) == "custom:7"


def _metadata(
    controller: AuxMetadataController,
    mod: MagicMock,
    categories_file: str = "",
    mod_symbol: str | None = None,
) -> CustomListWidgetItemMetadata:
    with patch(f"{MODULE}.MetadataController.instance") as instance:
        instance.return_value.get_mod.return_value = mod
        instance.return_value.is_version_mismatch.return_value = False
        instance.return_value.has_alternative_mod.return_value = None
        return CustomListWidgetItemMetadata(
            path="/mods/a",
            settings=_settings(controller, categories_file),
            mod_symbol=mod_symbol,
            aux_metadata_controller=controller,
        )


class TestResolution:
    def test_a_stored_symbol_wins_and_sets_the_flag(self, database: Database) -> None:
        controller, _db_path = database
        auxdb_update_mod_symbols(
            _settings(controller), {"/mods/a": "glyph:star"}, controller
        )
        with patch(f"{MODULE}._category_symbol_for") as resolver:
            metadata = _metadata(controller, _mod("a.b", "A Bee"))
        assert metadata.mod_symbol == "glyph:star"
        assert metadata.mod_symbol_hand_picked is True
        resolver.assert_not_called()

    def test_a_mod_without_its_own_symbol_takes_its_category_symbol(
        self, database: Database, tmp_path: Path
    ) -> None:
        controller, _db_path = database
        categories_file = _write_categories(
            tmp_path,
            {
                "categories": [
                    {
                        "name": "Core",
                        "color": "#ef4444",
                        "symbol": "letter:B",
                        "mods": ["a.b"],
                    }
                ]
            },
        )
        metadata = _metadata(controller, _mod("A.B", "Unrelated"), categories_file)
        assert metadata.mod_symbol == "letter:B"
        # The flag stays false: a category symbol is not a hand-picked one
        assert metadata.mod_symbol_hand_picked is False
        # The category's color still follows the mod beside its symbol
        assert metadata.mod_color is not None
        assert metadata.mod_color.name() == "#ef4444"

    def test_a_category_without_a_symbol_leaves_the_mod_without_one(
        self, database: Database, tmp_path: Path
    ) -> None:
        controller, _db_path = database
        categories_file = _write_categories(
            tmp_path,
            {"categories": [{"name": "Core", "color": "#ef4444", "mods": ["a.b"]}]},
        )
        metadata = _metadata(controller, _mod("a.b", ""), categories_file)
        assert metadata.mod_symbol is None
        assert metadata.mod_symbol_hand_picked is False

    def test_the_package_id_is_tried_before_the_name(
        self, database: Database, tmp_path: Path
    ) -> None:
        controller, _db_path = database
        categories_file = _write_categories(
            tmp_path,
            {
                "categories": [
                    {
                        "name": "X",
                        "color": "#111111",
                        "symbol": "glyph:star",
                        "mods": ["a.b"],
                    },
                    {
                        "name": "Y",
                        "color": "#222222",
                        "symbol": "letter:C",
                        "mods": ["bee"],
                    },
                ]
            },
        )
        settings = _settings(controller, categories_file)
        with patch(f"{MODULE}.MetadataController.instance") as instance:
            instance.return_value.get_mod.return_value = _mod("A.B", "Bee")
            assert _category_symbol_for(settings, "/mods/a") == "glyph:star"

    def test_an_unknown_category_symbol_is_passed_over(
        self, database: Database, tmp_path: Path
    ) -> None:
        controller, _db_path = database
        categories_file = _write_categories(
            tmp_path,
            {
                "categories": [
                    {
                        "name": "X",
                        "color": "#111111",
                        "symbol": "nonsense",
                        "mods": ["a.b"],
                    },
                    {
                        "name": "Y",
                        "color": "#222222",
                        "symbol": "digit:2",
                        "mods": ["a.b"],
                    },
                ]
            },
        )
        settings = _settings(controller, categories_file)
        with patch(f"{MODULE}.MetadataController.instance") as instance:
            instance.return_value.get_mod.return_value = _mod("a.b", "")
            assert _category_symbol_for(settings, "/mods/a") == "digit:2"

    def test_color_and_symbol_come_from_one_read_of_the_file(
        self, database: Database, tmp_path: Path
    ) -> None:
        controller, _db_path = database
        categories_file = _write_categories(
            tmp_path,
            {
                "categories": [
                    {
                        "name": "Core",
                        "color": "#ef4444",
                        "symbol": "glyph:star",
                        "mods": ["a.b"],
                    }
                ]
            },
        )
        content = json.loads(Path(categories_file).read_text(encoding="utf-8"))
        settings = _settings(controller, categories_file)
        with (
            patch(f"{MODULE}.MetadataController.instance") as instance,
            patch(f"{MODULE}.load_categories", wraps=None) as loader,
        ):
            instance.return_value.get_mod.return_value = _mod("a.b", "")
            loader.side_effect = lambda _arg: content
            color = _category_color_for(settings, "/mods/a")
            assert color is not None
            assert color.name() == "#ef4444"
            assert _category_symbol_for(settings, "/mods/a") == "glyph:star"
            assert loader.call_count == 1
