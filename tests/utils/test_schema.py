import os
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from app.utils.schema import (
    ModsConfigStatus,
    generate_rimworld_mods_list,
    read_mods_config,
    validate_rimworld_mods_list,
)
from tests.game_layout_fixtures import make_mods_config


def test_read_mods_config_preserves_order_case_and_source_suffixes(
    tmp_path: Path,
) -> None:
    package_ids = ["Author.Uninstalled_STEAM", "ludeon.rimworld", "Other.Mod_steam"]
    config = make_mods_config(tmp_path / "ModsConfig.xml", package_ids)
    result = read_mods_config(config)
    assert result.status is ModsConfigStatus.VALID
    assert result.package_ids == tuple(package_ids)


def test_read_mods_config_distinguishes_missing_from_unreadable(
    tmp_path: Path,
) -> None:
    config = tmp_path / "ModsConfig.xml"
    assert read_mods_config(config).status is ModsConfigStatus.MISSING
    assert not config.exists()
    config.mkdir()
    assert read_mods_config(config).status is ModsConfigStatus.INVALID


def test_read_mods_config_rejects_a_dangling_symlink(tmp_path: Path) -> None:
    config = tmp_path / "ModsConfig.xml"
    target = tmp_path / "missing.xml"
    try:
        config.symlink_to(target)
    except OSError as error:
        if getattr(error, "winerror", None) == 1314:
            pytest.skip("Windows symlink creation requires Developer Mode or privilege")
        raise
    assert read_mods_config(config).status is ModsConfigStatus.INVALID
    assert config.is_symlink()
    assert not target.exists()


@pytest.mark.parametrize("replace_before_open", [False, True])
def test_read_mods_config_rejects_a_fifo_without_blocking(
    tmp_path: Path, replace_before_open: bool
) -> None:
    if os.name != "posix":
        pytest.skip("Named-pipe filesystem entry requires POSIX")
    config = tmp_path / "ModsConfig.xml"
    if replace_before_open:
        make_mods_config(config, [])
    else:
        os.mkfifo(config)
    open_file = os.open

    def open_pipe(path: str, flags: int) -> int:
        assert flags & os.O_NONBLOCK
        if replace_before_open:
            config.unlink()
            os.mkfifo(config)
        return open_file(path, flags)

    with (
        patch("app.utils.schema.os.open", side_effect=open_pipe),
        patch("app.utils.schema.ElementTree.parse") as parse,
    ):
        assert read_mods_config(config).status is ModsConfigStatus.INVALID
    parse.assert_not_called()


@pytest.mark.parametrize(
    "contents",
    [
        "",
        "<activeMods/><activeMods/>",
        "<activeMods>text</activeMods>",
        "<activeMods><li> </li></activeMods>",
        "<activeMods><li><nested/></li></activeMods>",
        "stray text<activeMods/>",
        "<version>1.7</version>stray text<activeMods/>",
    ],
)
def test_read_mods_config_rejects_invalid_active_lists(
    tmp_path: Path, contents: str
) -> None:
    config = tmp_path / "ModsConfig.xml"
    config.write_text(f"<ModsConfigData>{contents}</ModsConfigData>", encoding="utf-8")
    result = read_mods_config(config)
    assert result.status is ModsConfigStatus.INVALID
    assert result.package_ids == ()


class TestGenerateRimworldModsList:
    def test_basic_generation(self) -> None:
        result = generate_rimworld_mods_list(
            "1.5",
            ["ludeon.rimworld", "brrainz.harmony"],
        )
        assert result["ModsConfigData"]["version"] == "1.5"
        active = result["ModsConfigData"]["activeMods"]["li"]
        assert active == ["ludeon.rimworld", "brrainz.harmony"]

    def test_known_expansions_excludes_base_game(self) -> None:
        result = generate_rimworld_mods_list(
            "1.5",
            ["ludeon.rimworld"],
            dlc_ids=["ludeon.rimworld", "ludeon.rimworld.royalty"],
        )
        known = result["ModsConfigData"]["knownExpansions"]["li"]
        assert "ludeon.rimworld" not in known
        assert "ludeon.rimworld.royalty" in known

    def test_empty_packageids(self) -> None:
        result = generate_rimworld_mods_list("1.5", [])
        assert result["ModsConfigData"]["activeMods"]["li"] == []


class TestValidateRimworldModsList:
    @patch("app.utils.schema.show_warning")
    def test_modsconfig_format(self, mock_warn: MagicMock, qapp: Any) -> None:
        data = {
            "ModsConfigData": {
                "activeMods": {"li": ["ludeon.rimworld", "brrainz.harmony"]}
            }
        }
        result = validate_rimworld_mods_list(data)
        assert result == ["ludeon.rimworld", "brrainz.harmony"]
        mock_warn.assert_not_called()

    @patch("app.utils.schema.show_warning")
    def test_modsconfig_single_mod_string(
        self, mock_warn: MagicMock, qapp: Any
    ) -> None:
        data = {"ModsConfigData": {"activeMods": {"li": "ludeon.rimworld"}}}
        result = validate_rimworld_mods_list(data)
        assert result == ["ludeon.rimworld"]
        mock_warn.assert_not_called()

    @patch("app.utils.schema.show_warning")
    def test_savegame_format(self, mock_warn: MagicMock, qapp: Any) -> None:
        data = {"savegame": {"meta": {"modIds": {"li": ["ludeon.rimworld"]}}}}
        result = validate_rimworld_mods_list(data)
        assert result == ["ludeon.rimworld"]
        mock_warn.assert_not_called()

    @patch("app.utils.schema.show_warning")
    def test_saved_mod_list_format(self, mock_warn: MagicMock, qapp: Any) -> None:
        data = {"savedModList": {"meta": {"modIds": {"li": ["ludeon.rimworld"]}}}}
        result = validate_rimworld_mods_list(data)
        assert result == ["ludeon.rimworld"]
        mock_warn.assert_not_called()

    @patch("app.utils.schema.show_warning")
    def test_invalid_format_returns_default(
        self, mock_warn: MagicMock, qapp: Any
    ) -> None:
        result = validate_rimworld_mods_list({"garbage": "data"})
        assert result == ["Ludeon.RimWorld"]
        mock_warn.assert_called_once()
