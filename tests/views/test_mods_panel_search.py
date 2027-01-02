from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import Qt

from app.models.metadata.metadata_structure import (
    AboutXmlMod,
    CaseInsensitiveStr,
    ListedMod,
)
from app.models.settings import Settings
from app.utils.constants import MODERN_PROFILE
from app.utils.custom_list_widget_item import CustomListWidgetItem
from app.utils.custom_list_widget_item_metadata import CustomListWidgetItemMetadata
from app.views.mods_panel import ModsPanel


def _add_mod_item(panel: ModsPanel, list_type: str, path: str) -> CustomListWidgetItem:
    mod_list = (
        panel.active_mods_list if list_type == "Active" else panel.inactive_mods_list
    )
    data = object.__new__(CustomListWidgetItemMetadata)
    data.path = path
    data.filtered = False
    data.invalid = False
    data.mod_tags = []
    item = CustomListWidgetItem()
    item.setData(Qt.ItemDataRole.UserRole, data, avoid_emit=True)
    mod_list.addItem(item)
    return item


@pytest.mark.parametrize("list_type", ["Active", "Inactive"])
def test_author_search_filters_mods_case_insensitively(
    qtbot: object, list_type: str
) -> None:
    settings = Settings()
    matching_path = "/mods/matching"
    other_path = "/mods/other"
    matching_mod = AboutXmlMod(
        name="Matching Mod",
        package_id=CaseInsensitiveStr("example.matching"),
        authors=["Jane Doe", "Second Author"],
    )
    other_mod = AboutXmlMod(
        name="Other Mod",
        package_id=CaseInsensitiveStr("example.other"),
        authors=["Someone Else"],
    )
    metadata = MagicMock()
    metadata.mods_metadata = {
        matching_path: matching_mod,
        other_path: other_mod,
    }
    metadata.get_mod.side_effect = metadata.mods_metadata.get

    panel = ModsPanel(settings, metadata)
    qtbot.addWidget(panel)  # type: ignore[attr-defined]
    mod_list = (
        panel.active_mods_list if list_type == "Active" else panel.inactive_mods_list
    )
    search_filter = (
        panel.active_mods_search_filter
        if list_type == "Active"
        else panel.inactive_mods_search_filter
    )
    matching_item = _add_mod_item(panel, list_type, matching_path)
    other_item = _add_mod_item(panel, list_type, other_path)
    mod_list.paths = [matching_path, other_path]
    mod_list.check_widgets_visible = MagicMock()  # type: ignore[method-assign]
    search_filter.setCurrentText(panel.tr("Author(s)"))

    panel.signal_search_and_filters(list_type, "jAnE")

    assert not matching_item.isHidden()
    assert other_item.isHidden()


@pytest.mark.parametrize(
    "mod",
    [
        AboutXmlMod(
            name="No Author Mod",
            package_id=CaseInsensitiveStr("example.noauthor"),
        ),
        ListedMod(name="Invalid Mod"),
    ],
)
def test_author_search_filters_mods_without_authors(
    qtbot: object, mod: AboutXmlMod | ListedMod
) -> None:
    settings = Settings()
    path = "/mods/no-author"
    metadata = MagicMock()
    metadata.mods_metadata = {path: mod}
    metadata.get_mod.side_effect = metadata.mods_metadata.get

    panel = ModsPanel(settings, metadata)
    qtbot.addWidget(panel)  # type: ignore[attr-defined]
    item = _add_mod_item(panel, "Active", path)
    panel.active_mods_list.paths = [path]
    panel.active_mods_list.check_widgets_visible = MagicMock()  # type: ignore[method-assign]
    panel.active_mods_search_filter.setCurrentText(panel.tr("Author(s)"))

    panel.signal_search_and_filters("Active", "author")

    assert item.isHidden()


