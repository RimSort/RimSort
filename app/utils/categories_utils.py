from __future__ import annotations

import json
from pathlib import Path
from typing import Any, TypeIs

from loguru import logger

from app.utils.app_info import AppInfo

DEFAULT_CATEGORIES: dict[str, Any] = {
    "categories": [
        {
            "name": "Core",
            "color": "#3b82f6",
            "mods": ["RimWorld"],
        }
    ]
}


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
        # The default used to sit in the storage's root. It moves on the
        # first look, so categories already made carry over.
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
            # An unwritable or unreachable parent directory must not stop
            # the main window from opening; run on the defaults instead
            logger.warning(f"Failed to create categories file {path}: {e}")
        return DEFAULT_CATEGORIES
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        logger.warning(f"Failed to read categories file {path}: {e}")
        return DEFAULT_CATEGORIES
    if not _valid_categories(data):
        # A file that parses but has the wrong shape (a bare list, a
        # category without its keys) would crash the color resolver while
        # the lists are filled
        logger.warning(f"Invalid categories structure in {path}; using defaults")
        return DEFAULT_CATEGORIES
    return data


def save_categories(settings_categories_file: str, data: dict[str, Any]) -> bool:
    """Persist the categories file to its configured path."""
    path = get_categories_path(settings_categories_file)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=4), encoding="utf-8")
        return True
    except OSError as e:
        logger.warning(f"Failed to write categories file {path}: {e}")
        return False
