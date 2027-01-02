import os
from typing import Any

from loguru import logger
from PySide6.QtGui import QColor
from sqlalchemy.orm.session import Session

from app.controllers.metadata_controller import MetadataController
from app.controllers.metadata_db_controller import AuxMetadataController
from app.models.metadata.metadata_structure import AboutXmlMod, ModType
from app.models.settings import Settings
from app.utils.aux_db_utils import (
    auxdb_get_aux_db_entry,
    auxdb_get_ignored_issues,
    auxdb_get_mod_color,
    auxdb_get_mod_symbol,
    auxdb_get_mod_tags,
    auxdb_get_mod_user_notes,
    auxdb_get_mod_warning_toggled,
)
from app.utils.categories_utils import get_categories_path, load_categories
from app.utils.mod_utils import resolve_workshop_updated_timestamp
from app.utils.symbols import is_symbol

# Category membership, cached by path and time: the lists build thousands of metadata objects
_CATEGORY_COLOR_CACHE: dict[str, tuple[float, dict[str, dict[str, str]]]] = {}


def _category_member_values(settings: Settings) -> dict[str, dict[str, str]]:
    """Every category member's color and symbol, as text, read from the
    categories file once per change of the file."""
    # An empty setting means the default location, resolved as every categories reader does
    categories_path = get_categories_path(
        getattr(settings, "categories_file", "") or ""
    )
    if not categories_path.exists():
        return {}
    cache_key = str(categories_path)
    try:
        mtime = os.path.getmtime(categories_path)
    except OSError:
        return {}
    cached = _CATEGORY_COLOR_CACHE.get(cache_key)
    if cached is not None and cached[0] == mtime:
        return cached[1]
    values: dict[str, dict[str, str]] = {}
    try:
        categories = load_categories(getattr(settings, "categories_file", "") or "")
    except Exception as e:
        logger.warning(f"Could not load categories for coloring: {e}")
        categories = {"categories": []}
    for category in categories.get("categories", []):
        color_text = str(category.get("color", "") or "")
        symbol_text = str(category.get("symbol", "") or "")
        for key in category.get("mods", []) or []:
            member = values.setdefault(str(key).casefold(), {})
            if color_text and QColor(color_text).isValid():
                member.setdefault("color", color_text)
            if is_symbol(symbol_text):
                member.setdefault("symbol", symbol_text)
    _CATEGORY_COLOR_CACHE[cache_key] = (mtime, values)
    return values


def _category_member_value(settings: Settings, path: str, field: str) -> str | None:
    """One category value for the mod: the first its package id or
    name finds, the same pair the Modern table matches on."""
    values = _category_member_values(settings)
    try:
        metadata_controller = MetadataController.instance()
        mod = metadata_controller.get_mod(path)
    except Exception:
        return None
    if mod is None:
        return None
    keys = [
        str(getattr(mod, "package_id", "") or "").casefold(),
        str(getattr(mod, "name", "") or "").casefold(),
    ]
    for key in keys:
        if not key:
            continue
        found = values.get(key, {}).get(field)
        if found is not None:
            return found
    return None


def _category_color_for(settings: Settings, path: str) -> QColor | None:
    """The category's color for a mod that carries no hand-picked one, in
    both profiles. Matches by package id and name, the same pair the
    Modern table matches on."""
    color_text = _category_member_value(settings, path, "color")
    return QColor(color_text) if color_text is not None else None


def _category_symbol_for(settings: Settings, path: str) -> str | None:
    """The symbol of the category the mod belongs to, found the way its
    color is, for a mod carrying no hand-picked symbol."""
    return _category_member_value(settings, path, "symbol")


