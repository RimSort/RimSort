from pathlib import Path

from loguru import logger
from PySide6.QtCore import QCoreApplication, Slot
from PySide6.QtWidgets import QAbstractButton, QComboBox

from app.controllers.language_controller import LanguageController
from app.controllers.settings_tabs.base_tab_controller import BaseTabController
from app.controllers.theme_controller import ThemeController
from app.models.settings import Settings
from app.utils.app_info import AppInfo
from app.utils.categories_utils import default_categories_path
from app.utils.color_vision import NO_CORRECTION
from app.utils.constants import CLASSIC_PROFILE, MODERN_PROFILE
from app.utils.event_bus import EventBus
from app.utils.generic import platform_specific_open, restart_application
from app.utils.gui_info import show_dialogue_conditional
from app.utils.mod_marks import BOTH
from app.utils.modern_columns import current_slot
from app.utils.modern_settings import COLUMN_PRESETS, DEFAULT_COLUMN_PRESET
from app.utils.sounds import WINDOWS_DEFAULT
from app.views.settings_dialog import SettingsDialog


class AppearanceTabController(BaseTabController):
    """Controller for the Appearance tab and the Accessibility tab, which
    holds the sounds and the language in sections of its own.

    Manages: the profile and its options, theme settings, font settings,
    language selection, alert sounds, color vision, the Modern UI's
    settings, main/browser/settings window launch states, and dialogue
    positioning.
    """

    # Set when a save changes a setting that only takes effect after a restart
    _profile_format_switched: bool = False
    _language_switched: bool = False

    def __init__(
        self,
        settings: Settings,
        dialog: SettingsDialog,
    ) -> None:
        super().__init__(settings, dialog)
        self._theme_controller = ThemeController()
        self._language_controller = LanguageController()

    def connect_signals(self) -> None:
        # Main window radio buttons toggle custom size spinboxes
        self.dialog.main_launch_maximized_radio.toggled.connect(
            self.dialog.disable_main_custom_size_spinboxes
        )
        self.dialog.main_launch_normal_radio.toggled.connect(
            self.dialog.disable_main_custom_size_spinboxes
        )
        self.dialog.main_launch_custom_radio.toggled.connect(
            self.dialog.enable_main_custom_size_spinboxes
        )
        # Browser window radio buttons toggle custom size spinboxes
        self.dialog.browser_launch_maximized_radio.toggled.connect(
            self.dialog.disable_browser_custom_size_spinboxes
        )
        self.dialog.browser_launch_normal_radio.toggled.connect(
            self.dialog.disable_browser_custom_size_spinboxes
        )
        self.dialog.browser_launch_custom_radio.toggled.connect(
            self.dialog.enable_browser_custom_size_spinboxes
        )

        # Settings Window (modal dialog — spinboxes always enabled)
        self.dialog.settings_custom_width_spinbox.setEnabled(True)
        self.dialog.settings_custom_height_spinbox.setEnabled(True)

        # Theme location open button
        self.dialog.theme_location_open_button.clicked.connect(
            self._on_theme_location_open_button_clicked
        )

        # The profile format box alone switches the profile; the Modern UI group follows it
        self.dialog.profile_format_combobox.currentIndexChanged.connect(
            self._on_profile_format_changed
        )

        # A preset fills the six slots with its own columns
        self.dialog.column_preset_group.buttonClicked.connect(
            self._on_column_preset_clicked
        )

        # Categories file: Open shows its folder; the file itself has one fixed place
        self.dialog.categories_file_open_button.clicked.connect(
            self._on_categories_file_open_clicked
        )

    def update_view_from_model(self) -> None:
        # Profile: select by identifier, then let the Modern UI group follow the selection
        self._select_identifier(
            self.dialog.profile_format_combobox,
            self.settings.profile_format,
            CLASSIC_PROFILE,
        )
        self._sync_modern_group()
        for slot, combobox in enumerate(self.dialog.active_columns_comboboxes):
            # A slot an earlier build saved lands on the column it was split into
            column = current_slot(
                self.settings.active_columns[slot]
                if slot < len(self.settings.active_columns)
                else "None"
            )
            # The identifier is matched first; an older build's saved label is matched on its text
            index = combobox.findData(column)
            if index < 0:
                index = combobox.findText(column)
            combobox.setCurrentIndex(max(0, index))
        # The preset chosen last time is the one shown, whatever the slots hold
        self._show_column_preset(self.settings.modern_ui_column_preset)
        # The default shows as its own path, as the Locations tab shows a configured folder
        self.dialog.categories_file_input.setText(
            self.settings.categories_file or str(default_categories_path())
        )
        self._select_identifier(
            self.dialog.modern_row_style_combobox,
            "striped" if self.settings.modern_ui_striped_rows else "plain",
            "plain",
        )
        self._select_identifier(
            self.dialog.modern_category_style_combobox,
            self.settings.modern_ui_category_style,
            "solid",
        )
        self._select_identifier(
            self.dialog.modern_category_align_combobox,
            self.settings.modern_ui_category_text_align,
            "center",
        )
        self._select_identifier(
            self.dialog.modern_active_style_combobox,
            self.settings.modern_ui_active_mod_style,
            "default",
        )
        self._select_identifier(
            self.dialog.modern_panel_width_combobox,
            self.settings.modern_ui_panel_width,
            "both",
        )
        self._select_identifier(
            self.dialog.modern_column_sizes_combobox,
            self.settings.modern_ui_column_sizes,
            "automatic",
        )
        self.dialog.disable_save_button_blinking_checkbox.setChecked(
            self.settings.disable_save_button_blinking
        )

        # Theme
        self.dialog.enable_themes_checkbox.setChecked(self.settings.enable_themes)
        self._theme_controller.populate_themes_combobox(self.dialog.themes_combobox)
        self._theme_controller.setup_theme_dialog(self.dialog, self.settings)

        # Language
        self._language_controller.populate_languages_combobox(
            self.dialog.language_combobox
        )
        self._language_controller.setup_language_dialog(self.dialog, self.settings)

        # Sounds
        self._select_identifier(
            self.dialog.sound_set_combobox, self.settings.sound_set, WINDOWS_DEFAULT
        )
        self.dialog.sound_volume_slider.setValue(self.settings.sound_volume)

        # Color vision
        self._select_identifier(
            self.dialog.color_vision_combobox,
            self.settings.color_vision_deficiency,
            NO_CORRECTION,
        )
        self._select_identifier(
            self.dialog.sorting_method_combobox, self.settings.sorting_method, BOTH
        )
        self.dialog.colored_symbols_checkbox.setChecked(self.settings.colored_symbols)
        self.dialog.classic_color_visibility_checkbox.setChecked(
            self.settings.modern_ui_classic_color_visibility
        )

        # Dialogue positioning
        self.dialog.constrain_dialogues_to_main_window_monitor_checkbox.setChecked(
            self.settings.constrain_dialogues_to_main_window_monitor
        )

        # Main Window launch state
        main_state = self.settings.main_window_launch_state
        if main_state == "maximized":
            self.dialog.main_launch_maximized_radio.setChecked(True)
            self.dialog.disable_main_custom_size_spinboxes()
        elif main_state == "normal":
            self.dialog.main_launch_normal_radio.setChecked(True)
            self.dialog.disable_main_custom_size_spinboxes()
        elif main_state == "custom":
            self.dialog.main_launch_custom_radio.setChecked(True)
            self.dialog.enable_main_custom_size_spinboxes()
            min_size, max_size = 400, 1600
            width = self.settings.main_window_custom_width
            height = self.settings.main_window_custom_height
            if not (min_size <= width <= max_size):
                width = 900
            if not (min_size <= height <= max_size):
                height = 600
            self.dialog.main_custom_width_spinbox.setValue(width)
            self.dialog.main_custom_height_spinbox.setValue(height)
        else:
            self.dialog.main_launch_maximized_radio.setChecked(True)

        # Browser Window launch state
        browser_state = self.settings.browser_window_launch_state
        if browser_state == "maximized":
            self.dialog.browser_launch_maximized_radio.setChecked(True)
            self.dialog.disable_browser_custom_size_spinboxes()
        elif browser_state == "normal":
            self.dialog.browser_launch_normal_radio.setChecked(True)
            self.dialog.disable_browser_custom_size_spinboxes()
        elif browser_state == "custom":
            self.dialog.browser_launch_custom_radio.setChecked(True)
            self.dialog.enable_browser_custom_size_spinboxes()
            min_size, max_size = 400, 1600
            width = self.settings.browser_window_custom_width
            height = self.settings.browser_window_custom_height
            if not (min_size <= width <= max_size):
                width = 900
            if not (min_size <= height <= max_size):
                height = 600
            self.dialog.browser_custom_width_spinbox.setValue(width)
            self.dialog.browser_custom_height_spinbox.setValue(height)
        else:
            self.dialog.browser_launch_maximized_radio.setChecked(True)

        # Settings Window (only custom option — modal dialog)
        self.dialog.settings_custom_width_spinbox.setValue(
            self.settings.settings_window_custom_width
        )
        self.dialog.settings_custom_height_spinbox.setValue(
            self.settings.settings_window_custom_height
        )

    def update_model_from_view(self) -> None:
        # Profile: saved by identifier, as the labels are translated
        profile_format = self._identifier(
            self.dialog.profile_format_combobox, CLASSIC_PROFILE
        )
        self._profile_format_switched = profile_format != self.settings.profile_format
        self.settings.profile_format = profile_format
        self.settings.active_columns = [
            str(combobox.currentData() or "None")
            for combobox in self.dialog.active_columns_comboboxes
        ]
        # The slots as they stand belong to the preset chosen, which keeps them as its own
        chosen = self._chosen_column_preset()
        self.settings.modern_ui_column_preset = chosen
        self.settings.modern_ui_column_presets = {
            **self.settings.modern_ui_column_presets,
            chosen: self.settings.active_columns,
        }
        # The categories file has one fixed place, so the saved path is always the default
        self.settings.categories_file = ""
        self.settings.modern_ui_striped_rows = (
            self._identifier(self.dialog.modern_row_style_combobox, "plain")
            == "striped"
        )
        self.settings.modern_ui_category_style = self._identifier(
            self.dialog.modern_category_style_combobox, "solid"
        )
        self.settings.modern_ui_category_text_align = self._identifier(
            self.dialog.modern_category_align_combobox, "center"
        )
        self.settings.modern_ui_active_mod_style = self._identifier(
            self.dialog.modern_active_style_combobox, "default"
        )
        self.settings.modern_ui_panel_width = self._identifier(
            self.dialog.modern_panel_width_combobox, "both"
        )
        self.settings.modern_ui_column_sizes = self._identifier(
            self.dialog.modern_column_sizes_combobox, "automatic"
        )

        # Theme
        self.settings.enable_themes = self.dialog.enable_themes_checkbox.isChecked()
        self.settings.theme_name = self.dialog.themes_combobox.currentText()

        # Font
        self.settings.font_family = self.dialog.font_family_combobox.currentText()
        self.settings.font_size = self.dialog.font_size_spinbox.value()

        # Language
        language = self.dialog.language_combobox.currentData()
        # An empty box offers no language to switch to
        self._language_switched = (
            language is not None and language != self.settings.language
        )
        if language is not None:
            self.settings.language = language

        # Sounds
        self.settings.sound_set = self._identifier(
            self.dialog.sound_set_combobox, WINDOWS_DEFAULT
        )
        self.settings.sound_volume = self.dialog.sound_volume_slider.value()

        # Color vision
        self.settings.color_vision_deficiency = self._identifier(
            self.dialog.color_vision_combobox, NO_CORRECTION
        )
        self.settings.sorting_method = self._identifier(
            self.dialog.sorting_method_combobox, BOTH
        )
        self.settings.colored_symbols = self.dialog.colored_symbols_checkbox.isChecked()
        previous_visibility = self.settings.modern_ui_classic_color_visibility
        self.settings.modern_ui_classic_color_visibility = (
            self.dialog.classic_color_visibility_checkbox.isChecked()
        )
        # The lists repaint once the setting is stored, and only when it changed
        if self.settings.modern_ui_classic_color_visibility != previous_visibility:
            EventBus().do_change_mod_coloring_mode.emit()

        # Dialogue positioning
        self.settings.constrain_dialogues_to_main_window_monitor = (
            self.dialog.constrain_dialogues_to_main_window_monitor_checkbox.isChecked()
        )

        # Main Window
        if self.dialog.main_launch_maximized_radio.isChecked():
            self.settings.main_window_launch_state = "maximized"
        elif self.dialog.main_launch_normal_radio.isChecked():
            self.settings.main_window_launch_state = "normal"
        elif self.dialog.main_launch_custom_radio.isChecked():
            self.settings.main_window_launch_state = "custom"
            self.settings.main_window_custom_width = (
                self.dialog.main_custom_width_spinbox.value()
            )
            self.settings.main_window_custom_height = (
                self.dialog.main_custom_height_spinbox.value()
            )
        else:
            self.settings.main_window_launch_state = "maximized"

        # Browser Window
        if self.dialog.browser_launch_maximized_radio.isChecked():
            self.settings.browser_window_launch_state = "maximized"
        elif self.dialog.browser_launch_normal_radio.isChecked():
            self.settings.browser_window_launch_state = "normal"
        elif self.dialog.browser_launch_custom_radio.isChecked():
            self.settings.browser_window_launch_state = "custom"
            self.settings.browser_window_custom_width = (
                self.dialog.browser_custom_width_spinbox.value()
            )
            self.settings.browser_window_custom_height = (
                self.dialog.browser_custom_height_spinbox.value()
            )
        else:
            self.settings.browser_window_launch_state = "maximized"

        # Settings Window (only custom option — modal dialog)
        self.settings.settings_window_custom_width = (
            self.dialog.settings_custom_width_spinbox.value()
        )
        self.settings.settings_window_custom_height = (
            self.dialog.settings_custom_height_spinbox.value()
        )

    @Slot()
    def _on_theme_location_open_button_clicked(self) -> None:
        selected_theme_name = self.dialog.themes_combobox.currentText()
        logger.info(f"Opening theme location: {selected_theme_name}")
        stylesheet_path = self._theme_controller.get_theme_stylesheet_path(
            selected_theme_name
        )

        if stylesheet_path and stylesheet_path.exists():
            platform_specific_open(stylesheet_path.parent)
        else:
            logger.warning(
                f"Failed to open theme location: {stylesheet_path} not found or does not exist"
            )

    @staticmethod
    def _select_identifier(combobox: QComboBox, identifier: str, fallback: str) -> None:
        """Select the item carrying an identifier. An unknown saved value
        (older settings) lands on the fallback."""
        index = combobox.findData(identifier)
        if index < 0:
            index = combobox.findData(fallback)
        combobox.setCurrentIndex(max(0, index))

    @staticmethod
    def _identifier(combobox: QComboBox, fallback: str) -> str:
        """The selected item's identifier, or the fallback when the box
        has no selection."""
        return str(combobox.currentData() or fallback)

    @Slot(int)
    def _on_profile_format_changed(self, _index: int) -> None:
        """The Modern UI group follows the profile format. Nothing is
        saved here: OK saves every tab together and offers one restart."""
        self._sync_modern_group()

    def _sync_modern_group(self) -> None:
        """The Modern UI settings are shown under their own profile only."""
        is_modern = self.dialog.profile_format_combobox.currentData() == MODERN_PROFILE
        self.dialog.modern_profile_group_box.setVisible(is_modern)
        # The classic lists always draw a picked color, so this switch is the Modern UI's
        self.dialog.classic_color_visibility_checkbox.setVisible(is_modern)

    def restart_needed(self) -> bool:
        """Whether the last save changed a setting that only takes effect
        after a restart: the profile format or the language."""
        return self._profile_format_switched or self._language_switched

    def offer_restart(self) -> None:
        """Ask whether to restart now that settings needing it are saved."""
        if show_dialogue_conditional(
            # Asked in the dialog's own class: that is where its strings are filed for translation
            title=QCoreApplication.translate("SettingsDialog", "Restart Needed"),
            text=QCoreApplication.translate(
                "SettingsDialog",
                "Some of the saved settings take effect after a restart. "
                "Restart RimSort now to apply them?",
            ),
            icon="info",
        ):
            logger.info(
                "Settings that need a restart were saved; restarting application"
            )
            restart_application()

    @Slot()
    def _on_categories_file_open_clicked(self) -> None:
        """Open the folder of the file named in the field, the way the
        Locations tab opens a configured folder."""
        named = self.dialog.categories_file_input.text().strip()
        folder = Path(named).parent if named else default_categories_path().parent
        if not folder.exists():
            folder = AppInfo().databases_folder
        platform_specific_open(str(folder))

    def _show_column_preset(self, identifier: str) -> None:
        """Mark the preset named as the one chosen; a name no longer
        among the presets marks the first one."""
        button = self.dialog.column_preset_buttons.get(identifier)
        if button is None:
            button = self.dialog.column_preset_buttons[DEFAULT_COLUMN_PRESET]
        button.setChecked(True)

    def _chosen_column_preset(self) -> str:
        """The preset whose button is marked, and the first where none is."""
        for preset in COLUMN_PRESETS:
            if self.dialog.column_preset_buttons[preset.identifier].isChecked():
                return preset.identifier
        return DEFAULT_COLUMN_PRESET

    def _preset_columns(self, identifier: str) -> list[str]:
        """A preset's six slots: those saved under its name, and otherwise
        the ones it is built with."""
        saved = self.settings.modern_ui_column_presets.get(identifier)
        built = next(
            preset.slots for preset in COLUMN_PRESETS if preset.identifier == identifier
        )
        slots = [current_slot(str(slot)) for slot in (saved or built)][:6]
        return slots + ["None"] * (6 - len(slots))

    @Slot()
    def _on_column_preset_clicked(self, button: QAbstractButton) -> None:
        """A preset fills the six slots with its own columns."""
        identifier = next(
            name
            for name, preset_button in self.dialog.column_preset_buttons.items()
            if preset_button is button
        )
        for slot, combobox in enumerate(self.dialog.active_columns_comboboxes):
            index = combobox.findData(self._preset_columns(identifier)[slot])
            # A saved column the table no longer has leaves its slot empty
            combobox.setCurrentIndex(index if index >= 0 else combobox.findData("None"))