def test_the_modern_active_list_takes_its_field_from_a_prefix(
    qtbot: object,
) -> None:
    """Under the Modern UI the active list has no search-by box: a prefix
    names the field, and the box left on Name decides nothing."""
    settings = Settings()
    settings.profile_format = MODERN_PROFILE
    matching_mod = AboutXmlMod(
        name="Annex",
        package_id=CaseInsensitiveStr("example.matching"),
        authors=["Jane Doe"],
    )
    other_mod = AboutXmlMod(
        name="Jane's Other",
        package_id=CaseInsensitiveStr("example.other"),
        authors=["Someone Else"],
    )
    metadata = MagicMock()
    metadata.mods_metadata = {
        "/mods/matching": matching_mod,
        "/mods/other": other_mod,
    }
    metadata.get_mod.side_effect = metadata.mods_metadata.get
    panel = ModsPanel(settings, metadata)
    qtbot.addWidget(panel)  # type: ignore[attr-defined]
    matching_item = _add_mod_item(panel, "Active", "/mods/matching")
    other_item = _add_mod_item(panel, "Active", "/mods/other")
    panel.active_mods_list.paths = ["/mods/matching", "/mods/other"]
    panel.active_mods_list.check_widgets_visible = MagicMock()  # type: ignore[method-assign]
    assert panel.active_mods_search_filter.currentText() == panel.tr("Name")

    panel.signal_search_and_filters("Active", "author:jane")

    assert not matching_item.isHidden()
    assert other_item.isHidden()


def test_the_modern_active_list_forgives_a_typo_and_joins_terms(
    qtbot: object,
) -> None:
    settings = Settings()
    settings.profile_format = MODERN_PROFILE
    first = AboutXmlMod(
        name="Vanilla Framework Expanded",
        package_id=CaseInsensitiveStr("example.vfe"),
        authors=["Oskar"],
    )
    second = AboutXmlMod(
        name="Vanilla Cooking Expanded",
        package_id=CaseInsensitiveStr("example.vce"),
        authors=["Oskar"],
    )
    metadata = MagicMock()
    metadata.mods_metadata = {"/mods/first": first, "/mods/second": second}
    metadata.get_mod.side_effect = metadata.mods_metadata.get
    panel = ModsPanel(settings, metadata)
    qtbot.addWidget(panel)  # type: ignore[attr-defined]
    first_item = _add_mod_item(panel, "Active", "/mods/first")
    second_item = _add_mod_item(panel, "Active", "/mods/second")
    panel.active_mods_list.paths = ["/mods/first", "/mods/second"]
    panel.active_mods_list.check_widgets_visible = MagicMock()  # type: ignore[method-assign]

    panel.signal_search_and_filters("Active", "vanila framewerk")

    assert not first_item.isHidden()
    assert second_item.isHidden()

    panel.signal_search_and_filters("Active", "vanila author:nobody")

    assert first_item.isHidden()


def test_the_modern_active_list_searches_the_notes_by_prefix(
    qtbot: object,
) -> None:
    settings = Settings()
    settings.profile_format = MODERN_PROFILE
    mod = AboutXmlMod(name="A Mod", package_id=CaseInsensitiveStr("example.a"))
    metadata = MagicMock()
    metadata.mods_metadata = {"/mods/a": mod}
    metadata.get_mod.side_effect = metadata.mods_metadata.get
    panel = ModsPanel(settings, metadata)
    qtbot.addWidget(panel)  # type: ignore[attr-defined]
    item = _add_mod_item(panel, "Active", "/mods/a")
    panel.active_mods_list.paths = ["/mods/a"]
    panel.active_mods_list.check_widgets_visible = MagicMock()  # type: ignore[method-assign]
    notes = MagicMock(return_value=set[str]())
    panel.search_mod_notes = notes  # type: ignore[method-assign]

    panel.signal_search_and_filters("Active", "notes:greeting")

    assert item.isHidden()
    notes.assert_called_once_with("greeting")

    # A mod without a path is asked for by the empty path
    notes.return_value = {""}
    panel.signal_search_and_filters("Active", "notes:greeting")

    assert not item.isHidden()
