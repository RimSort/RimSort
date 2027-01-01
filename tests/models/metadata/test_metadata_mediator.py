import json
import os
from pathlib import Path

import pytest

from app.models.metadata.metadata_mediator import MetadataMediator
from app.models.metadata.metadata_structure import AboutXmlMod


@pytest.fixture
def mediator() -> MetadataMediator:
    return MetadataMediator(
        user_rules_path=Path("tests/data/dbs/userRules.json"),
        community_rules_path=None,
        steam_db_path=None,
        workshop_mods_path=None,
        local_mods_path=Path("tests/data/mod_examples/Local"),
        game_path=Path("tests/data/mod_examples/RimWorld"),
    )


def test_initial_state(mediator: MetadataMediator) -> None:
    assert mediator.user_rules is None
    assert mediator.community_rules is None
    assert mediator.steam_db is None
    assert mediator.game_version == "Unknown"

    assert mediator.mods_metadata == {}


def test_refresh_metadata(mediator: MetadataMediator) -> None:
    mediator.refresh_metadata()
    assert mediator.user_rules is not None
    assert mediator.community_rules is None
    assert mediator.steam_db is None
    assert mediator.mods_metadata is not None
    assert len(mediator.mods_metadata) > 0
    a = len(mediator.mods_metadata)
    assert mediator.game_version != "Unknown"

    mediator.workshop_mods_path = Path("tests/data/mod_examples/Steam")
    mediator.steam_db_path = Path("tests/data/dbs/steamDB.json")
    mediator.refresh_metadata()
    assert mediator.user_rules is not None
    assert mediator.community_rules is None
    assert mediator.steam_db is not None
    assert mediator.mods_metadata is not None
    assert len(mediator.mods_metadata) > 0
    assert len(mediator.mods_metadata) > a
    assert mediator.game_version != "Unknown"

    mediator.game_path = Path("tests/data/mod_examples")
    mediator.refresh_metadata()
    assert mediator.game_version == "Unknown"


def test_user_rules_addition(mediator: MetadataMediator) -> None:
    mediator.refresh_metadata()

    assert mediator.user_rules is not None
    assert mediator.mods_metadata is not None
    assert len(mediator.mods_metadata) > 0

    mod = mediator.mods_metadata.get(
        str(Path("tests/data/mod_examples/Local/local_mod_1")), None
    )
    assert mod is not None

    assert isinstance(mod, AboutXmlMod)
    assert mod.about_rules.load_after == {}
    assert len(mod.user_rules.load_after) > 0
    assert len(mod.overall_rules.load_after) > 0

    assert mod.user_rules.load_last
    assert mod.overall_rules.load_last


def test_mediator_no_version_warning_defaults_none(tmp_path: Path) -> None:
    """no_version_warning is None when no path configured."""
    mediator = MetadataMediator(
        user_rules_path=tmp_path / "rules.json",
        community_rules_path=None,
        steam_db_path=None,
        workshop_mods_path=None,
        local_mods_path=None,
        game_path=None,
    )
    assert mediator.no_version_warning is None


def test_mediator_use_this_instead_defaults_none(tmp_path: Path) -> None:
    """use_this_instead is None when no path configured."""
    mediator = MetadataMediator(
        user_rules_path=tmp_path / "rules.json",
        community_rules_path=None,
        steam_db_path=None,
        workshop_mods_path=None,
        local_mods_path=None,
        game_path=None,
    )
    assert mediator.use_this_instead is None


def _load_no_version_warning_from_xml(
    tmp_path: Path, xml_content: str
) -> list[str] | None:
    """Write a No Version Warning XML file and load it through a mediator."""
    nvw_path = tmp_path / "ModIdsToFix.xml"
    nvw_path.write_text(xml_content)

    mediator = MetadataMediator(
        user_rules_path=tmp_path / "rules.json",
        community_rules_path=None,
        steam_db_path=None,
        workshop_mods_path=None,
        local_mods_path=None,
        game_path=None,
        no_version_warning_path=nvw_path,
    )
    mediator._load_no_version_warning()
    return mediator.no_version_warning


def test_mediator_loads_no_version_warning(tmp_path: Path) -> None:
    """Mediator loads No Version Warning from XML file."""
    xml_content = '<?xml version="1.0" encoding="utf-8"?>\n<ModIdsToFix><li>mod.a</li><li>mod.b</li></ModIdsToFix>'

    no_version_warning = _load_no_version_warning_from_xml(tmp_path, xml_content)

    assert no_version_warning is not None
    assert "mod.a" in no_version_warning
    assert "mod.b" in no_version_warning


