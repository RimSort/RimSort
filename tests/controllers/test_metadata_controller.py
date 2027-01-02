import json
import shutil
from collections.abc import Generator
from pathlib import Path
from unittest.mock import MagicMock, patch

import msgspec
import pytest
from sqlalchemy.exc import OperationalError

from app.controllers.metadata_controller import MetadataController
from app.controllers.metadata_db_controller import AuxMetadataController
from app.models.instance import Instance
from app.models.metadata.metadata_structure import (
    AboutXmlMod,
    CaseInsensitiveStr,
    ModType,
    SteamDbSchema,
)
from app.models.settings import Settings
from app.utils.app_info import AppInfo
from app.utils.steam.steamcmd.wrapper import SteamcmdInterface
from app.views import dialogue
from app.views.settings_dialog import SettingsDialog
from tests.game_layout_fixtures import make_mods_config


@pytest.fixture
def mock_settings() -> Generator[MagicMock]:
    with (
        patch("app.models.settings.Settings.load") as _,
        patch("app.models.settings.Settings.save") as _,
    ):
        mock_settings = MagicMock(spec=Settings)
        mock_settings.load.return_value = None
        mock_settings.save.return_value = None

        mock_settings.external_community_rules_file_path = ""
        mock_settings.external_community_rules_metadata_source = "Disabled"
        mock_settings.external_community_rules_repo = ""
        mock_settings.external_steam_metadata_file_path = ""
        mock_settings.external_steam_metadata_source = "Disabled"
        mock_settings.external_steam_metadata_repo = ""
        mock_settings.external_no_version_warning_file_path = ""
        mock_settings.external_no_version_warning_metadata_source = "Disabled"
        mock_settings.external_no_version_warning_repo_path = ""
        mock_settings.external_use_this_instead_file_path = ""
        mock_settings.external_use_this_instead_metadata_source = "Disabled"
        mock_settings.external_use_this_instead_repo_path = ""
        mock_settings.prefer_versioned_about_tags = True
        mock_settings.database_expiry = 0
        mock_settings.case_insensitive_about_xml_lookup = True

        yield mock_settings


@pytest.fixture
def mock_settings_dialog() -> MagicMock:
    return MagicMock(spec=SettingsDialog)


@pytest.fixture()
def mock_active_instance() -> MagicMock:
    instance = MagicMock(spec=Instance)
    instance.game_folder = ""
    instance.local_folder = ""
    instance.workshop_folder = ""
    return instance


@pytest.fixture()
def temp_db(tmp_path: Path) -> Generator[AuxMetadataController]:
    db_path = tmp_path / "test_metadata.db"
    controller = AuxMetadataController(db_path)
    yield controller


@pytest.fixture()
def metadata_controller(
    mock_settings: Settings,
    mock_active_instance: MagicMock,
    temp_db: AuxMetadataController,
) -> MetadataController:
    with (
        patch.object(SteamcmdInterface, "instance") as steamcmd_instance,
        patch.object(AppInfo, "user_rules_file", Path("tests/data/dbs/userRules.json")),
    ):
        steamcmd_instance.return_value = MagicMock(spec=SteamcmdInterface)
        steamcmd_instance.return_value.steamcmd_appworkshop_acf_path = str(
            Path("tests/data/instance/instance_1/steam")
            / "steamapps"
            / "workshop"
            / "appworkshop_294100.acf"
        )
        return MetadataController(mock_settings, lambda: mock_active_instance, temp_db)


def test_metadata_controller_creation(metadata_controller: MetadataController) -> None:
    assert metadata_controller.metadata_mediator is not None
    assert metadata_controller.metadata_db_controller is not None
    assert metadata_controller.steamcmd_wrapper is not None


@pytest.mark.parametrize("source", ["None", "Disabled"])
def test_resolve_db_path_returns_none_for_disabled_sources(source: str) -> None:
    assert (
        MetadataController._resolve_db_path(
            source,
            "/configured/database.json",
            "https://github.com/example/database",
            "database.json",
        )
        is None
    )


@pytest.fixture
def metadata_controller_p(
    metadata_controller: MetadataController,
    mock_active_instance: MagicMock,
) -> MetadataController:
    metadata_controller.settings.external_steam_metadata_file_path = (
        "tests/data/dbs/steamDB.json"
    )
    mock_active_instance.game_folder = "tests/data/mod_examples/RimWorld"
    mock_active_instance.local_folder = "tests/data/mod_examples/Local"
    mock_active_instance.workshop_folder = "tests/data/mod_examples/Steam"

    metadata_controller.reset_paths()
    return metadata_controller


def test_metadata_controller_refresh(metadata_controller_p: MetadataController) -> None:
    metadata_controller_p.refresh_metadata()

    assert metadata_controller_p.metadata_mediator.mods_metadata is not None
    assert len(metadata_controller_p.metadata_mediator.mods_metadata) > 0


def test_metadata_refreshed_emits_when_aux_db_is_locked(
    metadata_controller: MetadataController,
) -> None:
    refreshed = MagicMock()
    metadata_controller.metadata_refreshed.connect(refreshed)
    error = OperationalError(None, None, Exception("database is locked"))

    with (
        patch.object(metadata_controller.metadata_mediator, "refresh_metadata"),
        patch.object(
            metadata_controller.metadata_db_controller,
            "sync_mods",
            side_effect=error,
        ),
        patch(
            "app.controllers.metadata_controller.load_acf_from_path", return_value={}
        ),
    ):
        metadata_controller.refresh_metadata()

    refreshed.assert_called_once_with()


