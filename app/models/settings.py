import json
import sys
from json import JSONDecodeError
from os import path, rename
from pathlib import Path
from shutil import copy2, copytree, rmtree
from time import time
from typing import Any

import msgspec
from loguru import logger
from PySide6.QtCore import QObject
from PySide6.QtWidgets import QApplication

from app.controllers.instance_controller import InstanceController
from app.models.instance import Instance
from app.utils.acf_utils import (
    is_rimworld_workshop_folder,
    validate_acf_file_exists,
)
from app.utils.app_info import AppInfo
from app.utils.constants import (
    DEFAULT_INSTANCE_NAME,
    INSTANCE_FOLDER_NAME,
    STEAM_FOLDER_NAME,
    STEAMCMD_FOLDER_NAME,
    SortMethod,
)
from app.utils.event_bus import EventBus
from app.utils.generic import handle_remove_read_only
from app.utils.json_utils import atomic_json_dump
from app.utils.modern_settings import DEFAULT_COLUMN_PRESET
from app.views.dialogue import BinaryChoiceDialog, InformationBox


class Settings(QObject):
    MIN_SIZE = 400
    MAX_SIZE = 1600
    DEFAULT_WIDTH = 900
    DEFAULT_HEIGHT = 600

    @staticmethod
    def validate_window_custom_size(width: int, height: int) -> tuple[int, int]:
        """Validate custom width and height, resetting to defaults if out of range."""
        if not (Settings.MIN_SIZE <= width <= Settings.MAX_SIZE):
            width = Settings.DEFAULT_WIDTH
        if not (Settings.MIN_SIZE <= height <= Settings.MAX_SIZE):
            height = Settings.DEFAULT_HEIGHT
        return width, height

    def __init__(self) -> None:
        super().__init__()

        self._settings_file = AppInfo().app_settings_file
        self._debug_file = AppInfo().app_storage_folder / "DEBUG"

        # RimSort Update check
        self.check_for_update_startup: bool = True

        # Databases
        self.external_steam_metadata_source: str = "Configured URL"
        self.external_steam_metadata_file_path: str = str(
            AppInfo().app_storage_folder / "steamDB.json"
        )
        self.external_steam_metadata_repo: str = (
            "https://github.com/RimSort/Steam-Workshop-Database"
        )
        self.external_steam_metadata_url: str = "https://github.com/RimSort/Steam-Workshop-Database/archive/refs/heads/main.zip"

        self.external_community_rules_metadata_source: str = "Configured URL"
        self.external_community_rules_file_path: str = str(
            AppInfo().app_storage_folder / "communityRules.json"
        )
        self.external_community_rules_repo: str = (
            "https://github.com/RimSort/Community-Rules-Database"
        )
        self.external_community_rules_url: str = "https://github.com/RimSort/Community-Rules-Database/archive/refs/heads/main.zip"

        # Default (-1) means do not delete data from Aux Metadata DB
        self.aux_db_time_limit: int = -1

        self.external_no_version_warning_metadata_source: str = "Configured URL"
        self.external_no_version_warning_file_path: str = str(
            AppInfo().app_storage_folder / "ModIdsToFix.xml"
        )
        self.external_no_version_warning_repo_path: str = (
            "https://github.com/emipa606/NoVersionWarning"
        )
        self.external_no_version_warning_url: str = (
            "https://github.com/emipa606/NoVersionWarning/archive/refs/heads/main.zip"
        )

        self.external_use_this_instead_metadata_source: str = "Configured URL"
        self.external_use_this_instead_file_path: str = str(
            AppInfo().databases_folder / "UseThisInstead" / "replacements.json.gz"
        )
        self.external_use_this_instead_repo_path: str = (
            "https://github.com/emipa606/UseThisInstead"
        )
        self.external_use_this_instead_url: str = (
            "https://github.com/emipa606/UseThisInstead/archive/refs/heads/main.zip"
        )

        self.external_rimworld_versions_metadata_source: str = "Configured URL"
        self.external_rimworld_versions_file_path: str = str(
            AppInfo().databases_folder / "rimworld-versions" / "rimworld_versions.json"
        )
        self.external_rimworld_versions_repo_path: str = (
            "https://github.com/bukforks/rimworld-versions"
        )
        self.external_rimworld_versions_url: str = (
            "https://github.com/bukforks/rimworld-versions/archive/refs/heads/main.zip"
        )

        # Sorting
        self.sorting_algorithm: SortMethod = SortMethod.TOPOLOGICAL
        # Whether to use moddependencies as loadTheseBefore rules
        self.use_moddependencies_as_loadTheseBefore: bool = False
        # Whether to use alternativePackageIds as satisfying dependencies
        self.use_alternative_package_ids_as_satisfying_dependencies: bool = True
        # Whether to check for missing dependencies when sorting
        self.check_dependencies_on_sort: bool = True

        # XML parsing behavior
        # If enabled, About.xml *ByVersion tags take precedence over base tags
        # e.g., modDependenciesByVersion, loadAfterByVersion, loadBeforeByVersion, incompatibleWithByVersion, descriptionsByVersion
        self.prefer_versioned_about_tags: bool = True
        self.render_unity_rich_text: bool = True
        self.color_background_instead_of_text_toggle: bool = True
        self.case_insensitive_about_xml_lookup: bool = sys.platform == "linux"

        # Whether to notify user about missing mods
        self.try_download_missing_mods: bool = True
        # Whether to notify user about duplicate mods
        self.duplicate_mods_warning: bool = True
        # Whether to show the "recently updated" indicator on Steam Workshop mods
        self.mod_list_updated_indicator: bool = False
        # Number of days within which a workshop mod counts as "recently updated"
        self.mod_list_updated_threshold_days: int = 3
        # Whether to show per-mod startup load time from the Loading Progress mod
        self.mod_list_startup_impact: bool = False
        # Whether to enable Mod type filter
        self.mod_type_filter: bool = True
        # Whether to hide invalid mods
        self.hide_invalid_mods_when_filtering: bool = False
        # Inactive mods sort state saving
        self.save_inactive_mods_sort_state: bool = False
        self.inactive_mods_sort_key: str = "FILESYSTEM_MODIFIED_TIME"
        self.inactive_mods_sort_descending: bool = True

        # DB Builder
        self.db_builder_include: str = "all_mods"
        self.build_steam_database_dlc_data: bool = True
        self.build_steam_database_update_toggle: bool = False
        self.steam_apikey: str = ""
        # Disable by default previously this was 7 days "604800"
        self.database_expiry: int = 0

        # SteamCMD
        self.steamcmd_validate_downloads: bool = True
        self.steamcmd_delete_before_update: bool = False

        # todds
        self.todds_preset: str = "optimized"
        self.todds_custom_command: str = ""
        self.todds_active_mods_target: bool = True
        self.todds_dry_run: bool = False
        self.todds_overwrite: bool = False
        self.auto_delete_orphaned_dds: bool = False
        self.auto_run_todds_before_launch: bool = False

        # External Tools
        self.text_editor_location: str = ""
        self.text_editor_folder_arg: str = ""
        self.text_editor_file_arg: str = ""

        # Theme
        self.enable_themes: bool = True
        self.theme_name: str = "RimPy"
        self.disable_save_button_blinking: bool = False

        # Profile (mod-management UI format): "RimSort" is classic, "RimSort - Modern UI" modern
        self.profile_format: str = "RimSort"

        # Active Columns: six slots naming the columns shown in the Modern UI's center table
        self.active_columns: list[str] = [
            "Default",
            "Mod Version",
            "Author",
            "Modified Time",
            "Folder Size",
        ]

        # Categories file: empty means the default beside RimSort's other databases
        self.categories_file: str = ""

        # Modern UI row style: striped (alternating) or plain background
        self.modern_ui_striped_rows: bool = True

        # Modern UI category divider style: "solid", a flat block, or "neon", a gradient band
        self.modern_ui_category_style: str = "solid"

        # Modern UI category text alignment: "left", "center", or "right"
        self.modern_ui_category_text_align: str = "center"

        # Active-mod coloring: "default" as the classic lists paint it, or "double_gradient"
        self.modern_ui_active_mod_style: str = "double_gradient"

        # Modern UI panel shrunk: "fixed" holds its width, "horizontal_scrollbar" scrolls, "both"
        self.modern_ui_panel_width: str = "both"

        # Modern UI table columns: "automatic" sizes them, "manual" leaves them to the user
        self.modern_ui_column_sizes: str = "automatic"

        # The column presets: the slots saved under each one's name, and the one chosen
        self.modern_ui_column_presets: dict[str, list[str]] = {}
        self.modern_ui_column_preset: str = DEFAULT_COLUMN_PRESET

        # The left panel's cards by key in the order a user dragged them; empty is the built order
        self.modern_ui_info_panel_order: list[str] = []

        # The left panel's cards by key: True is open, False folded, as a user left them by hand
        self.modern_ui_card_states: dict[str, bool] = {}

        self.font_family: str = QApplication.font().family()
        self.font_size: int = 12

        # Language
        self.language = "en_US"

        # Accessibility
        #
        # Alert sounds: "windows_default" keeps the system's sound; a set plays at sound_volume
        self.sound_set: str = "windows_default"
        self.sound_volume: int = 70
        # Color vision: the deficiency the shown colors are corrected for; "none" leaves them
        self.color_vision_deficiency: str = "none"
        # Which of a mod's marks tell it apart: "colors", "symbols" or "both"
        self.sorting_method: str = "both"
        # A mod's color lives on its symbol alone, where it has one
        self.colored_symbols: bool = False
        # The Modern UI's lists show a color the user picked for a mod only when this is on
        self.modern_ui_classic_color_visibility: bool = False

        # Launch state
        # Dialogue positioning
        self.constrain_dialogues_to_main_window_monitor: bool = False

        # Launch state setting: "maximized", "normal", or "custom"
        # Main Window
        self.main_window_launch_state: str = "maximized"
        self.main_window_custom_width: int = 900
        self.main_window_custom_height: int = 600

        # Browser Window
        self.browser_window_launch_state: str = "maximized"
        self.browser_window_custom_width: int = 900
        self.browser_window_custom_height: int = 600

        # Settings Window
        self.settings_window_custom_width: int = 900
        self.settings_window_custom_height: int = 600

        # Advanced
        self.debug_logging_enabled: bool = False
        self.watchdog_toggle: bool = True

        # Backups
        self.backup_saves_on_launch: bool = False
        self.last_backup_date: str = ""
        self.auto_backup_retention_count: int = 10
        self.auto_backup_compression_count: int = 10
        self.steam_mods_update_check: bool = False
        self.update_databases_on_startup: bool = True
        self.include_mod_notes_in_mod_name_filter: bool = False
        # UI: Save-comparison labels and icons
        self.show_save_comparison_indicators: bool = True
        # Mod list history: write a timestamped snapshot on every save
        self.modlist_history_enabled: bool = True
        self.modlist_history_retention_count: int = 100
        # Clear button behavior
        self.clear_moves_dlc: bool = False

        # Update backup settings
        self.enable_backup_before_update: bool = True
        self.max_backups: int = 3

        # Authentication
        self.rentry_auth_code: str = ""
        self.github_username: str = ""
        self.github_token: str = ""

        # GitHub Mod Updates
        self.github_update_check_enabled: bool = True
        self.github_update_check_interval_hours: int = 24

        # Auxiliary Metadata DB
        self.enable_aux_db_behavior_editing: bool = False

        # Player Log
        self.auto_load_player_log_on_startup: bool = False

        # Instances
        self.current_instance: str = DEFAULT_INSTANCE_NAME
        self.current_instance_path: str = str(
            Path(AppInfo().app_storage_folder)
            / INSTANCE_FOLDER_NAME
            / self.current_instance
        )
        self.instances: dict[str, Instance] = {DEFAULT_INSTANCE_NAME: Instance()}

        # Color Picker Custom Colors (Store as hex)
        self.color_picker_custom_colors: list[str] = []

        # Active mod list dividers: list of {uuid, name, collapsed, index}
        self.active_mods_dividers: list[dict[str, Any]] = []

        # Accumulates human-readable warnings from the last model-level
        # steam integration validation so the UI can show them on dialog open.
        self._steam_integration_warnings: list[str] = []

    @property
    def aux_db_path(self) -> Path:
        """
        Get the path to the auxiliary metadata database for the current instance.
        """

        instance = self.instances[self.current_instance]
        # Default instance never uses override
        override = (
            ""
            if self.current_instance == DEFAULT_INSTANCE_NAME
            else instance.instance_folder_override
        )
        instance_path = InstanceController.get_instance_folder_path(
            self.current_instance, override
        )
        return instance_path / "aux_metadata.db"

    def __setattr__(self, key: str, value: Any) -> None:
        # If private attribute, set it normally
        if key.startswith("_"):
            super().__setattr__(key, value)
            return

        if hasattr(self, key) and getattr(self, key) == value:
            return
        super().__setattr__(key, value)
        EventBus().settings_have_changed.emit()

    def load(self) -> None:
        if self._debug_file.exists() and self._debug_file.is_file():
            self.debug_logging_enabled = True
        else:
            self.debug_logging_enabled = False

        try:
            with open(str(self._settings_file), "r") as file:
                data = json.load(file)
                # Assume there are mitigations unless we reach else block
                mitigations = True
                # Mitigate issues when "instances" key is not parsed, but the old path attributes are present
                if not data.get("instances"):
                    logger.debug(
                        "Instances key not found in settings.json. Performing mitigation."
                    )
                    steamcmd_prefix_default_instance_path = str(
                        Path(
                            AppInfo().app_storage_folder
                            / INSTANCE_FOLDER_NAME
                            / DEFAULT_INSTANCE_NAME
                        )
                    )
                    # Create Default instance
                    data["instances"] = {
                        DEFAULT_INSTANCE_NAME: Instance(
                            name=DEFAULT_INSTANCE_NAME,
                            game_folder=data.get("game_folder", ""),
                            local_folder=data.get("local_folder", ""),
                            workshop_folder=data.get("workshop_folder", ""),
                            config_folder=data.get("config_folder", ""),
                            run_args=self._migrate_run_args_value(
                                data.get("run_args", "")
                            ),
                            steamcmd_install_path=steamcmd_prefix_default_instance_path,
                            steam_client_integration=False,
                        )
                    }
                    steamcmd_prefix_to_mitigate = data.get("steamcmd_install_path", "")
                    steamcmd_path_to_mitigate = str(
                        Path(steamcmd_prefix_to_mitigate) / STEAMCMD_FOLDER_NAME
                    )
                    steam_path_to_mitigate = str(
                        Path(steamcmd_prefix_to_mitigate) / STEAM_FOLDER_NAME
                    )
                    if steamcmd_prefix_to_mitigate and path.exists(
                        steamcmd_prefix_to_mitigate
                    ):
                        logger.debug(
                            "Configured SteamCMD install path found. Attempting to migrate it to the Default instance path..."
                        )
                        steamcmd_prefix_steamcmd_path = str(
                            Path(steamcmd_prefix_default_instance_path)
                            / STEAMCMD_FOLDER_NAME
                        )
                        steamcmd_prefix_steam_path = str(
                            Path(steamcmd_prefix_default_instance_path)
                            / STEAM_FOLDER_NAME
                        )
                        try:
                            if path.exists(steamcmd_prefix_steamcmd_path):
                                current_timestamp = int(time())
                                rename(
                                    steamcmd_prefix_steamcmd_path,
                                    f"{steamcmd_prefix_steamcmd_path}_{current_timestamp}",
                                )
                            elif path.exists(steamcmd_prefix_steam_path):
                                current_timestamp = int(time())
                                rename(
                                    steamcmd_prefix_steam_path,
                                    f"{steamcmd_prefix_steam_path}_{current_timestamp}",
                                )
                            logger.info(
                                f"Migrated SteamCMD install path from {steamcmd_prefix_to_mitigate} to {steamcmd_prefix_default_instance_path}"
                            )
                            copytree(
                                steamcmd_path_to_mitigate,
                                steamcmd_prefix_steamcmd_path,
                                symlinks=True,
                            )
                            logger.info(
                                f"Deleting old SteamCMD install path at {steamcmd_path_to_mitigate}..."
                            )
                            rmtree(
                                steamcmd_path_to_mitigate,
                                ignore_errors=False,
                                onerror=handle_remove_read_only,
                            )
                            logger.info(
                                f"Migrated SteamCMD data path from {steam_path_to_mitigate} to {steamcmd_prefix_default_instance_path}"
                            )
                            copytree(
                                steam_path_to_mitigate,
                                steamcmd_prefix_steam_path,
                                symlinks=True,
                            )
                            logger.info(
                                f"Deleting old SteamCMD data path at {steam_path_to_mitigate}..."
                            )
                            rmtree(
                                steam_path_to_mitigate,
                                ignore_errors=False,
                                onerror=handle_remove_read_only,
                            )
                        except Exception as e:
                            logger.error(
                                f"Failed to migrate SteamCMD install path. Error: {e}"
                            )
                elif (
                    not data.get("current_instance")
                    or data["current_instance"] not in data["instances"]
                ):
                    logger.debug(
                        "Current instance not found in settings.json. Performing mitigation."
                    )
                    data["current_instance"] = DEFAULT_INSTANCE_NAME

                    new_path = str(
                        Path(AppInfo().app_storage_folder)
                        / "instances"
                        / data.get("current_instance")
                    )
                    data["current_instance_path"] = new_path
                elif not data.get("current_instance_path"):
                    new_path = str(
                        Path(AppInfo().app_storage_folder)
                        / "instances"
                        / data.get("current_instance")
                    )
                    data["current_instance_path"] = new_path
                else:
                    # There was nothing to mitigate, so don't save the model to the file
                    mitigations = False
            # The settings file handle is closed at this point. The forced save
            # below must run outside the ``with`` block: on Windows, replacing a
            # file that is still open for reading fails with
            # ``PermissionError [WinError 5]`` (see #2317/#2323).
            # Parse data from settings.json into the model
            self._from_dict(data)
            # Validate Steam integration configuration after loading
            config_fixed = self._validate_steam_integration_config()
            # Save the model to the file if there were mitigations or config fixes
            if mitigations or config_fixed:
                self._save_after_load()
            else:
                # Update .backup only if no mitigations/config fixing took place
                # This might prevent overwriting a good/better backup
                self.update_backup()

        except FileNotFoundError:
            self._save_after_load()
        except JSONDecodeError:
            self.handle_corrupted_settings()

    def _save_after_load(self) -> None:
        """Persist settings during ``load()`` without aborting startup.

        Load-time mitigation and Steam integration validation can trigger a
        save. If that write fails (for example the settings file is read-only
        or locked by another process) the in-memory configuration is still
        usable, so the failure is logged and startup continues instead of
        crashing. A later save retries the write.

        :return: None
        """
        try:
            self.save()
        except OSError as e:
            logger.error(f"Failed to save settings during load: {e}")

    def save(self) -> None:
        if self.debug_logging_enabled:
            self._debug_file.touch(exist_ok=True)
        else:
            self._debug_file.unlink(missing_ok=True)

        self._validate_steam_integration_config()
        atomic_json_dump(self._to_dict(), str(self._settings_file), indent=4)

    def _save_blinking_preference(self, disabled: bool) -> None:
        """Persist the preference without writing other in-memory settings."""
        with self._settings_file.open(encoding="utf-8") as settings_file:
            data = json.load(settings_file)
        if not isinstance(data, dict):
            raise TypeError("Settings file must contain a JSON object")
        data["disable_save_button_blinking"] = disabled
        atomic_json_dump(data, str(self._settings_file), indent=4)

    def handle_corrupted_settings(self) -> None:
        use_old_backup = False
        msg = self.tr("Your settings file seems to be corrupted and cannot be loaded.")
        if (AppInfo().settings_backups_folder / "settings.json.backup").exists():
            msg += " " + self.tr(
                "RimSort found a backup at {backup_path}. Do you want to attempt to recover your settings from this backup?"
            ).format(
                backup_path=AppInfo().settings_backups_folder / "settings.json.backup"
            )
        elif (AppInfo().settings_backups_folder / "settings.json.backup.old").exists():
            msg += " " + self.tr(
                "RimSort found an old backup at {backup_path}. Do you want to attempt to recover your settings from this backup?"
            ).format(
                backup_path=AppInfo().settings_backups_folder
                / "settings.json.backup.old"
            )
            use_old_backup = True
        else:
            msg += " " + self.tr(
                "No backup file was found, RimSort will reset your settings to defaults."
            )

        dlg = BinaryChoiceDialog(
            title=self.tr("Settings Load Error"),
            text=msg,
            information=self.tr(
                "If you proceed, a backup of the corrupted file will be saved to {corrupted_path}."
            ).format(
                corrupted_path=AppInfo().settings_backups_folder
                / "settings.json.corrupted"
            ),
            positive_text=self.tr("Proceed"),
            negative_text=self.tr("Exit RimSort"),
        )
        if dlg.exec_is_positive():
            try:
                self.recover_backup(use_old_backup=use_old_backup)
            except Exception as e:
                logger.error(f"Failed to recover settings from backup: {e}")
                InformationBox(
                    title=self.tr("Settings Recovery Failed"),
                    text=self.tr(
                        "RimSort failed to recover your settings from the backup. "
                        'You may be able to manually recover your settings by restoring "settings.json.backup" or "settings.json.backup.old" from {backups_folder} to {settings_file}.'
                    ).format(
                        backups_folder=AppInfo().settings_backups_folder,
                        settings_file=self._settings_file,
                    ),
                ).exec()
        else:
            sys.exit(0)

    def update_backup(self) -> bool:
        backups_dir = AppInfo().settings_backups_folder

        backup_path = backups_dir / f"{self._settings_file.name}.backup"
        backup_old_path = backups_dir / f"{self._settings_file.name}.backup.old"
        try:
            if backup_path.exists():
                copy2(backup_path, backup_old_path)
            if self._settings_file.exists():
                copy2(self._settings_file, backup_path)
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to update settings backup: {e}")
            return False

    def recover_backup(self, use_old_backup: bool = False) -> bool:
        logger.info("Attempting to recover settings from backup...")
        try:
            backups_dir = AppInfo().settings_backups_folder

            backup_path = backups_dir / f"{self._settings_file.name}.backup"
            backup_old_path = backups_dir / f"{self._settings_file.name}.backup.old"
            corrupted_path = backups_dir / f"{self._settings_file.name}.corrupted"

            if self._settings_file.exists():
                copy2(self._settings_file, corrupted_path)

            if backup_path.exists():
                copy2(backup_path, self._settings_file)
            elif use_old_backup and backup_old_path.exists():
                copy2(backup_old_path, self._settings_file)
            else:
                logger.info("No backup settings file found. Resetting to defaults.")
                self._settings_file.unlink()
                return False

            return True

        except Exception as e:
            logger.error(f"Failed to recover settings from backup: {e}")
            return False

    @staticmethod
    def _migrate_run_args_value(value: object) -> str:
        """Migrate legacy run_args formats to a single string.

        Handles all historical formats:
        - [] -> ""
        - ["-logfile", "/path", "-flag"] -> "-logfile /path -flag"
        - ["-logfile,/path,-flag"] -> "-logfile /path -flag"
        - ["-logfile /path -flag"] -> "-logfile /path -flag"
        - "already a string" -> "already a string"

        :param value: The raw run_args value from settings JSON
        :return: Normalized run_args string
        """
        if isinstance(value, str):
            return value
        if not isinstance(value, list):
            return ""
        if not value:
            return ""
        if len(value) == 1:
            arg = value[0]
            if "," in arg:
                parts = [p.strip() for p in arg.split(",") if p.strip()]
                return " ".join(parts)
            return arg
        return " ".join(value)

    def _from_dict(self, data: dict[str, Any]) -> None:
        special_attributes = ["instances"]

        for key, value in data.items():
            if key in special_attributes:
                continue
            if not hasattr(self, key):
                continue
            setattr(self, key, value)

        if "instances" in data:
            # Convert to Instance objects
            instances = {}
            for instance_name, instance_data in data["instances"].items():
                if isinstance(instance_data, Instance):
                    instances[instance_name] = instance_data
                elif isinstance(instance_data, dict):
                    if "run_args" in instance_data:
                        instance_data["run_args"] = self._migrate_run_args_value(
                            instance_data["run_args"]
                        )
                    instances[instance_name] = msgspec.convert(instance_data, Instance)
                else:
                    logger.warning(
                        f"Instance data for {instance_name} is not a valid type: {type(instance_data)}"
                    )
            self.instances = instances

    def _to_dict(self, skip_private: bool = True) -> dict[str, Any]:
        special_attributes = ["instances"]
        skip_attributes = ["destroyed", "objectNameChanged"]

        data = {}

        for key, value in self.__dict__.items():
            if key in special_attributes:
                continue
            if key in skip_attributes:
                continue
            if skip_private and key.startswith("_"):
                continue
            data[key] = value

        # Serialize instances using msgspec
        instances_dict = {}
        for name, instance in self.instances.items():
            instances_dict[name] = msgspec.json.decode(
                msgspec.json.encode(instance), type=dict
            )
        data["instances"] = instances_dict
        return data

    def _validate_steam_integration_config(self) -> bool:
        """
        Validate and fix Steam client integration configuration on load.

        Ensures that Steam client integration settings are consistent:
        - If ``steam_client_integration`` is enabled but ``workshop_folder`` is
          empty or does not pass validation (path must end with ``294100`` and
          ``appworkshop_294100.acf`` must exist), disable integration and
          clear the workshop folder.
        - If ``launch_via_steam_protocol`` is enabled without
          ``steam_client_integration``, disable it.

        Invalid configurations are silently fixed without user interaction.
        Validation does **not** depend on ``launch_via_steam_protocol``.

        :return: True if configuration was fixed, False if no changes were made.
        """
        instance = self.instances[self.current_instance]
        fixed = False

        # Fix: steam protocol requires steam client integration
        if instance.launch_via_steam_protocol and not instance.steam_client_integration:
            logger.warning(
                "Steam protocol launch is enabled but Steam client integration is disabled. Disabling..."
            )
            instance.launch_via_steam_protocol = False
            fixed = True

        # Validate steam_client_integration prerequisites
        if instance.steam_client_integration:
            if not instance.workshop_folder:
                logger.warning(
                    "Steam client integration is enabled but workshop folder is not configured. Disabling..."
                )
                instance.steam_client_integration = False
                instance.launch_via_steam_protocol = False
                fixed = True
                self._steam_integration_warnings.append(
                    "Steam client integration requires a Steam mods location to be configured.<br><br>"
                    "Steam client integration, Steam mods location, and Steam protocol launch have been disabled."
                )
            elif not (
                is_rimworld_workshop_folder(instance.workshop_folder)
                and validate_acf_file_exists(instance.workshop_folder)
            ):
                logger.warning(
                    f"Workshop folder validation failed for: {instance.workshop_folder}. "
                    "Disabling Steam client integration and clearing workshop folder..."
                )
                instance.steam_client_integration = False
                instance.launch_via_steam_protocol = False
                instance.workshop_folder = ""
                fixed = True
                self._steam_integration_warnings.append(
                    "Steam client integration has been disabled because the configured Steam mods "
                    "location is not a valid RimWorld Steam Workshop folder.<br><br>"
                    "Steam mods location and Steam protocol launch have been cleared."
                )

        # Clear orphaned workshop folder when integration is disabled
        if not instance.steam_client_integration and instance.workshop_folder:
            logger.warning(
                "Steam client integration is disabled. Clearing workshop folder..."
            )
            instance.workshop_folder = ""
            fixed = True
            self._steam_integration_warnings.append(
                "Steam client integration is disabled.<br><br>"
                "The Steam mods location has been cleared."
            )

        return fixed
