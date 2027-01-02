from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QIntValidator, QShowEvent
from PySide6.QtWidgets import (
    QBoxLayout,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QDialog,
    QFontComboBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QSpinBox,
    QTabWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.controllers.theme_controller import ThemeController
from app.models.settings import Settings
from app.utils.color_vision import DEFICIENCIES, shown_stylesheet
from app.utils.constants import PROFILE_FORMATS
from app.utils.gui_info import GUIInfo
from app.utils.mod_marks import SORTING_METHODS
from app.utils.modern_columns import SLOTS
from app.utils.modern_settings import (
    ACTIVE_MOD_STYLES,
    CATEGORY_ALIGNS,
    CATEGORY_STYLES,
    COLUMN_PRESETS,
    COLUMN_SIZES,
    PANEL_WIDTHS,
    ROW_STYLES,
)
from app.utils.sounds import SOUND_SETS, WINDOWS_DEFAULT, SoundPreview
from app.views.font_family_delegate import FontFamilyDelegate


class SettingsDialog(QDialog):
    """
    Dialog for application settings, organized into tabs.
    Provides UI elements for all settings categories.
    """

    def __init__(self) -> None:
        super().__init__()

        self.setWindowModality(Qt.WindowModality.ApplicationModal)

        self.setWindowTitle(self.tr("Settings"))
        self.setObjectName("settingsPanel")

        main_layout = QVBoxLayout(self)
        self.tab_widget = QTabWidget()
        main_layout.addWidget(self.tab_widget)

        self._init_tabs()

        button_layout = QHBoxLayout()
        main_layout.addLayout(button_layout)

        self.global_reset_to_defaults_button = QPushButton(
            self.tr("Reset to Defaults"), self
        )
        button_layout.addWidget(self.global_reset_to_defaults_button)

        button_layout.addStretch()

        self.global_cancel_button = QPushButton(self.tr("Cancel"), self)
        button_layout.addWidget(self.global_cancel_button)

        self.global_ok_button = QPushButton(self.tr("OK"), self)
        self.global_ok_button.setDefault(True)
        button_layout.addWidget(self.global_ok_button)

    def other_settings_values(self) -> dict[QWidget, object]:
        """Read the settings form values other than the blinking preference."""
        return {
            widget: (
                (widget.currentText(), widget.currentData())
                if isinstance(widget, QComboBox)
                else widget.metaObject().userProperty().read(widget)
            )
            for control_type in (
                QCheckBox,
                QRadioButton,
                QComboBox,
                QLineEdit,
                QSpinBox,
                QSlider,
            )
            for widget in self.tab_widget.findChildren(control_type)
            if widget is not self.disable_save_button_blinking_checkbox
        }

    # --- UI helpers ---

    @staticmethod
    def _add_group_box(layout: QBoxLayout) -> tuple[QGroupBox, QVBoxLayout]:
        group_box = QGroupBox()
        layout.addWidget(group_box)
        group_layout = QVBoxLayout(group_box)
        return group_box, group_layout

    def _add_identified_items(
        self, combobox: QComboBox, items: tuple[tuple[str, str], ...]
    ) -> None:
        """Fill a combobox with translated labels that each carry their
        stable identifier as item data."""
        for label, identifier in items:
            combobox.addItem(self.tr(label), identifier)

    @staticmethod
    def _style_line_edit(edit: QLineEdit) -> QLineEdit:
        edit.setTextMargins(GUIInfo().text_field_margins)
        edit.setFixedHeight(GUIInfo().default_font_line_height * 2)
        return edit

    def _make_section_label(
        self, text: str, alignment: Qt.AlignmentFlag | None = None
    ) -> QLabel:
        label = QLabel(text)
        label.setFont(GUIInfo().emphasis_font)
        if alignment is not None:
            label.setAlignment(alignment)
        return label

    def _init_tabs(self) -> None:
        """Initialize all tabs in the settings dialog."""
        self._do_locations_tab()
        self._do_game_launch_tab()
        self._do_databases_tab()
        self._do_sorting_tab()
        self._do_db_builder_tab()
        self._do_internal_tools_tab()
        self._do_external_tools_tab()
        self._do_appearance_tab()
        self._do_accessibility_tab()
        self._do_advanced_tab()

    def _do_locations_tab(self) -> None:
        tab = QWidget()
        self.tab_widget.addTab(tab, self.tr("Locations"))

        tab_layout = QVBoxLayout(tab)
        tab_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self._do_game_location_area(tab_layout)
        self._do_config_folder_location_area(tab_layout)
        self._do_steam_mods_folder_location_area(tab_layout)
        self._do_local_mods_folder_location_area(tab_layout)
        self._do_instance_folder_location_area(tab_layout)

        # Set the tab order:
        # "Game location" → "Config location" → "Steam mods location" → "Local mods location"
        self.setTabOrder(self.game_location, self.config_folder_location)
        self.setTabOrder(self.config_folder_location, self.steam_mods_folder_location)
        self.setTabOrder(
            self.steam_mods_folder_location, self.local_mods_folder_location
        )

        tab_layout.addStretch()

        buttons_layout = QHBoxLayout()
        tab_layout.addLayout(buttons_layout)

        buttons_layout.addStretch()

        self.locations_clear_button = QPushButton(self.tr("Clear All Locations"), tab)
        buttons_layout.addWidget(self.locations_clear_button)

        self.locations_autodetect_button = QPushButton(self.tr("Autodetect"), tab)
        buttons_layout.addWidget(self.locations_autodetect_button)

    def _do_game_location_area(self, tab_layout: QVBoxLayout) -> None:
        _, group_layout = self._add_group_box(tab_layout)

        header_layout = QHBoxLayout()
        group_layout.addLayout(header_layout)

        header_label = self._make_section_label(self.tr("Game location"))
        header_layout.addWidget(header_label)

        self.game_location_open_button = QToolButton()
        self.game_location_open_button.setText(self.tr("Open…"))
        header_layout.addWidget(self.game_location_open_button)

        self.game_location_choose_button = QToolButton()
        self.game_location_choose_button.setText(self.tr("Choose…"))
        header_layout.addWidget(self.game_location_choose_button)

        self.game_location_clear_button = QToolButton()
        self.game_location_clear_button.setText(self.tr("Clear…"))
        header_layout.addWidget(self.game_location_clear_button)

        self.game_location = self._style_line_edit(QLineEdit())
        self.game_location.setPlaceholderText(
            self.tr(
                r"Should be like: C:\Program Files (x86)\Steam\steamapps\common\RimWorld"
            )
        )
        group_layout.addWidget(self.game_location)

    def _do_config_folder_location_area(self, tab_layout: QVBoxLayout) -> None:
        _, group_layout = self._add_group_box(tab_layout)

        header_layout = QHBoxLayout()
        group_layout.addLayout(header_layout)

        header_label = self._make_section_label(self.tr("Config location"))
        header_layout.addWidget(header_label)

        self.config_folder_location_open_button = QToolButton()
        self.config_folder_location_open_button.setText(self.tr("Open…"))
        header_layout.addWidget(self.config_folder_location_open_button)

        self.config_folder_location_choose_button = QToolButton()
        self.config_folder_location_choose_button.setText(self.tr("Choose…"))
        header_layout.addWidget(self.config_folder_location_choose_button)

        self.config_folder_location_clear_button = QToolButton()
        self.config_folder_location_clear_button.setText(self.tr("Clear…"))
        header_layout.addWidget(self.config_folder_location_clear_button)

        self.config_folder_location = self._style_line_edit(QLineEdit())
        self.config_folder_location.setPlaceholderText(
            self.tr(
                r"Should be like: C:\Users\UserName\AppData\LocalLow\Ludeon Studios\RimWorld by Ludeon Studios\Config"
            )
        )
        group_layout.addWidget(self.config_folder_location)

    def _do_steam_mods_folder_location_area(self, tab_layout: QVBoxLayout) -> None:
        _, group_layout = self._add_group_box(tab_layout)

        header_layout = QHBoxLayout()
        group_layout.addLayout(header_layout)

        self.steam_client_integration_checkbox = QCheckBox(
            self.tr("Enable Steam client integration")
        )
        group_layout.addWidget(self.steam_client_integration_checkbox)

        self.steam_client_integration_checkbox.stateChanged.connect(
            self._on_steam_integration_toggled
        )

        section_label = self._make_section_label(self.tr("Steam mods location"))
        header_layout.addWidget(section_label)

        self.steam_mods_folder_location_open_button = QToolButton()
        self.steam_mods_folder_location_open_button.setText(self.tr("Open…"))
        header_layout.addWidget(self.steam_mods_folder_location_open_button)

        self.steam_mods_folder_location_choose_button = QToolButton()
        self.steam_mods_folder_location_choose_button.setText(self.tr("Choose…"))
        header_layout.addWidget(self.steam_mods_folder_location_choose_button)

        self.steam_mods_folder_location_clear_button = QToolButton()
        self.steam_mods_folder_location_clear_button.setText(self.tr("Clear…"))
        header_layout.addWidget(self.steam_mods_folder_location_clear_button)

        self.steam_mods_folder_location = self._style_line_edit(QLineEdit())
        self.steam_mods_folder_location.setPlaceholderText(
            self.tr(
                r"Only if you use steam should be like: C:\Program Files (x86)\Steam\steamapps\workshop\content\294100"
            )
        )
        group_layout.addWidget(self.steam_mods_folder_location)

    def _do_local_mods_folder_location_area(self, tab_layout: QVBoxLayout) -> None:
        _, group_layout = self._add_group_box(tab_layout)

        header_layout = QHBoxLayout()
        group_layout.addLayout(header_layout)

        section_label = self._make_section_label(self.tr("Local mods location"))
        header_layout.addWidget(section_label)

        self.local_mods_folder_location_open_button = QToolButton()
        self.local_mods_folder_location_open_button.setText(self.tr("Open…"))
        header_layout.addWidget(self.local_mods_folder_location_open_button)

        self.local_mods_folder_location_choose_button = QToolButton()
        self.local_mods_folder_location_choose_button.setText(self.tr("Choose…"))
        header_layout.addWidget(self.local_mods_folder_location_choose_button)

        self.local_mods_folder_location_clear_button = QToolButton()
        self.local_mods_folder_location_clear_button.setText(self.tr("Clear…"))
        header_layout.addWidget(self.local_mods_folder_location_clear_button)

        self.local_mods_folder_location = self._style_line_edit(QLineEdit())
        self.local_mods_folder_location.setPlaceholderText(
            self.tr(
                r"should be like: C:\Program Files (x86)\Steam\steamapps\common\Rimworld\Mods"
            )
        )
        group_layout.addWidget(self.local_mods_folder_location)

    def _do_instance_folder_location_area(self, tab_layout: QVBoxLayout) -> None:
        """Create UI for custom instance folder location selection."""
        _, group_layout = self._add_group_box(tab_layout)

        header_layout = QHBoxLayout()
        group_layout.addLayout(header_layout)

        section_label = self._make_section_label(
            self.tr("Instance folder location (optional)")
        )
        header_layout.addWidget(section_label)

        self.instance_folder_location_choose_button = QToolButton()
        self.instance_folder_location_choose_button.setText(self.tr("Choose…"))
        header_layout.addWidget(self.instance_folder_location_choose_button)

        self.instance_folder_location_clear_button = QToolButton()
        self.instance_folder_location_clear_button.setText(self.tr("Use Default"))
        header_layout.addWidget(self.instance_folder_location_clear_button)

        self.instance_folder_location = self._style_line_edit(QLineEdit())
        self.instance_folder_location.setReadOnly(True)
        self.instance_folder_location.setPlaceholderText(
            self.tr("Leave empty to use default location")
        )
        group_layout.addWidget(self.instance_folder_location)

    def _do_game_launch_tab(self) -> None:
        tab = QWidget()
        self.tab_widget.addTab(tab, self.tr("Game Launch"))

        tab_layout = QVBoxLayout(tab)
        tab_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Steam protocol launch option
        steam_protocol_group = QGroupBox()
        tab_layout.addWidget(steam_protocol_group)

        steam_protocol_layout = QVBoxLayout(steam_protocol_group)

        self.launch_via_steam_protocol_checkbox = QCheckBox(
            self.tr("Launch game via Steam protocol (enables Steam overlay)")
        )
        self.launch_via_steam_protocol_checkbox.setToolTip(
            self.tr(
                "If enabled, RimSort will launch the game using the Steam protocol (steam://rungameid/294100) "
                "instead of directly running the executable. This enables the Steam overlay. "
                "Note: This requires Steam to be running and will ignore custom launch arguments."
            )
        )
        # Connect checkbox to disable/enable run_args group
        self.launch_via_steam_protocol_checkbox.stateChanged.connect(
            self._on_steam_protocol_toggled
        )
        steam_protocol_layout.addWidget(self.launch_via_steam_protocol_checkbox)

        # Game arguments group
        self.run_args_group = QGroupBox()
        tab_layout.addWidget(self.run_args_group)

        run_args_layout = QGridLayout()
        self.run_args_group.setLayout(run_args_layout)

        run_args_info_layout = QHBoxLayout()

        self.run_args_info_label = QLabel(
            self.tr(
                "Enter launch options using Steam-style syntax with optional %command% placeholder:\n"
                "\n Basic examples (game arguments only):\n"
                "\n   -logfile /tmp/log -popupwindow\n"
                "\n   -savedatafolder=/path/to/savedata\n"
                "\n Advanced examples (with %command%, env vars, wrappers):\n"
                "\n   PROTON_LOG=1 %command%\n"
                "\n   gamemoderun %command% -logfile /tmp/log\n"
                "\n   DXVK_HUD=1 mangohud %command% -popupwindow\n"
                "\n NOTE: wrapper commands will be ignored on macOS\n"
                "\n NOTE: These arguments are ignored if 'Launch game via Steam protocol' is enabled"
            )
        )
        self.run_args_info_label.setFixedHeight(GUIInfo().default_font_line_height * 18)
        run_args_info_layout.addWidget(self.run_args_info_label, 0)
        self.run_args_info_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        run_args_layout.addLayout(run_args_info_layout, 0, 0, 1, 2)

        run_args_label = QLabel(self.tr("Edit Game Run Arguments:"))
        run_args_layout.addWidget(
            run_args_label, 1, 0, alignment=Qt.AlignmentFlag.AlignRight
        )

        self.run_args = self._style_line_edit(QLineEdit())
        run_args_layout.addWidget(self.run_args, 1, 1)

        self.setTabOrder(self.run_args_info_label, self.run_args)

        # Push the content to the top
        tab_layout.addStretch()

    def _do_databases_tab(self) -> None:
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        self.tab_widget.addTab(scroll_area, self.tr("Databases"))

        tab = QWidget()
        scroll_area.setWidget(tab)
        tab.setAutoFillBackground(False)
        scroll_area.viewport().setAutoFillBackground(False)

        tab_layout = QVBoxLayout()
        tab.setLayout(tab_layout)

        self._do_community_rules_db_group(tab_layout)
        self._do_steam_workshop_db_group(tab_layout)
        self._do_no_version_warning_db_group(tab_layout)
        self._do_use_this_instead_db_group(tab_layout)
        self._do_rimworld_versions_db_group(tab_layout)

    def _do_backup_settings_group(self, tab_layout: QBoxLayout) -> None:
        backup_group_label = self._make_section_label(
            self.tr("Backup Settings"), Qt.AlignmentFlag.AlignCenter
        )
        tab_layout.addWidget(backup_group_label)

        self.backup_saves_on_launch_checkbox = QCheckBox(
            self.tr("Automatically backup saves on first daily launch")
        )
        self.backup_saves_on_launch_checkbox.setToolTip(
            self.tr(
                "If enabled, RimSort will automatically backup saves on the first daily launch."
            )
        )
        tab_layout.addWidget(self.backup_saves_on_launch_checkbox)

        # Retention count
        retention_layout = QHBoxLayout()
        retention_label = QLabel(self.tr("Number of backups to keep:"))
        retention_label.setToolTip(
            self.tr(
                "The number of backups to keep. Set to -1 to keep all backups, 0 to delete all."
            )
        )
        retention_layout.addWidget(retention_label)

        self.auto_backup_retention_count_spinbox = QSpinBox()
        self.auto_backup_retention_count_spinbox.setRange(-1, 999)
        self.auto_backup_retention_count_spinbox.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        retention_layout.addWidget(self.auto_backup_retention_count_spinbox)
        tab_layout.addLayout(retention_layout)

        # Compression count
        compression_layout = QHBoxLayout()
        compression_label = QLabel(self.tr("Number of saves to compress:"))
        compression_label.setToolTip(
            self.tr(
                "The number of recent saves to include in the backup. Set to -1 to compress all saves, 0 to compress none."
            )
        )
        compression_layout.addWidget(compression_label)
        self.auto_backup_compression_count_spinbox = QSpinBox()
        self.auto_backup_compression_count_spinbox.setRange(-1, 999)
        self.auto_backup_compression_count_spinbox.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        compression_layout.addWidget(self.auto_backup_compression_count_spinbox)
        tab_layout.addLayout(compression_layout)

    def _do_recent_save_integration_group(self, tab_layout: QBoxLayout) -> None:
        section_label = self._make_section_label(
            self.tr("Integration with recent save"), Qt.AlignmentFlag.AlignCenter
        )
        tab_layout.addWidget(section_label)

        row_layout = QHBoxLayout()
        self.show_save_comparison_indicators_checkbox = QCheckBox(
            self.tr("Compare mod lists with the recent save file")
        )
        row_layout.addWidget(self.show_save_comparison_indicators_checkbox)
        tab_layout.addLayout(row_layout)

        self._do_modlist_history_group(tab_layout)

    def _do_modlist_history_group(self, tab_layout: QBoxLayout) -> None:
        section_label = self._make_section_label(
            self.tr("Mod list history"), Qt.AlignmentFlag.AlignCenter
        )
        tab_layout.addWidget(section_label)

        self.modlist_history_enabled_checkbox = QCheckBox(
            self.tr("Save a snapshot of the mod list every time it is saved")
        )
        self.modlist_history_enabled_checkbox.setToolTip(
            self.tr(
                "If enabled, RimSort writes a timestamped copy of the active and "
                "inactive mod lists on every save so you can compare them later "
                "(File → Mod List History…)."
            )
        )
        tab_layout.addWidget(self.modlist_history_enabled_checkbox)

        retention_layout = QHBoxLayout()
        retention_label = QLabel(self.tr("Number of snapshots to keep:"))
        retention_label.setToolTip(
            self.tr("The number of mod list snapshots to keep. Set to -1 to keep all.")
        )
        retention_layout.addWidget(retention_label)
        self.modlist_history_retention_count_spinbox = QSpinBox()
        self.modlist_history_retention_count_spinbox.setRange(-1, 9999)
        self.modlist_history_retention_count_spinbox.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        retention_layout.addWidget(self.modlist_history_retention_count_spinbox)
        retention_layout.addStretch()
        tab_layout.addLayout(retention_layout)

    def __create_db_group(
        self, section_lbl: str, none_lbl: str, tab_layout: QBoxLayout
    ) -> tuple[
        QVBoxLayout,
        QRadioButton,
        QRadioButton,
        QLineEdit,
        QToolButton,
        QToolButton,
        QRadioButton,
        QLineEdit,
        QToolButton,
        QRadioButton,
        QLineEdit,
        QToolButton,
    ]:
        group = QGroupBox()
        tab_layout.addWidget(group, stretch=1)

        group_layout = QVBoxLayout()
        group_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        group.setLayout(group_layout)

        section_label = QLabel(section_lbl)
        section_label.setFont(GUIInfo().emphasis_font)
        section_label.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed
        )
        group_layout.addWidget(section_label)

        section_layout = QVBoxLayout()
        section_layout.setSpacing(0)
        group_layout.addLayout(section_layout)

        item_layout = QHBoxLayout()
        section_layout.addLayout(item_layout, stretch=1)

        none_radio = QRadioButton(self.tr("None"))
        none_radio.setMinimumSize(0, GUIInfo().default_font_line_height * 2)
        none_radio.setChecked(True)
        item_layout.addWidget(none_radio, stretch=2)

        label = QLabel(self.tr("No {none_lbl} will be used.").format(none_lbl=none_lbl))
        label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        label.setEnabled(False)
        item_layout.addWidget(label, stretch=8)

        item_layout = QHBoxLayout()
        section_layout.addLayout(item_layout, stretch=1)

        github_radio = QRadioButton(self.tr("GitHub"))
        github_radio.setMinimumSize(0, GUIInfo().default_font_line_height * 2)
        item_layout.addWidget(github_radio, stretch=2)

        row_layout = QHBoxLayout()
        row_layout.setSpacing(8)
        item_layout.addLayout(row_layout, stretch=8)

        github_url = self._style_line_edit(QLineEdit())
        github_url.setClearButtonEnabled(True)
        github_url.setEnabled(False)
        row_layout.addWidget(github_url)

        github_upload_button = QToolButton()
        github_upload_button.setText(self.tr("Upload…"))
        github_upload_button.setEnabled(False)
        row_layout.addWidget(github_upload_button)

        github_download_button = QToolButton()
        github_download_button.setText(self.tr("Download…"))
        github_download_button.setEnabled(False)
        row_layout.addWidget(github_download_button)

        item_layout = QHBoxLayout()
        section_layout.addLayout(item_layout, stretch=1)

        url_radio = QRadioButton(self.tr("URL"))
        url_radio.setMinimumSize(0, GUIInfo().default_font_line_height * 2)
        item_layout.addWidget(url_radio, stretch=2)

        row_layout = QHBoxLayout()
        row_layout.setSpacing(8)
        item_layout.addLayout(row_layout, stretch=8)

        url_input = self._style_line_edit(QLineEdit())
        url_input.setClearButtonEnabled(True)
        url_input.setEnabled(False)
        url_input.setPlaceholderText(
            self.tr("https://github.com/.../archive/refs/heads/main.zip")
        )
        row_layout.addWidget(url_input)

        url_download_button = QToolButton()
        url_download_button.setText(self.tr("Download…"))
        url_download_button.setEnabled(False)
        row_layout.addWidget(url_download_button)

        item_layout = QHBoxLayout()
        section_layout.addLayout(item_layout, stretch=1)
        local_file_radio = QRadioButton(self.tr("Local File"))
        local_file_radio.setMinimumSize(0, GUIInfo().default_font_line_height * 2)
        item_layout.addWidget(local_file_radio, stretch=2)

        row_layout = QHBoxLayout()
        row_layout.setSpacing(8)
        item_layout.addLayout(row_layout, stretch=8)

        local_file = self._style_line_edit(QLineEdit())
        local_file.setClearButtonEnabled(True)
        local_file.setEnabled(False)
        row_layout.addWidget(local_file)

        local_file_choose_button = QToolButton()
        local_file_choose_button.setText(self.tr("Choose…"))
        local_file_choose_button.setEnabled(False)
        local_file_choose_button.setFixedWidth(
            github_download_button.sizeHint().width()
        )
        row_layout.addWidget(local_file_choose_button)

        section_layout.addStretch(1)

        item_layout = QHBoxLayout()
        section_layout.addLayout(item_layout, stretch=1)

        info_label = QLabel("")
        info_label.setWordWrap(True)
        item_layout.addWidget(info_label)

        return (
            group_layout,
            none_radio,
            github_radio,
            github_url,
            github_upload_button,
            github_download_button,
            url_radio,
            url_input,
            url_download_button,
            local_file_radio,
            local_file,
            local_file_choose_button,
        )

    def _do_community_rules_db_group(self, tab_layout: QBoxLayout) -> None:
        section_lbl = self.tr("Community Rules database")
        none_lbl = self.tr("community rules database")

        (
            _,
            self.community_rules_db_none_radio,
            self.community_rules_db_github_radio,
            self.community_rules_db_github_url,
            self.community_rules_db_github_upload_button,
            self.community_rules_db_github_download_button,
            self.community_rules_db_url_radio,
            self.community_rules_db_url_input,
            self.community_rules_db_url_download_button,
            self.community_rules_db_local_file_radio,
            self.community_rules_db_local_file,
            self.community_rules_db_local_file_choose_button,
        ) = self.__create_db_group(section_lbl, none_lbl, tab_layout)

    def _do_steam_workshop_db_group(self, tab_layout: QBoxLayout) -> None:
        section_lbl = self.tr("Steam Workshop database")
        none_lbl = self.tr("Steam Workshop database")

        (
            _,
            self.steam_workshop_db_none_radio,
            self.steam_workshop_db_github_radio,
            self.steam_workshop_db_github_url,
            self.steam_workshop_db_github_upload_button,
            self.steam_workshop_db_github_download_button,
            self.steam_workshop_db_url_radio,
            self.steam_workshop_db_url_input,
            self.steam_workshop_db_url_download_button,
            self.steam_workshop_db_local_file_radio,
            self.steam_workshop_db_local_file,
            self.steam_workshop_db_local_file_choose_button,
        ) = self.__create_db_group(section_lbl, none_lbl, tab_layout)

    def _do_no_version_warning_db_group(self, tab_layout: QBoxLayout) -> None:
        section_lbl = self.tr('"No Version Warning" Database')
        none_lbl = self.tr('"No Version Warning" Database')
        (
            _,
            self.no_version_warning_db_none_radio,
            self.no_version_warning_db_github_radio,
            self.no_version_warning_db_github_url,
            self.no_version_warning_db_github_upload_button,
            self.no_version_warning_db_github_download_button,
            self.no_version_warning_db_url_radio,
            self.no_version_warning_db_url_input,
            self.no_version_warning_db_url_download_button,
            self.no_version_warning_db_local_file_radio,
            self.no_version_warning_db_local_file,
            self.no_version_warning_db_local_file_choose_button,
        ) = self.__create_db_group(section_lbl, none_lbl, tab_layout)

    def _do_use_this_instead_db_group(self, tab_layout: QBoxLayout) -> None:
        section_lbl = self.tr('"Use This Instead" Database')
        none_lbl = self.tr('"Use This Instead" Database')
        (
            _,
            self.use_this_instead_db_none_radio,
            self.use_this_instead_db_github_radio,
            self.use_this_instead_db_github_url,
            self.use_this_instead_db_github_upload_button,
            self.use_this_instead_db_github_download_button,
            self.use_this_instead_db_url_radio,
            self.use_this_instead_db_url_input,
            self.use_this_instead_db_url_download_button,
            self.use_this_instead_db_local_file_radio,
            self.use_this_instead_db_local_file,
            self.use_this_instead_db_local_file_choose_button,
        ) = self.__create_db_group(section_lbl, none_lbl, tab_layout)

    def _do_rimworld_versions_db_group(self, tab_layout: QBoxLayout) -> None:
        section_lbl = self.tr("RimWorld Versions Database")
        none_lbl = self.tr("RimWorld Versions Database")
        (
            _,
            self.rimworld_versions_db_none_radio,
            self.rimworld_versions_db_github_radio,
            self.rimworld_versions_db_github_url,
            self.rimworld_versions_db_github_upload_button,
            self.rimworld_versions_db_github_download_button,
            self.rimworld_versions_db_url_radio,
            self.rimworld_versions_db_url_input,
            self.rimworld_versions_db_url_download_button,
            self.rimworld_versions_db_local_file_radio,
            self.rimworld_versions_db_local_file,
            self.rimworld_versions_db_local_file_choose_button,
        ) = self.__create_db_group(section_lbl, none_lbl, tab_layout)

    def _do_aux_db_time_limit_group(self, tab_layout: QBoxLayout) -> None:
        self.aux_db_time_limit_label = self._make_section_label(
            self.tr(
                "Auxiliary Metadata DB deletion time limit in seconds. (Delete instantly 0, Never Delete -1)"
            )
        )
        aux_db_tooltip = self.tr("""To enable editing of this time limit, enable the checkbox (Enable editing) on the right.
After a mod is deleted, this is the time we wait until this mod item is deleted from the Auxiliary Metadata DB.
This Auxiliary DB contains info for mod colors, toggled warning, user notes etc.
This basically preserves your mod coloring, user notes etc. for this many seconds after deletion.
(This applies to deletion outside of RimSort too)""")
        self.aux_db_time_limit_label.setToolTip(aux_db_tooltip)

        self.aux_db_time_limit = self._style_line_edit(QLineEdit())
        int_validator = QIntValidator()
        self.aux_db_time_limit.setValidator(int_validator)

        self.enable_aux_db_behavior_editing = QCheckBox(self.tr("Enable editing"))
        self.enable_aux_db_behavior_editing.stateChanged.connect(
            self.enable_aux_db_time_limit_line_edit
        )
        self.enable_aux_db_behavior_editing.setToolTip(
            self.tr(
                "This enables the editing of the time limit for Aux Metadata DB data deletion."
            )
        )

        label_layout = QHBoxLayout()
        label_layout.addWidget(self.aux_db_time_limit_label)
        label_layout.addStretch()
        label_layout.addWidget(self.enable_aux_db_behavior_editing)

        tab_layout.addLayout(label_layout)
        tab_layout.addWidget(self.aux_db_time_limit)

    def _do_sorting_tab(self) -> None:
        tab = QWidget()
        self.tab_widget.addTab(tab, self.tr("Sorting"))

        tab_layout = QVBoxLayout(tab)
        tab_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Sort mods group
        _, sort_group_box_layout = self._add_group_box(tab_layout)

        sorting_label = self._make_section_label(self.tr("Sorting Method"))
        sort_group_box_layout.addWidget(sorting_label)

        self.sorting_topological_radio = QRadioButton(self.tr("Topologically"))
        sort_group_box_layout.addWidget(self.sorting_topological_radio)

        alphabetical_layout = QHBoxLayout()
        self.sorting_alphabetical_radio = QRadioButton(self.tr("Alphabetically"))
        self.sorting_alphabetical_radio.setToolTip(
            self.tr(
                "Alphabetical sorting may produce incorrect results with complex mod lists. "
                "Topological sorting is recommended."
            )
        )
        alphabetical_layout.addWidget(self.sorting_alphabetical_radio)
        alphabetical_warning = QLabel(self.tr("(Deprecated — use Topological instead)"))
        alphabetical_warning.setStyleSheet(
            shown_stylesheet("color: #e8a838; font-style: italic;")
        )
        alphabetical_layout.addWidget(alphabetical_warning)
        alphabetical_layout.addStretch()
        sort_group_box_layout.addLayout(alphabetical_layout)

        # Dependencies group
        _, deps_group_box_layout = self._add_group_box(tab_layout)

        deps_label = self._make_section_label(self.tr("Dependencies Handling Behavior"))
        deps_group_box_layout.addWidget(deps_label)

        # Use dependencies for sorting checkbox
        self.use_moddependencies_as_loadTheseBefore = QCheckBox(
            self.tr("Use dependency rules for sorting.")
        )
        self.use_moddependencies_as_loadTheseBefore.setToolTip(
            self.tr(
                "If enabled, also uses moddependencies as loadTheseBefore, and mods will be sorted such that dependencies are loaded before the dependent mod."
            )
        )
        deps_group_box_layout.addWidget(self.use_moddependencies_as_loadTheseBefore)

        # Use alternativePackageIds as satisfying dependencies
        self.use_alternative_package_ids_as_satisfying_dependencies_checkbox = (
            QCheckBox(self.tr("Use alternativePackageIds as satisfying dependencies"))
        )
        self.use_alternative_package_ids_as_satisfying_dependencies_checkbox.setToolTip(
            self.tr(
                "If enabled, an alternativePackageIds entry in About.xml can satisfy a mod's dependency when the main dependency is missing. \n"
                "E.g., 'oels.vehiclemapframework', alternatives: 'oels.vehiclemapframework.dev'"
            )
        )
        deps_group_box_layout.addWidget(
            self.use_alternative_package_ids_as_satisfying_dependencies_checkbox
        )

        self.check_deps_checkbox = QCheckBox(
            self.tr("Prompt user to download dependencies when click in Sort")
        )
        deps_group_box_layout.addWidget(self.check_deps_checkbox)

        # XML parsing behavior group
        _, xml_parsing_group_box_layout = self._add_group_box(tab_layout)

        # Prefer versioned About.xml tags over base tags
        xml_parsing_explanatory_label = self._make_section_label(
            self.tr("XML Parsing Behavior")
        )
        xml_parsing_group_box_layout.addWidget(xml_parsing_explanatory_label)
        self.prefer_versioned_about_tags_checkbox = QCheckBox(
            self.tr("Prefer versioned About.xml tags over base tags")
        )
        self.prefer_versioned_about_tags_checkbox.setToolTip(
            self.tr(
                "When enabled, *ByVersion tags take precedence over the base tags, \n"
                "If a matching version tag exists but is empty, the base tag is ignored. \n"
                "e.g.(modDependenciesByVersion, loadAfterByVersion, loadBeforeByVersion, incompatibleWithByVersion, descriptionsByVersion)"
            )
        )

        xml_parsing_group_box_layout.addWidget(
            self.prefer_versioned_about_tags_checkbox
        )

        self.case_insensitive_about_xml_checkbox = QCheckBox(
            self.tr("Case-insensitive About.xml lookup")
        )
        self.case_insensitive_about_xml_checkbox.setToolTip(
            self.tr(
                "Enable case-insensitive lookup for About/About.xml.\n"
                "Some mods use incorrect casing (e.g., about/about.xml) which breaks on\n"
                "case-sensitive filesystems (Linux). Per the RimWorld modding spec, the\n"
                "correct path is About/About.xml.\n"
                "See: https://www.rimworldwiki.com/wiki/Modding_Tutorials/About.xml"
            )
        )
        xml_parsing_group_box_layout.addWidget(self.case_insensitive_about_xml_checkbox)

        # Mod list options group
        _, modlist_option_group_box_layout = self._add_group_box(tab_layout)

        modlist_option_label = self._make_section_label(self.tr("Mod list options"))
        modlist_option_group_box_layout.addWidget(modlist_option_label)

        # Rich text rendering checkbox
        self.render_unity_rich_text_checkbox = QCheckBox(
            self.tr("Render Unity Rich Text in mod descriptions")
        )
        self.render_unity_rich_text_checkbox.setToolTip(
            self.tr(
                "Enable this option to render Unity Rich Text in mod descriptions. Images will not be displayed."
            )
        )
        modlist_option_group_box_layout.addWidget(self.render_unity_rich_text_checkbox)

        # Mod coloring checkbox
        self.color_background_instead_of_text_checkbox = QCheckBox(
            self.tr("Apply mod coloring to background instead of text")
        )
        modlist_option_group_box_layout.addWidget(
            self.color_background_instead_of_text_checkbox
        )

        # Download missing mods checkbox
        self.download_missing_mods_checkbox = QCheckBox(
            self.tr("Download missing mods automatically")
        )
        self.download_missing_mods_checkbox.setToolTip(
            self.tr(
                "Notifies to download mods that may be missing in the active modlist"
            )
        )
        modlist_option_group_box_layout.addWidget(self.download_missing_mods_checkbox)

        # Duplicate mod notification checkbox
        self.show_duplicate_mods_warning_checkbox = QCheckBox(
            self.tr("Show duplicate mods warning")
        )
        self.show_duplicate_mods_warning_checkbox.setToolTip(
            self.tr("Notifies and displays the mods that have the same packageid")
        )
        modlist_option_group_box_layout.addWidget(
            self.show_duplicate_mods_warning_checkbox
        )

        # Recently updated mods indicator checkbox
        self.mod_list_updated_indicator_checkbox = QCheckBox(
            self.tr("Show recently updated mods indicator")
        )
        self.mod_list_updated_indicator_checkbox.setToolTip(
            self.tr(
                "Shows an icon on Steam Workshop mods that were updated within the "
                "configured number of days. The update time is refreshed when RimSort "
                "refreshes its metadata."
            )
        )
        modlist_option_group_box_layout.addWidget(
            self.mod_list_updated_indicator_checkbox
        )

        # Recently updated threshold (days)
        updated_threshold_layout = QHBoxLayout()
        updated_threshold_label = QLabel(
            self.tr("Days to consider a mod recently updated:")
        )
        updated_threshold_layout.addWidget(updated_threshold_label)
        self.mod_list_updated_threshold_spinbox = QSpinBox()
        self.mod_list_updated_threshold_spinbox.setRange(1, 30)
        self.mod_list_updated_threshold_spinbox.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        updated_threshold_layout.addWidget(self.mod_list_updated_threshold_spinbox)
        modlist_option_group_box_layout.addLayout(updated_threshold_layout)

        # Startup impact (load time) indicator checkbox
        self.mod_list_startup_impact_checkbox = QCheckBox(
            self.tr("Show startup load time per mod")
        )
        self.mod_list_startup_impact_checkbox.setToolTip(
            self.tr(
                "Shows each mod's game startup time, measured by the 'Loading "
                "Progress' mod. Requires that mod with its 'Track startup loading "
                "impact' setting enabled, and a saved startup impact report "
                "(StartupImpactData.xml in the RimWorld save data folder)."
            )
        )
        modlist_option_group_box_layout.addWidget(self.mod_list_startup_impact_checkbox)

        # Hide invalid mod filtering checkbox
        self.hide_invalid_mods_when_filtering_checkbox = QCheckBox(
            self.tr("Hide invalid mods when filtering")
        )
        self.hide_invalid_mods_when_filtering_checkbox.setToolTip(
            self.tr("Hides invalid mods, not recommended to enable")
        )
        modlist_option_group_box_layout.addWidget(
            self.hide_invalid_mods_when_filtering_checkbox
        )

        # Inactive mods sorting group
        self.inactive_mods_sort_group_box = QGroupBox()
        tab_layout.addWidget(self.inactive_mods_sort_group_box)

        inactive_mods_sort_group_box_layout = QVBoxLayout()
        self.inactive_mods_sort_group_box.setLayout(inactive_mods_sort_group_box_layout)

        inactive_mods_sort_label = self._make_section_label(
            self.tr("Inactive Mods Sorting")
        )
        inactive_mods_sort_group_box_layout.addWidget(inactive_mods_sort_label)

        self.save_inactive_mods_sort_state_checkbox = QCheckBox(
            self.tr("Save inactive mods sort state")
        )
        inactive_mods_sort_group_box_layout.addWidget(
            self.save_inactive_mods_sort_state_checkbox
        )

        tab_layout.addStretch()

    def _do_db_builder_tab(self) -> None:
        tab = QWidget()
        self.tab_widget.addTab(tab, self.tr("DB Builder"))

        tab_layout = QVBoxLayout(tab)
        tab_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # "When building the database:" radio buttons
        _, group_layout = self._add_group_box(tab_layout)

        when_building_database_label = self._make_section_label(
            self.tr("When building the database:")
        )
        group_layout.addWidget(when_building_database_label)

        self.db_builder_include_all_radio = QRadioButton(
            self.tr("Get PublishedFileIDs from locally installed mods.")
        )
        group_layout.addWidget(self.db_builder_include_all_radio)

        explanatory_label = QLabel(
            self.tr(
                "Mods you wish to update must be installed, "
                "as the initial DB is built including data from mods' About.xml files."
            )
        )
        group_layout.addWidget(explanatory_label)

        self.db_builder_include_no_local_radio = QRadioButton(
            self.tr("Get PublishedFileIDs from the Steam Workshop.")
        )
        group_layout.addWidget(self.db_builder_include_no_local_radio)

        explanatory_label = QLabel(
            self.tr(
                "Mods to be updated don't have to be installed, "
                "as the initial DB is built by scraping the Steam Workshop."
            )
        )
        group_layout.addWidget(explanatory_label)

        # Checkboxes
        _, group_layout = self._add_group_box(tab_layout)

        self.db_builder_query_dlc_checkbox = QCheckBox(
            self.tr("Query DLC dependency data with Steamworks API")
        )
        group_layout.addWidget(self.db_builder_query_dlc_checkbox)

        self.db_builder_update_instead_of_overwriting_checkbox = QCheckBox(
            self.tr("Update database instead of overwriting")
        )
        group_layout.addWidget(self.db_builder_update_instead_of_overwriting_checkbox)

        # Text fields
        group_box = QGroupBox()
        tab_layout.addWidget(group_box)

        grid_group_layout = QGridLayout()
        group_box.setLayout(grid_group_layout)

        steam_api_key_label = QLabel(self.tr("Steam API key:"))
        grid_group_layout.addWidget(steam_api_key_label, 1, 0)

        self.db_builder_steam_api_key = self._style_line_edit(QLineEdit())
        self.db_builder_steam_api_key.setEchoMode(QLineEdit.EchoMode.Password)
        grid_group_layout.addWidget(self.db_builder_steam_api_key, 1, 1)

        grid_group_layout.setColumnStretch(0, 0)
        grid_group_layout.setColumnStretch(1, 1)

        tab_layout.addStretch()

        # "Download all workshop mods via" buttons
        item_layout = QHBoxLayout()
        tab_layout.addLayout(item_layout)

        item_layout.addStretch()

        item_label = QLabel(self.tr("Download all published Workshop mods via:"))
        item_layout.addWidget(item_label)

        self.db_builder_download_all_mods_via_steamcmd_button = QPushButton(
            self.tr("SteamCMD")
        )
        item_layout.addWidget(self.db_builder_download_all_mods_via_steamcmd_button)

        self.db_builder_download_all_mods_via_steam_button = QPushButton(
            self.tr("Steam")
        )
        self.db_builder_download_all_mods_via_steam_button.setFixedWidth(
            self.db_builder_download_all_mods_via_steamcmd_button.sizeHint().width()
        )
        item_layout.addWidget(self.db_builder_download_all_mods_via_steam_button)

        # Compare/Merge/Build database buttons
        item_layout = QHBoxLayout()
        tab_layout.addLayout(item_layout)

        item_layout.addStretch()

        self.db_builder_compare_databases_button = QPushButton(
            self.tr("Compare Databases")
        )
        item_layout.addWidget(self.db_builder_compare_databases_button)

        self.db_builder_merge_databases_button = QPushButton(self.tr("Merge Databases"))
        self.db_builder_merge_databases_button.setFixedWidth(
            self.db_builder_compare_databases_button.sizeHint().width()
        )
        item_layout.addWidget(self.db_builder_merge_databases_button)

        self.db_builder_build_database_button = QPushButton(self.tr("Build Database"))
        self.db_builder_build_database_button.setFixedWidth(
            self.db_builder_compare_databases_button.sizeHint().width()
        )
        item_layout.addWidget(self.db_builder_build_database_button)

        # Database expiry
        _, db_expiry_group_layout = self._add_group_box(tab_layout)

        database_expiry_label = self._make_section_label(
            self.tr(
                "Database expiry in seconds for example, 604800 for 7 days. and 0 for no expiry."
            )
        )
        db_expiry_group_layout.addWidget(database_expiry_label)

        self.database_expiry = self._style_line_edit(QLineEdit())
        self.database_expiry.setValidator(
            QIntValidator(0, 999999999, self.database_expiry)
        )
        db_expiry_group_layout.addWidget(self.database_expiry)

    def _do_internal_tools_tab(self) -> None:
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        self.tab_widget.addTab(scroll_area, self.tr("Internal Tools"))

        tab = QWidget()
        scroll_area.setWidget(tab)
        tab.setAutoFillBackground(False)
        scroll_area.viewport().setAutoFillBackground(False)

        tab_layout = QVBoxLayout(tab)

        # === SteamCMD group ===
        steamcmd_label = self._make_section_label(self.tr("SteamCMD"))
        tab_layout.addWidget(steamcmd_label)

        _, group_layout = self._add_group_box(tab_layout)

        self.steamcmd_validate_downloads_checkbox = QCheckBox(
            self.tr("Validate downloaded mods")
        )
        group_layout.addWidget(self.steamcmd_validate_downloads_checkbox)

        self.steamcmd_auto_clear_depot_cache_checkbox = QCheckBox(
            self.tr("Automatically clear depot cache")
        )
        self.steamcmd_auto_clear_depot_cache_checkbox.setToolTip(
            self.tr(
                "Automatically clear the depot cache before downloading mods through SteamCMD.\n"
                "This may potentially prevent some issues with downloading mods such as download failures and deleted mods repopulating."
            )
        )
        group_layout.addWidget(self.steamcmd_auto_clear_depot_cache_checkbox)

        self.steamcmd_delete_before_update_checkbox = QCheckBox(
            self.tr("Delete before update")
        )
        self.steamcmd_delete_before_update_checkbox.setToolTip(
            self.tr("This is useful if you want to ensure clean mod updates.")
        )
        group_layout.addWidget(self.steamcmd_delete_before_update_checkbox)

        _, group_layout = self._add_group_box(tab_layout)

        header_layout = QHBoxLayout()
        group_layout.addLayout(header_layout)

        section_label = self._make_section_label(
            self.tr("SteamCMD installation location")
        )
        header_layout.addWidget(section_label)

        self.steamcmd_install_location_choose_button = QToolButton()
        self.steamcmd_install_location_choose_button.setText(self.tr("Choose…"))
        header_layout.addWidget(self.steamcmd_install_location_choose_button)

        self.steamcmd_install_location = self._style_line_edit(QLineEdit())
        group_layout.addWidget(self.steamcmd_install_location)

        button_layout = QHBoxLayout()
        tab_layout.addLayout(button_layout)

        button_layout.addStretch()

        self.steamcmd_clear_depot_cache_button = QPushButton(
            self.tr("Clear depot cache")
        )
        self.steamcmd_clear_depot_cache_button.setToolTip(
            self.tr(
                "Clear the depot cache manually. This may be useful if you encounter issues with downloading mods through SteamCMD."
            )
        )
        button_layout.addWidget(self.steamcmd_clear_depot_cache_button)

        self.steamcmd_import_acf_button = QPushButton(self.tr("Import .acf"))
        button_layout.addWidget(self.steamcmd_import_acf_button)

        self.steamcmd_delete_acf_button = QPushButton(self.tr("Delete .acf"))
        button_layout.addWidget(self.steamcmd_delete_acf_button)

        self.steamcmd_install_button = QPushButton(self.tr("Install SteamCMD"))
        button_layout.addWidget(self.steamcmd_install_button)

        # === todds group ===
        todds_label = self._make_section_label(self.tr("todds"))
        tab_layout.addWidget(todds_label)

        _, group_layout = self._add_group_box(tab_layout)

        quality_preset_label = self._make_section_label(self.tr("Quality preset"))
        group_layout.addWidget(quality_preset_label)

        self.todds_preset_optimized_radio = QRadioButton(
            self.tr("Optimized - Recommended for RimWorld")
        )
        group_layout.addWidget(self.todds_preset_optimized_radio)

        self.todds_preset_custom_radio = QRadioButton(self.tr("Custom todds command"))
        group_layout.addWidget(self.todds_preset_custom_radio)

        custom_command_label = self._make_section_label(
            self.tr(
                "If -p as in path is not specified, path from current active or all mods selection will be used."
            )
        )
        group_layout.addWidget(custom_command_label)

        self.todds_custom_command_lineedit = self._style_line_edit(QLineEdit())
        todds_example = (
            '-f BC1 -af BC7 -on -vf -fs -r Textures -t -p "D:\\Games\\RimWorld\\Mods"'
        )
        self.todds_custom_command_lineedit.setPlaceholderText(
            self.tr("eg: {todds_example}").format(todds_example=todds_example)
        )
        group_layout.addWidget(self.todds_custom_command_lineedit)

        _, group_layout = self._add_group_box(tab_layout)

        when_optimizing_label = self._make_section_label(
            self.tr("When optimizing textures")
        )
        group_layout.addWidget(when_optimizing_label)

        self.todds_active_mods_only_radio = QRadioButton(
            self.tr("Optimize active mods only")
        )
        group_layout.addWidget(self.todds_active_mods_only_radio)

        self.todds_all_mods_radio = QRadioButton(self.tr("Optimize all mods"))
        group_layout.addWidget(self.todds_all_mods_radio)

        _, group_layout = self._add_group_box(tab_layout)

        self.todds_dry_run_checkbox = QCheckBox(self.tr("Enable dry-run mode"))
        group_layout.addWidget(self.todds_dry_run_checkbox)

        self.todds_overwrite_checkbox = QCheckBox(
            self.tr("Overwrite existing optimized textures")
        )
        group_layout.addWidget(self.todds_overwrite_checkbox)

        self.auto_delete_orphaned_dds_checkbox = QCheckBox(
            self.tr(
                "Automatically delete .dds files if no corresponding .png file exists"
            )
        )
        self.auto_delete_orphaned_dds_checkbox.setToolTip(
            self.tr(
                "This will delete .dds files that are not paired with a .png file,\n\n"
                "This checks may take few seconds depending on the number of .dds files present."
            )
        )
        group_layout.addWidget(self.auto_delete_orphaned_dds_checkbox)

        self.auto_run_todds_before_launch_checkbox = QCheckBox(
            self.tr("Automatically run todds before launching the game")
        )
        group_layout.addWidget(self.auto_run_todds_before_launch_checkbox)

        # Connect radio buttons to enable/disable custom command input
        self.todds_preset_optimized_radio.toggled.connect(self._on_preset_radio_toggled)
        self.todds_preset_custom_radio.toggled.connect(self._on_preset_radio_toggled)

        tab_layout.addStretch()

    def _do_external_tools_tab(self) -> None:
        tab = QWidget()
        self.tab_widget.addTab(tab, self.tr("External Tools"))

        tab_layout = QVBoxLayout(tab)
        tab_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        _, group_layout = self._add_group_box(tab_layout)

        header_layout = QHBoxLayout()
        group_layout.addLayout(header_layout)

        section_label = self._make_section_label(
            self.tr("Text Editor command location")
        )
        header_layout.addWidget(section_label)

        self.text_editor_location_choose_button = QToolButton()
        self.text_editor_location_choose_button.setText(self.tr("Choose…"))
        header_layout.addWidget(self.text_editor_location_choose_button)

        self.text_editor_location = self._style_line_edit(QLineEdit())
        group_layout.addWidget(self.text_editor_location)

        folder_arg_label = QLabel(self.tr("Additional Arguments (Opening Folders)"))
        group_layout.addWidget(folder_arg_label)
        self.text_editor_folder_arg = self._style_line_edit(QLineEdit())
        group_layout.addWidget(self.text_editor_folder_arg)

        file_arg_label = QLabel(self.tr("Additional Arguments (Opening Single File)"))
        group_layout.addWidget(file_arg_label)
        self.text_editor_file_arg = self._style_line_edit(QLineEdit())
        group_layout.addWidget(self.text_editor_file_arg)

    def _on_preset_radio_toggled(self, checked: bool) -> None:
        self.todds_custom_command_lineedit.setEnabled(
            self.todds_preset_custom_radio.isChecked()
        )

    def _on_steam_integration_toggled(self) -> None:
        checked = self.steam_client_integration_checkbox.isChecked()
        self.steam_mods_folder_location.setEnabled(checked)
        self.steam_mods_folder_location_open_button.setEnabled(checked)
        self.steam_mods_folder_location_choose_button.setEnabled(checked)
        self.steam_mods_folder_location_clear_button.setEnabled(checked)
        self.launch_via_steam_protocol_checkbox.setEnabled(checked)
        if not checked:
            self.steam_mods_folder_location.clear()
            self.launch_via_steam_protocol_checkbox.setChecked(False)

    def _on_steam_protocol_toggled(self) -> None:
        # Disable run_args group when Steam protocol launch is enabled
        # since run_args are ignored when using Steam protocol
        checked = self.launch_via_steam_protocol_checkbox.isChecked()
        self.run_args_group.setEnabled(not checked)

    def _add_scroll_tab(self, title: str) -> QVBoxLayout:
        """A tab whose contents scroll when they outgrow the dialog. The
        layout the contents go in is handed back."""
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        self.tab_widget.addTab(scroll_area, title)

        tab = QWidget()
        scroll_area.setWidget(tab)
        tab.setAutoFillBackground(False)
        scroll_area.viewport().setAutoFillBackground(False)
        return QVBoxLayout(tab)

    def _do_appearance_tab(self) -> None:
        tab_layout = self._add_scroll_tab(self.tr("Appearance"))

        # Profile settings group
        profile_group_label = self._make_section_label(self.tr("Profile Settings"))
        tab_layout.addWidget(profile_group_label)

        _, profile_group_layout = self._add_group_box(tab_layout)

        profile_format_layout = QHBoxLayout()
        profile_group_layout.addLayout(profile_format_layout)

        profile_format_label = QLabel(self.tr("Profile Format"))
        profile_format_layout.addWidget(profile_format_label)
        profile_format_layout.addStretch()

        self.profile_format_combobox = QComboBox()
        self.profile_format_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        # The label is translated and the item data keeps the identifier, so no label gets saved
        for label, identifier in PROFILE_FORMATS:
            self.profile_format_combobox.addItem(self.tr(label), identifier)
        self.profile_format_combobox.setToolTip(
            self.tr(
                "How RimSort's main window is laid out. The Modern UI shows "
                "every mod in one table grouped by category."
            )
        )
        profile_format_layout.addWidget(self.profile_format_combobox)

        self.profile_apply_note = QLabel(
            self.tr(
                "The profile format takes effect after RimSort restarts. "
                "OK offers the restart when it changed."
            )
        )
        self.profile_apply_note.setStyleSheet("font-style: italic;")
        self.profile_apply_note.setWordWrap(True)
        profile_group_layout.addWidget(self.profile_apply_note)

        # The profile's options, with no scroll area of their own: the tab's scroll covers them
        profile_options_layout = QVBoxLayout()
        profile_options_layout.setContentsMargins(4, 4, 4, 4)
        profile_group_layout.addLayout(profile_options_layout)

        # The theme serves both profiles, so it stands outside the options of either
        theme_settings_label = QLabel(self.tr("Theme Settings"))
        theme_settings_label.setStyleSheet("font-style: italic;")
        profile_options_layout.addWidget(theme_settings_label)

        theme_layout = QHBoxLayout()
        profile_options_layout.addLayout(theme_layout)

        self.enable_themes_checkbox = QCheckBox(
            self.tr("Enable to use theme / stylesheet instead of system Theme")
        )
        self.enable_themes_checkbox.setToolTip(
            self.tr(
                "To add your own theme / stylesheet \n\n"
                "1) Create a new-folder in 'themes' folder in your 'RimSort' config folder \n"
                "2) Using the default 'RimPy' theme copy it to the folder you created \n"
                "3) Edit the copied 'style.qss' as per your imagination \n"
                "4) Start 'RimSort' and select your theme from dropdown \n"
                "5) Click 'ok' to save settings and apply the selected theme \n\n"
                "NOTE \n"
                "Name of folder will be used as name of the theme and any invalid theme will be ignored \n"
            )
        )
        theme_layout.addWidget(self.enable_themes_checkbox)

        self.themes_combobox = QComboBox()
        self.themes_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        theme_layout.addWidget(self.themes_combobox)

        self.theme_location_open_button = QToolButton()
        self.theme_location_open_button.setText(self.tr("Open Theme Location"))
        theme_layout.addWidget(self.theme_location_open_button)

        # One theme serves both profiles: the Modern UI paints with the colors selected here
        self.theme_note = QLabel(
            self.tr("The RimSort - Modern UI profile uses this theme's colors as well.")
        )
        self.theme_note.setStyleSheet("font-style: italic;")
        self.theme_note.setWordWrap(True)
        profile_options_layout.addWidget(self.theme_note)

        # The profile format box alone switches the profile, and the group is its title
        self.modern_profile_group_box = QGroupBox(
            self.tr("RimSort - Modern UI profile")
        )
        self.modern_profile_group_box.setVisible(False)
        modern_group_layout = QVBoxLayout()
        modern_group_layout.setContentsMargins(4, 4, 4, 4)
        self.modern_profile_group_box.setLayout(modern_group_layout)
        profile_group_layout.addWidget(self.modern_profile_group_box)

        active_columns_label = QLabel(self.tr("Active Columns (6 slots)"))
        active_columns_label.setStyleSheet("font-style: italic;")
        active_columns_label.setToolTip(
            self.tr(
                "What each column of the mods table shows, from left to right. "
                "A preset fills the slots with its own columns, and the slots "
                "you then set are kept as that preset's."
            )
        )
        modern_group_layout.addWidget(active_columns_label)

        # Three presets above the slots, a click filling the slots with a preset's columns
        self.column_preset_buttons: dict[str, QPushButton] = {}
        self.column_preset_notes: dict[str, QLabel] = {}
        self.column_preset_group = QButtonGroup(self)
        presets_row = QHBoxLayout()
        modern_group_layout.addLayout(presets_row)
        for preset in COLUMN_PRESETS:
            preset_layout = QVBoxLayout()
            presets_row.addLayout(preset_layout, 1)
            button = QPushButton(self.tr(preset.label))
            button.setCheckable(True)
            button.setToolTip(self.tr("Fill the slots below with these columns"))
            self.column_preset_group.addButton(button)
            self.column_preset_buttons[preset.identifier] = button
            preset_layout.addWidget(button)
            note = QLabel(self.tr(preset.description))
            note.setWordWrap(True)
            note.setStyleSheet("font-size: small;")
            self.column_preset_notes[preset.identifier] = note
            preset_layout.addWidget(note)

        self.active_columns_comboboxes: list[QComboBox] = []
        for slot in range(6):
            slot_layout = QHBoxLayout()
            modern_group_layout.addLayout(slot_layout)
            slot_label = QLabel(self.tr("Slot {number}").format(number=slot + 1))
            slot_layout.addWidget(slot_label)
            slot_layout.addStretch()
            slot_combobox = QComboBox()
            slot_combobox.setSizePolicy(
                QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
            )
            # The columns a slot can be set to; the data keeps the identifier the table matches on
            for column, label in SLOTS:
                slot_combobox.addItem(self.tr(label), column)
            slot_combobox.setToolTip(self.tr("The column shown in this slot"))
            slot_layout.addWidget(slot_combobox)
            self.active_columns_comboboxes.append(slot_combobox)

        categories_label = QLabel(self.tr("Categories (collapsible mod groups)"))
        categories_label.setStyleSheet("font-style: italic;")
        modern_group_layout.addWidget(categories_label)

        categories_file_layout = QHBoxLayout()
        modern_group_layout.addLayout(categories_file_layout)

        categories_file_path_label = QLabel(self.tr("Categories file"))
        categories_file_layout.addWidget(categories_file_path_label)

        self.categories_file_input = QLineEdit()
        self._style_line_edit(self.categories_file_input)
        # The file has one fixed place, shared by every window that lists categories
        self.categories_file_input.setReadOnly(True)
        self.categories_file_input.setToolTip(
            self.tr(
                "The file that lists your categories and the mods in them. "
                "It lives beside RimSort's other databases, in one place for every profile."
            )
        )
        categories_file_layout.addWidget(self.categories_file_input, 1)

        # Open shows the folder that holds it; there is no other file to choose
        self.categories_file_open_button = QToolButton()
        self.categories_file_open_button.setText(self.tr("Open…"))
        self.categories_file_open_button.setToolTip(
            self.tr("Open the folder that holds this file")
        )
        categories_file_layout.addWidget(self.categories_file_open_button)

        # Modern UI list styles: the rows, the category dividers and the mark of an active mod
        list_styles_label = QLabel(self.tr("List Styles"))
        list_styles_label.setStyleSheet("font-style: italic;")
        list_styles_label.setToolTip(
            self.tr(
                "How the Modern UI draws the rows of its lists, the category dividers and their "
                "text, and the mark of an active mod. The colors come from the theme chosen "
                "under Theme Settings."
            )
        )
        modern_group_layout.addWidget(list_styles_label)

        row_style_layout = QHBoxLayout()
        modern_group_layout.addLayout(row_style_layout)
        row_style_text_label = QLabel(self.tr("Mod list row background"))
        row_style_layout.addWidget(row_style_text_label)
        row_style_layout.addStretch()
        self.modern_row_style_combobox = QComboBox()
        self.modern_row_style_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self._add_identified_items(self.modern_row_style_combobox, ROW_STYLES)
        self.modern_row_style_combobox.setToolTip(
            self.tr("How the rows of the mods table are told apart.")
        )
        row_style_layout.addWidget(self.modern_row_style_combobox)

        # Category divider style: Neon, a gradient band ending in a slash, or Solid, a flat block
        category_style_layout = QHBoxLayout()
        modern_group_layout.addLayout(category_style_layout)
        category_style_label = QLabel(self.tr("Category divider style"))
        category_style_layout.addWidget(category_style_label)
        category_style_layout.addStretch()
        self.modern_category_style_combobox = QComboBox()
        self.modern_category_style_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self._add_identified_items(self.modern_category_style_combobox, CATEGORY_STYLES)
        self.modern_category_style_combobox.setToolTip(
            self.tr(
                "How a category's divider is drawn: a flat block of the category's color, or a neon gradient band."
            )
        )
        category_style_layout.addWidget(self.modern_category_style_combobox)

        # Category text alignment inside the divider
        category_align_layout = QHBoxLayout()
        modern_group_layout.addLayout(category_align_layout)
        category_align_label = QLabel(self.tr("Category text format"))
        category_align_layout.addWidget(category_align_label)
        category_align_layout.addStretch()
        self.modern_category_align_combobox = QComboBox()
        self.modern_category_align_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self._add_identified_items(self.modern_category_align_combobox, CATEGORY_ALIGNS)
        self.modern_category_align_combobox.setToolTip(
            self.tr("Where a category's name sits in its divider.")
        )
        category_align_layout.addWidget(self.modern_category_align_combobox)

        # Active mod coloring style on the right panel
        active_style_layout = QHBoxLayout()
        modern_group_layout.addLayout(active_style_layout)
        active_style_label = QLabel(self.tr("Active mod style"))
        active_style_layout.addWidget(active_style_label)
        active_style_layout.addStretch()
        self.modern_active_style_combobox = QComboBox()
        self.modern_active_style_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self._add_identified_items(self.modern_active_style_combobox, ACTIVE_MOD_STYLES)
        self.modern_active_style_combobox.setToolTip(
            self.tr("How active mods are marked in the list on the right.")
        )
        active_style_layout.addWidget(self.modern_active_style_combobox)

        # Panel Customization: how the center panel meets a narrow window, and who sizes its columns
        panel_customization_label = QLabel(self.tr("Panel Customization"))
        panel_customization_label.setStyleSheet("font-style: italic;")
        modern_group_layout.addWidget(panel_customization_label)

        panel_width_layout = QHBoxLayout()
        modern_group_layout.addLayout(panel_width_layout)
        panel_width_label = QLabel(self.tr("Panel Width"))
        panel_width_layout.addWidget(panel_width_label)
        panel_width_layout.addStretch()
        self.modern_panel_width_combobox = QComboBox()
        self.modern_panel_width_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self._add_identified_items(self.modern_panel_width_combobox, PANEL_WIDTHS)
        self.modern_panel_width_combobox.setToolTip(
            self.tr(
                "What the center panel does when the window leaves it too little room: "
                "keep its width, scroll sideways, or both."
            )
        )
        panel_width_layout.addWidget(self.modern_panel_width_combobox)

        column_sizes_layout = QHBoxLayout()
        modern_group_layout.addLayout(column_sizes_layout)
        column_sizes_label = QLabel(self.tr("Column Sizes"))
        column_sizes_layout.addWidget(column_sizes_label)
        column_sizes_layout.addStretch()
        self.modern_column_sizes_combobox = QComboBox()
        self.modern_column_sizes_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self._add_identified_items(self.modern_column_sizes_combobox, COLUMN_SIZES)
        self.modern_column_sizes_combobox.setToolTip(
            self.tr(
                "Automatic sizes the columns for you; Manual lets you drag their edges in the header."
            )
        )
        column_sizes_layout.addWidget(self.modern_column_sizes_combobox)

        self.enable_themes_checkbox.stateChanged.connect(
            self.connect_populate_themes_combobox
        )

        # === Launch state group ===
        _, group_layout = self._add_group_box(tab_layout)

        user_note = self._make_section_label(
            self.tr("RimSort restart required for some settings"),
            Qt.AlignmentFlag.AlignCenter,
        )
        group_layout.addWidget(user_note)

        self.constrain_dialogues_to_main_window_monitor_checkbox = QCheckBox(
            self.tr("Constrain dialogues to main window monitor")
        )
        group_layout.addWidget(self.constrain_dialogues_to_main_window_monitor_checkbox)

        size_note = QLabel(
            self.tr(
                "Min is {MIN_SIZE} and Max is {MAX_SIZE}. Values outside this range will be reset to defaults."
            ).format(MIN_SIZE=Settings.MIN_SIZE, MAX_SIZE=Settings.MAX_SIZE)
        )
        size_note.setFont(GUIInfo().emphasis_font)
        size_note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        group_layout.addWidget(size_note)

        # Main Window
        (
            self.main_window_group,
            self.main_launch_maximized_radio,
            self.main_launch_normal_radio,
            self.main_launch_custom_radio,
            self.main_custom_width_spinbox,
            self.main_custom_height_spinbox,
        ) = create_launch_state_group(
            self.tr("Maximized"),
            self.tr("Normal"),
            self.tr("Custom size"),
            Settings.MIN_SIZE,
            Settings.MAX_SIZE,
            Settings.DEFAULT_WIDTH,
            Settings.DEFAULT_HEIGHT,
        )
        main_window_title_label = self._make_section_label(
            self.tr("Main Window Launch State")
        )
        group_layout.addWidget(main_window_title_label)
        group_layout.addWidget(self.main_window_group)

        # Browser Window
        (
            self.browser_window_group,
            self.browser_launch_maximized_radio,
            self.browser_launch_normal_radio,
            self.browser_launch_custom_radio,
            self.browser_custom_width_spinbox,
            self.browser_custom_height_spinbox,
        ) = create_launch_state_group(
            self.tr("Maximized"),
            self.tr("Normal"),
            self.tr("Custom size"),
            Settings.MIN_SIZE,
            Settings.MAX_SIZE,
            Settings.DEFAULT_WIDTH,
            Settings.DEFAULT_HEIGHT,
        )
        browser_window_title_label = self._make_section_label(
            self.tr("Browser Window Launch State")
        )
        group_layout.addWidget(browser_window_title_label)
        group_layout.addWidget(self.browser_window_group)

        # Settings Window (modal dialog — only custom sizing)
        settings_window_title_label = self._make_section_label(
            self.tr("Settings Window Launch State")
        )
        group_layout.addWidget(settings_window_title_label)

        settings_window_group = QGroupBox()
        settings_window_layout = QHBoxLayout()
        settings_window_group.setLayout(settings_window_layout)

        self.settings_custom_width_spinbox = QSpinBox()
        self.settings_custom_width_spinbox.setRange(
            Settings.MIN_SIZE, Settings.MAX_SIZE
        )
        self.settings_custom_width_spinbox.setValue(Settings.DEFAULT_WIDTH)
        self.settings_custom_width_spinbox.setSuffix(" px")
        self.settings_custom_width_spinbox.setFixedWidth(100)
        custom_width_label = self._make_section_label(self.tr("Custom Width:"))
        settings_window_layout.addWidget(custom_width_label)
        settings_window_layout.addWidget(self.settings_custom_width_spinbox)

        self.settings_custom_height_spinbox = QSpinBox()
        self.settings_custom_height_spinbox.setRange(
            Settings.MIN_SIZE, Settings.MAX_SIZE
        )
        self.settings_custom_height_spinbox.setValue(Settings.DEFAULT_HEIGHT)
        self.settings_custom_height_spinbox.setSuffix(" px")
        self.settings_custom_height_spinbox.setFixedWidth(100)
        custom_height_label = self._make_section_label(self.tr("Custom Height:"))
        settings_window_layout.addWidget(custom_height_label)
        settings_window_layout.addWidget(self.settings_custom_height_spinbox)

        group_layout.addWidget(settings_window_group)

        tab_layout.addStretch()

    def _do_accessibility_tab(self) -> None:
        tab_layout = self._add_scroll_tab(self.tr("Accessibility"))

        # === Font settings group ===
        tab_layout.addWidget(self._make_section_label(self.tr("Font Settings")))
        _, font_layout = self._add_group_box(tab_layout)

        font_family_layout = QHBoxLayout()
        font_layout.addLayout(font_family_layout)

        font_family_label = QLabel(self.tr("Font Family"))
        font_family_layout.addWidget(font_family_label)

        self.font_family_combobox = QFontComboBox()
        # Qt's own rows set the same font-format symbol before every name
        self.font_family_combobox.view().setItemDelegate(
            FontFamilyDelegate(self.font_family_combobox)
        )
        self.font_family_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self.font_family_combobox.setToolTip(
            self.tr("The font RimSort's text is drawn in.")
        )
        font_family_layout.addWidget(self.font_family_combobox)

        font_size_layout = QHBoxLayout()
        font_layout.addLayout(font_size_layout)

        font_size_label = QLabel(self.tr("Font Size"))
        font_size_layout.addWidget(font_size_label)

        self.font_size_spinbox = QSpinBox()
        self.font_size_spinbox.setRange(8, 20)
        self.font_size_spinbox.setValue(12)
        self.font_size_spinbox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self.font_size_spinbox.setToolTip(
            self.tr("The size RimSort's text is drawn in, in points.")
        )
        font_size_layout.addWidget(self.font_size_spinbox)

        # Color vision group
        tab_layout.addWidget(self._make_section_label(self.tr("Color Vision")))
        _, color_layout = self._add_group_box(tab_layout)

        color_vision_layout = QHBoxLayout()
        color_layout.addLayout(color_vision_layout)
        color_vision_label = QLabel(self.tr("Color blindness"))
        color_vision_layout.addWidget(color_vision_label)
        color_vision_layout.addStretch()
        self.color_vision_combobox = QComboBox()
        self.color_vision_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self._add_identified_items(self.color_vision_combobox, DEFICIENCIES)
        self.color_vision_combobox.setToolTip(
            self.tr(
                "Correct RimSort's colors for this kind of color vision "
                "deficiency, so that colors stay apart."
            )
        )
        color_vision_layout.addWidget(self.color_vision_combobox)

        sorting_method_layout = QHBoxLayout()
        color_layout.addLayout(sorting_method_layout)
        sorting_method_label = QLabel(self.tr("Sorting Method"))
        sorting_method_layout.addWidget(sorting_method_label)
        sorting_method_layout.addStretch()
        self.sorting_method_combobox = QComboBox()
        self.sorting_method_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self._add_identified_items(self.sorting_method_combobox, SORTING_METHODS)
        self.sorting_method_combobox.setToolTip(
            self.tr(
                "Which of a mod's marks the lists draw: its color, its symbol, or both."
            )
        )
        sorting_method_layout.addWidget(self.sorting_method_combobox)

        self.colored_symbols_checkbox = QCheckBox(self.tr("Colored Symbols"))
        self.colored_symbols_checkbox.setToolTip(
            self.tr(
                "Draw a mod's symbol in the mod's color instead of the color of its name."
            )
        )
        color_layout.addWidget(self.colored_symbols_checkbox)

        # The Modern UI hides a color the user picked for a mod until this shows it
        self.classic_color_visibility_checkbox = QCheckBox(
            self.tr("Classic Color Visibility")
        )
        self.classic_color_visibility_checkbox.setToolTip(
            self.tr(
                "Show the colors you picked for mods yourself in the Modern UI's lists. "
                "Unticked they are kept but hidden, so the lists stay easy to read."
            )
        )
        color_layout.addWidget(self.classic_color_visibility_checkbox)

        # Animation reductions group
        tab_layout.addWidget(self._make_section_label(self.tr("Animation Reductions")))
        _, animation_layout = self._add_group_box(tab_layout)

        self.disable_save_button_blinking_checkbox = QCheckBox(
            self.tr("Disable Save button blinking")
        )
        self.disable_save_button_blinking_checkbox.setToolTip(
            self.tr(
                "Keep the Save button from blinking while there are changes to save."
            )
        )
        animation_layout.addWidget(self.disable_save_button_blinking_checkbox)

        # Sounds and Language sit under Accessibility, in sections of this tab
        self._do_sounds_section(tab_layout)
        self._do_language_section(tab_layout)

        tab_layout.addStretch()

    def _do_sounds_section(self, tab_layout: QVBoxLayout) -> None:
        # Alert sounds group
        tab_layout.addWidget(self._make_section_label(self.tr("Alert Sounds")))
        _, sound_layout = self._add_group_box(tab_layout)

        sound_set_layout = QHBoxLayout()
        sound_layout.addLayout(sound_set_layout)
        sound_set_label = QLabel(self.tr("Alert sounds"))
        sound_set_layout.addWidget(sound_set_label)
        sound_set_layout.addStretch()
        self.sound_set_combobox = QComboBox()
        self.sound_set_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self._add_identified_items(self.sound_set_combobox, SOUND_SETS)
        self.sound_set_combobox.setToolTip(
            self.tr(
                "The sound RimSort plays when a message box appears. System "
                "default leaves it to the operating system, at the system's volume. "
                "Each of RimSort's sets has tones of its own."
            )
        )
        sound_set_layout.addWidget(self.sound_set_combobox)

        sound_volume_layout = QHBoxLayout()
        sound_layout.addLayout(sound_volume_layout)
        sound_volume_label = QLabel(self.tr("Volume"))
        sound_volume_layout.addWidget(sound_volume_label)
        self.sound_volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.sound_volume_slider.setRange(0, 100)
        self.sound_volume_slider.setSingleStep(5)
        self.sound_volume_slider.setPageStep(25)
        self.sound_volume_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.sound_volume_slider.setTickInterval(25)
        self.sound_volume_slider.setToolTip(
            self.tr("How loud RimSort's own alert sounds play.")
        )
        sound_volume_layout.addWidget(self.sound_volume_slider, 1)
        self.sound_volume_value_label = QLabel("0")
        sound_volume_layout.addWidget(self.sound_volume_value_label)
        self.sound_volume_slider.valueChanged.connect(self.show_sound_volume)
        self.sound_set_combobox.currentIndexChanged.connect(
            self.sync_sound_volume_enabled
        )

        # The preview plays what the next message box would
        self._sound_preview = SoundPreview(self)
        sound_preview_layout = QHBoxLayout()
        sound_preview_layout.addStretch()
        self.sound_preview_button = QPushButton(self.tr("Preview"))
        self.sound_preview_button.setToolTip(
            self.tr("Play the chosen alert sound once.")
        )
        self.sound_preview_button.clicked.connect(self.preview_sound)
        sound_preview_layout.addWidget(self.sound_preview_button)
        sound_layout.addLayout(sound_preview_layout)
        self.sync_sound_volume_enabled()

    def _do_language_section(self, tab_layout: QVBoxLayout) -> None:
        # === Language setting group ===
        tab_layout.addWidget(self._make_section_label(self.tr("Language Setting")))
        _, language_layout = self._add_group_box(tab_layout)

        language_row = QHBoxLayout()
        language_layout.addLayout(language_row)

        language_label = QLabel(
            self.tr("Select Language (Restart required to apply changes)")
        )
        language_row.addWidget(language_label)

        self.language_combobox = QComboBox()
        self.language_combobox.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )
        self.language_combobox.setToolTip(language_label.text())

        language_row.addWidget(self.language_combobox)

        self.connect_populate_languages_combobox()

    def disable_main_custom_size_spinboxes(self) -> None:
        """Disable main window custom size spinboxes when 'Maximized' or 'Normal' radio buttons are checked"""
        self.main_custom_width_spinbox.setEnabled(False)
        self.main_custom_height_spinbox.setEnabled(False)

    def enable_main_custom_size_spinboxes(self) -> None:
        """Enable main window custom size spinboxes when 'Custom size' radio button is checked"""
        self.main_custom_width_spinbox.setEnabled(True)
        self.main_custom_height_spinbox.setEnabled(True)

    def disable_browser_custom_size_spinboxes(self) -> None:
        """Disable browser window custom size spinboxes when 'Maximized' or 'Normal' radio buttons are checked"""
        self.browser_custom_width_spinbox.setEnabled(False)
        self.browser_custom_height_spinbox.setEnabled(False)

    def enable_browser_custom_size_spinboxes(self) -> None:
        """Enable browser window custom size spinboxes when 'Custom size' radio button is checked"""
        self.browser_custom_width_spinbox.setEnabled(True)
        self.browser_custom_height_spinbox.setEnabled(True)

    def show_sound_volume(self, value: int) -> None:
        """Keep the number beside the volume bar in step with it."""
        self.sound_volume_value_label.setText(str(value))

    def sync_sound_volume_enabled(self) -> None:
        """The volume bar governs RimSort's own sounds, so it rests while
        the system's sound is chosen. The preview rests only where the
        chosen sound cannot be played by itself."""
        is_rimsort_set = self.sound_set_combobox.currentData() != WINDOWS_DEFAULT
        self.sound_volume_slider.setEnabled(is_rimsort_set)
        self.sound_preview_button.setEnabled(
            SoundPreview.can_play(str(self.sound_set_combobox.currentData()))
        )

    @Slot()
    def preview_sound(self) -> None:
        """Play the chosen alert sound once, at the chosen volume."""
        self._sound_preview.play(
            str(self.sound_set_combobox.currentData()),
            self.sound_volume_slider.value(),
        )

    def enable_aux_db_time_limit_line_edit(self) -> None:
        """Enables/Disables aux DB time limit line edit based on the checkbox state."""
        enable = self.enable_aux_db_behavior_editing.isChecked()
        self.aux_db_time_limit.setEnabled(enable)

    def connect_populate_themes_combobox(self) -> None:
        """Populate the themes combobox with available themes."""
        if self.enable_themes_checkbox.isChecked():
            theme_controller = ThemeController()
            theme_controller.populate_themes_combobox(self.themes_combobox)
        else:
            self.themes_combobox.clear()

    def connect_populate_languages_combobox(self) -> None:
        from app.controllers.language_controller import LanguageController

        language_controller = LanguageController()
        language_controller.populate_languages_combobox(self.language_combobox)

    def _do_advanced_tab(self) -> None:
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        self.tab_widget.addTab(scroll_area, self.tr("Advanced"))

        tab = QWidget()
        scroll_area.setWidget(tab)
        tab.setAutoFillBackground(False)
        scroll_area.viewport().setAutoFillBackground(False)

        tab_layout = QVBoxLayout(tab)

        # === Advanced settings group ===
        _, group_layout = self._add_group_box(tab_layout)

        user_note = self._make_section_label(
            self.tr("RimSort restart required for some settings"),
            Qt.AlignmentFlag.AlignCenter,
        )
        group_layout.addWidget(user_note)

        self.debug_logging_checkbox = QCheckBox(self.tr("Enable debug logging"))
        group_layout.addWidget(self.debug_logging_checkbox)

        self.watchdog_checkbox = QCheckBox(
            self.tr("Enable watchdog file monitor daemon")
        )
        group_layout.addWidget(self.watchdog_checkbox)

        self.clear_moves_dlc_checkbox = QCheckBox(self.tr("Clear also moves DLC"))
        group_layout.addWidget(self.clear_moves_dlc_checkbox)

        self.show_mod_updates_checkbox = QCheckBox(
            self.tr("Check for mod updates on refresh")
        )
        group_layout.addWidget(self.show_mod_updates_checkbox)

        self.update_databases_on_startup_checkbox = QCheckBox(
            self.tr("Update databases on startup")
        )
        self.update_databases_on_startup_checkbox.setToolTip(
            self.tr(
                "Enable this option to automatically update enabled databases when RimSort starts. "
                "This will check for updates and download them if available."
            )
        )
        group_layout.addWidget(self.update_databases_on_startup_checkbox)

        self.include_mod_notes_in_mod_name_filter_checkbox = QCheckBox(
            self.tr("Include mod notes in mod name search filter")
        )
        self.include_mod_notes_in_mod_name_filter_checkbox.setToolTip(
            self.tr(
                "This option will include searching mod notes when searching by mod name."
            )
        )
        group_layout.addWidget(self.include_mod_notes_in_mod_name_filter_checkbox)

        backup_layout = QHBoxLayout()
        self.enable_backup_before_update_checkbox = QCheckBox(
            self.tr("Create backup before RimSort update")
        )
        self.enable_backup_before_update_checkbox.setToolTip(
            self.tr(
                "Recommended to keep this enabled as it creates a backup before updating RimSort, "
                "This helps prevent any unwanted changes or data getting deleted."
            )
        )
        backup_layout.addWidget(self.enable_backup_before_update_checkbox)

        max_backups_label = QLabel(self.tr("Maximum number of backups to keep:"))
        backup_layout.addWidget(max_backups_label)

        self.max_backups_spinbox = QSpinBox()
        self.max_backups_spinbox.setRange(1, 10)
        self.max_backups_spinbox.setValue(3)
        backup_layout.addWidget(self.max_backups_spinbox)

        group_layout.addLayout(backup_layout)

        # === Auxiliary Metadata DB group ===
        self._do_aux_db_time_limit_group(tab_layout)

        # === Integration with recent save ===
        self._do_recent_save_integration_group(tab_layout)

        # === Backup Settings ===
        self._do_backup_settings_group(tab_layout)

        # === Authentication group ===
        auth_group = QGroupBox()
        tab_layout.addWidget(auth_group)

        auth_group_layout = QGridLayout()
        auth_group.setLayout(auth_group_layout)

        rentry_auth_label = QLabel(self.tr("Rentry Auth:"))
        auth_group_layout.addWidget(
            rentry_auth_label, 0, 0, alignment=Qt.AlignmentFlag.AlignRight
        )

        self.rentry_auth_code = self._style_line_edit(QLineEdit())
        self.rentry_auth_code.setPlaceholderText(
            self.tr("Obtain rentry auth code by emailing: support@rentry.co")
        )
        auth_group_layout.addWidget(self.rentry_auth_code, 0, 1)

        github_identity_group = QGroupBox()
        tab_layout.addWidget(github_identity_group)

        github_identity_layout = QGridLayout()
        github_identity_group.setLayout(github_identity_layout)

        github_username_label = QLabel(self.tr("GitHub username:"))
        github_identity_layout.addWidget(
            github_username_label, 0, 0, alignment=Qt.AlignmentFlag.AlignRight
        )

        self.github_username = self._style_line_edit(QLineEdit())
        github_identity_layout.addWidget(self.github_username, 0, 1)

        github_token_label = QLabel(self.tr("GitHub personal access token:"))
        github_identity_layout.addWidget(
            github_token_label, 1, 0, alignment=Qt.AlignmentFlag.AlignRight
        )

        self.github_token = self._style_line_edit(QLineEdit())
        self.github_token.setEchoMode(QLineEdit.EchoMode.Password)
        github_identity_layout.addWidget(self.github_token, 1, 1)

        self.setTabOrder(self.github_username, self.github_token)

        tab_layout.addStretch()

    def _find_tab_index(self, tab_name: str) -> int:
        for i in range(self.tab_widget.count()):
            if self.tab_widget.tabText(i) == tab_name:
                return i
        return -1  # Return -1 if no tab found

    def switch_to_tab(self, tab_name: str) -> None:
        """
        Switch to the specified tab by name if it exists.
        """
        index = self._find_tab_index(tab_name)
        if index != -1:
            self.tab_widget.setCurrentIndex(index)

    def showEvent(self, arg__1: QShowEvent) -> None:
        """Using arg__1 instead of event to avoid name conflict"""
        super().showEvent(arg__1)
        self.global_ok_button.setFocus()


