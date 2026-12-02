"""Read-only diagnostics for missing official game content."""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from app.models.metadata.metadata_structure import AboutXmlMod, ListedMod, ModType
from app.services.game_layout_service import resolve_game_layout
from app.utils.constants import RIMWORLD_PACKAGE_IDS
from app.utils.schema import ModsConfigStatus, read_mods_config

_OFFICIAL_PACKAGE_IDS = frozenset(RIMWORLD_PACKAGE_IDS)


@dataclass(frozen=True)
class OfficialContentIssues:
    missing_package_ids: tuple[str, ...]
    config_unreadable: bool
    data_path: Path | None

    @property
    def has_issues(self) -> bool:
        return bool(self.missing_package_ids) or self.config_unreadable


def find_official_content_issues(
    mods: Mapping[str, ListedMod], game_path: Path, mods_config_path: Path
) -> OfficialContentIssues:
    """Compare enabled official IDs with valid metadata from the selected Data root."""
    layout = resolve_game_layout(game_path)
    discovered: set[str] = set()
    if layout is not None:
        for mod in mods.values():
            if (
                not isinstance(mod, AboutXmlMod)
                or not mod.valid
                or mod.mod_type != ModType.LUDEON
            ):
                continue
            package_id = str(mod.package_id).casefold()
            if package_id not in _OFFICIAL_PACKAGE_IDS or mod.mod_path is None:
                continue
            try:
                if mod.mod_path.is_dir() and mod.mod_path.parent.samefile(
                    layout.data_path
                ):
                    discovered.add(package_id)
            except OSError:
                continue
    config = read_mods_config(mods_config_path)
    enabled = {
        package_id.casefold().removesuffix("_steam")
        for package_id in config.package_ids
    } & _OFFICIAL_PACKAGE_IDS
    missing = ({"ludeon.rimworld"} | enabled) - discovered
    return OfficialContentIssues(
        tuple(sorted(missing)),
        config.status is ModsConfigStatus.INVALID,
        layout.data_path if layout is not None else None,
    )
