import sqlite3
from collections.abc import Generator
from datetime import datetime
from pathlib import Path

import pytest
from sqlalchemy import event
from sqlalchemy.exc import OperationalError

from app.controllers import metadata_db_controller
from app.controllers.metadata_db_controller import AuxMetadataController
from app.models.metadata.metadata_db import AuxMetadataEntry, TagsEntry
from app.models.metadata.metadata_structure import ListedMod, ModType


@pytest.fixture()
def temp_db(tmp_path: Path) -> Generator[AuxMetadataController]:
    db_path = tmp_path / "test_metadata.db"
    controller = AuxMetadataController(db_path)
    yield controller


def test_get_or_create(temp_db: AuxMetadataController) -> None:
    item_path = Path("/test/path")
    with temp_db.Session() as session:
        entry = temp_db.get_or_create(session, item_path)
        assert entry is not None
        assert entry.path == str(item_path)
        assert entry.user_notes == ""  # Default value
        entry.user_notes = "test_notes"
        session.commit()

    # Fetch the same entry again and ensure it's the same
    with temp_db.Session() as session:
        same_entry = temp_db.get_or_create(session, item_path)
        assert same_entry is not None
        assert same_entry.path == str(item_path)
        assert same_entry.user_notes == "test_notes"

    # Ensure only one entry exists
    with temp_db.Session() as session:
        entries = session.query(AuxMetadataEntry).all()
        assert len(entries) == 1
        assert entries[0].path == str(item_path)


def test_get(temp_db: AuxMetadataController) -> None:
    item_path = Path("/test/path")
    with temp_db.Session() as session:
        temp_db.get_or_create(session, item_path)  # Ensure the entry exists

    with temp_db.Session() as session:
        entry = temp_db.get(session, item_path)
        assert entry is not None
        assert entry.path == str(item_path)


def test_sync_mods_preserves_user_data_and_clears_removed_workshop_id(
    temp_db: AuxMetadataController,
) -> None:
    old_timestamp = datetime.fromisoformat("2000-01-01")
    with temp_db.Session() as session:
        temp_db.add(
            session,
            [
                AuxMetadataEntry(
                    path="changed",
                    type=str(ModType.STEAM_WORKSHOP),
                    published_file_id="123",
                    user_notes="Keep my notes",
                    outdated=True,
                    tags=[TagsEntry(tag="test")],
                ),
                AuxMetadataEntry(
                    path="unchanged",
                    type=str(ModType.LOCAL),
                    db_time_touched=old_timestamp,
                ),
            ],
        )

    with temp_db.Session() as session:
        temp_db.sync_mods(
            session,
            {
                path: ListedMod(_mod_type=ModType.LOCAL)
                for path in ("changed", "unchanged", "new")
            },
        )
        session.commit()

    with temp_db.Session() as session:
        changed = temp_db.get(session, "changed")
        unchanged = temp_db.get(session, "unchanged")
        new = temp_db.get(session, "new")
        assert changed is not None
        assert changed.type == str(ModType.LOCAL)
        assert changed.published_file_id is None
        assert changed.user_notes == "Keep my notes"
        assert changed.outdated is True
        assert changed.tags == ["test"]
        assert unchanged is not None and unchanged.db_time_touched == old_timestamp
        assert new is not None and new.type == str(ModType.LOCAL)


def test_sync_mods_empty_mapping_is_noop(temp_db: AuxMetadataController) -> None:
    with temp_db.Session() as session:
        temp_db.sync_mods(session, {})
        session.commit()

    with temp_db.Session() as session:
        assert session.query(AuxMetadataEntry).all() == []


def test_sync_mods_skips_unreadable_published_file_id_and_syncs_remaining(
    temp_db: AuxMetadataController, tmp_path: Path
) -> None:
    broken_dir = tmp_path / "broken_mod"
    (broken_dir / "About").mkdir(parents=True)
    (broken_dir / "About" / "PublishedFileId.txt").write_bytes(b"\xff\xfe")

    valid_dir = tmp_path / "valid_mod"
    (valid_dir / "About").mkdir(parents=True)
    (valid_dir / "About" / "PublishedFileId.txt").write_text("456", encoding="utf-8")

    with temp_db.Session() as session:
        temp_db.sync_mods(
            session,
            {
                str(broken_dir): ListedMod(
                    _mod_path=broken_dir, _mod_type=ModType.LOCAL
                ),
                str(valid_dir): ListedMod(
                    _mod_path=valid_dir, _mod_type=ModType.STEAM_WORKSHOP
                ),
            },
        )
        session.commit()

    with temp_db.Session() as session:
        assert temp_db.get(session, broken_dir) is None
        valid = temp_db.get(session, valid_dir)
        assert valid is not None
        assert valid.type == str(ModType.STEAM_WORKSHOP)
        assert valid.published_file_id == "456"


