from __future__ import annotations

import copy
import json
import locale
import time
from pathlib import Path
from typing import Any, TypeIs

from loguru import logger

from app.utils.app_info import AppInfo

# Core and the official expansions sit together, listed by name and by package id both
DEFAULT_CATEGORIES: dict[str, Any] = {
    "categories": [
        {
            "name": "Core",
            "color": "#3b82f6",
            "mods": [
                "RimWorld",
                "ludeon.rimworld",
                "Royalty",
                "ludeon.rimworld.royalty",
                "Ideology",
                "ludeon.rimworld.ideology",
                "Biotech",
                "ludeon.rimworld.biotech",
                "Anomaly",
                "ludeon.rimworld.anomaly",
                "Odyssey",
                "ludeon.rimworld.odyssey",
            ],
        }
    ]
}

# Files that could not be read and could not be set aside: nothing saves over them
_UNSAVABLE: set[Path] = set()


def default_categories_path() -> Path:
    """Where the categories file lives unless one is configured: beside
    RimSort's other databases."""
    return AppInfo().databases_folder / "categories.json"


def get_categories_path(settings_categories_file: str) -> Path:
    """The configured categories file's path. An empty setting means the
    default, which sits beside RimSort's other databases."""
    if settings_categories_file:
        return Path(settings_categories_file)
    current = default_categories_path()
    former = AppInfo().app_storage_folder / "categories.json"
    if not current.exists() and former.exists():
        # Moved from the storage's root on the first look, so categories already made carry over
        try:
            current.parent.mkdir(parents=True, exist_ok=True)
            former.replace(current)
            logger.info(f"Moved the categories file to {current}")
        except OSError as e:
            logger.warning(f"Could not move the categories file to {current}: {e}")
            return former
    return current


def _valid_categories(data: object) -> TypeIs[dict[str, Any]]:
    """The structure every consumer walks: a dict holding a list of
    categories, each with a string name, color, and member list."""
    if not isinstance(data, dict):
        return False
    categories = data.get("categories")
    if not isinstance(categories, list):
        return False
    for category in categories:
        if not (
            isinstance(category, dict)
            and isinstance(category.get("name"), str)
            and isinstance(category.get("color"), str)
            and isinstance(category.get("mods"), list)
        ):
            return False
    return True


def _read_text(path: Path) -> str:
    """The file's text: UTF-8 as RimSort writes it, else the system's own
    encoding, else UTF-16 when a byte-order mark says so."""
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        pass
    encodings: list[str] = []
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        encodings.append("utf-16")
    encodings.append(locale.getpreferredencoding(False))
    for encoding in encodings:
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8")


def _set_aside(path: Path, why: str) -> dict[str, Any]:
    """Move a file RimSort cannot use beside itself and run on a fresh copy
    of the defaults, so that the next save writes a new file and the user's
    own stays within reach. A file that cannot be moved is never saved over."""
    aside: Path = path.with_name(
        f"{path.stem}.corrupt-{time.strftime('%Y%m%d-%H%M%S')}{path.suffix}"
    )
    backup: Path | None = aside
    try:
        path.replace(aside)
    except OSError:
        _UNSAVABLE.add(path)
        backup = None
    if backup is None:
        logger.warning(
            f"Categories file {path} {why} and could not be set aside; "
            "using defaults and leaving the file as it is"
        )
    else:
        logger.warning(
            f"Categories file {path} {why}; moved to {backup}, using defaults"
        )
    return copy.deepcopy(DEFAULT_CATEGORIES)


def load_categories(settings_categories_file: str) -> dict[str, Any]:
    """Load the categories file, creating the default ("Core" holding
    RimWorld) on first use."""
    path = get_categories_path(settings_categories_file)
    if not path.exists():
        try:
            logger.info(f"Creating default categories file: {path}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(DEFAULT_CATEGORIES, indent=4), encoding="utf-8")
        except OSError as e:
            # An unwritable or unreachable parent must not stop the main window from opening
            logger.warning(f"Failed to create categories file {path}: {e}")
        return copy.deepcopy(DEFAULT_CATEGORIES)
    try:
        data = json.loads(_read_text(path))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        return _set_aside(path, f"could not be read as JSON ({e})")
    except OSError as e:
        return _set_aside(path, f"could not be read ({e})")
    if not _valid_categories(data):
        return _set_aside(path, "does not hold a list of categories")
    _UNSAVABLE.discard(path)
    return data


def save_categories(settings_categories_file: str, data: dict[str, Any]) -> bool:
    """Persist the categories file to its configured path."""
    path = get_categories_path(settings_categories_file)
    if path in _UNSAVABLE:
        logger.warning(
            f"Refusing to save categories over {path}: it could not be read and "
            "was left as it is"
        )
        return False
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=4), encoding="utf-8")
        return True
    except OSError as e:
        logger.warning(f"Failed to write categories file {path}: {e}")
        return False