def test_metadata_controller_get_metadata_with_path(
    metadata_controller_p: MetadataController,
) -> None:
    metadata_controller_p.refresh_metadata()
    steam_mod_1_path = Path("tests/data/mod_examples/Steam/steam_mod_1")
    mod, aux_metadata = metadata_controller_p.get_metadata_with_path(steam_mod_1_path)

    assert mod is not None
    assert aux_metadata is not None
    assert aux_metadata.type == "ModType.STEAM_WORKSHOP"
    assert aux_metadata.published_file_id == "123456789"
    assert aux_metadata.acf_time_updated > 0
    assert aux_metadata.acf_time_touched > 0

    rimworld_core_path = Path("tests/data/mod_examples/RimWorld/Data/Core")
    mod, aux_metadata = metadata_controller_p.get_metadata_with_path(rimworld_core_path)

    assert isinstance(mod, AboutXmlMod)
    assert aux_metadata is not None
    assert aux_metadata.type == "ModType.LUDEON"

    assert mod.preview_img_path is not None
    assert mod.preview_img_path.exists()
    assert mod.steam_app_id == 294100

    steamcmd_mod_1_path = Path("tests/data/mod_examples/Local/steamcmd_mod_1")
    mod, aux_metadata = metadata_controller_p.get_metadata_with_path(
        steamcmd_mod_1_path
    )

    assert mod is not None
    assert aux_metadata is not None
    assert aux_metadata.type == "ModType.STEAM_CMD"
    assert aux_metadata.published_file_id == "1111"
    assert aux_metadata.acf_time_updated > 0
    assert aux_metadata.acf_time_touched > 0


@pytest.fixture
def metadata_controller_with_steamdb(
    metadata_controller_p: MetadataController,
) -> MetadataController:
    """metadata_controller_p with Steam DB source enabled."""
    metadata_controller_p.settings.external_steam_metadata_source = (
        "Configured file path"
    )
    metadata_controller_p.reset_paths()
    return metadata_controller_p


def test_steamdb_packageid_to_name_uses_packageid_not_pfid(
    metadata_controller_with_steamdb: MetadataController,
) -> None:
    """Verify mapping keys are actual packageIds, not published file IDs."""
    metadata_controller_with_steamdb.refresh_metadata()
    mapping = metadata_controller_with_steamdb.steamdb_packageid_to_name
    # The test steamDB.json has entries with packageId like "packageId1",
    # NOT keyed by the dict keys like "basic_mod1-multiversion-..."
    assert "packageid1" in mapping
    assert "basic_mod1-multiversion-multiauthor-nodependencies" not in mapping


def test_steamdb_packageid_to_name_is_cached(
    metadata_controller_with_steamdb: MetadataController,
) -> None:
    """Verify steamdb_packageid_to_name returns the same object on repeated calls."""
    metadata_controller_with_steamdb.refresh_metadata()
    result1 = metadata_controller_with_steamdb.steamdb_packageid_to_name
    result2 = metadata_controller_with_steamdb.steamdb_packageid_to_name
    assert result1 is result2
    assert len(result1) > 0