def test_sync_mods_falls_back_to_individual_rows_after_batch_failure(
    temp_db: AuxMetadataController,
) -> None:
    """Keep valid rows when a path cannot be encoded by SQLite."""
    broken_path = "broken-\udcff"
    valid_path = "valid"

    with temp_db.Session() as session:
        temp_db.sync_mods(
            session,
            {
                valid_path: ListedMod(_mod_type=ModType.STEAM_WORKSHOP),
                broken_path: ListedMod(_mod_type=ModType.LOCAL),
            },
        )
        session.commit()

    with temp_db.Session() as session:
        entries = session.query(AuxMetadataEntry).all()
        assert len(entries) == 1
        assert entries[0].path == valid_path
        assert entries[0].type == str(ModType.STEAM_WORKSHOP)


@pytest.mark.parametrize(
    "lock_during_fallback", [False, True], ids=["batch", "fallback"]
)
def test_sync_mods_stops_on_operational_error(
    temp_db: AuxMetadataController, lock_during_fallback: bool
) -> None:
    locked = OperationalError(
        None, None, sqlite3.OperationalError("database is locked")
    )
    invalid_path = UnicodeEncodeError("utf-8", "\udcff", 0, 1, "surrogates not allowed")
    # During fallback, let the first row succeed before the database becomes locked.
    failures = iter([invalid_path, None, locked] if lock_during_fallback else [locked])
    mod = ListedMod(_mod_type=ModType.LOCAL)
    attempts = 0

    with temp_db.Session() as session:

        @event.listens_for(session.connection(), "before_cursor_execute")
        def fail_writes(
            _connection: object, _cursor: object, statement: str, *_args: object
        ) -> None:
            nonlocal attempts
            if statement.startswith("INSERT INTO auxiliary_metadata"):
                attempts += 1
                failure = next(failures, None)
                if failure is not None:
                    raise failure

        with pytest.raises(OperationalError, match="database is locked"):
            temp_db.sync_mods(session, {"first": mod, "second": mod, "third": mod})

        assert attempts == (3 if lock_during_fallback else 1)
        session.rollback()

    with temp_db.Session() as session:
        assert temp_db.get(session, "first") is None


def test_get_or_create_many(temp_db: AuxMetadataController) -> None:
    with temp_db.Session() as session:
        existing = temp_db.get_or_create(session, "/mods/existing")
        existing.user_notes = "keep me"
        existing.tags.append(TagsEntry(tag="qol"))
        session.commit()

    statements: list[str] = []
    with temp_db.Session() as session:
        entries = temp_db.get_or_create_many(
            session, ["/mods/existing", "/mods/new", "/mods/new"]
        )
        session.commit()

        event.listen(
            temp_db.engine,
            "before_cursor_execute",
            lambda _conn, _cursor, statement, *_args: statements.append(statement),
        )
        found = temp_db.get(session, "/mods/existing")
        created = temp_db.get(session, "/mods/new")
        assert found is not None
        assert found.user_notes == "keep me"
        assert [tag.tag for tag in found.tags] == ["qol"]
        assert created is not None
        assert created.user_notes == ""
        assert created.outdated is False
        assert created.tags == []

    assert statements == []
    assert len(entries) == 2
    with temp_db.Session() as session:
        assert session.query(AuxMetadataEntry).count() == 2


def test_get_or_create_many_stays_under_the_parameter_limit(
    temp_db: AuxMetadataController, monkeypatch: pytest.MonkeyPatch
) -> None:
    limit = 20
    monkeypatch.setattr(metadata_db_controller, "MAX_PATHS_PER_QUERY", limit)
    paths = {f"/mods/{i}" for i in range(limit * 2 + 5)}

    with temp_db.Session() as session:
        connection = session.connection().connection.driver_connection
        assert isinstance(connection, sqlite3.Connection)
        default_limit = connection.setlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER, limit)
        try:
            created = temp_db.get_or_create_many(session, paths)
            session.commit()
            session.expunge_all()
            loaded = temp_db.get_or_create_many(session, paths)
        finally:
            connection.setlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER, default_limit)

    assert len(created) == len(loaded) == len(paths)
    assert {entry.path for entry in loaded} == paths


def test_path_batches_fit_the_sqlite_parameter_limit() -> None:
    connection = sqlite3.connect(":memory:")
    try:
        limit = connection.getlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER)
    finally:
        connection.close()
    assert metadata_db_controller.MAX_PATHS_PER_QUERY <= limit


