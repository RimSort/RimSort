from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import QMenu
from pytestqt.qtbot import QtBot

from app.models.metadata.metadata_structure import (
    AboutXmlMod,
    CaseInsensitiveStr,
    ModType,
    SteamDbEntry,
    SteamDbEntryBlacklist,
    SteamDbSchema,
)
from app.models.settings import Settings
from app.utils.custom_list_widget_item import CustomListWidgetItem
from app.utils.custom_list_widget_item_metadata import CustomListWidgetItemMetadata
from app.views.mods_panel import ModListWidget

PFID = "123456789"
ADD = "Add mod to SteamDB blacklist"
REMOVE = "Remove mod from SteamDB blacklist"


def _open_context_menu(
    qtbot: QtBot,
    monkeypatch: pytest.MonkeyPatch,
    path: Path,
    database: dict[str, SteamDbEntry],
) -> set[str]:
    """Right-click a Workshop mod and return the texts of the offered actions."""
    mod = AboutXmlMod(
        name="Workshop Mod",
        package_id=CaseInsensitiveStr("example.workshop"),
        _mod_path=path,
        _mod_type=ModType.STEAM_WORKSHOP,
    )
    metadata = MagicMock()
    metadata.get_mod.return_value = mod
    metadata.steam_db = SteamDbSchema(database=database)
    mod_list = ModListWidget("Inactive", Settings(), metadata)
    qtbot.addWidget(mod_list)

    data = object.__new__(CustomListWidgetItemMetadata)
    data.path = str(path)
    item = CustomListWidgetItem()
    item.setData(Qt.ItemDataRole.UserRole, data, avoid_emit=True)
    mod_list.addItem(item)
    item.setSelected(True)
    monkeypatch.setattr(mod_list, "itemAt", lambda _pos: item)

    texts: set[str] = set()

    class RecordingMenu(QMenu):
        def addAction(self, *args: Any, **kwargs: Any) -> Any:
            texts.add(args[0].text())
            return super().addAction(*args, **kwargs)

        def exec_(self, *_args: Any, **_kwargs: Any) -> Any:
            return None

    monkeypatch.setattr("app.views.mods_panel.QMenu", RecordingMenu)
    mod_list.eventFilter(mod_list, QEvent(QEvent.Type.ContextMenu))
    return texts


@pytest.mark.parametrize(
    ("database", "expected"),
    [
        ({}, set()),
        ({"1": SteamDbEntry()}, {ADD}),
        ({PFID: SteamDbEntry()}, {ADD}),
        ({PFID: SteamDbEntry(blacklist=SteamDbEntryBlacklist(value=True))}, {REMOVE}),
    ],
    ids=["no database", "not in database", "not blacklisted", "blacklisted"],
)
def test_context_menu_offers_matching_blacklist_action(
    qtbot: QtBot,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    fresh_event_bus: None,
    database: dict[str, SteamDbEntry],
    expected: set[str],
) -> None:
    path = tmp_path / PFID
    path.mkdir()

    texts = _open_context_menu(qtbot, monkeypatch, path, database)

    assert "Open folder" in texts
    assert texts & {ADD, REMOVE} == expected