def test_steamdb_packageid_to_name_empty_when_no_db(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify empty dict returned and cached when steam DB is not loaded."""
    metadata_controller_p.refresh_metadata()
    result1 = metadata_controller_p.steamdb_packageid_to_name
    result2 = metadata_controller_p.steamdb_packageid_to_name
    assert result1 == {}
    assert result2 == {}
    assert result1 is result2


def test_packageid_to_paths_is_cached(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify packageid_to_paths returns the same object on repeated calls (cached)."""
    metadata_controller_p.refresh_metadata()
    result1 = metadata_controller_p.packageid_to_paths
    result2 = metadata_controller_p.packageid_to_paths
    assert result1 is result2
    assert len(result1) > 0


def test_packageid_to_paths_invalidated_on_refresh(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify cache is invalidated after refresh_metadata()."""
    metadata_controller_p.refresh_metadata()
    result1 = metadata_controller_p.packageid_to_paths
    metadata_controller_p.refresh_metadata()
    result2 = metadata_controller_p.packageid_to_paths
    assert result1 is not result2


def test_refresh_invalidates_package_index_before_aux_db_update(
    metadata_controller: MetadataController,
) -> None:
    mediator = metadata_controller.metadata_mediator
    mediator._mods_metadata = {
        "old": _make_about_xml_mod("Old Mod", "test.old", ModType.LOCAL),
    }

    def reload_metadata(**_kwargs: bool) -> None:
        # A reader can rebuild the index after reset_paths clears it.
        assert metadata_controller.packageid_to_paths == {"test.old": {"old"}}
        mediator._mods_metadata = {
            "new": _make_about_xml_mod("New Mod", "test.new", ModType.LOCAL),
        }

    with (
        patch.object(mediator, "refresh_metadata", side_effect=reload_metadata),
        patch.object(
            metadata_controller.metadata_db_controller,
            "update_from_acf",
            side_effect=RuntimeError("aux DB update failed"),
        ),
        pytest.raises(RuntimeError, match="aux DB update failed"),
    ):
        metadata_controller.refresh_metadata()

    assert metadata_controller.get_mods_from_list(["test.old", "test.new"]) == (
        ["new"],
        [],
        {},
        ["test.old"],
    )


def test_refresh_discards_partial_index_stored_during_aux_db_update(
    metadata_controller: MetadataController,
) -> None:
    """A partial index stored late by another thread must not outlive the refresh."""
    mediator = metadata_controller.metadata_mediator

    def load_metadata(**_kwargs: bool) -> None:
        mediator._mods_metadata = {
            "new": _make_about_xml_mod("New Mod", "test.new", ModType.LOCAL),
        }

    def store_partial_index(*_args: object) -> None:
        metadata_controller._packageid_to_paths_cache = {}

    with (
        patch.object(mediator, "refresh_metadata", side_effect=load_metadata),
        patch.object(
            metadata_controller.metadata_db_controller,
            "update_from_acf",
            side_effect=store_partial_index,
        ),
    ):
        metadata_controller.refresh_metadata()

    active, _, _, missing = metadata_controller.get_mods_from_list(["test.new"])
    assert active == ["new"]
    assert missing == []


def test_packageid_to_paths_survives_concurrent_invalidation(
    metadata_controller: MetadataController,
) -> None:
    """Clearing the cache right after it is stored must not yield None."""
    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/a": _make_about_xml_mod("A", "test.a", ModType.LOCAL),
    }
    always_cleared = property(lambda _self: None, lambda _self, _value: None)
    with patch.object(
        MetadataController, "_packageid_to_paths_cache", always_cleared, create=True
    ):
        assert metadata_controller.packageid_to_paths == {"test.a": {"/mods/a"}}


def test_steamdb_packageid_to_name_invalidated_on_refresh(
    metadata_controller_with_steamdb: MetadataController,
) -> None:
    """Verify steamdb cache is invalidated after refresh_metadata()."""
    metadata_controller_with_steamdb.refresh_metadata()
    result1 = metadata_controller_with_steamdb.steamdb_packageid_to_name
    metadata_controller_with_steamdb.refresh_metadata()
    result2 = metadata_controller_with_steamdb.steamdb_packageid_to_name
    assert result1 is not result2


def test_get_mod_name_from_package_id_found_in_metadata(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify name resolution from parsed mod metadata."""
    metadata_controller_p.refresh_metadata()
    name = metadata_controller_p.get_mod_name_from_package_id("steam.mod1")
    assert name == "steam mod 1"


def test_get_mod_name_from_package_id_not_found(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify fallback to package ID when mod is not found anywhere."""
    metadata_controller_p.refresh_metadata()
    name = metadata_controller_p.get_mod_name_from_package_id("nonexistent.mod.id")
    assert name == "nonexistent.mod.id"


def test_get_mod_name_from_package_id_case_insensitive(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify lookup is case-insensitive."""
    metadata_controller_p.refresh_metadata()
    name_lower = metadata_controller_p.get_mod_name_from_package_id("steam.mod1")
    name_mixed = metadata_controller_p.get_mod_name_from_package_id("Steam.Mod1")
    assert name_lower == name_mixed
    assert name_lower == "steam mod 1"


def test_workshop_acf_path_property(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify workshop_acf_path is derived from workshop_mods_path."""
    metadata_controller_p.refresh_metadata()
    acf_path = metadata_controller_p.workshop_acf_path
    assert acf_path is not None
    assert acf_path.name == "appworkshop_294100.acf"


def test_workshop_acf_path_when_no_workshop(
    metadata_controller: MetadataController,
) -> None:
    """Verify workshop_acf_path returns None when workshop is not configured."""
    metadata_controller._get_active_instance().workshop_folder = ""
    metadata_controller.reset_paths()
    acf_path = metadata_controller.workshop_acf_path
    assert acf_path is None


def test_acf_data_populated_after_refresh(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify ACF data dicts are populated during refresh."""
    metadata_controller_p.refresh_metadata()
    assert isinstance(metadata_controller_p.steamcmd_acf_data, dict)
    assert len(metadata_controller_p.steamcmd_acf_data) > 0
    assert isinstance(metadata_controller_p.workshop_acf_data, dict)
    assert len(metadata_controller_p.workshop_acf_data) > 0


def test_acf_data_empty_before_refresh(
    metadata_controller: MetadataController,
) -> None:
    """Verify ACF data dicts are empty before refresh."""
    assert metadata_controller.steamcmd_acf_data == {}
    assert metadata_controller.workshop_acf_data == {}


def test_user_rules_property(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify user_rules delegates to mediator."""
    metadata_controller_p.refresh_metadata()
    result = metadata_controller_p.user_rules
    assert result is metadata_controller_p.metadata_mediator.user_rules


# ---- Task 1: Path-based lookup helpers ----


def test_get_mod_returns_mod_for_known_path(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify get_mod returns ListedMod for a populated path."""
    metadata_controller_p.refresh_metadata()
    mod = metadata_controller_p.get_mod(
        Path("tests/data/mod_examples/Steam/steam_mod_1")
    )
    assert mod is not None
    assert mod.name == "steam mod 1"


def test_get_mod_returns_none_for_unknown_path(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify get_mod returns None for an unknown path."""
    metadata_controller_p.refresh_metadata()
    mod = metadata_controller_p.get_mod("tests/data/mod_examples/Steam/nonexistent_mod")
    assert mod is None


def test_get_mod_accepts_path_object(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify get_mod works with Path objects (converted to str internally)."""
    metadata_controller_p.refresh_metadata()
    mod = metadata_controller_p.get_mod(
        Path("tests/data/mod_examples/Steam/steam_mod_1")
    )
    assert mod is not None
    assert mod.name == "steam mod 1"


def test_has_mod_true_for_known_path(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify has_mod returns True for a populated path."""
    metadata_controller_p.refresh_metadata()
    assert metadata_controller_p.has_mod(
        Path("tests/data/mod_examples/Steam/steam_mod_1")
    )


def test_has_mod_false_for_unknown_path(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify has_mod returns False for an unknown path."""
    metadata_controller_p.refresh_metadata()
    assert not metadata_controller_p.has_mod(
        "tests/data/mod_examples/Steam/nonexistent_mod"
    )


def test_has_mod_accepts_path_object(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify has_mod works with Path objects."""
    metadata_controller_p.refresh_metadata()
    assert metadata_controller_p.has_mod(
        Path("tests/data/mod_examples/Steam/steam_mod_1")
    )


def test_resolve_about_xml_to_mod_path_valid(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify resolve_about_xml_to_mod_path finds the mod from About.xml path."""
    metadata_controller_p.refresh_metadata()
    result = metadata_controller_p.resolve_about_xml_to_mod_path(
        str(Path("tests/data/mod_examples/Steam/steam_mod_1/About/About.xml"))
    )
    assert result == str(Path("tests/data/mod_examples/Steam/steam_mod_1"))


def test_resolve_about_xml_to_mod_path_unknown(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify resolve_about_xml_to_mod_path returns None for unknown mods."""
    metadata_controller_p.refresh_metadata()
    result = metadata_controller_p.resolve_about_xml_to_mod_path(
        "tests/data/mod_examples/Steam/nonexistent/About/About.xml"
    )
    assert result is None


# ---- Task 2: DB path properties ----


def test_steam_db_path_when_disabled(
    metadata_controller: MetadataController,
) -> None:
    """Verify steam_db_path returns None when Steam DB is disabled."""
    assert metadata_controller.steam_db_path is None


def test_community_rules_path_when_disabled(
    metadata_controller: MetadataController,
) -> None:
    """Verify community_rules_path returns None when community rules are disabled."""
    assert metadata_controller.community_rules_path is None


def test_steam_db_path_when_configured(
    metadata_controller_with_steamdb: MetadataController,
) -> None:
    """Verify steam_db_path returns a Path when Steam DB is configured."""
    metadata_controller_with_steamdb.reset_paths()
    result = metadata_controller_with_steamdb.steam_db_path
    assert result is not None
    assert isinstance(result, Path)
    assert result.name == "steamDB.json"


def test_community_rules_path_when_configured(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify community_rules_path returns a Path when community rules are configured."""
    metadata_controller_p.settings.external_community_rules_metadata_source = (
        "Configured file path"
    )
    metadata_controller_p.settings.external_community_rules_file_path = (
        "tests/data/dbs/communityRules.json"
    )
    metadata_controller_p.reset_paths()
    result = metadata_controller_p.community_rules_path
    assert result is not None
    assert isinstance(result, Path)
    assert result.name == "communityRules.json"


# ---- Task 3: steamcmd_acf_path property ----


def test_steamcmd_acf_path_property(
    metadata_controller: MetadataController,
) -> None:
    """Verify steamcmd_acf_path delegates to steamcmd_wrapper."""
    result = metadata_controller.steamcmd_acf_path
    assert isinstance(result, str)
    assert "appworkshop_294100.acf" in result


def test_delete_mod_emits_signal_after_invalidating_cache(
    metadata_controller_p: MetadataController,
) -> None:
    """A deletion signal handler can resolve the mod list immediately."""
    metadata_controller_p.refresh_metadata()

    steam_mod_1_path = Path("tests/data/mod_examples/Steam/steam_mod_1")
    package_id = "steam.mod1"
    assert str(steam_mod_1_path) in metadata_controller_p.packageid_to_paths[package_id]

    observed_at_signal: list[tuple[str, list[str]]] = []

    def record_deletion(path: str) -> None:
        active, _, _, _ = metadata_controller_p.get_mods_from_list([package_id])
        observed_at_signal.append((path, active))

    metadata_controller_p.mod_deleted_signal.connect(record_deletion)

    metadata_controller_p.delete_mod(steam_mod_1_path)
    assert observed_at_signal == [(str(steam_mod_1_path), [])]


def test_metadata_controller_delete_mod(
    metadata_controller_p: MetadataController,
) -> None:
    metadata_controller_p.refresh_metadata()

    steam_mod_1_path = Path("tests/data/mod_examples/Steam/steam_mod_1")
    local_mod_2_path = Path("tests/data/mod_examples/Local/local_mod_2")
    mod_1, aux_metadata_1 = metadata_controller_p.get_metadata_with_path(
        steam_mod_1_path
    )
    mod_2, aux_metadata_2 = metadata_controller_p.get_metadata_with_path(
        local_mod_2_path
    )

    assert mod_1 is not None
    assert aux_metadata_1 is not None

    assert mod_2 is not None
    assert aux_metadata_2 is not None

    # Ensure mod_1 is deleted but not mod_2
    metadata_controller_p.delete_mod(steam_mod_1_path)

    mod_1, aux_metadata_1 = metadata_controller_p.get_metadata_with_path(
        steam_mod_1_path
    )
    mod_2, aux_metadata_2 = metadata_controller_p.get_metadata_with_path(
        local_mod_2_path
    )

    assert mod_1 is None
    assert aux_metadata_1 is None

    assert mod_2 is not None
    assert aux_metadata_2 is not None

    # Ensure mod_2 is deleted
    metadata_controller_p.delete_mod(local_mod_2_path)
    mod_2, aux_metadata_2 = metadata_controller_p.get_metadata_with_path(
        local_mod_2_path
    )

    assert mod_2 is None
    assert aux_metadata_2 is None


# ---- Task 4: set_steam_db_blacklist mutation method ----


def test_set_steam_db_blacklist_adds_entry(
    metadata_controller_with_steamdb: MetadataController,
    tmp_path: Path,
) -> None:
    """Verify blacklisting a known PFID updates both in-memory struct and disk."""
    mc = metadata_controller_with_steamdb
    mc.refresh_metadata()

    # Redirect persistence to a temp file
    src = Path("tests/data/dbs/steamDB.json")
    dest = tmp_path / "steamDB.json"
    shutil.copy(src, dest)
    mc.metadata_mediator.steam_db_path = dest

    known_pfid = "basic_mod1-multiversion-multiauthor-nodependencies"
    result = mc.set_steam_db_blacklist(
        known_pfid, blacklisted=True, comment="test reason"
    )
    assert result is True

    # Verify in-memory
    assert mc.steam_db is not None
    entry = mc.steam_db.database[known_pfid]
    assert entry.blacklist.value is True
    assert entry.blacklist.comment == "test reason"

    # Verify on disk
    disk_data = msgspec.json.decode(dest.read_bytes(), type=SteamDbSchema)
    disk_entry = disk_data.database[known_pfid]
    assert disk_entry.blacklist.value is True
    assert disk_entry.blacklist.comment == "test reason"


def test_set_steam_db_blacklist_creates_entry_for_unknown_pfid(
    metadata_controller_with_steamdb: MetadataController,
    tmp_path: Path,
) -> None:
    """Verify blacklisting an unknown PFID creates a new entry."""
    mc = metadata_controller_with_steamdb
    mc.refresh_metadata()

    dest = tmp_path / "steamDB.json"
    shutil.copy(Path("tests/data/dbs/steamDB.json"), dest)
    mc.metadata_mediator.steam_db_path = dest

    new_pfid = "999999999"
    assert mc.steam_db is not None
    assert new_pfid not in mc.steam_db.database

    result = mc.set_steam_db_blacklist(new_pfid, blacklisted=True, comment="spam mod")
    assert result is True

    # Verify entry was created in memory
    assert new_pfid in mc.steam_db.database
    entry = mc.steam_db.database[new_pfid]
    assert entry.blacklist.value is True
    assert entry.blacklist.comment == "spam mod"

    # Verify entry exists on disk
    disk_data = msgspec.json.decode(dest.read_bytes(), type=SteamDbSchema)
    assert new_pfid in disk_data.database
    assert disk_data.database[new_pfid].blacklist.value is True


def test_set_steam_db_blacklist_clears_entry(
    metadata_controller_with_steamdb: MetadataController,
    tmp_path: Path,
) -> None:
    """Verify clearing blacklist resets it to defaults."""
    mc = metadata_controller_with_steamdb
    mc.refresh_metadata()

    dest = tmp_path / "steamDB.json"
    shutil.copy(Path("tests/data/dbs/steamDB.json"), dest)
    mc.metadata_mediator.steam_db_path = dest

    pfid = "basic_mod1-multiversion-multiauthor-nodependencies"

    # First blacklist it
    mc.set_steam_db_blacklist(pfid, blacklisted=True, comment="blocked")
    assert mc.steam_db is not None
    assert mc.steam_db.database[pfid].blacklist.value is True

    # Then clear it
    result = mc.set_steam_db_blacklist(pfid, blacklisted=False)
    assert result is True

    # Verify in-memory: defaults mean value=False, comment=""
    entry = mc.steam_db.database[pfid]
    assert entry.blacklist.value is False
    assert entry.blacklist.comment == ""

    # Verify on disk: blacklist should be omitted (omit_defaults=True)
    disk_data = msgspec.json.decode(dest.read_bytes(), type=SteamDbSchema)
    assert disk_data.database[pfid].blacklist.value is False


def test_set_steam_db_blacklist_returns_false_when_no_db(
    metadata_controller_p: MetadataController,
) -> None:
    """Verify returns False when no steam DB is loaded."""
    mc = metadata_controller_p
    # Steam DB is disabled in metadata_controller_p (source = "Disabled")
    mc.refresh_metadata()
    assert mc.steam_db is None

    result = mc.set_steam_db_blacklist("12345", blacklisted=True, comment="test")
    assert result is False


def test_set_steam_db_blacklist_persists_to_disk(
    metadata_controller_with_steamdb: MetadataController,
    tmp_path: Path,
) -> None:
    """Verify the JSON file written to disk is valid and contains the update."""
    mc = metadata_controller_with_steamdb
    mc.refresh_metadata()

    dest = tmp_path / "steamDB.json"
    shutil.copy(Path("tests/data/dbs/steamDB.json"), dest)
    mc.metadata_mediator.steam_db_path = dest

    pfid = "basic_mod4-multiversion-singleauthor-nodependencies"
    mc.set_steam_db_blacklist(pfid, blacklisted=True, comment="reason here")

    # Verify disk file is valid JSON with expected structure
    raw = json.loads(dest.read_text())
    assert "version" in raw
    assert "database" in raw
    assert isinstance(raw["version"], int)
    assert raw["version"] > 0

    # Verify the specific entry
    assert pfid in raw["database"]
    assert raw["database"][pfid]["blacklist"]["value"] is True
    assert raw["database"][pfid]["blacklist"]["comment"] == "reason here"

    # Verify version was updated with expiry offset
    # The version should be roughly time.time() + database_expiry
    import time

    expected_min = int(time.time()) - 10  # allow some slack
    assert raw["version"] >= expected_min


def test_process_creation_adds_mod_to_metadata(
    metadata_controller: MetadataController, tmp_path: Path
) -> None:
    """process_creation should parse a mod and add it to mods_metadata."""
    mod_path = tmp_path / "test_mod"
    mod_path.mkdir()
    about_dir = mod_path / "About"
    about_dir.mkdir()
    (about_dir / "About.xml").write_text(
        "<ModMetaData><name>Test Mod</name><packageId>test.mod</packageId></ModMetaData>"
    )

    metadata_controller.metadata_mediator.local_mods_path = tmp_path
    metadata_controller.metadata_mediator.game_path = tmp_path
    metadata_controller.metadata_mediator._game_version = "1.5"
    metadata_controller.metadata_mediator._mods_metadata = {}

    metadata_controller.process_creation("local", str(mod_path))
    assert str(mod_path) in metadata_controller.mods_metadata


def test_process_creation_normalizes_mod_path(
    metadata_controller: MetadataController, tmp_path: Path
) -> None:
    """A path spelled differently from its metadata key is still registered."""
    mod_path = tmp_path / "test_mod"
    about_dir = mod_path / "About"
    about_dir.mkdir(parents=True)
    (about_dir / "About.xml").write_text(
        "<ModMetaData><name>Test Mod</name><packageId>test.mod</packageId></ModMetaData>"
    )

    metadata_controller.metadata_mediator.local_mods_path = tmp_path
    metadata_controller.metadata_mediator.game_path = tmp_path
    metadata_controller.metadata_mediator._game_version = "1.5"
    metadata_controller.metadata_mediator._mods_metadata = {}
    assert metadata_controller.packageid_to_paths == {}
    created: list[str] = []
    metadata_controller.mod_created_signal.connect(created.append)

    metadata_controller.process_creation("local", f"{tmp_path.as_posix()}//test_mod")

    assert created == [str(mod_path)]
    active, _, _, missing = metadata_controller.get_mods_from_list(["test.mod"])
    assert active == [str(mod_path)]
    assert missing == []


def test_process_deletion_removes_mod(
    metadata_controller: MetadataController, tmp_path: Path
) -> None:
    """process_deletion should remove a mod from mods_metadata."""
    mod_path = str(tmp_path / "test_mod")
    from app.models.metadata.metadata_structure import ListedMod

    metadata_controller.metadata_mediator._mods_metadata = {}
    mock_mod = MagicMock(spec=ListedMod)
    metadata_controller.metadata_mediator._mods_metadata[mod_path] = mock_mod

    metadata_controller.process_deletion("local", mod_path)
    assert mod_path not in metadata_controller.mods_metadata


def test_process_deletion_invalidates_index_when_aux_db_delete_fails(
    metadata_controller: MetadataController, tmp_path: Path
) -> None:
    """A failed aux DB delete leaves mod list resolution using the remaining copy."""
    removed_path = str(tmp_path / "removed")
    remaining_path = str(tmp_path / "remaining")
    package_id = "test.mod"
    metadata_controller.metadata_mediator._mods_metadata = {
        removed_path: _make_about_xml_mod("Removed Mod", package_id, ModType.LOCAL),
        remaining_path: _make_about_xml_mod("Remaining Mod", package_id, ModType.LOCAL),
    }
    assert metadata_controller.packageid_to_paths[package_id] == {
        removed_path,
        remaining_path,
    }

    with (
        patch.object(
            metadata_controller.metadata_db_controller,
            "delete",
            side_effect=RuntimeError("aux DB delete failed"),
        ),
        pytest.raises(RuntimeError, match="aux DB delete failed"),
    ):
        metadata_controller.process_deletion("local", removed_path)

    active, inactive, duplicates, missing = metadata_controller.get_mods_from_list(
        [package_id]
    )
    assert active == [remaining_path]
    assert inactive == []
    assert duplicates == {}
    assert missing == []


def test_process_update_refreshes_metadata(
    metadata_controller: MetadataController, tmp_path: Path
) -> None:
    """process_update should re-parse a mod and update mods_metadata."""
    mod_path = tmp_path / "test_mod"
    mod_path.mkdir()
    about_dir = mod_path / "About"
    about_dir.mkdir()
    (about_dir / "About.xml").write_text(
        "<ModMetaData><name>Original Name</name><packageId>test.mod</packageId></ModMetaData>"
    )

    metadata_controller.metadata_mediator.local_mods_path = tmp_path
    metadata_controller.metadata_mediator.game_path = tmp_path
    metadata_controller.metadata_mediator._game_version = "1.5"
    metadata_controller.metadata_mediator._mods_metadata = {}

    metadata_controller.process_creation("local", str(mod_path))
    assert metadata_controller.mods_metadata[str(mod_path)].name == "Original Name"

    (about_dir / "About.xml").write_text(
        "<ModMetaData><name>Updated Name</name><packageId>test.mod</packageId></ModMetaData>"
    )
    metadata_controller.process_update("local", str(mod_path))
    assert metadata_controller.mods_metadata[str(mod_path)].name == "Updated Name"


# ---- Task 4: get_mods_from_list ----


def _make_about_xml_mod(
    name: str,
    package_id: str,
    mod_type: ModType,
    mod_path: str | None = None,
) -> AboutXmlMod:
    """Helper to create an AboutXmlMod with the given properties.

    mod_type setter is write-once (from UNKNOWN), so we set it immediately.
    mod_path setter is also write-once; we bypass it via _mod_path to avoid
    side-effects on published_file_id cached_property.
    """
    mod = AboutXmlMod(name=name, package_id=CaseInsensitiveStr(package_id))
    mod.mod_type = mod_type
    if mod_path is not None:
        mod._mod_path = Path(mod_path)
    return mod


def test_get_mods_from_list_happy_path(
    metadata_controller: MetadataController,
) -> None:
    """Given a list of package IDs, return correct active/inactive split."""
    mod_a = _make_about_xml_mod("Mod A", "author.moda", ModType.LOCAL, "/mods/mod_a")
    mod_b = _make_about_xml_mod("Mod B", "author.modb", ModType.LOCAL, "/mods/mod_b")
    mod_c = _make_about_xml_mod("Mod C", "author.modc", ModType.LOCAL, "/mods/mod_c")

    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/mod_a": mod_a,
        "/mods/mod_b": mod_b,
        "/mods/mod_c": mod_c,
    }

    active, inactive, duplicates, missing = metadata_controller.get_mods_from_list(
        ["author.modA", "author.modC"]  # case-insensitive
    )

    assert active == ["/mods/mod_a", "/mods/mod_c"]
    assert "/mods/mod_b" in inactive
    assert "/mods/mod_a" not in inactive
    assert "/mods/mod_c" not in inactive
    assert duplicates == {}
    assert missing == []


def test_get_mods_from_list_missing_mods(
    metadata_controller: MetadataController,
) -> None:
    """Package IDs not in metadata appear in the missing list."""
    mod_a = _make_about_xml_mod("Mod A", "author.moda", ModType.LOCAL, "/mods/mod_a")

    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/mod_a": mod_a,
    }

    active, _inactive, _duplicates, missing = metadata_controller.get_mods_from_list(
        ["author.modA", "nonexistent.mod"]
    )

    assert active == ["/mods/mod_a"]
    assert "nonexistent.mod" in missing
    assert len(missing) == 1


def test_get_mods_from_list_duplicate_resolution(
    metadata_controller: MetadataController,
) -> None:
    """When duplicate mods exist, resolve by source priority (default: Ludeon > Local > Workshop)."""
    # Same package ID, different sources
    mod_local = _make_about_xml_mod(
        "Core Local", "ludeon.rimworld", ModType.LOCAL, "/mods/local/core"
    )
    mod_ludeon = _make_about_xml_mod(
        "Core Ludeon", "ludeon.rimworld", ModType.LUDEON, "/mods/ludeon/core"
    )
    mod_workshop = _make_about_xml_mod(
        "Core Workshop",
        "ludeon.rimworld",
        ModType.STEAM_WORKSHOP,
        "/mods/workshop/core",
    )

    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/local/core": mod_local,
        "/mods/ludeon/core": mod_ludeon,
        "/mods/workshop/core": mod_workshop,
    }

    active, inactive, duplicates, missing = metadata_controller.get_mods_from_list(
        ["Ludeon.RimWorld"]
    )

    # Should pick Ludeon source (highest priority in default order)
    assert active == ["/mods/ludeon/core"]
    assert "/mods/local/core" in inactive
    assert "/mods/workshop/core" in inactive
    assert "ludeon.rimworld" in duplicates
    assert len(duplicates["ludeon.rimworld"]) == 3
    assert missing == []


def test_get_mods_from_list_steam_suffix_priority(
    metadata_controller: MetadataController,
) -> None:
    """The _steam suffix triggers Steam Workshop priority for duplicate resolution."""
    mod_local = _make_about_xml_mod(
        "My Mod Local", "author.mymod", ModType.LOCAL, "/mods/local/mymod"
    )
    mod_workshop = _make_about_xml_mod(
        "My Mod Workshop",
        "author.mymod",
        ModType.STEAM_WORKSHOP,
        "/mods/workshop/mymod",
    )

    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/local/mymod": mod_local,
        "/mods/workshop/mymod": mod_workshop,
    }

    active, inactive, _duplicates, missing = metadata_controller.get_mods_from_list(
        ["author.mymod_steam"]
    )

    # _steam suffix => SOURCE_PRIORITY_STEAM: Workshop > Local
    assert active == ["/mods/workshop/mymod"]
    assert "/mods/local/mymod" in inactive
    assert missing == []


def test_get_mods_from_list_git_duplicate_prefers_git_over_workshop(
    metadata_controller: MetadataController,
) -> None:
    """Regression test for issue #2300.

        For a bare package ID (no ``_steam`` suffix), a locally installed git-backed
        copy of a mod must win over a Steam Workshop copy that shares the package ID.
        If ``ModType.GIT`` is missing from the default source-priority order,
        resolution falls through to the Workshop copy and the in-development mod is
    # jscpd:ignore-start
        deactivated on reload.
    """
    mod_git = _make_about_xml_mod(
        "My Mod Git", "author.mymod", ModType.GIT, "/mods/local/mymod"
    )
    mod_workshop = _make_about_xml_mod(
        "My Mod Workshop",
        "author.mymod",
        ModType.STEAM_WORKSHOP,
        "/mods/workshop/mymod",
    )

    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/local/mymod": mod_git,
        "/mods/workshop/mymod": mod_workshop,
    }

    active, inactive, _duplicates, missing = metadata_controller.get_mods_from_list(
        ["author.mymod"]
        # jscpd:ignore-end
    )

    assert active == ["/mods/local/mymod"]
    assert "/mods/workshop/mymod" in inactive
    assert missing == []


def test_get_mods_from_list_steamcmd_duplicate_prefers_steamcmd_over_workshop(
    metadata_controller: MetadataController,
) -> None:
    """A SteamCMD copy must also win over a Workshop copy for a bare package ID.

    Like ``ModType.GIT``, ``ModType.STEAM_CMD`` must be selectable in the default
    source-priority order rather than falling through to Steam Workshop.
    """
    mod_steamcmd = _make_about_xml_mod(
        "My Mod SteamCMD", "author.mymod", ModType.STEAM_CMD, "/mods/local/mymod"
    )
    mod_workshop = _make_about_xml_mod(
        "My Mod Workshop",
        "author.mymod",
        ModType.STEAM_WORKSHOP,
        "/mods/workshop/mymod",
    )

    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/local/mymod": mod_steamcmd,
        "/mods/workshop/mymod": mod_workshop,
    }

    active, inactive, _duplicates, missing = metadata_controller.get_mods_from_list(
        ["author.mymod"]
    )

    assert active == ["/mods/local/mymod"]
    assert "/mods/workshop/mymod" in inactive
    assert missing == []


def test_get_mods_from_list_steam_suffix_prefers_workshop_over_git(
    metadata_controller: MetadataController,
) -> None:
    """The ``_steam`` suffix must still select the Workshop copy even when a
    git-backed copy of the same package ID is present."""
    mod_git = _make_about_xml_mod(
        "My Mod Git", "author.mymod", ModType.GIT, "/mods/local/mymod"
    )
    mod_workshop = _make_about_xml_mod(
        "My Mod Workshop",
        "author.mymod",
        ModType.STEAM_WORKSHOP,
        "/mods/workshop/mymod",
    )

    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/local/mymod": mod_git,
        "/mods/workshop/mymod": mod_workshop,
    }

    active, inactive, _duplicates, missing = metadata_controller.get_mods_from_list(
        ["author.mymod_steam"]
    )

    assert active == ["/mods/workshop/mymod"]
    assert "/mods/local/mymod" in inactive
    assert missing == []


def test_get_mods_from_list_no_duplicates_single_mod(
    metadata_controller: MetadataController,
) -> None:
    """When a package ID has only one mod, no duplicate resolution is needed."""
    mod_a = _make_about_xml_mod(
        "Mod A", "author.moda", ModType.STEAM_WORKSHOP, "/mods/mod_a"
    )

    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/mod_a": mod_a,
    }

    active, inactive, duplicates, missing = metadata_controller.get_mods_from_list(
        ["author.modA"]
    )

    assert active == ["/mods/mod_a"]
    assert inactive == []
    assert duplicates == {}
    assert missing == []


def test_get_mods_from_list_keeps_literal_steam_alias_matches_in_order(
    metadata_controller: MetadataController,
) -> None:
    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/literal": _make_about_xml_mod(
            "Literal", "example.mod_steam", ModType.LOCAL, "/mods/literal"
        ),
        "/mods/base": _make_about_xml_mod(
            "Base", "example.mod", ModType.STEAM_WORKSHOP, "/mods/base"
        ),
    }

    active, inactive, duplicates, missing = metadata_controller.get_mods_from_list(
        ["example.mod_STEAM", "example.mod"]
    )

    assert active == ["/mods/literal", "/mods/base", "/mods/base"]
    assert inactive == []
    assert duplicates == {}
    assert missing == []