@pytest.mark.parametrize(
    ("xml_content", "expected"),
    [
        (
            '<?xml version="1.0" encoding="utf-8"?>\n<ModIdsToFix>\n</ModIdsToFix>',
            [],
        ),
        (
            '<?xml version="1.0" encoding="utf-8"?>\n<ModIdsToFix>mod.a</ModIdsToFix>',
            ["mod.a"],
        ),
    ],
)
def test_mediator_loads_no_version_warning_without_list_entries(
    tmp_path: Path, xml_content: str, expected: list[str]
) -> None:
    """Mediator loads a No Version Warning XML root element without li entries."""
    assert _load_no_version_warning_from_xml(tmp_path, xml_content) == expected


def test_mediator_loads_use_this_instead(tmp_path: Path) -> None:
    """Mediator loads Use This Instead from JSON file, indexed by oldWorkshopId."""
    uti_data = {
        "version": "2026-01-01T00:00:00Z",
        "rules": [
            {
                "oldWorkshopId": "111111",
                "oldName": "Old Mod",
                "oldPackageId": "old.mod.a",
                "newWorkshopId": "222222",
                "newName": "New Mod",
                "newPackageId": "new.mod.b",
                "newAuthor": "Author",
                "oldVersions": ["1.4"],
                "newVersions": ["1.5"],
            }
        ],
    }
    uti_path = tmp_path / "use_this_instead.json"
    uti_path.write_text(json.dumps(uti_data))

    mediator = MetadataMediator(
        user_rules_path=tmp_path / "rules.json",
        community_rules_path=None,
        steam_db_path=None,
        workshop_mods_path=None,
        local_mods_path=None,
        game_path=None,
        use_this_instead_path=uti_path,
    )
    mediator._load_use_this_instead()
    assert mediator.use_this_instead is not None
    assert "111111" in mediator.use_this_instead
    entry = mediator.use_this_instead["111111"]
    assert entry["newName"] == "New Mod"
    assert entry["newPackageId"] == "new.mod.b"


@pytest.mark.parametrize(
    ("game_version", "expected"),
    [
        ("1.6.4", False),
        ("1.7.4", True),
        ("1.10.0", True),
        ("1.5", False),
        ("Unknown", False),
        ("1", False),
        ("1.x", False),
    ],
)
def test_is_waylith(
    mediator: MetadataMediator, game_version: str, expected: bool
) -> None:
    mediator._game_version = game_version
    assert mediator.is_waylith is expected


def _write_steam_db(path: Path, name: str) -> None:
    path.write_text(
        json.dumps({"version": 1, "database": {"123": {"steamName": name}}}),
        encoding="utf-8",
    )


@pytest.fixture
def steam_db_file(mediator: MetadataMediator, tmp_path: Path) -> Path:
    path = tmp_path / "steamDB.json"
    _write_steam_db(path, "first")
    mediator.steam_db_path = path
    mediator.refresh_metadata()
    assert mediator.steam_db is not None
    return path


def test_refresh_keeps_decoded_steam_db_when_file_is_unchanged(
    mediator: MetadataMediator, steam_db_file: Path
) -> None:
    before = mediator.steam_db
    steam_db_file.touch()

    mediator.refresh_metadata()

    assert mediator.steam_db is before


def test_refresh_reloads_steam_db_with_same_size_and_modified_time(
    mediator: MetadataMediator, steam_db_file: Path
) -> None:
    before = steam_db_file.stat()
    _write_steam_db(steam_db_file, "other")
    os.utime(steam_db_file, ns=(before.st_atime_ns, before.st_mtime_ns))
    assert steam_db_file.stat().st_size == before.st_size

    mediator.refresh_metadata()

    assert mediator.steam_db is not None
    assert mediator.steam_db.database["123"].steamName == "other"


def test_refresh_drops_steam_db_when_file_is_gone_or_invalid(
    mediator: MetadataMediator, steam_db_file: Path
) -> None:
    content = steam_db_file.read_bytes()
    steam_db_file.write_text("not json", encoding="utf-8")
    mediator.refresh_metadata()
    assert mediator.steam_db is None

    steam_db_file.write_bytes(content)
    mediator.refresh_metadata()
    assert mediator.steam_db is not None

    steam_db_file.unlink()
    mediator.refresh_metadata()
    assert mediator.steam_db is None

    steam_db_file.write_bytes(content)
    mediator.refresh_metadata()
    assert mediator.steam_db is not None

    mediator.steam_db_path = None
    mediator.refresh_metadata()
    assert mediator.steam_db is None
