from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import Qt
from pytestqt.qtbot import QtBot
from sqlalchemy import event
from sqlalchemy.exc import OperationalError

from app.controllers.metadata_controller import MetadataController
from app.controllers.metadata_db_controller import AuxMetadataController
from app.models.metadata.metadata_db import AuxMetadataEntry
from app.models.metadata.metadata_structure import (
    AboutXmlMod,
    CaseInsensitiveStr,
    ModType,
)
from app.models.settings import Settings
from app.utils.aux_db_utils import auxdb_replace_mod_tags
from app.utils.custom_list_widget_item_metadata import CustomListWidgetItemMetadata
from app.views.mods_panel import ModListItemInner, ModListWidget


@pytest.fixture
def mod_list(
    qtbot: QtBot,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    fresh_event_bus: None,
) -> ModListWidget:
    paths = [str(tmp_path / f"mod{i}") for i in range(30)]
    mods = {
        path: AboutXmlMod(
            name=Path(path).name,
            package_id=CaseInsensitiveStr(f"example.{Path(path).name}"),
            _mod_path=Path(path),
            _mod_type=ModType.LOCAL,
        )
        for path in paths
    }
    metadata = MagicMock()
    metadata.mods_metadata = mods
    metadata.get_mod.side_effect = mods.get
    metadata.is_version_mismatch.return_value = False
    metadata.has_alternative_mod.return_value = None
    monkeypatch.setattr(MetadataController, "instance", lambda: metadata)
    db_path = tmp_path / "aux_metadata.db"
    monkeypatch.setattr(Settings, "aux_db_path", property(lambda _self: db_path))
    widget = ModListWidget("Active", Settings(), metadata)
    qtbot.addWidget(widget)
    return widget


def _paths(mod_list: ModListWidget) -> list[str]:
    return list(mod_list.metadata_controller.mods_metadata)


def _rebuild(mod_list: ModListWidget, paths: list[str]) -> None:
    mod_list.recreate_mod_list("Active", paths)


def _data(mod_list: ModListWidget, row: int) -> CustomListWidgetItemMetadata:
    return mod_list.item(row).data(Qt.ItemDataRole.UserRole)


def _aux_db(mod_list: ModListWidget) -> AuxMetadataController:
    return AuxMetadataController.get_or_create_cached_instance(
        mod_list.settings.aux_db_path
    )


def test_rebuild_picks_up_database_changes(mod_list: ModListWidget) -> None:
    path = _paths(mod_list)[0]
    _rebuild(mod_list, [path])
    before = _data(mod_list, 0)
    assert before.mod_color is None
    assert before.mod_tags == []
    assert before.user_notes == ""
    assert before.warning_toggled is False

    aux_db = _aux_db(mod_list)
    with aux_db.Session() as session:
        aux_db.update(
            session,
            path,
            color_hex="#ff0000",
            user_notes="changed",
            ignore_warnings=True,
        )
    auxdb_replace_mod_tags(mod_list.settings, path, ["qol"])
    _rebuild(mod_list, [path])

    after = _data(mod_list, 0)
    assert after.mod_color is not None
    assert after.mod_color.name() == "#ff0000"
    assert after.mod_tags == ["qol"]
    assert after.user_notes == "changed"
    assert after.warning_toggled is True
    widget = mod_list.itemWidget(mod_list.item(0))
    assert isinstance(widget, ModListItemInner)
    assert "Tags: qol\n" in widget.toolTip()


def test_widget_created_after_rebuild_reads_current_tags(
    mod_list: ModListWidget,
) -> None:
    path = _paths(mod_list)[0]
    _rebuild(mod_list, [path])
    item = mod_list.item(0)
    mod_list.removeItemWidget(item)
    auxdb_replace_mod_tags(mod_list.settings, path, ["later"])

    mod_list.check_widgets_visible()

    widget = mod_list.itemWidget(item)
    assert isinstance(widget, ModListItemInner)
    assert "Tags: later\n" in widget.toolTip()


def test_rebuild_creates_missing_entries_and_clears_outdated(
    mod_list: ModListWidget,
) -> None:
    existing, missing = _paths(mod_list)[:2]
    aux_db = _aux_db(mod_list)
    with aux_db.Session() as session:
        aux_db.get_or_create(session, existing)
        aux_db.update(session, existing, outdated=True, user_notes="keep me")

    _rebuild(mod_list, [existing, missing])

    with aux_db.Session() as session:
        entries = {entry.path: entry for entry in session.query(AuxMetadataEntry)}
    assert set(entries) == {existing, missing}
    assert not any(entry.outdated for entry in entries.values())
    assert entries[existing].user_notes == "keep me"
    assert [_data(mod_list, row).path for row in range(2)] == [existing, missing]


@pytest.mark.parametrize(
    "target, method",
    [
        (AuxMetadataController, "get_or_create_many"),
        (CustomListWidgetItemMetadata, "get_alternative_by_path"),
    ],
    ids=["loading entries", "building items"],
)
def test_failed_rebuild_keeps_the_old_list_usable(
    mod_list: ModListWidget,
    monkeypatch: pytest.MonkeyPatch,
    target: type,
    method: str,
) -> None:
    old, new = _paths(mod_list)[:2]
    _rebuild(mod_list, [old])

    with monkeypatch.context() as patch:
        patch.setattr(
            target,
            method,
            MagicMock(side_effect=OperationalError("", {}, Exception("locked"))),
        )
        with pytest.raises(OperationalError):
            _rebuild(mod_list, [new])

    assert mod_list.paths == [old]
    assert mod_list.count() == 1
    assert _data(mod_list, 0).path == old
    assert mod_list.updatesEnabled()
    # Fails if the failed rebuild left the signals disconnected
    assert mod_list.model().rowsInserted.disconnect(mod_list.handle_rows_inserted)
    assert mod_list.model().rowsAboutToBeRemoved.disconnect(
        mod_list.handle_rows_removed
    )


def test_rebuild_with_no_mods_empties_the_list(mod_list: ModListWidget) -> None:
    _rebuild(mod_list, _paths(mod_list))

    _rebuild(mod_list, [])

    assert mod_list.count() == 0
    assert mod_list.paths == []
    assert mod_list.updatesEnabled()


def test_rebuild_query_count_does_not_grow_with_mod_count(
    mod_list: ModListWidget,
) -> None:
    paths = _paths(mod_list)
    _rebuild(mod_list, paths)
    statements: list[str] = []
    event.listen(
        _aux_db(mod_list).engine,
        "before_cursor_execute",
        lambda _conn, _cursor, statement, *_args: statements.append(statement),
    )

    _rebuild(mod_list, paths[:3])
    few = len(statements)
    statements.clear()
    _rebuild(mod_list, paths)

    assert len(statements) == few


def test_first_rebuild_of_shown_list_does_not_query_per_widget(
    mod_list: ModListWidget, qtbot: QtBot
) -> None:
    mod_list.resize(300, 200)
    with qtbot.waitExposed(mod_list):
        mod_list.show()
    statements: list[str] = []
    event.listen(
        _aux_db(mod_list).engine,
        "before_cursor_execute",
        lambda _conn, _cursor, statement, *_args: statements.append(statement),
    )

    _rebuild(mod_list, _paths(mod_list))

    assert mod_list.itemWidget(mod_list.item(0)) is not None
    assert mod_list.itemWidget(mod_list.item(1)) is not None
    # Load, insert and reload the missing entries, plus the tags of each load
    assert len(statements) <= 5