def test_get_mods_from_list_skips_already_processed_duplicate(
    metadata_controller: MetadataController,
) -> None:
    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/local/dup": _make_about_xml_mod(
            "Dup Local", "example.dup", ModType.LOCAL, "/mods/local/dup"
        ),
        "/mods/workshop/dup": _make_about_xml_mod(
            "Dup Workshop", "example.dup", ModType.STEAM_WORKSHOP, "/mods/workshop/dup"
        ),
    }

    active, inactive, duplicates, missing = metadata_controller.get_mods_from_list(
        ["example.dup", "example.dup_steam"]
    )

    assert active == ["/mods/local/dup"]
    assert inactive == ["/mods/workshop/dup"]
    assert duplicates == {"example.dup": ["/mods/local/dup", "/mods/workshop/dup"]}
    assert missing == []


def test_get_mods_from_list_ignores_indexed_paths_missing_from_metadata(
    metadata_controller: MetadataController,
) -> None:
    """An index newer than the metadata snapshot must not raise KeyError."""
    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/a": _make_about_xml_mod("A", "test.a", ModType.LOCAL),
    }
    metadata_controller._packageid_to_paths_cache = {
        "test.a": {"/mods/a", "/mods/a_copy"},
        "test.b": {"/mods/b"},
    }

    assert metadata_controller.get_mods_from_list(["test.a", "test.b"]) == (
        ["/mods/a"],
        [],
        {},
        ["test.b"],
    )