class CustomListWidgetItemMetadata:
    """
    A class to store metadata for CustomListWidgetItem.
    """

    def __init__(
        self,
        path: str,
        settings: Settings,
        errors_warnings: str = "",
        errors: str = "",
        warnings: str = "",
        warning_toggled: bool = False,
        ignored_issues: set[str] | None = None,
        filtered: bool = False,
        hidden_by_filter: bool = False,
        user_notes: str = "",
        invalid: bool | None = None,
        mismatch: bool | None = None,
        mod_color: QColor | None = None,
        mod_symbol: str | None = None,
        mod_tags: list[str] | None = None,
        alternative: str | None = None,
        list_type: str | None = None,
        aux_metadata_controller: AuxMetadataController | None = None,
        aux_metadata_session: Session | None = None,
    ) -> None:
        """
        Must provide a path, the rest is optional.

        Unless explicitly provided, invalid and mismatch are automatically set based on the path using metadata controller.

        :param path: str, the path of the mod which corresponds to a mod's metadata key
        :param settings: Settings, settings model instance
        :param errors_warnings: a string of errors and warnings
        :param errors: a string of errors for the notification tooltip
        :param warnings: a string of warnings for the notification tooltip
        :param warning_toggled: a bool representing if the warning/error icons are toggled off
        :param ignored_issues: the kinds of issue the user ignores one by one, read from the aux metadata database unless given
        :param filtered: a bool representing whether the widget's item is filtered
        :param hidden_by_filter: a bool representing whether the widget's item is hidden because of a filter
        :param invalid: a bool representing whether the widget's item is an invalid mod
        :param user_notes: str, representing the users own notes for this mod
        :param mismatch: a bool representing whether the widget's item has a version mismatch
        :param mod_color: QColor, the color of the mod's text/background in the modlist
        :param mod_symbol: str, the symbol shown beside the mod, when it was already looked up
        :param alternative: a string representing whether the widget's item has an alternative mod
        :param aux_metadata_controller: AuxMetadataController, an instance of the controller used for fetching mod color
        :param aux_metadata_session: Session, an instance of the session used for fetching mod color
        """
        # Do not cache the metadata controller, aux metadata controller or settings controller
        # They will cause freezes/crashes when dragging mods from inactive->active or vice versa

        # Metadata attributes
        self.path = path
        self.errors_warnings = errors_warnings
        self.errors = errors
        self.warnings = warnings
        self.filtered = filtered
        self.hidden_by_filter = hidden_by_filter
        if not warning_toggled:
            self.warning_toggled = auxdb_get_mod_warning_toggled(
                settings, path, aux_metadata_controller, aux_metadata_session
            )
        else:
            self.warning_toggled = warning_toggled
        self.ignored_issues: set[str] = (
            ignored_issues
            if ignored_issues is not None
            else auxdb_get_ignored_issues(
                settings, path, aux_metadata_controller, aux_metadata_session
            )
        )
        # The kinds of issue the mod carries, filled in by the list's recalculation
        self.issues: set[str] = set()
        self.invalid = (
            invalid if invalid is not None else self.get_invalid_by_path(path)
        )
        self.mismatch = (
            mismatch if mismatch is not None else self.get_mismatch_by_path(path)
        )
        if mod_color is None:
            self.mod_color = auxdb_get_mod_color(
                settings, path, aux_metadata_controller, aux_metadata_session
            )
        else:
            self.mod_color = mod_color
        # A hand-picked color wins; the flag keeps later styling passes from painting over it
        self.mod_color_hand_picked = self.mod_color is not None
        if self.mod_color is None:
            self.mod_color = _category_color_for(settings, path)
        # A hand-picked symbol wins the same way; otherwise its category's symbol follows
        self.mod_symbol = (
            auxdb_get_mod_symbol(
                settings, path, aux_metadata_controller, aux_metadata_session
            )
            if mod_symbol is None
            else mod_symbol
        )
        self.mod_symbol_hand_picked = bool(self.mod_symbol)
        if not self.mod_symbol:
            self.mod_symbol = _category_symbol_for(settings, path)
        self.alternative = (
            alternative
            if alternative is not None
            else self.get_alternative_by_path(path)
        )
        self.mod_tags = (
            auxdb_get_mod_tags(
                settings, path, aux_metadata_controller, aux_metadata_session
            )
            if mod_tags is None
            else mod_tags
        )
        # Workshop update timestamp, only resolved when the indicator is enabled
        # (avoids an extra aux DB lookup per item when the feature is off).
        self.updated_timestamp: int | None = (
            self.get_updated_timestamp_by_path(
                path, settings, aux_metadata_controller, aux_metadata_session
            )
            if settings.mod_list_updated_indicator
            else None
        )
        # Startup impact (per-mod load time), stamped during the bulk
        # errors/warnings recompute when the feature is enabled
        self.startup_impact_s: float | None = None
        self.startup_impact_tooltip: str = ""
        # Persist list type for UI logic that depends on which list the item is in (Active/Inactive)
        self.list_type = list_type

        logger.debug(
            f"Finished initializing CustomListWidgetItemMetadata for path: {path}"
        )
        if user_notes == "":
            self.user_notes = auxdb_get_mod_user_notes(
                settings, path, aux_metadata_controller, aux_metadata_session
            )
        else:
            self.user_notes = user_notes

    def get_invalid_by_path(self, path: str) -> bool:
        """
        Get the invalid status of the mod by its path.

        :param path: str, the path of the mod
        :return: bool, the invalid status of the mod
        """
        metadata_controller = MetadataController.instance()
        try:
            mod = metadata_controller.get_mod(path)
            if mod is None:
                return False
            return not isinstance(mod, AboutXmlMod)
        except KeyError:
            logger.error(f"Path {path} not found in metadata")
            return False

    def get_mismatch_by_path(self, path: str) -> bool:
        """
        Get the version mismatch status of the mod by its path.

        :param path: str, the path of the mod
        :return: bool, the version mismatch status of the mod
        """
        metadata_controller = MetadataController.instance()
        try:
            return metadata_controller.is_version_mismatch(path)
        except KeyError:
            logger.error(f"Path {path} not found in metadata")
            return False

    def get_updated_timestamp_by_path(
        self,
        path: str,
        settings: Settings,
        aux_metadata_controller: AuxMetadataController | None,
        aux_metadata_session: Session | None,
    ) -> int | None:
        """
        Get the workshop update timestamp for the mod by its path.

        Only Steam Workshop / SteamCMD mods have a meaningful workshop update
        time; every other source (local, git, Ludeon) returns None so the
        "recently updated" indicator never shows for them.

        :param path: str, the path of the mod
        :return: int | None, the epoch update timestamp, or None if unavailable
        """
        metadata_controller = MetadataController.instance()
        try:
            mod = metadata_controller.get_mod(path)
        except KeyError:
            logger.error(f"Path {path} not found in metadata")
            return None
        if mod is None or mod.mod_type not in (
            ModType.STEAM_WORKSHOP,
            ModType.STEAM_CMD,
        ):
            return None
        entry = auxdb_get_aux_db_entry(
            settings, path, aux_metadata_controller, aux_metadata_session
        )
        return resolve_workshop_updated_timestamp(entry)

    def get_alternative_by_path(self, path: str) -> str | None:
        """
        Get the "has alternative" status of the mod by its path.

        :param path: str, the path of the mod
        :return: None if there is no alternative, otherwise the replacement string.
        """
        metadata_controller = MetadataController.instance()
        try:
            mr = metadata_controller.has_alternative_mod(path)
            if mr is None:
                return None
            return f"{mr.name} ({mr.pfid}) by {mr.author}"

        except KeyError:
            logger.info(f"Path {path} not found in metadata - probably non-steam mod")
            return None

    def __getitem__(self, key: str) -> Any:
        """
        Get the value of the attribute by key.

        :param key: str, the attribute name
        :return: Any, the value of the attribute
        """
        return getattr(self, key)

    def __setitem__(self, key: str, value: Any) -> None:
        """
        Set the value of the attribute by key.

        :param key: str, the attribute name
        :param value: Any, the value to set
        """
        setattr(self, key, value)