def create_launch_state_group(
    maximized_text: str,
    normal_text: str,
    custom_text: str,
    min_size: int,
    max_size: int,
    default_width: int,
    default_height: int,
) -> tuple[
    QGroupBox,
    QRadioButton,
    QRadioButton,
    QRadioButton,
    QSpinBox,
    QSpinBox,
]:
    group_box = QGroupBox()
    layout = QVBoxLayout()
    group_box.setLayout(layout)

    maximized_radio = QRadioButton(maximized_text)
    layout.addWidget(maximized_radio)

    normal_radio = QRadioButton(normal_text)
    layout.addWidget(normal_radio)

    custom_layout = QHBoxLayout()
    custom_radio = QRadioButton(custom_text)
    custom_layout.addWidget(custom_radio)

    custom_width_spinbox = QSpinBox()
    custom_width_spinbox.setRange(min_size, max_size)
    custom_width_spinbox.setValue(default_width)
    custom_width_spinbox.setSuffix(" px")
    custom_width_spinbox.setFixedWidth(100)
    custom_layout.addWidget(custom_width_spinbox)

    custom_height_spinbox = QSpinBox()
    custom_height_spinbox.setRange(min_size, max_size)
    custom_height_spinbox.setValue(default_height)
    custom_height_spinbox.setSuffix(" px")
    custom_height_spinbox.setFixedWidth(100)
    custom_layout.addWidget(custom_height_spinbox)

    layout.addLayout(custom_layout)

    return (
        group_box,
        maximized_radio,
        normal_radio,
        custom_radio,
        custom_width_spinbox,
        custom_height_spinbox,
    )
