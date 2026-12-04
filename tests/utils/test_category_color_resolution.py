"""Tests for the category-color resolution behind the metadata layer.

A mod's category membership colors it in both profiles when it carries
no hand-picked color; the resolver matches package id and name against
the categories file, reads the file once per change (mtime-keyed cache),
and the metadata constructor records mod_color_hand_picked so styling
passes keep their hands off explicit colors.
"""

from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtGui import QColor

from app.controllers.metadata_db_controller import AuxMetadataController
from app.utils.custom_list_widget_item_metadata import (
    _CATEGORY_COLOR_CACHE,
    CustomListWidgetItemMetadata,
    _category_color_for,
)

MODULE = "app.utils.custom_list_widget_item_metadata"

CATEGORY_FILE = {
    "categories": [
        {
            "name": "Core",
            "color": "#ef4444",
            "mods": ["rimworld.core", "Harmony"],
        },
        {
            "name": "UI",
            "color": "#10b981",
            "mods": ["someone.ui"],
        },
    ]
}


def _write_categories(tmp_path: Path, content: dict[str, Any]) -> str:
    import json

    target = tmp_path / "categories.json"
    target.write_text(json.dumps(content), encoding="utf-8")
    return str(target)


@pytest.fixture(autouse=True)
def _clean_cache() -> Any:
    _CATEGORY_COLOR_CACHE.clear()
    yield
    _CATEGORY_COLOR_CACHE.clear()


def _mod(package_id: str = "", name: str = "") -> MagicMock:
    mod = MagicMock()
    mod.package_id = package_id
    mod.name = name
    return mod


class TestCategoryColorFor:
    def test_package_id_match_returns_the_category_color(self, tmp_path: Path) -> None:
        categories_file = _write_categories(tmp_path, CATEGORY_FILE)
        settings = MagicMock(categories_file=categories_file)
        with patch(f"{MODULE}.MetadataController.instance") as instance:
            instance.return_value.get_mod.return_value = _mod(
                package_id="RimWorld.Core", name="Unrelated Name"
            )
            assert _category_color_for(settings, "/mods/core") == QColor("#ef4444")

    def test_name_match_returns_the_category_color(self, tmp_path: Path) -> None:
        categories_file = _write_categories(tmp_path, CATEGORY_FILE)
        settings = MagicMock(categories_file=categories_file)
        with patch(f"{MODULE}.MetadataController.instance") as instance:
            instance.return_value.get_mod.return_value = _mod(
                package_id="", name="harmony"
            )
            assert _category_color_for(settings, "/mods/harmony") == QColor("#ef4444")

    def test_unmatched_mod_returns_none(self, tmp_path: Path) -> None:
        categories_file = _write_categories(tmp_path, CATEGORY_FILE)
        settings = MagicMock(categories_file=categories_file)
        with patch(f"{MODULE}.MetadataController.instance") as instance:
            instance.return_value.get_mod.return_value = _mod(
                package_id="other.mod", name="Other"
            )
            assert _category_color_for(settings, "/mods/other") is None

    def test_missing_file_returns_none(self, tmp_path: Path) -> None:
        settings = MagicMock(categories_file=str(tmp_path / "absent.json"))
        assert _category_color_for(settings, "/mods/core") is None

    def test_invalid_and_empty_colors_are_skipped(self, tmp_path: Path) -> None:
        content = {
            "categories": [
                {"name": "Broken", "color": "notacolor", "mods": ["broken.mod"]},
                {"name": "Empty", "color": "", "mods": ["empty.mod"]},
                {"name": "Good", "color": "#3b82f6", "mods": ["broken.mod"]},
            ]
        }
        categories_file = _write_categories(tmp_path, content)
        settings = MagicMock(categories_file=categories_file)
        with patch(f"{MODULE}.MetadataController.instance") as instance:
            instance.return_value.get_mod.return_value = _mod(
                package_id="broken.mod", name=""
            )
            assert _category_color_for(settings, "/mods/broken") == QColor("#3b82f6")

    def test_the_file_is_read_once_until_it_changes(self, tmp_path: Path) -> None:
        categories_file = _write_categories(tmp_path, CATEGORY_FILE)
        settings = MagicMock(categories_file=categories_file)
        with (
            patch(f"{MODULE}.MetadataController.instance") as instance,
            patch(f"{MODULE}.load_categories", wraps=None) as loader,
        ):
            instance.return_value.get_mod.return_value = _mod(
                package_id="rimworld.core", name=""
            )
            loader.side_effect = lambda _arg: CATEGORY_FILE
            _category_color_for(settings, "/mods/a")
            _category_color_for(settings, "/mods/a")
            assert loader.call_count == 1
            # A change to the file invalidates the cache
            import os

            stamp = os.path.getmtime(categories_file) + 5
            os.utime(categories_file, (stamp, stamp))
            _category_color_for(settings, "/mods/a")
            assert loader.call_count == 2


def _metadata(
    tmp_path: Path,
    mod: MagicMock,
    mod_color: QColor | None,
    categories_file: str | None,
) -> CustomListWidgetItemMetadata:
    db_path = tmp_path / "category_color.db"
    controller = AuxMetadataController(db_path)
    settings = MagicMock(
        categories_file=categories_file or "",
        mod_list_updated_indicator=False,
    )
    with patch(f"{MODULE}.MetadataController.instance") as instance:
        instance.return_value.get_mod.return_value = mod
        instance.return_value.is_version_mismatch.return_value = False
        instance.return_value.has_alternative_mod.return_value = None
        return CustomListWidgetItemMetadata(
            path="/mods/a",
            settings=settings,
            mod_color=mod_color,
            aux_metadata_controller=controller,
        )


class TestHandPickedPrecedence:
    def test_an_explicit_color_wins_and_sets_the_flag(self, tmp_path: Path) -> None:
        categories_file = _write_categories(tmp_path, CATEGORY_FILE)
        metadata = _metadata(
            tmp_path,
            _mod(package_id="rimworld.core", name="Harmony"),
            QColor("#ffd700"),
            categories_file,
        )
        assert metadata.mod_color_hand_picked is True
        assert metadata.mod_color == QColor("#ffd700")

    def test_an_explicit_color_never_consults_the_category(
        self, tmp_path: Path
    ) -> None:
        categories_file = _write_categories(tmp_path, CATEGORY_FILE)
        with patch(f"{MODULE}._category_color_for") as resolver:
            metadata = _metadata(
                tmp_path,
                _mod(package_id="rimworld.core", name="Harmony"),
                QColor("#ffd700"),
                categories_file,
            )
            assert metadata.mod_color_hand_picked is True
            resolver.assert_not_called()

    def test_a_mod_without_a_color_takes_its_category_color(
        self, tmp_path: Path
    ) -> None:
        categories_file = _write_categories(tmp_path, CATEGORY_FILE)
        metadata = _metadata(
            tmp_path,
            _mod(package_id="rimworld.core", name="Harmony"),
            None,
            categories_file,
        )
        # The flag stays false: a category color is not a hand-picked one
        assert metadata.mod_color_hand_picked is False
        assert metadata.mod_color == QColor("#ef4444")