def test_get_mods_from_list_empty_list(
    metadata_controller: MetadataController,
) -> None:
    """An empty package ID list should produce all mods as inactive."""
    mod_a = _make_about_xml_mod("Mod A", "author.moda", ModType.LOCAL, "/mods/mod_a")

    metadata_controller.metadata_mediator._mods_metadata = {
        "/mods/mod_a": mod_a,
    }

    active, inactive, _duplicates, missing = metadata_controller.get_mods_from_list([])

    assert active == []
    assert inactive == ["/mods/mod_a"]
    assert missing == []


@pytest.mark.parametrize("exists", [False, True])
def test_live_config_empty_or_missing_does_not_write(
    metadata_controller: MetadataController, tmp_path: Path, exists: bool
) -> None:
    core = str(tmp_path / "Core")
    metadata_controller.metadata_mediator._mods_metadata = {
        core: _make_about_xml_mod("Core", "ludeon.rimworld", ModType.LUDEON, core)
    }
    config = tmp_path / "ModsConfig.xml"
    if exists:
        make_mods_config(config, [])
    original = config.read_bytes() if exists else None

    with (
        patch("app.utils.schema.show_warning") as import_warning,
        patch.object(dialogue, "show_warning") as config_warning,
    ):
        active, inactive, duplicates, missing = metadata_controller.get_mods_from_list(
            str(config)
        )

    assert config.exists() is exists
    if exists:
        assert config.read_bytes() == original
    assert (active, inactive) == (([], [core]) if exists else ([core], []))
    assert duplicates == {}
    assert missing == []
    import_warning.assert_not_called()
    config_warning.assert_not_called()


