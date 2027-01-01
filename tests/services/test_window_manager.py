"""Tests for WindowManager's missing Publish Field ID query."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from app.models.metadata.metadata_structure import (
    AboutXmlMod,
    CaseInsensitiveStr,
    ModType,
)
from app.services.window_manager import WindowManager
from app.utils.ignore_manager import IgnoreManager


def _mod(
    folder: str,
    mod_type: ModType,
    package_id: str,
    pfid: str | None = None,
) -> AboutXmlMod:
    mod = AboutXmlMod()
    mod.mod_path = Path("/fake") / folder
    mod._mod_type = mod_type
    mod.package_id = CaseInsensitiveStr(package_id)
    mod.__dict__["published_file_id"] = pfid
    return mod


def _missing_paths(
    controller: MagicMock, mods: list[AboutXmlMod], ignored: set[str] | None = None
) -> list[str]:
    controller.mods_metadata = {str(m.mod_path): m for m in mods}
    with patch.object(
        IgnoreManager, "load_ignored_mods", return_value=ignored or set()
    ):
        return WindowManager(controller).get_missing_publishfieldid_paths()


@pytest.mark.parametrize("mod_type", [ModType.LOCAL, ModType.GIT])
def test_local_and_git_mods_without_pfid_are_not_reported(
    mock_metadata_controller: MagicMock, mod_type: ModType
) -> None:
    mod = _mod("MyDevMod", mod_type, "author.mydevmod")
    assert _missing_paths(mock_metadata_controller, [mod]) == []


@pytest.mark.parametrize(
    "mod_type", [ModType.STEAM_WORKSHOP, ModType.STEAM_CMD, ModType.UNKNOWN]
)
def test_non_local_mods_without_pfid_are_reported(
    mock_metadata_controller: MagicMock, mod_type: ModType
) -> None:
    mod = _mod("SomeMod", mod_type, "author.somemod")
    assert _missing_paths(mock_metadata_controller, [mod]) == [str(mod.mod_path)]


def test_mods_with_pfid_are_not_reported(mock_metadata_controller: MagicMock) -> None:
    mod = _mod("123456", ModType.STEAM_WORKSHOP, "author.somemod", pfid="123456")
    assert _missing_paths(mock_metadata_controller, [mod]) == []


def test_ignored_mods_are_not_reported(mock_metadata_controller: MagicMock) -> None:
    mod = _mod("SomeMod", ModType.STEAM_CMD, "author.somemod")
    assert (
        _missing_paths(mock_metadata_controller, [mod], ignored={"author.somemod"})
        == []
    )
