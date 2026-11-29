import os
import stat
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

from loguru import logger
from PySide6.QtCore import QCoreApplication

from app.utils.constants import RIMWORLD_PACKAGE_IDS
from app.utils.xml import xml_path_to_json
from app.views.dialogue import show_warning

translate = QCoreApplication.translate


class ModsConfigStatus(Enum):
    VALID = auto()
    MISSING = auto()
    INVALID = auto()


@dataclass(frozen=True)
class ModsConfigRead:
    status: ModsConfigStatus
    package_ids: tuple[str, ...] = ()


def _open_config(path: str, flags: int) -> int:
    return os.open(path, flags | getattr(os, "O_NONBLOCK", 0))


def read_mods_config(path: Path) -> ModsConfigRead:
    """Read the live config without recovery parsing or writing to disk."""
    try:
        with open(path, "rb", opener=_open_config) as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError("Expected a regular config file")
            root = ElementTree.parse(stream).getroot()
        active_lists = root.findall("activeMods")
        if root.tag != "ModsConfigData" or len(active_lists) != 1:
            raise ValueError("Expected ModsConfigData with one activeMods list")
        if (root.text or "").strip() or any(
            (child.tail or "").strip() for child in root
        ):
            raise ValueError("Unexpected text in ModsConfigData")

        active = active_lists[0]
        if active.text and active.text.strip():
            raise ValueError("Unexpected text in activeMods")
        package_ids = []
        for item in active:
            package_id = (item.text or "").strip()
            if (
                item.tag != "li"
                or not package_id
                or len(item)
                or (item.tail and item.tail.strip())
            ):
                raise ValueError("Invalid entry in activeMods")
            package_ids.append(package_id)
    except (OSError, ElementTree.ParseError, ValueError, LookupError) as error:
        if isinstance(error, FileNotFoundError) and not path.is_symlink():
            return ModsConfigRead(ModsConfigStatus.MISSING)
        logger.warning(f"Could not read or validate ModsConfig.xml at {path}: {error}")
        return ModsConfigRead(ModsConfigStatus.INVALID)
    return ModsConfigRead(ModsConfigStatus.VALID, tuple(package_ids))


def read_rimworld_mod_list(path: str) -> list[str]:
    """Read a user-selected list with the legacy import parser."""
    return validate_rimworld_mods_list(xml_path_to_json(path))


def generate_rimworld_mods_list(
    game_version: str, packageids: list[str], dlc_ids: list[str] = RIMWORLD_PACKAGE_IDS
) -> dict[str, Any]:
    """
    Generate the default Rimworld mods list
    """
    return {
        "ModsConfigData": {
            "version": game_version,
            "activeMods": {
                "li": packageids,
            },
            "knownExpansions": {
                "li": [
                    packageid
                    for packageid in dlc_ids
                    if packageid.lower() in RIMWORLD_PACKAGE_IDS
                    and packageid.lower() != "ludeon.rimworld"
                ],
            },
        },
    }


def validate_rimworld_mods_list(
    mods_config_data: dict[str, Any],
) -> list[str]:
    """
    Validate format of RimWorld-supported mod lists

    :return: True if the ModsConfig is in the expected format, otherwise False.
    """
    logger.debug("Validating RimWorld mods list")
    try:
        # RimWorld Config/ModsConfig.xml format
        if (
            mods_config_data.get("ModsConfigData", {})
            .get("activeMods", {})
            .get("li", {})
        ):
            logger.info("Validated XML formatting (RimWorld Config/ModsConfig.xml)")
            active_mods = mods_config_data["ModsConfigData"]["activeMods"]["li"]
            if isinstance(active_mods, list):
                return active_mods
            elif isinstance(active_mods, str):
                return [active_mods]
        # RimWorld .rws XML save file format
        elif (
            mods_config_data.get("savegame", {})
            .get("meta", {})
            .get("modIds", {})
            .get("li", {})
        ):
            logger.info("Validated XML formatting (RimWorld .rws savegame)")
            active_mods = mods_config_data["savegame"]["meta"]["modIds"]["li"]
            return [active_mods] if isinstance(active_mods, str) else active_mods
        # RimWorld .rws XML file format
        elif (
            mods_config_data.get("savedModList", {})
            .get("meta", {})
            .get("modIds", {})
            .get("li", {})
        ):
            logger.info("Validated XML formatting (RimWorld .rml modlist)")
            active_mods = mods_config_data["savedModList"]["meta"]["modIds"]["li"]
            return [active_mods] if isinstance(active_mods, str) else active_mods
    except Exception as e:
        logger.error(f"Error trying to validate data: {e}")
        show_warning(
            title=translate("validate_rimworld_mods_list", "Unable to read data"),
            text=translate(
                "validate_rimworld_mods_list",
                "RimSort was unable to read the supplied mods list.",
            ),
            information=translate(
                "validate_rimworld_mods_list",
                "The supplied mods list may be missing or invalid. "
                + "If you just (re)installed RimWorld, you may need to run it once to generate the mods list.",
            ),
            details=str(e),
        )
    else:
        logger.error(f"Invalid format: {mods_config_data}")
        show_warning(
            title=translate("validate_rimworld_mods_list", "Unable to read data"),
            text=(
                translate(
                    "validate_rimworld_mods_list",
                    "RimSort was unable to read the supplied mods list because it may be invalid or missing.",
                )
            ),
        )

    return ["Ludeon.RimWorld"]