@pytest.mark.parametrize(
    "contents",
    [
        b"<savegame><meta><modIds><li>ludeon.rimworld</li></modIds></meta></savegame>",
        b"<ModsConfigData><activeMods><li>ludeon.rimworld</li></activeMods>",
    ],
)
def test_invalid_live_config_warns_without_loading_a_recoverable_prefix(
    metadata_controller: MetadataController, tmp_path: Path, contents: bytes
) -> None:
    config = tmp_path / "ModsConfig.xml"
    config.write_bytes(contents)
    core = str(tmp_path / "Core")
    metadata_controller.metadata_mediator._mods_metadata = {
        core: _make_about_xml_mod("Core", "ludeon.rimworld", ModType.LUDEON, core)
    }

    with (
        patch("app.utils.schema.show_warning"),
        patch.object(dialogue, "show_warning") as warning,
    ):
        result = metadata_controller.get_mods_from_list(str(config))

    assert result == ([], [core], {}, [])
    warning.assert_called_once()
    assert "ModsConfig.xml" in warning.call_args.kwargs["text"]
    assert config.read_bytes() == contents


# ---- Local mods path derivation ----


def test_reset_paths_derives_local_mods_from_game_when_empty(
    metadata_controller: MetadataController,
) -> None:
    """When local_folder is empty but game_folder is set, local_mods_path is derived as game_path / 'Mods'."""
    metadata_controller._get_active_instance().game_folder = (
        "tests/data/mod_examples/RimWorld"
    )
    metadata_controller._get_active_instance().local_folder = ""

    metadata_controller.reset_paths()

    assert metadata_controller.metadata_mediator.local_mods_path == Path(
        "tests/data/mod_examples/RimWorld/Mods"
    )