def test_get_value_equals(temp_db: AuxMetadataController) -> None:
    item_path1 = Path("/test/path1")
    item_path2 = Path("/test/path2")
    item_path3 = Path("/test/path3")
    with temp_db.Session() as session:
        entry1 = temp_db.get_or_create(session, item_path1)
        entry2 = temp_db.get_or_create(session, item_path2)
        _ = temp_db.get_or_create(session, item_path3)

        assert entry1 is not None
        assert entry2 is not None
        entry1.user_notes = "test_key"
        entry1.color_hex = "test_value"
        entry2.user_notes = "test_key"
        entry2.color_hex = "test_value"

        session.commit()

    with temp_db.Session() as session:
        entries = temp_db.get_value_equals(session, "color_hex", "test_value")
        assert len(entries) == 2
        assert Path(entries[0].path) in [item_path1, item_path2]
        assert Path(entries[1].path) in [item_path1, item_path2]


def test_tags(temp_db: AuxMetadataController) -> None:
    item_path = Path("/test/path")
    with temp_db.Session() as session:
        entry: AuxMetadataEntry | None = temp_db.get_or_create(session, item_path)
        assert entry is not None
        assert len(entry.tags) == 0

        entry.tags = [TagsEntry(tag="tag1"), TagsEntry(tag="tag2")]
        session.commit()

    with temp_db.Session() as session:
        entry = temp_db.get(session, item_path)
        assert entry is not None
        assert len(entry.tags) == 2
        assert entry.tags[0] == "tag1"
        assert entry.tags[1] == TagsEntry(tag="tag2")

        entry.tags.append(TagsEntry(tag="tag2"))
        entry.tags.append(TagsEntry(tag="tag3"))
        # Ensure unique constraint is enforced
        try:
            session.commit()
        except Exception:
            session.rollback()
        else:
            assert False

        entry.tags.append(TagsEntry(tag="tag3"))
        session.commit()

    with temp_db.Session() as session:
        entry = temp_db.get(session, item_path)
        assert entry is not None
        assert len(entry.tags) == 3
        assert entry.tags[2] == "tag3"

        # Remove a tag
        entry.tags.remove(TagsEntry(tag="tag2"))
        session.commit()

    with temp_db.Session() as session:
        entry = temp_db.get(session, item_path)
        assert entry is not None
        assert entry.tags == ["tag1", "tag3"]


def test_aux_metadata_webapi_timestamp_fields(tmp_path: Path) -> None:
    """WebAPI timestamp columns exist and default to -1."""
    from app.controllers.metadata_db_controller import AuxMetadataController

    controller = AuxMetadataController(tmp_path / "test.db")
    with controller.Session() as session:
        entry = controller.get_or_create(session, "/test/mod/path")
        assert entry.external_time_created == -1
        assert entry.external_time_updated == -1
        entry.external_time_created = 1234567890
        entry.external_time_updated = 1234567891
        session.commit()

    with controller.Session() as session:
        fetched = controller.get(session, "/test/mod/path")
        assert fetched is not None
        assert fetched.external_time_created == 1234567890
        assert fetched.external_time_updated == 1234567891


def test_schema_migration_from_legacy_published_file_id(tmp_path: Path) -> None:
    """Test migration of auxiliary_metadata from legacy schema (published_file_id is non-nullable INTEGER)."""
    import sqlite3

    db_path = tmp_path / "legacy.db"

    # 1. Create a legacy SQLite table manually
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE auxiliary_metadata ("
        "  path TEXT PRIMARY KEY, "
        "  published_file_id INTEGER NOT NULL"
        ")"
    )
    # Insert legacy rows: one valid integer ID, one placeholder -1
    cursor.execute(
        "INSERT INTO auxiliary_metadata (path, published_file_id) VALUES (?, ?)",
        (str(Path("/mods/mod_a")), 123456),
    )
    cursor.execute(
        "INSERT INTO auxiliary_metadata (path, published_file_id) VALUES (?, ?)",
        (str(Path("/mods/mod_b")), -1),
    )
    conn.commit()
    conn.close()

    # 2. Instantiate the controller. This triggers the schema migration.
    controller = AuxMetadataController(db_path)

    # 3. Verify the data migration and schema changes
    with controller.Session() as session:
        # Check mod_a: 123456 -> "123456"
        entry_a = controller.get(session, Path("/mods/mod_a"))
        assert entry_a is not None
        assert entry_a.published_file_id == "123456"

        # Check mod_b: -1 -> None
        entry_b = controller.get(session, Path("/mods/mod_b"))
        assert entry_b is not None
        assert entry_b.published_file_id is None

        # Verify added fields default correctly
        assert entry_a.external_time_created == -1