def test_reset_paths_preserves_explicit_local_folder(
    metadata_controller: MetadataController,
) -> None:
    """An explicitly set local_folder is NOT overwritten by derivation."""
    metadata_controller._get_active_instance().game_folder = (
        "tests/data/mod_examples/RimWorld"
    )
    metadata_controller._get_active_instance().local_folder = (
        "tests/data/mod_examples/Local"
    )

    metadata_controller.reset_paths()

    assert metadata_controller.metadata_mediator.local_mods_path == Path(
        "tests/data/mod_examples/Local"
    )


def test_reset_paths_leaves_local_mods_none_when_no_game(
    metadata_controller: MetadataController,
) -> None:
    """When both game_folder and local_folder are empty, local_mods_path stays None."""
    metadata_controller._get_active_instance().game_folder = ""
    metadata_controller._get_active_instance().local_folder = ""

    metadata_controller.reset_paths()

    assert metadata_controller.metadata_mediator.local_mods_path is None


def test_is_waylith_delegates_to_mediator(
    metadata_controller: MetadataController,
) -> None:
    metadata_controller.metadata_mediator._game_version = "1.7.4"
    assert metadata_controller.is_waylith is True

    metadata_controller.metadata_mediator._game_version = "1.6.4"
    assert metadata_controller.is_waylith is False


@pytest.mark.parametrize(
    ("game_version", "supported_versions", "expected"),
    [
        ("1.7.4", {"1.6"}, True),
        ("1.7.4", {"1.5", "1.6"}, True),
        ("1.7.4", {"1.10"}, True),
        ("1.7.4", {"1.5"}, False),
        ("1.7.4", {"1.7"}, False),
        ("1.7.4", {"bogus"}, False),
        ("1.6.4", {"1.5"}, False),
    ],
)
def test_is_soft_version_mismatch(
    metadata_controller: MetadataController,
    game_version: str,
    supported_versions: set[str],
    expected: bool,
) -> None:
    mod = _make_about_xml_mod("Mod", "author.mod", ModType.LOCAL, "/mods/mod")
    mod.supported_versions = supported_versions
    metadata_controller.metadata_mediator._mods_metadata = {"/mods/mod": mod}
    metadata_controller.metadata_mediator._game_version = game_version

    assert metadata_controller.is_soft_version_mismatch("/mods/mod") is expected


def test_is_soft_version_mismatch_false_for_non_about_xml_mod(
    metadata_controller: MetadataController,
) -> None:
    metadata_controller.metadata_mediator._game_version = "1.7.4"
    metadata_controller.is_version_mismatch = lambda path: True  # type: ignore[method-assign]

    assert metadata_controller.is_soft_version_mismatch("/mods/unknown") is False
