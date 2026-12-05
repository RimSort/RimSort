import os
from collections.abc import Sequence
from copy import deepcopy
from datetime import datetime
from difflib import SequenceMatcher
from functools import partial
from pathlib import Path
from shutil import copy2, copytree
from traceback import format_exc
from typing import Any, cast

from loguru import logger
from platformdirs import PlatformDirs
from PySide6.QtCore import (
    QEvent,
    QItemSelection,
    QKeyCombination,
    QMimeData,
    QModelIndex,
    QObject,
    QRectF,
    QSize,
    Qt,
    QThread,
    QTimer,
    Signal,
    Slot,
)
from PySide6.QtGui import (
    QAction,
    QColor,
    QCursor,
    QDropEvent,
    QEnterEvent,
    QFocusEvent,
    QFontMetrics,
    QIcon,
    QImage,
    QKeyEvent,
    QKeySequence,
    QPalette,
    QPixmap,
    QResizeEvent,
)
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QColorDialog,
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QMessageBox,
    QProgressDialog,
    QPushButton,
    QSplitter,
    QToolButton,
    QVBoxLayout,
    QWidget,
)
from rapidfuzz import fuzz
from sqlalchemy import text

from app.controllers.metadata_controller import MetadataController
from app.controllers.metadata_db_controller import AuxMetadataController
from app.models.divider import DividerData, generate_divider_uuid, is_divider_uuid
from app.models.filter_state import FilterState
from app.models.metadata.metadata_structure import AboutXmlMod, ListedMod, ModType
from app.models.settings import Settings
from app.sort.mod_sorting import (
    _FOLDER_SIZE_CACHE,
    FolderSizeWorker,
    ModsPanelSortKey,
    sort_paths,
)
from app.utils import mod_marks
from app.utils.acf_utils import steamcmd_purge_mods
from app.utils.app_info import AppInfo
from app.utils.aux_db_utils import (
    auxdb_add_mod_tags,
    auxdb_cleanup_unused_tags,
    auxdb_get_all_tags,
    auxdb_get_mod_tags,
    auxdb_remove_mod_tags,
    auxdb_replace_mod_tags,
    auxdb_update_all_mod_colors,
    auxdb_update_mod_color,
    auxdb_update_mod_symbols,
)
from app.utils.color_vision import shown_color, shown_icon, shown_stylesheet
from app.utils.constants import (
    KNOWN_MOD_REPLACEMENTS,
)
from app.utils.custom_list_widget_item import CustomListWidgetItem
from app.utils.custom_list_widget_item_metadata import (
    CustomListWidgetItemMetadata,
    _category_symbol_for,
)
from app.utils.custom_qlabels import AdvancedClickableQLabel, ClickableQLabel
from app.utils.event_bus import EventBus
from app.utils.generic import (
    copy_to_clipboard_safely,
    delete_files_except_extension,
    format_file_size,
    get_relative_time,
    launch_process,
    open_url_browser,
    platform_specific_open,
    sanitize_filename,
)
from app.utils.startup_impact import (
    IMPACT_HIGH_THRESHOLD_S,
    IMPACT_WARN_THRESHOLD_S,
    StartupImpactMod,
    StartupImpactReport,
    format_impact,
    load_startup_impact_report,
)
from app.utils.symbols import symbol_icon, symbol_label
from app.utils.xml import extract_xml_package_ids, fast_rimworld_xml_save_validation
from app.views.deletion_menu import ModDeletionMenu
from app.views.dialogue import (
    show_dialogue_conditional,
    show_warning,
)
from app.views.divider_widget import DividerItemInner
from app.views.filter_panel import FilterButton
from app.views.symbol_dialog import SymbolDialog


class ModListItemInner(QWidget):
    """
    Subclass for QWidget. Used to store data for a single
    mod and display relevant data on a mod list.
    """

    toggle_warning_signal = Signal(str, str)
    toggle_error_signal = Signal(str, str)

    def __init__(
        self,
        errors_warnings: str,
        errors: str,
        warnings: str,
        filtered: bool,
        invalid: bool,
        mismatch: bool,
        alternative: bool,
        settings: Settings,
        path: str,
        mod_color: QColor,
        show_tags: bool = False,
        metadata_controller: MetadataController | None = None,
        soft_warning: bool = False,
    ) -> None:
        """
        Initialize the QWidget with mod path. Metadata can be accessed via MetadataController.

        All metadata tags are set to the corresponding field if it
        exists in the metadata dict. See tags:
        https://rimworldwiki.com/wiki/About.xml

        :param errors_warnings: a string of errors and warnings
        :param errors: a string of errors for the notification tooltip
        :param warnings: a string of warnings for the notification tooltip
        :param filtered: a bool representing whether the widget's item is filtered
        :param invalid: a bool representing whether the widget's item is an invalid mod
        :param mismatch: a bool representing whether the widget's item has a version mismatch
        :param alternative: a bool representing whether the widget's item has a recommended alternative mod
        :param settings: an instance of Settings for accessing settings
        :param path: str, the path of the mod which corresponds to a mod's metadata
        :param mod_color: QColor, the color of the mod's text/background in the modlist
        """

        super().__init__()

        # Used to handle hover, select etc. behavior for this custom widget
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self._selected = False
        self._hovered = False

        # Cache MetadataController instance
        self.metadata_controller = metadata_controller or MetadataController.instance()

        # Cache error and warning strings for tooltips
        self.errors_warnings = errors_warnings
        self.errors = errors
        self.warnings = warnings
        # Cache filtered state of widget's item - used to determine styling of widget
        self.filtered = filtered
        # Cache invalid state of widget's item - used to determine styling of widget
        self.invalid = invalid
        # Cache mismatch state of widget's item - used to determine warning icon visibility
        self.mismatch = mismatch
        # Cache alternative state of widget's item - used to determine warning icon visibility
        self.alternative = alternative
        # Cache SettingsManager instance
        self.settings = settings
        # Cache whether tags should be displayed
        self.show_tags = show_tags
        # Cache the mod color
        self.mod_color: QColor | None = mod_color
        # Cache which warning icon the row shows
        self._soft_warning = soft_warning
        # The symbol the row is showing, for the color it is drawn in
        self._symbol: str | None = None

        # All data, including name, author, package id, dependencies,
        # whether the mod is a workshop mod or expansion, etc is encapsulated
        # in this variable. This is exactly equal to the dict value of a
        # single all_mods key-value
        self.path = path
        mod = self.metadata_controller.get_mod(self.path)
        name_value = mod.name if mod is not None else None
        if not isinstance(name_value, str):
            name_value = "name error in mod about.xml"
        self.list_item_name = name_value
        self.main_label = QLabel()
        self.mod_tags_label = QLabel()
        self.mod_tags_label.setObjectName("ListItemTagsLabel")

        # Visuals
        self.setToolTip(self.get_tool_tip_text())
        self.main_item_layout = QHBoxLayout()
        self.main_item_layout.setContentsMargins(0, 0, 0, 0)
        self.main_item_layout.setSpacing(0)
        self.font_metrics = QFontMetrics(self.font())

        # Icons that are conditional
        self.csharp_icon = None
        self.xml_icon = None
        if self.settings.mod_type_filter:
            if mod is not None and mod.c_sharp_mod:
                self.csharp_icon = QLabel()
                self.csharp_icon.setPixmap(
                    _indicator_pixmap(ModListIcons.csharp_icon())
                )
                self.csharp_icon.setToolTip(
                    self.tr("Contains custom C# assemblies (custom code)")
                )
            else:
                self.xml_icon = QLabel()
                self.xml_icon.setPixmap(_indicator_pixmap(ModListIcons.xml_icon()))
                self.xml_icon.setToolTip(
                    self.tr("Contains custom content (textures / XML)")
                )
        self.git_icon = None
        if mod is not None and mod.mod_type == ModType.GIT:
            self.git_icon = QLabel()
            self.git_icon.setPixmap(_indicator_pixmap(ModListIcons.git_icon()))
            self.git_icon.setToolTip(
                self.tr("Local mod that contains a git repository")
            )
        self.steamcmd_icon = None
        if mod is not None and mod.mod_type == ModType.STEAM_CMD:
            self.steamcmd_icon = QLabel()
            self.steamcmd_icon.setPixmap(
                _indicator_pixmap(ModListIcons.steamcmd_icon())
            )
            self.steamcmd_icon.setToolTip(
                self.tr("Local mod that can be used with SteamCMD")
            )
        # Warning icon hidden by default
        self.warning_icon_label = ClickableQLabel()
        self.warning_icon_label.clicked.connect(self.__on_warning_icon_clicked)
        self.warning_icon_label.setPixmap(
            _indicator_pixmap(self._warning_icon_for(soft_warning))
        )
        # Default to hidden to avoid showing early
        self.warning_icon_label.setHidden(True)
        # New icon hidden by default
        self.new_icon_label = QLabel()
        self.new_icon_label.setPixmap(_indicator_pixmap(ModListIcons.new_icon()))
        self.new_icon_label.setToolTip(self.tr("Not in latest save"))
        # Default to hidden to avoid showing early
        self.new_icon_label.setHidden(True)
        # In-save icon (for inactive list items): hidden by default
        self.in_save_icon_label = QLabel()
        self.in_save_icon_label.setPixmap(_indicator_pixmap(ModListIcons.clear_icon()))
        self.in_save_icon_label.setToolTip(self.tr("In latest save"))
        self.in_save_icon_label.setHidden(True)
        # Recently-updated icon (clickable), hidden by default; opt-in via settings
        self.updated_icon_label = ClickableQLabel()
        self.updated_icon_label.clicked.connect(self.__on_updated_icon_clicked)
        self.updated_icon_label.setPixmap(
            _indicator_pixmap(ModListIcons.updated_icon())
        )
        self.updated_icon_label.setHidden(True)
        # Startup impact (load time) text label, hidden by default; opt-in via settings
        self.startup_impact_label = QLabel()
        self.startup_impact_label.setObjectName("startupImpactLabel")
        self.startup_impact_label.setHidden(True)
        # Error icon hidden by default
        self.error_icon_label = ClickableQLabel()
        self.error_icon_label.clicked.connect(self.__on_error_icon_clicked)
        self.error_icon_label.setPixmap(_indicator_pixmap(ModListIcons.error_icon()))
        # Default to hidden to avoid showing early
        self.error_icon_label.setHidden(True)
        # Translation status label
        self.translation_status_label = QLabel()
        self.translation_status_label.setHidden(True)
        # Icons by mod source
        self.mod_source_icon = None
        if not self.git_icon and not self.steamcmd_icon:
            self.mod_source_icon = QLabel()
            self.mod_source_icon.setPixmap(_indicator_pixmap(self.get_icon()))
            # Set tooltip based on mod source
            if mod is not None:
                mod_type = mod.mod_type
                if mod_type == ModType.LUDEON:
                    self.mod_source_icon.setObjectName("expansion")
                    self.mod_source_icon.setToolTip(
                        self.tr("Official RimWorld content by Ludeon Studios")
                    )
                elif mod_type == ModType.LOCAL:
                    self.mod_source_icon.setObjectName("local")
                    self.mod_source_icon.setToolTip(self.tr("Installed locally"))
                elif mod_type == ModType.GIT:
                    self.mod_source_icon.setObjectName("git_repo")
                elif mod_type == ModType.STEAM_CMD:
                    self.mod_source_icon.setObjectName("steamcmd")
                elif mod_type == ModType.STEAM_WORKSHOP:
                    self.mod_source_icon.setObjectName("workshop")
                    self.mod_source_icon.setToolTip(self.tr("Subscribed via Steam"))
        # Set label color if mod has errors/warnings
        if self.mod_color is not None:
            self.main_label.setObjectName("ListItemLabelCustomColor")
            self.handle_mod_color_change(init=True)
        elif self.filtered:
            self.main_label.setObjectName("ListItemLabelFiltered")
        elif soft_warning and not errors:
            self.main_label.setObjectName("ListItemLabelSoftWarning")
        elif errors_warnings:
            self.main_label.setObjectName("ListItemLabelInvalid")
        else:
            self.main_label.setObjectName("ListItemLabel")
        # Add icons
        if self.git_icon:
            self.main_item_layout.addWidget(self.git_icon, Qt.AlignmentFlag.AlignRight)
        if self.steamcmd_icon:
            self.main_item_layout.addWidget(
                self.steamcmd_icon, Qt.AlignmentFlag.AlignRight
            )
        if self.mod_source_icon:
            self.main_item_layout.addWidget(
                self.mod_source_icon, Qt.AlignmentFlag.AlignRight
            )
        if self.csharp_icon:
            self.main_item_layout.addWidget(
                self.csharp_icon, Qt.AlignmentFlag.AlignRight
            )
        if self.xml_icon:
            self.main_item_layout.addWidget(self.xml_icon, Qt.AlignmentFlag.AlignRight)
        # Compose the layout of our widget and set it to the main layout
        self.main_item_layout.addWidget(self.main_label, Qt.AlignmentFlag.AlignCenter)
        self.main_item_layout.addWidget(
            self.mod_tags_label, Qt.AlignmentFlag.AlignCenter
        )
        if self.settings.show_save_comparison_indicators:
            self.main_item_layout.addWidget(
                self.in_save_icon_label, Qt.AlignmentFlag.AlignRight
            )
            self.main_item_layout.addWidget(
                self.new_icon_label, Qt.AlignmentFlag.AlignRight
            )
        if self.settings.mod_list_updated_indicator:
            self.main_item_layout.addWidget(
                self.updated_icon_label, Qt.AlignmentFlag.AlignRight
            )
        self.main_item_layout.addWidget(
            self.translation_status_label, Qt.AlignmentFlag.AlignRight
        )
        self.main_item_layout.addWidget(
            self.warning_icon_label, Qt.AlignmentFlag.AlignRight
        )
        self.main_item_layout.addWidget(
            self.error_icon_label, Qt.AlignmentFlag.AlignRight
        )
        if self.settings.mod_list_startup_impact:
            self.main_item_layout.addWidget(
                self.startup_impact_label, Qt.AlignmentFlag.AlignRight
            )
        self.main_item_layout.addStretch()
        # The mod's symbol, when it carries one, leads the row
        self.symbol_label = QLabel()
        self.symbol_label.setObjectName("listItemSymbol")
        self.symbol_label.setHidden(True)
        self.main_item_layout.insertWidget(0, self.symbol_label)
        self.setLayout(self.main_item_layout)
        self.update_tags_label()

        # Reveal if errors or warnings exist
        if self.warnings:
            self.warning_icon_label.setToolTip(self.warnings)
            self.warning_icon_label.setHidden(False)
        if self.errors:
            self.error_icon_label.setToolTip(self.errors)
            self.error_icon_label.setHidden(False)

        self._last_icon_count = self.count_icons(self)

    def __on_error_icon_clicked(self) -> None:
        mod = self.metadata_controller.get_mod(self.path)
        package_id = str(mod.package_id) if isinstance(mod, AboutXmlMod) else ""
        self.toggle_error_signal.emit(
            package_id,
            self.path,
        )

    @staticmethod
    def _warning_icon_for(soft_warning: bool) -> QIcon:
        """Return the grayscale icon for soft warnings, otherwise the normal one."""
        if soft_warning:
            return ModListIcons.soft_warning_icon()
        return ModListIcons.warning_icon()

    def refresh_indicator_icons(self) -> None:
        """Repaint every status icon the row carries, so a changed color
        vision setting reaches rows that already exist."""
        icons = (
            (self.csharp_icon, ModListIcons.csharp_icon()),
            (self.xml_icon, ModListIcons.xml_icon()),
            (self.git_icon, ModListIcons.git_icon()),
            (self.steamcmd_icon, ModListIcons.steamcmd_icon()),
            (self.mod_source_icon, self.get_icon()),
            (self.warning_icon_label, self._warning_icon_for(self._soft_warning)),
            (self.new_icon_label, ModListIcons.new_icon()),
            (self.in_save_icon_label, ModListIcons.clear_icon()),
            (self.updated_icon_label, ModListIcons.updated_icon()),
            (self.error_icon_label, ModListIcons.error_icon()),
        )
        for label, icon in icons:
            if label is not None:
                label.setPixmap(_indicator_pixmap(icon))

    def __on_warning_icon_clicked(self) -> None:
        mod = self.metadata_controller.get_mod(self.path)
        package_id = str(mod.package_id) if isinstance(mod, AboutXmlMod) else ""
        self.toggle_warning_signal.emit(
            package_id,
            self.path,
        )

    def __on_updated_icon_clicked(self) -> None:
        mod = self.metadata_controller.get_mod(self.path)
        pfid = mod.published_file_id if mod is not None else None
        if pfid:
            open_url_browser(
                f"https://steamcommunity.com/sharedfiles/filedetails/changelog/{pfid}"
            )

    def _resize_text_after_icon_toggle(self, icon_count: int = -1) -> None:
        event = QResizeEvent(self.size(), self.size())
        self.resizeEvent(event, icon_count=icon_count)

    def update_translation_status(self, is_translated: bool) -> None:
        if is_translated:
            self.translation_status_label.setText("🟢")
            self.translation_status_label.setToolTip(
                self.tr(
                    "Translation available - This mod has a translation or is already localized"
                )
            )
        else:
            self.translation_status_label.setText("🔴")
            self.translation_status_label.setToolTip(
                self.tr(
                    "No translation found - This mod does not have a translation installed"
                )
            )
        self.translation_status_label.setHidden(False)
        self._resize_text_after_icon_toggle()

    def hide_translation_status(self) -> None:
        self.translation_status_label.setHidden(True)
        self._resize_text_after_icon_toggle()

    def enterEvent(self, event: QEnterEvent) -> None:
        self._hovered = True
        if self._selected:
            return
        self.setStyleSheet("")
        super().enterEvent(event)

    def leaveEvent(self, event: QEvent) -> None:
        self._hovered = False
        if self._selected:
            return
        if self.mod_color is None:
            self.setStyleSheet("")
        else:
            self.handle_mod_color_change(init=True)
        super().leaveEvent(event)

    def set_selected(self, selected: bool) -> None:
        self._selected = selected
        self.handle_selected()

    def handle_selected(self) -> None:
        if self._selected:
            self.setStyleSheet("")
        elif not self._selected:
            if self.mod_color:
                self.handle_mod_color_change(init=True)
            else:
                self.setStyleSheet("")

    def count_icons(self, widget: QObject) -> int:
        count = 0
        if isinstance(widget, QLabel):
            try:
                if widget.isHidden():
                    return 0
            except Exception:  # noqa: S110
                pass
            pixmap = widget.pixmap()
            if pixmap and not pixmap.isNull():
                count += 1

        if isinstance(widget, QWidget):
            for child in widget.children():
                count += self.count_icons(child)

        return count

    def get_tool_tip_text(self) -> str:
        """
        Compose a mod_list_item's tool_tip_text

        :return: string containing the tool_tip_text
        """
        mod = self.metadata_controller.get_mod(self.path)

        name_line = f"Mod: {mod.name if mod is not None else 'Not specified'}\n"

        tags = auxdb_get_mod_tags(self.settings, self.path)
        tags_line = f"Tags: {', '.join(tags) if tags else 'None'}\n"

        if isinstance(mod, AboutXmlMod) and mod.authors:
            authors_text = ", ".join(mod.authors)
        else:
            authors_text = "Not specified"
        author_line = f"Authors: {authors_text}\n"

        package_id = (
            str(mod.package_id) if isinstance(mod, AboutXmlMod) else "Not specified"
        )
        package_id_line = f"PackageID: {package_id}\n"

        mod_version = (
            mod.mod_version
            if isinstance(mod, AboutXmlMod) and mod.mod_version
            else "Not specified"
        )
        modversion_line = f"Mod Version: {mod_version}\n"

        if mod is not None and mod.supported_versions:
            supported_versions_text = ", ".join(sorted(mod.supported_versions))
        else:
            supported_versions_text = "Not specified"
        supported_versions_line = f"Supported Versions: {supported_versions_text}\n"

        mod_path_str = (
            str(mod.mod_path)
            if mod is not None and mod.mod_path is not None
            else "Not specified"
        )
        path_line = f"Path: {mod_path_str}\n"

        # Add folder size and filesystem modification time information without heavy IO on hover
        # Folder size: read from in-memory cache only; avoid computing on tooltip
        folder_size_line = "Folder Size: Not available\n"
        if mod is not None and mod.mod_path is not None:
            cached = _FOLDER_SIZE_CACHE.get(str(mod.mod_path))
            if cached:
                folder_size_line = f"Folder Size: {format_file_size(cached[1])}\n"

        # Filesystem modified time: prefer cached metadata value
        fs_time_val = mod.internal_time_touched if mod is not None else None
        if isinstance(fs_time_val, int) and fs_time_val > 0:
            try:
                dt_fs = datetime.fromtimestamp(fs_time_val)  # noqa: DTZ006
                formatted_time = dt_fs.strftime("%Y-%m-%d %H:%M:%S")
                last_touched_line = f"Filesystem Modified: {formatted_time}"
            except ValueError, OSError, OverflowError:
                last_touched_line = "Filesystem Modified: Invalid timestamp"
        else:
            last_touched_line = "Filesystem Modified: Not available"

        return f"{name_line}{tags_line}{author_line}{package_id_line}{modversion_line}{folder_size_line}{supported_versions_line}{path_line}{last_touched_line}"

    def get_icon(self) -> QIcon:
        """
        Check custom tags added to mod metadata upon initialization, and return the corresponding
        QIcon for the mod's source type (expansion, workshop, or local mod?)

        :return: QIcon object set to the path of the corresponding icon image
        """
        mod = self.metadata_controller.get_mod(self.path)
        if mod is not None:
            if mod.mod_type == ModType.LUDEON:
                return ModListIcons.ludeon_icon()
            elif mod.mod_type in (ModType.LOCAL, ModType.GIT, ModType.STEAM_CMD):
                return ModListIcons.local_icon()
            elif mod.mod_type == ModType.STEAM_WORKSHOP:
                return ModListIcons.steam_icon()
        package_id = str(mod.package_id) if isinstance(mod, AboutXmlMod) else "unknown"
        logger.error(f"No type found for ModListItemInner with package id {package_id}")
        return ModListIcons.local_icon()

    def resizeEvent(self, event: QResizeEvent, icon_count: int = -1) -> None:
        """
        When the label is resized (as the window is resized),
        also elide the label if needed.

        :param event: the resize event
        :param icon_count: int, the number of icons to consider for width calculation. If -1, icon count will be calculated
        """
        if icon_count == -1:
            # Count the number of QLabel widgets with QIcon and calculate total icon width
            icon_count = self.count_icons(self)

        icon_width = icon_count * 20
        if not self.startup_impact_label.isHidden():
            icon_width += (
                self.startup_impact_label.fontMetrics()
                .boundingRect(self.startup_impact_label.text())
                .width()
                + 6
            )
        if not self.translation_status_label.isHidden():
            icon_width += (
                self.translation_status_label.fontMetrics()
                .boundingRect(self.translation_status_label.text())
                .width()
                + 6
            )

        # If only 2 icons (On the left, eg. c#/xml/steam/local etc.) No need for padding.
        padding = 6 if icon_count > 2 else 0
        self.item_width = super().width()

        available_content_width = max(0, int(self.item_width - icon_width - padding))
        min_name_width = int(available_content_width * 0.45)
        max_tags_width = int(available_content_width * 0.35)

        tags_width = 0
        if (
            self.show_tags
            and not self.mod_tags_label.isHidden()
            and self.mod_tags_label.toolTip()
        ):
            tags_text = self.mod_tags_label.toolTip()
            tags_width_needed = (
                self.mod_tags_label.fontMetrics().boundingRect(tags_text).width() + 6
            )
            tags_width = min(max_tags_width, tags_width_needed)

            shortened_tags = self.mod_tags_label.fontMetrics().elidedText(
                tags_text,
                Qt.TextElideMode.ElideRight,
                tags_width,
            )
            self.mod_tags_label.setText(" " + shortened_tags)
            self.mod_tags_label.setMaximumWidth(tags_width)
        else:
            self.mod_tags_label.setText("")
            self.mod_tags_label.setMaximumWidth(0)
            tags_width = 0

        name_width = max(min_name_width, available_content_width - tags_width)
        text_width_needed = QRectF(
            self.font_metrics.boundingRect(self.list_item_name)
        ).width()

        if text_width_needed > name_width:
            shortened_text = self.font_metrics.elidedText(
                self.list_item_name,
                Qt.TextElideMode.ElideRight,
                name_width,
            )
            self.main_label.setText(str(shortened_text))
        else:
            self.main_label.setText(self.list_item_name)
        return super().resizeEvent(event)

    def repolish(self, item: CustomListWidgetItem) -> None:
        """
        Repolish the widget items
        """
        item_data = item.data(Qt.ItemDataRole.UserRole)
        error_tooltip = item_data["errors"]
        warning_tooltip = item_data["warnings"]

        self.set_tags_visible(
            bool(item_data.__dict__.get("show_tags", False)), item_data["mod_tags"]
        )
        # If an error exists we show an error icon with error tooltip
        # If a warning exists we show a warning icon with warning tooltip
        if error_tooltip:
            self.error_icon_label.setHidden(False)
            self.error_icon_label.setToolTip(error_tooltip)
        else:  # Hide the error icon if no error tool tip text
            self.error_icon_label.setHidden(True)
            self.error_icon_label.setToolTip("")
        if warning_tooltip:
            self._soft_warning = bool(item_data.__dict__.get("soft_warning", False))
            self.warning_icon_label.setHidden(False)
            self.warning_icon_label.setToolTip(warning_tooltip)
        else:  # Hide the warning icon if no warning tool tip text
            self.warning_icon_label.setHidden(True)
            self.warning_icon_label.setToolTip("")
        # New / In-save icon visibility depends on list type and user setting
        is_new = bool(item_data.__dict__.get("is_new", False))
        in_save = bool(item_data.__dict__.get("in_save", False))
        # Read list_type from persisted item metadata instead of Qt widget to satisfy static typing
        list_type = cast(str | None, item_data.__dict__.get("list_type"))
        # Respect setting toggle
        show_indicators = self.settings.show_save_comparison_indicators
        if not show_indicators:
            self.new_icon_label.setHidden(True)
            self.in_save_icon_label.setHidden(True)
        elif list_type == "Active":
            self.new_icon_label.setHidden(not is_new)
            self.in_save_icon_label.setHidden(True)
        elif list_type == "Inactive":
            self.new_icon_label.setHidden(True)
            self.in_save_icon_label.setHidden(not in_save)
        else:
            self.new_icon_label.setHidden(True)
            self.in_save_icon_label.setHidden(True)
        # Recently-updated icon visibility (both lists) depends on the setting
        is_recently_updated = bool(item_data.__dict__.get("is_recently_updated", False))
        if self.settings.mod_list_updated_indicator and is_recently_updated:
            updated_timestamp = getattr(item_data, "updated_timestamp", None)
            if updated_timestamp:
                self.updated_icon_label.setToolTip(
                    self.tr(
                        "Updated {time_ago}. Click to open the Workshop changelog."
                    ).format(time_ago=get_relative_time(updated_timestamp))
                )
            else:
                self.updated_icon_label.setToolTip(self.tr("Recently updated"))
            self.updated_icon_label.setHidden(False)
        else:
            self.updated_icon_label.setHidden(True)
            self.updated_icon_label.setToolTip("")
        # Startup impact label (both lists) depends on the setting
        startup_impact_was_hidden = self.startup_impact_label.isHidden()
        startup_impact_old_text = self.startup_impact_label.text()
        startup_impact_s = item_data.__dict__.get("startup_impact_s")
        if self.settings.mod_list_startup_impact and startup_impact_s is not None:
            self.startup_impact_label.setText(format_impact(startup_impact_s))
            if startup_impact_s >= IMPACT_HIGH_THRESHOLD_S:
                self.startup_impact_label.setStyleSheet(
                    shown_stylesheet("color: #d9534f;")
                )
            elif startup_impact_s >= IMPACT_WARN_THRESHOLD_S:
                self.startup_impact_label.setStyleSheet(
                    shown_stylesheet("color: #f0ad4e;")
                )
            else:
                self.startup_impact_label.setStyleSheet(
                    shown_stylesheet("color: #5cb85c;")
                )
            self.startup_impact_label.setToolTip(
                item_data.__dict__.get("startup_impact_tooltip", "")
            )
            self.startup_impact_label.setHidden(False)
        else:
            self.startup_impact_label.setHidden(True)
            self.startup_impact_label.setText("")
            self.startup_impact_label.setToolTip("")
        # Text labels are not part of count_icons, so a change here must
        # trigger the name eliding recalculation explicitly
        if (
            self.startup_impact_label.isHidden() != startup_impact_was_hidden
            or self.startup_impact_label.text() != startup_impact_old_text
        ):
            self._resize_text_after_icon_toggle()
        # Recalculate the widget label's styling based on item data
        widget_object_name = self.main_label.objectName()
        if item_data["mod_color"] is not None:
            self.handle_mod_color_change(item)
            new_widget_object_name = "ListItemLabelCustomColor"
        elif item_data["filtered"]:
            new_widget_object_name = "ListItemLabelFiltered"
            self.handle_mod_color_reset()
        elif error_tooltip or warning_tooltip:
            soft_warning = bool(item_data.__dict__.get("soft_warning", False))
            if soft_warning and not error_tooltip:
                new_widget_object_name = "ListItemLabelSoftWarning"
            else:
                new_widget_object_name = "ListItemLabelInvalid"
            self.handle_mod_color_reset()
        else:
            new_widget_object_name = "ListItemLabel"
            self.handle_mod_color_reset()
        if widget_object_name != new_widget_object_name:
            logger.debug("Repolishing: " + new_widget_object_name)
            self.main_label.setObjectName(new_widget_object_name)
            self.main_label.style().unpolish(self.main_label)
            self.main_label.style().polish(self.main_label)

        self.show_symbol(getattr(item_data, "mod_symbol", None))
        self.refresh_indicator_icons()
        new_icon_count = self.count_icons(self)
        if new_icon_count != self._last_icon_count:
            self._resize_text_after_icon_toggle(icon_count=new_icon_count)
            self._last_icon_count = new_icon_count

    def show_mod_color(
        self,
        color: QColor | None,
        has_symbol: bool = False,
        stylesheet: str | None = None,
    ) -> None:
        """Record the mod's color and paint it on the row, unless the
        settings keep a color off the row. `stylesheet` paints what the
        plain text and background forms cannot, such as a gradient."""
        self.mod_color = color
        if color is None or not mod_marks.color_stays_on_the_row(
            self.settings, has_symbol
        ):
            # A color was painted with a stylesheet, so it is cleared the
            # same way
            self.setStyleSheet("")
            return
        if stylesheet is None:
            name = shown_color(color).name()
            if self.settings.color_background_instead_of_text_toggle:
                stylesheet = f"background: {name};"
            else:
                stylesheet = f"color: {name};"
        else:
            # A stylesheet built elsewhere, such as a gradient, carries
            # stored colors too, so it is corrected as well
            stylesheet = shown_stylesheet(stylesheet)
        self.setStyleSheet(stylesheet)

    def handle_mod_color_change(
        self, item: CustomListWidgetItem | None = None, init: bool = False
    ) -> None:
        """
        Handle mod color change (Background or Text) for *ModListItemInner*.

        :param item: CustomListWidgetItem, instance of CustomListWidgetItem.

        :param init: bool, if running inside __init__ method, uses class attribute.

        """
        if init:
            self.show_mod_color(self.mod_color)
        elif item is not None:
            item_data = item.data(Qt.ItemDataRole.UserRole)
            has_symbol = bool(getattr(item_data, "mod_symbol", None))
            color = item_data["mod_color"]
            if mod_marks.color_moves_to_the_symbol(self.settings, has_symbol):
                # A gradient carries no color for a symbol; the plain
                # color stored beside it is the one that moves
                color = getattr(item_data, "mod_color_plain", None) or color
            self.show_mod_color(color, has_symbol=has_symbol)

    def handle_mod_color_reset(self) -> None:
        """
        Reset mod color to default (Background or Text) for *ModListItemInner*.
        """
        self.show_mod_color(None)

    def show_symbol(self, symbol: str | None) -> None:
        """Show the mod's symbol before its name, in the color of the
        name or, with Colored Symbols, in the mod's own color. Hide it
        when the mod carries none or the Sorting Method hides symbols."""
        self._symbol = symbol or None
        if not symbol or not mod_marks.symbols_are_shown(self.settings):
            self.symbol_label.setHidden(True)
            return
        icon = symbol_icon(symbol, self._symbol_color(), 20)
        if icon is None:
            self.symbol_label.setHidden(True)
            return
        self.symbol_label.setPixmap(icon.pixmap(QSize(20, 20)))
        self.symbol_label.setToolTip(symbol_label(symbol or ""))
        self.symbol_label.setHidden(False)

    def _symbol_color(self) -> QColor:
        """The color the row's symbol is drawn in: the mod's own color
        where it colors the name or has moved onto the symbol, else the
        color of the name."""
        color = self.mod_color
        has_symbol = self._symbol is not None
        # A gradient paints a background and no color of its own, so a
        # symbol never takes its color from one
        if (
            color is not None
            and color.alpha() > 0
            and (
                mod_marks.color_moves_to_the_symbol(self.settings, has_symbol)
                or (
                    mod_marks.color_stays_on_the_row(self.settings, has_symbol)
                    and not self.settings.color_background_instead_of_text_toggle
                )
            )
        ):
            return shown_color(QColor(color))
        self.main_label.ensurePolished()
        return self.main_label.palette().color(QPalette.ColorRole.WindowText)

    def update_tags_label(self, tags: list[str] | None = None) -> None:
        if tags is None:
            tags = auxdb_get_mod_tags(self.settings, self.path)

        if not self.show_tags or not tags:
            self.mod_tags_label.setText("")
            self.mod_tags_label.setToolTip(", ".join(tags) if tags else "")
            self.mod_tags_label.setHidden(True)
            return

        full_tags_text = " ".join(f"[{tag}]" for tag in tags)
        self.mod_tags_label.setToolTip(full_tags_text)
        self.mod_tags_label.setHidden(False)

        # The actual text is calculated in resizeEvent, where widget width is known.
        self.mod_tags_label.setText(full_tags_text)

    def set_tags_visible(self, visible: bool, tags: list[str] | None = None) -> None:
        self.show_tags = visible
        self.update_tags_label(tags)
        self._resize_text_after_icon_toggle()


class TagEditDialog(QDialog):
    def __init__(
        self,
        settings: Settings,
        title: str,
        existing_selected_tags: set[str] | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.settings = settings
        self.existing_selected_tags = existing_selected_tags or set()

        self.setObjectName("TagEditDialog")
        self.setWindowTitle(title)
        self.setMinimumWidth(420)
        self.setMinimumHeight(360)

        self.dialog_layout = QVBoxLayout()

        self.info_label = QLabel(
            self.tr("Select existing tags and/or enter new tags separated by commas:")
        )
        self.info_label.setObjectName("TagEditDialogLabel")
        self.info_label.setWordWrap(True)
        self.dialog_layout.addWidget(self.info_label)

        self.tags_text_input = QLineEdit()
        self.tags_text_input.setObjectName("TagEditDialogInput")
        self.tags_text_input.setPlaceholderText(self.tr("new-tag, qol, framework"))
        self.tags_text_input.textChanged.connect(self.filter_tags_list)
        self.tags_text_input.returnPressed.connect(self.upsert_typed_tag)
        self.tags_text_input.installEventFilter(self)
        self.dialog_layout.addWidget(self.tags_text_input)

        self.tags_list = QListWidget(sortingEnabled=True)
        self.tags_list.setObjectName("TagEditDialogList")
        self.tags_list.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        self.tags_list.installEventFilter(self)
        self.dialog_layout.addWidget(self.tags_list)

        self.buttons_layout = QHBoxLayout()

        self.select_all_button = QPushButton(self.tr("Select all"))
        self.select_all_button.setObjectName("TagEditDialogButton")
        self.select_none_button = QPushButton(self.tr("Select none"))
        self.select_none_button.setObjectName("TagEditDialogButton")
        self.ok_button = QPushButton(self.tr("OK"))
        self.ok_button.setObjectName("TagEditDialogButton")
        self.cancel_button = QPushButton(self.tr("Cancel"))
        self.cancel_button.setObjectName("TagEditDialogButton")

        self.select_all_button.clicked.connect(self.select_all)
        self.select_none_button.clicked.connect(self.select_none)
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

        self.buttons_layout.addWidget(self.select_all_button)
        self.buttons_layout.addWidget(self.select_none_button)
        self.buttons_layout.addStretch()
        self.buttons_layout.addWidget(self.ok_button)
        self.buttons_layout.addWidget(self.cancel_button)

        self.dialog_layout.addLayout(self.buttons_layout)
        self.setLayout(self.dialog_layout)

        self.populate_tags()

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        if event.type() == QEvent.Type.KeyPress:
            key = cast(QKeyEvent, event).key()
            if obj is self.tags_text_input and (
                key in [Qt.Key.Key_Down, Qt.Key.Key_Tab]
            ):
                self.tags_list.setFocus(Qt.FocusReason.ShortcutFocusReason)
                return True
            if (
                obj is self.tags_list
                and key == Qt.Key.Key_Up
                and self.tags_list.currentRow() == 0
            ):
                self.tags_text_input.setFocus(Qt.FocusReason.ShortcutFocusReason)
                return True
        return super().eventFilter(obj, event)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.keyCombination() in [
            QKeyCombination(Qt.KeyboardModifier.AltModifier, Qt.Key.Key_Enter),
            QKeyCombination(Qt.KeyboardModifier.AltModifier, Qt.Key.Key_Return),
        ]:
            # On Alt-Enter or Alt-Return key press, accept the current changes.
            self.accept()
            return

        if self.tags_text_input.hasFocus() and event.key() in [
            Qt.Key.Key_Return,
            Qt.Key.Key_Enter,
        ]:
            # On Enter or Return key press while focused on the tag text input field, upsert the current tag in the text
            #  input field.
            self.upsert_typed_tag()
            return
        if self.tags_list.hasFocus() and event.key() in [
            Qt.Key.Key_Return,
            Qt.Key.Key_Enter,
        ]:
            # On Enter or Return key press while focused on the tags list, toggle the selection of the current item.
            self.toggle_tag_item_selection(self.tags_list.currentItem())
            return

        super().keyPressEvent(event)

    def toggle_tag_item_selection(self, tag_item: QListWidgetItem) -> None:
        """
        Toggle the selection of the current tag item in the tags list.

        :param tag_item: Tag item to toggle the selection for.
        """
        tag_item.setSelected(not tag_item.isSelected())

    def upsert_typed_tag(self) -> None:
        """
        Upsert the current tag in the tag input (triggered by the Enter key or typing comma).

        If the typed tag exactly matches an existing tag, it is selected.
        Otherwise, a new pre-selected tag item is added to the list.
        The input field is then cleared so the user can type the next tag.
        """
        for tag in self.tags_text_input.text().split(","):
            tag = tag.strip().lower()
            if not tag:
                continue

            matched_items = self.tags_list.findItems(tag, Qt.MatchFlag.MatchExactly)
            if matched_items:
                assert len(matched_items) == 1, (
                    "Expected exactly one matched item matching exactly the typed tag"
                )
                self.toggle_tag_item_selection(matched_items[0])
            else:
                item_new = QListWidgetItem(tag)
                self.tags_list.addItem(item_new)
                item_new.setSelected(True)

        self.tags_text_input.clear()

    def filter_tags_list(self) -> None:
        """
        Filter the tag list to only items containing the current typed text as a substring.

        Adds a new tag when the user types a comma.
        """
        typed_text = self.tags_text_input.text().strip()
        if typed_text.endswith(","):
            self.upsert_typed_tag()
            return

        typed_tags = [
            tag.strip().lower() for tag in typed_text.split(",") if tag.strip()
        ]

        if not typed_tags:
            for index in range(self.tags_list.count()):
                self.tags_list.item(index).setHidden(False)
            return

        for index in range(self.tags_list.count()):
            item = self.tags_list.item(index)
            item.setHidden(
                not any(
                    typed_tag in item.text().strip().lower() for typed_tag in typed_tags
                )
            )

    def populate_tags(self) -> None:
        try:
            tags = auxdb_get_all_tags(self.settings)
        except Exception as e:
            logger.debug(f"Unable to load existing tags: {e}")
            tags = []

        self.tags_list.addItems(tags)
        for index in range(self.tags_list.count()):
            item = self.tags_list.item(index)
            item.setSelected(item.text().strip().lower() in self.existing_selected_tags)

    def select_all(self) -> None:
        for index in range(self.tags_list.count()):
            self.tags_list.item(index).setSelected(True)

    def select_none(self) -> None:
        for index in range(self.tags_list.count()):
            self.tags_list.item(index).setSelected(False)

    def selected_tags(self) -> list[str]:
        selected = set()

        for index in range(self.tags_list.count()):
            item = self.tags_list.item(index)
            if item.isSelected():
                selected.add(item.text().strip().lower())

        return sorted(selected)


class ModListIcons:
    _data_path: Path = AppInfo().theme_data_folder / "default-icons"
    _ludeon_icon_path: str = str(_data_path / "ludeon_icon.png")
    _local_icon_path: str = str(_data_path / "local_icon.png")
    _steam_icon_path: str = str(_data_path / "steam_icon.png")
    _csharp_icon_path: str = str(_data_path / "csharp.png")
    _xml_icon_path: str = str(_data_path / "xml.png")
    _git_icon_path: str = str(_data_path / "git.png")
    _steamcmd_icon_path: str = str(_data_path / "steamcmd_icon.png")
    _warning_icon_path: str = str(_data_path / "warning.png")
    _error_icon_path: str = str(_data_path / "error.png")
    _new_icon_path: str = str(_data_path / "new.png")
    _updated_icon_path: str = str(_data_path / "updated.png")
    _clear_icon_path: str = str(_data_path / "clear.png")

    _ludeon_icon: QIcon | None = None
    _local_icon: QIcon | None = None
    _steam_icon: QIcon | None = None
    _csharp_icon: QIcon | None = None
    _xml_icon: QIcon | None = None
    _git_icon: QIcon | None = None
    _steamcmd_icon: QIcon | None = None
    _warning_icon: QIcon | None = None
    _soft_warning_icon: QIcon | None = None
    # Scales the warning icon's luminance so soft warnings read as muted
    _soft_warning_brightness: float = 0.6
    _error_icon: QIcon | None = None
    _new_icon: QIcon | None = None
    _updated_icon: QIcon | None = None
    _clear_icon: QIcon | None = None

    @classmethod
    def ludeon_icon(cls) -> QIcon:
        if cls._ludeon_icon is None:
            cls._ludeon_icon = QIcon(cls._ludeon_icon_path)
        return cls._ludeon_icon

    @classmethod
    def local_icon(cls) -> QIcon:
        if cls._local_icon is None:
            cls._local_icon = QIcon(cls._local_icon_path)
        return cls._local_icon

    @classmethod
    def steam_icon(cls) -> QIcon:
        if cls._steam_icon is None:
            cls._steam_icon = QIcon(cls._steam_icon_path)
        return cls._steam_icon

    @classmethod
    def csharp_icon(cls) -> QIcon:
        if cls._csharp_icon is None:
            cls._csharp_icon = QIcon(cls._csharp_icon_path)
        return cls._csharp_icon

    @classmethod
    def xml_icon(cls) -> QIcon:
        if cls._xml_icon is None:
            cls._xml_icon = QIcon(cls._xml_icon_path)
        return cls._xml_icon

    @classmethod
    def git_icon(cls) -> QIcon:
        if cls._git_icon is None:
            cls._git_icon = QIcon(cls._git_icon_path)
        return cls._git_icon

    @classmethod
    def steamcmd_icon(cls) -> QIcon:
        if cls._steamcmd_icon is None:
            cls._steamcmd_icon = QIcon(cls._steamcmd_icon_path)
        return cls._steamcmd_icon

    @classmethod
    def warning_icon(cls) -> QIcon:
        if cls._warning_icon is None:
            cls._warning_icon = QIcon(cls._warning_icon_path)
        return cls._warning_icon

    @classmethod
    def soft_warning_icon(cls) -> QIcon:
        """Muted grayscale variant of the warning icon, keeping its transparency."""
        if cls._soft_warning_icon is None:
            image = (
                cls.warning_icon()
                .pixmap(QSize(20, 20))
                .toImage()
                .convertToFormat(QImage.Format.Format_ARGB32)
            )
            for y in range(image.height()):
                for x in range(image.width()):
                    color = image.pixelColor(x, y)
                    if color.alpha() == 0:
                        continue
                    luma = (
                        0.299 * color.red()
                        + 0.587 * color.green()
                        + 0.114 * color.blue()
                    )
                    shade = int(luma * cls._soft_warning_brightness)
                    image.setPixelColor(
                        x, y, QColor(shade, shade, shade, color.alpha())
                    )
            cls._soft_warning_icon = QIcon(QPixmap.fromImage(image))
        return cls._soft_warning_icon

    @classmethod
    def error_icon(cls) -> QIcon:
        if cls._error_icon is None:
            cls._error_icon = QIcon(cls._error_icon_path)
        return cls._error_icon

    @classmethod
    def new_icon(cls) -> QIcon:
        if cls._new_icon is None:
            # Reuse an existing icon if new.png is not present
            cls._new_icon = (
                QIcon(cls._new_icon_path)
                if Path(cls._new_icon_path).exists()
                else QIcon(str(cls._data_path / "AppIcon_b.png"))
            )
        return cls._new_icon

    @classmethod
    def updated_icon(cls) -> QIcon:
        if cls._updated_icon is None:
            # Reuse an existing icon if updated.png is not present
            cls._updated_icon = (
                QIcon(cls._updated_icon_path)
                if Path(cls._updated_icon_path).exists()
                else QIcon(str(cls._data_path / "AppIcon_b.png"))
            )
        return cls._updated_icon

    @classmethod
    def clear_icon(cls) -> QIcon:
        if cls._clear_icon is None:
            cls._clear_icon = (
                QIcon(cls._clear_icon_path)
                if Path(cls._clear_icon_path).exists()
                else QIcon(str(cls._data_path / "AppIcon_b.png"))
            )
        return cls._clear_icon


# Every status icon at the size a row shows it, corrected and scaled once
_INDICATORS: dict[int, QPixmap] = {}


def _indicator_pixmap(icon: QIcon) -> QPixmap:
    """A status icon at the size a row shows it, its colors corrected for
    the color vision deficiency in effect."""
    shown = shown_icon(icon)
    pixmap = _INDICATORS.get(shown.cacheKey())
    if pixmap is None:
        pixmap = shown.pixmap(QSize(20, 20))
        _INDICATORS[shown.cacheKey()] = pixmap
    return pixmap


class ModListMimeData(QMimeData):
    """Drag payload holding the dragged items' UserRole data as Python objects.

    PySide6 6.12 no longer serializes Python objects through Qt's QDataStream
    item encoding, so a cross-list drop would otherwise arrive without data.
    """

    def __init__(self, item_data: list[Any]) -> None:
        super().__init__()
        self.item_data = item_data


class ModListWidget(QListWidget):
    """
    Subclass for QListWidget. Used to store lists for
    active and inactive mods. Mods can be rearranged within
    their own lists or moved from one list to another.
    """

    SORT_TEXT_TO_KEY_MAP = {  # noqa: RUF012
        "Name": ModsPanelSortKey.MODNAME,
        "Author": ModsPanelSortKey.AUTHOR,
        "Modified Time": ModsPanelSortKey.FILESYSTEM_MODIFIED_TIME,
        "Folder Size": ModsPanelSortKey.FOLDER_SIZE,
        "Version": ModsPanelSortKey.VERSION,
        "PackageId": ModsPanelSortKey.PACKAGEID,
        "Color": ModsPanelSortKey.MOD_COLOR,
        "Tags": ModsPanelSortKey.MOD_TAGS,
        "Workshop Updated": ModsPanelSortKey.MOD_UPDATED,
    }

    # jscpd:ignore-start
    @staticmethod
    def _text_to_sort_key(text: str) -> ModsPanelSortKey:
        return ModListWidget.SORT_TEXT_TO_KEY_MAP.get(text, ModsPanelSortKey.MODNAME)

    edit_rules_signal = Signal(bool, str, str)
    item_added_signal = Signal(str)
    key_press_signal = Signal(str)
    list_update_signal = Signal(str)
    mod_info_signal = Signal(str, CustomListWidgetItem)
    recalculate_warnings_signal = Signal()
    refresh_signal = Signal()
    # jscpd:ignore-end
    tags_changed_signal = Signal()
    update_git_mods_signal = Signal(list)
    steamdb_blacklist_signal = Signal(list)

    def __init__(
        self,
        list_type: str,
        settings: Settings,
        metadata_controller: MetadataController,
    ) -> None:
        """
        Initialize the ListWidget with a dict of mods.
        Keys are the package ids and values are a dict of
        mod attributes. See tags:
        https://rimworldwiki.com/wiki/About.xml
        """
        logger.debug("Initializing ModListWidget")

        # Cache list_type for later use
        self.list_type = list_type

        # Cache MetadataController instance
        self.metadata_controller = metadata_controller

        self.settings = settings

        super().__init__()

        # Track when a custom widget (ModListItemInner) is selected/not selected
        self.selectionModel().selectionChanged.connect(self.on_selection_changed)

        # Allow for dragging and dropping between lists
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DragDrop)

        # Allow for selecting and moving multiple items
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)

        # When an item is clicked, display the mod information
        self.currentItemChanged.connect(self.mod_changed_to)
        self.itemClicked.connect(self.mod_clicked)

        # When an item is double clicked, move it to the opposite list
        self.itemDoubleClicked.connect(self.mod_double_clicked)

        # Add an eventFilter for per mod_list_item context menu
        self.installEventFilter(self)

        # Disable horizontal scroll bar
        self.horizontalScrollBar().setEnabled(False)
        self.horizontalScrollBar().setVisible(False)

        # Optimizes performance
        # self.setUniformItemSizes(True)

        # Slot to handle item widgets when itemChanged()
        self.itemChanged.connect(self.handle_item_data_changed)

        # Allow inserting custom list items
        self.model().rowsInserted.connect(
            self.handle_rows_inserted, Qt.ConnectionType.QueuedConnection
        )

        # Handle removing items to update count
        self.model().rowsAboutToBeRemoved.connect(
            self.handle_rows_removed, Qt.ConnectionType.QueuedConnection
        )

        # Lazy load ModListItemInner
        self.verticalScrollBar().valueChanged.connect(self.check_widgets_visible)

        # This set is used to keep track of mods that have been loaded
        # into widgets. Used for an optimization strategy for `handle_rows_inserted`
        self.paths: list[str] = []
        self.ignore_warning_list: list[str] = []
        # Cache of latest save package ids to check new mods
        self._latest_save_package_ids: set[str] | None = None

        # Translation status
        self.show_translation_status: bool = False
        self.translation_lookup: set[str] = set()

        # User tags display state. This must survive list rebuilds/sorting.
        self.show_tags: bool = False

        self.deletion_sub_menu = ModDeletionMenu(
            self.settings,
            self._get_selected_metadata,
            metadata_controller=self.metadata_controller,
            remove_from_uuids=self.paths,
        )  # TODO: should we enable items conditionally? For now use all
        logger.debug("Finished ModListWidget initialization")

    @staticmethod
    def _mod_to_context_dict(mod: ListedMod) -> dict[str, Any]:
        """
        Build a legacy-style dict from a ListedMod for context menu code.

        This is a bridge to avoid rewriting hundreds of lines of context menu
        dict-access patterns during the MetadataController migration.
        """
        pfid = mod.published_file_id
        d: dict[str, Any] = {
            "name": mod.name,
            "path": str(mod.mod_path) if mod.mod_path is not None else "",
            "folder": mod.mod_folder or "",
            "publishedfileid": pfid,
            "steamcmd": mod.mod_type == ModType.STEAM_CMD,
            "git_repo": mod.mod_type == ModType.GIT,
        }
        # Map mod_type to legacy data_source
        _type_to_source = {
            ModType.LUDEON: "expansion",
            ModType.STEAM_WORKSHOP: "workshop",
            ModType.LOCAL: "local",
            ModType.GIT: "local",
            ModType.STEAM_CMD: "local",
            ModType.UNKNOWN: "local",
        }
        d["data_source"] = _type_to_source.get(mod.mod_type, "local")
        # AboutXmlMod-specific fields
        if isinstance(mod, AboutXmlMod):
            d["packageid"] = str(mod.package_id)
            d["url"] = mod.url or ""
        else:
            d["packageid"] = ""
            d["url"] = ""
        # Derived Steam URLs
        if pfid:
            d["steam_url"] = (
                f"https://steamcommunity.com/sharedfiles/filedetails/?id={pfid}"
            )
            d["steam_uri"] = f"steam://url/CommunityFilePage/{pfid}"
        else:
            d["steam_url"] = ""
            d["steam_uri"] = ""
        return d

    def on_selection_changed(
        self, selected: QItemSelection, deselected: QItemSelection
    ) -> None:
        """
        Used to indicate when the custom widget is selected/not selected.
        """
        for index in selected.indexes():
            item = self.item(index.row())
            widget = self.itemWidget(item)
            if widget and (set_selected := getattr(widget, "set_selected", None)):
                set_selected(True)

        for index in deselected.indexes():
            item = self.item(index.row())
            widget = self.itemWidget(item)
            if widget and (set_selected := getattr(widget, "set_selected", None)):
                set_selected(False)

    def item(self, row: int) -> CustomListWidgetItem:
        """
        Return the currently selected item.

        It should always be a CustomListWidgetItem.*
        """
        widget = super().item(row)
        # This fixes mypy linter errors
        # * The only scenario of where the item is QListWidgetItem is in dropEvent, where it's dropped from one list to another.
        # * This is handled in dropEvent directly and it converts this item to CustomListWidgetItem.
        return cast(CustomListWidgetItem, widget)

    def dropEvent(self, event: QDropEvent) -> None:
        super().dropEvent(event)
        source_widget = event.source()
        drop_action = event.dropAction()
        # Only manipulate paths for within-list reorder (same source and dest).
        # For cross-list drops, handle_rows_inserted (queued) handles path
        # insertion exclusively — doing it here too creates duplicates that
        # break the count guard in handle_rows_inserted.
        if drop_action == Qt.DropAction.MoveAction and source_widget == self:
            new_indexes = [index.row() for index in self.selectedIndexes()]
            paths = [
                item.data(Qt.ItemDataRole.UserRole)["path"]
                for item in self.selectedItems()
            ]
            for idx, path in zip(new_indexes, paths):
                if path in self.paths:
                    self.paths.remove(path)
                self.paths.insert(idx, path)
        # Re-apply divider collapse states after reorder
        self.apply_collapse_states()
        logger.debug(
            f"Emitting {self.list_type} list update signal after rows dropped [{self.count()}]"
        )
        # Emit signal for within-list drops. Cross-list drops will emit
        # from handle_rows_inserted once the queued insertion completes.
        if source_widget == self:
            self.list_update_signal.emit("drop")

    def mimeData(self, items: Sequence[QListWidgetItem]) -> QMimeData:
        base = super().mimeData(items)
        mime = ModListMimeData([item.data(Qt.ItemDataRole.UserRole) for item in items])
        # Keep Qt's encoded format so the model still accepts the drop.
        for mime_format in base.formats():
            mime.setData(mime_format, base.data(mime_format))
        return mime

    def dropMimeData(self, index: int, data: QMimeData, action: Qt.DropAction) -> bool:
        if not isinstance(data, ModListMimeData):
            return super().dropMimeData(index, data, action)
        for offset, item_data in enumerate(data.item_data):
            if action == Qt.DropAction.CopyAction:
                # The source keeps its item; don't share mutable metadata.
                item_data = deepcopy(item_data)
            item = CustomListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, item_data, avoid_emit=True)
            self.insertItem(index + offset, item)
        return True

    def _get_selected_metadata(self) -> list[dict[str, Any]]:
        selected_items = self.selectedItems()
        metadata: list[dict[str, Any]] = []
        for source_item in selected_items:
            if type(source_item) is CustomListWidgetItem:
                item_data = source_item.data(Qt.ItemDataRole.UserRole)
                if getattr(item_data, "is_divider", False):
                    continue
                mod = self.metadata_controller.get_mod(item_data["path"])
                if mod is not None:
                    metadata.append(self._mod_to_context_dict(mod))
        return metadata

    def _calculate_translation_similarity(
        self, mod_name: str, trans_name: str
    ) -> float:
        """
        Calculate similarity score between original mod name and translation mod name.

        Uses multiple heuristics:
        1. Direct substring matching (original mod name in translation)
        2. Sequence matching ratio (difflib)
        3. Keyword matching (translation keywords presence)

        :param mod_name: Original mod name
        :param trans_name: Translation mod name
        :return: Similarity score between 0.0 and 1.0
        """
        if not mod_name or not trans_name:
            return 0.0

        # Normalize names for comparison
        mod_lower = mod_name.lower().strip()
        trans_lower = trans_name.lower().strip()

        # Check for common translation keywords
        translation_keywords = [
            "translation",
            "translate",
            "中文",
            "chinese",
            "简体",
            "繁體",
            "한국어",
            "korean",
            "日本語",
            "japanese",
            "русский",
            "russian",
            "français",
            "french",
            "deutsch",
            "german",
            "español",
            "spanish",
            "português",
            "portuguese",
            "italiano",
            "italian",
            "polski",
            "polish",
            "türkçe",
            "turkish",
            "中文翻译",
            "汉化",
            "翻译",
        ]

        has_translation_keyword = any(
            keyword in trans_lower for keyword in translation_keywords
        )

        # Bonus if translation keywords are present
        keyword_bonus = 0.2 if has_translation_keyword else 0.0

        # Check if original mod name is a substring of translation name
        if mod_lower in trans_lower:
            substring_score = 0.8
        else:
            # Try removing common prefixes/suffixes and check again
            cleaned_mod = (
                mod_lower.replace("[", "")
                .replace("]", "")
                .replace("(", "")
                .replace(")", "")
                .strip()
            )
            cleaned_trans = (
                trans_lower.replace("[", "")
                .replace("]", "")
                .replace("(", "")
                .replace(")", "")
                .strip()
            )

            if cleaned_mod in cleaned_trans:
                substring_score = 0.7
            else:
                # Use sequence matcher for partial matching
                substring_score = (
                    SequenceMatcher(None, mod_lower, trans_lower).ratio() * 0.6
                )

        # Combine scores
        final_score = min(1.0, substring_score + keyword_bonus)

        return final_score

    def _find_and_open_translations(
        self, package_id: str, mod_metadata: dict[str, Any]
    ) -> None:
        """
        Find and open translation mods for the specified mod.

        Searches the Steam Workshop metadata database for mods that:
        1. Depend on the target mod OR have the target mod in their loadAfter
        2. Have a "Translation" tag
        3. Match the same game version tag (e.g., "1.6")
        4. Have sufficient name similarity to the original mod

        Opens found translation mods in the browser.

        :param package_id: The packageId of the mod to find translations for
        :param mod_metadata: The metadata of the mod
        """
        steam_db = self.metadata_controller.steam_db
        steam_db_database = steam_db.database if steam_db else {}
        if not steam_db_database:
            logger.warning("Steam Workshop metadata database is not loaded")
            show_warning(
                title=self.tr("Database not available"),
                text=self.tr(
                    "Steam Workshop metadata database is not loaded. "
                    "Please build the database first using the Database Builder."
                ),
            )
            return

        # Get the mod's version tags from Steam metadata
        mod_pfid = mod_metadata.get("publishedfileid")
        current_pfid = mod_pfid  # Store for dependency checking
        mod_version_tags = set()

        if mod_pfid and mod_pfid in steam_db_database:
            steam_entry = steam_db_database[mod_pfid]
            for tag_item in steam_entry.tags:
                tag = tag_item.get("tag", "")
                # Version tags are typically like "1.6", "1.5", etc.
                if tag and tag.replace(".", "").isdigit():
                    mod_version_tags.add(tag)

        logger.info(
            f"Searching for translations of mod with packageId: {package_id}, version tags: {mod_version_tags}"
        )

        # Search for translation mods
        translation_mods = []

        # Optimized: iterate through Steam metadata only once and extract all needed data
        for pfid, steam_mod_data in steam_db_database.items():
            if not steam_mod_data.tags:
                continue

            # Build tag set once for faster lookups - O(n) instead of O(n*m)
            tag_set = {
                tag_item.get("tag", "").lower() for tag_item in steam_mod_data.tags
            }

            # Fast check: must have "translation" tag
            if "translation" not in tag_set:
                continue

            # Extract version tags in a single pass
            translation_version_tags = set()
            for tag_item in steam_mod_data.tags:
                tag = tag_item.get("tag", "")
                # Cache the string processing result
                if tag and tag.replace(".", "").isdigit():
                    translation_version_tags.add(tag)

            # Check if version tags match (if we have version tags)
            if mod_version_tags and translation_version_tags:  # noqa: SIM102
                if not mod_version_tags.intersection(translation_version_tags):
                    continue

            # Check if this mod has the target mod as a dependency
            # Fast check with 'in' operator on dict instead of .get()
            if current_pfid not in steam_mod_data.dependencies:
                continue

            # Calculate name similarity to filter out false positives
            trans_name = steam_mod_data.steamName
            mod_name = mod_metadata.get("name", "")

            # Calculate similarity score
            similarity = self._calculate_translation_similarity(mod_name, trans_name)

            # Only build the result dict if all checks pass
            translation_mods.append(
                {
                    "pfid": pfid,
                    "name": trans_name or f"Unknown ({pfid})",
                    "url": steam_mod_data.url
                    or f"https://steamcommunity.com/sharedfiles/filedetails/?id={pfid}",
                    "similarity": similarity,
                }
            )

        if not translation_mods:
            logger.info(f"No translations found for mod: {package_id}")
            show_warning(
                title=self.tr("No translations found"),
                text=self.tr(
                    "No translation mods were found for this mod in the Steam Workshop database."
                ),
            )
            return

        # Sort by similarity score (highest first) to show most relevant translations first
        translation_mods.sort(key=lambda x: cast(float, x["similarity"]), reverse=True)

        # Filter out translations with very low similarity (likely false positives)
        # Keep at least one result even if similarity is low
        SIMILARITY_THRESHOLD = 0.3
        filtered_mods = [
            m
            for m in translation_mods
            if cast(float, m["similarity"]) >= SIMILARITY_THRESHOLD
        ]
        if not filtered_mods and translation_mods:
            # If all mods filtered out, keep the best match
            filtered_mods = [translation_mods[0]]
        translation_mods = filtered_mods

        # Log found translations
        logger.info(
            f"Found {len(translation_mods)} translation(s) for {package_id} "
            f"(filtered by similarity >= {SIMILARITY_THRESHOLD})"
        )

        # If only one translation, open it directly
        if len(translation_mods) == 1:
            trans_mod = translation_mods[0]
            logger.info(
                f"Opening translation: {trans_mod['name']} - {trans_mod['url']}"
            )
            open_url_browser(cast(str, trans_mod["url"]))
            return

        # If multiple translations, let user choose
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr("Select Translation"))
        dialog.setMinimumWidth(600)
        dialog.setMinimumHeight(400)

        layout = QVBoxLayout()

        # Add label
        label = QLabel(
            self.tr("Found {count} translation(s). Select one to open:").format(
                count=len(translation_mods)
            )
        )
        layout.addWidget(label)

        # Add list widget
        list_widget = QListWidget()
        list_widget.setSelectionMode(QListWidget.SelectionMode.SingleSelection)

        for trans_mod in translation_mods:
            item = QListWidgetItem(cast(str, trans_mod["name"]))
            item.setData(Qt.ItemDataRole.UserRole, trans_mod["url"])
            list_widget.addItem(item)

        # Select first item by default
        list_widget.setCurrentRow(0)

        # Enable double-click to open
        def on_double_click(item: QListWidgetItem) -> None:
            url = item.data(Qt.ItemDataRole.UserRole)
            logger.info(f"Opening translation: {item.text()} - {url}")
            open_url_browser(url)
            dialog.accept()

        list_widget.itemDoubleClicked.connect(on_double_click)
        layout.addWidget(list_widget)

        # Add buttons
        button_layout = QHBoxLayout()
        open_button = QPushButton(self.tr("Open"))
        cancel_button = QPushButton(self.tr("Cancel"))

        def on_open() -> None:
            current_item = list_widget.currentItem()
            if current_item:
                url = current_item.data(Qt.ItemDataRole.UserRole)
                logger.info(f"Opening translation: {current_item.text()} - {url}")
                open_url_browser(url)
                dialog.accept()

        open_button.clicked.connect(on_open)
        cancel_button.clicked.connect(dialog.reject)

        button_layout.addStretch()
        button_layout.addWidget(open_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)

        dialog.setLayout(layout)
        dialog.exec()

    def eventFilter(self, object: QObject, event: QEvent) -> bool:
        """
        https://doc.qt.io/qtforpython/overviews/eventsandfilters.html

        Takes source object and filters an event at the ListWidget level, executes
        an action based on a per-mod_list_item contextMenu

        :param object: the source object returned from the event
        :param event: the QEvent type
        """
        if event.type() == QEvent.Type.ContextMenu and object is self:
            # Get the position of the right-click event
            pos = QCursor.pos()
            # Convert the global position to the list widget's coordinate system
            pos_local = self.mapFromGlobal(pos)
            # Get the item at the local position
            item = self.itemAt(pos_local)
            if not isinstance(item, CustomListWidgetItem):
                logger.debug("Mod list right-click non-QListWidgetItem")
                return super().eventFilter(object, event)

            # Handle divider-specific context menu
            item_data = item.data(Qt.ItemDataRole.UserRole)
            if getattr(item_data, "is_divider", False):
                return self._show_divider_context_menu(item, item_data, pos_local)

            # Otherwise, begin calculation
            logger.info("USER ACTION: Open right-click mod_list_item contextMenu")

            # GIT MOD PATHS
            # A list of git mod paths to update
            git_paths = []

            # LOCAL MOD CONVERSIONS
            # A dict to track local mod folder name -> publishedfileid
            local_steamcmd_name_to_publishedfileid = {}

            # STEAMCMD MOD PFIDS
            # A set to track any SteamCMD pfids to purge from acf data
            steamcmd_acf_pfid_purge: set[str] = set()
            # A list to track any SteamCMD mod paths
            steamcmd_mod_paths = []
            # A dict to track any SteamCMD mod publishedfileids -> name
            steamcmd_publishedfileid_to_name = {}

            # STEAM SUBSCRIBE/UNSUBSCRIBE
            # A list to track any workshop mod paths
            steam_mod_paths = []
            # A list to track any workshop mod publishedfileids
            steam_publishedfileid_to_name = {}

            # STEAMDB BLACKLIST
            # A list to track any publishedfileids we want to blacklist / remove from blacklist
            steamdb_add_blacklist = None
            steamdb_remove_blacklist = None

            # Define our QMenu & QActions
            context_menu = QMenu()
            # Open folder action
            open_folder_action = None
            # Open folder in text editor action
            open_folder_text_editor_action = None
            # Open URL in browser action
            open_url_browser_action = None
            # Open URL in Steam
            open_mod_steam_action = None
            # Copy to clipboard actions
            copy_packageid_to_clipboard_action = None
            copy_url_to_clipboard_action = None
            # Edit mod rules
            edit_mod_rules_action = None
            # Toggle warning action
            toggle_warning_action = None
            # Blacklist SteamDB options
            add_to_steamdb_blacklist_action = None
            remove_from_steamdb_blacklist_action = None
            # Convert SteamCMD -> local
            convert_steamcmd_local_action = None
            # Convert local -> SteamCMD
            convert_local_steamcmd_action = None
            # Convert Workshop -> local
            convert_workshop_local_action = None
            # Update/Re-download/re-subscribe git/steamcmd/steam mods
            re_git_action = None
            re_steamcmd_action = None
            re_steam_action = None
            # Unsubscribe mod
            unsubscribe_mod_steam_action = None
            # Change mod color
            change_mod_color_action = None
            # Reset mod color
            reset_mod_color_action = None
            # Change mod symbol
            change_mod_symbol_action = None
            # Reset mod symbol
            reset_mod_symbol_action = None
            # Tags
            add_mod_tags_action = None
            replace_mod_tags_action = None
            remove_mod_tags_action = None
            # Find translation mods
            find_translation_action = None
            # Disable all warnings by default
            all_warnings_toggled = False
            # Get all selected CustomListWidgetItems
            selected_items = self.selectedItems()
            # Track all paths selected
            all_selected_paths: dict[int, str] = {}
            # Single item selected
            if len(selected_items) == 1:
                logger.debug(f"{len(selected_items)} items selected")
                source_item = selected_items[0]
                if type(source_item) is CustomListWidgetItem:
                    item_data = source_item.data(Qt.ItemDataRole.UserRole)
                    uuid = item_data["path"]
                    all_selected_paths[0] = uuid
                    # Retrieve metadata
                    mod = self.metadata_controller.get_mod(uuid)
                    if mod is None:
                        return False
                    mod_metadata = self._mod_to_context_dict(mod)
                    mod_data_source = mod_metadata.get("data_source")
                    # Open folder action text
                    open_folder_action = QAction()
                    open_folder_action.setText(self.tr("Open folder"))
                    # Open folder in text editor text
                    if self.settings.text_editor_location:
                        open_folder_text_editor_action = QAction()
                        open_folder_text_editor_action.setText(
                            self.tr("Open folder in text editor")
                        )
                    # Change mod color action
                    change_mod_color_action = QAction()
                    change_mod_color_action.setText(self.tr("Change mod color"))
                    reset_mod_color_action = QAction()
                    reset_mod_color_action.setText(self.tr("Reset mod color"))
                    # Change mod symbol action
                    change_mod_symbol_action = QAction()
                    change_mod_symbol_action.setText(self.tr("Change mod symbol"))
                    reset_mod_symbol_action = QAction()
                    reset_mod_symbol_action.setText(self.tr("Reset mod symbol"))

                    add_mod_tags_action = QAction()
                    add_mod_tags_action.setText(self.tr("Add new tags..."))
                    replace_mod_tags_action = QAction()
                    replace_mod_tags_action.setText(self.tr("Replace all tags..."))
                    remove_mod_tags_action = QAction()
                    remove_mod_tags_action.setText(self.tr("Remove all tags"))

                    # If we have a "url" or "steam_url"
                    if mod_metadata.get("url") or mod_metadata.get("steam_url"):
                        open_url_browser_action = QAction()
                        # jscpd:ignore-start
                        open_url_browser_action.setText(self.tr("Open URL in browser"))
                        copy_url_to_clipboard_action = QAction()
                        copy_url_to_clipboard_action.setText(
                            self.tr("Copy URL to clipboard")
                        )
                    # If we have a "steam_uri"
                    if (
                        mod_metadata.get("steam_uri")
                        and self.settings.instances[
                            self.settings.current_instance
                        ].steam_client_integration
                    ):
                        open_mod_steam_action = QAction()
                        # jscpd:ignore-end
                        open_mod_steam_action.setText(self.tr("Open mod in Steam"))
                    # Conversion options (SteamCMD <-> local) + re-download (local mods found in SteamDB and SteamCMD)
                    if mod_data_source == "local":
                        mod_name = mod_metadata.get("name")
                        mod_folder_name = mod_metadata["folder"]
                        mod_folder_path = mod_metadata["path"]
                        publishedfileid = mod_metadata.get("publishedfileid", "")
                        if not isinstance(publishedfileid, str):
                            logger.error(
                                f"Invalid publishedfileid type: {publishedfileid} for {mod_name}"
                            )
                            publishedfileid = ""

                        _steam_db = self.metadata_controller.steam_db
                        _steam_db_db = _steam_db.database if _steam_db else {}
                        if not mod_metadata.get("steamcmd") and (
                            _steam_db_db
                            and publishedfileid
                            and publishedfileid in _steam_db_db
                        ):
                            local_steamcmd_name_to_publishedfileid[mod_folder_name] = (
                                publishedfileid
                            )
                            # Convert local mods -> steamcmd
                            convert_local_steamcmd_action = QAction()
                            convert_local_steamcmd_action.setText(
                                self.tr("Convert local mod to SteamCMD")
                            )
                        if mod_metadata.get("steamcmd"):
                            steamcmd_mod_paths.append(mod_folder_path)
                            steamcmd_publishedfileid_to_name[publishedfileid] = mod_name
                            # Convert steamcmd mods -> local
                            convert_steamcmd_local_action = QAction()
                            convert_steamcmd_local_action.setText(
                                self.tr("Convert SteamCMD mod to local")
                            )
                            # Re-download steamcmd mods
                            re_steamcmd_action = QAction()
                            re_steamcmd_action.setText(
                                self.tr("Re-download mod with SteamCMD")
                            )
                        # Update local mods that contain git repos that are not steamcmd mods
                        if not mod_metadata.get("steamcmd") and mod_metadata.get(
                            "git_repo"
                        ):
                            git_paths.append(mod_folder_path)
                            re_git_action = QAction()
                            re_git_action.setText(self.tr("Update mod with git"))
                    # If Workshop, and pfid, allow Steam actions
                    if mod_data_source == "workshop" and mod_metadata.get(
                        "publishedfileid"
                    ):
                        mod_name = mod_metadata.get("name")
                        mod_folder_path = mod_metadata["path"]
                        publishedfileid = mod_metadata["publishedfileid"]
                        steam_mod_paths.append(mod_folder_path)
                        steam_publishedfileid_to_name[publishedfileid] = mod_name
                        # Convert steam mods -> local
                        convert_workshop_local_action = QAction()
                        convert_workshop_local_action.setText(
                            self.tr("Convert Steam mod to local")
                        )
                        # Only enable subscription actions if user has enabled Steam client integration
                        if self.settings.instances[
                            self.settings.current_instance
                        ].steam_client_integration:
                            # Re-subscribe steam mods
                            re_steam_action = QAction()
                            re_steam_action.setText(
                                self.tr("Re-subscribe mod with Steam")
                            )
                            # Unsubscribe steam mods
                            unsubscribe_mod_steam_action = QAction()
                            unsubscribe_mod_steam_action.setText(
                                self.tr("Unsubscribe mod with Steam")
                            )
                    # SteamDB blacklist options
                    steam_db = self.metadata_controller.steam_db
                    steam_db_database = steam_db.database if steam_db else {}
                    if steam_db_database and mod_metadata.get("publishedfileid"):
                        publishedfileid = mod_metadata["publishedfileid"]
                        steam_entry = steam_db_database.get(publishedfileid)
                        if steam_entry and steam_entry.blacklist:
                            steamdb_remove_blacklist = publishedfileid
                            remove_from_steamdb_blacklist_action = QAction()
                            remove_from_steamdb_blacklist_action.setText(
                                self.tr("Remove mod from SteamDB blacklist")
                            )
                        else:
                            steamdb_add_blacklist = publishedfileid
                            add_to_steamdb_blacklist_action = QAction()
                            add_to_steamdb_blacklist_action.setText(
                                self.tr("Add mod to SteamDB blacklist")
                            )
                    # Copy packageId to clipboard
                    copy_packageid_to_clipboard_action = QAction()
                    copy_packageid_to_clipboard_action.setText(
                        self.tr("Copy packageId to clipboard")
                    )
                    # Edit mod rules with Rule Editor (only for individual mods)
                    edit_mod_rules_action = QAction()
                    edit_mod_rules_action.setText(self.tr("Edit mod with Rule Editor"))
                    # Ignore error action
                    toggle_warning_action = QAction()
                    toggle_warning_action.setText(self.tr("Toggle warning"))
                    package_id = mod_metadata.get("packageid")
                    if package_id and package_id in self.ignore_warning_list:
                        toggle_warning_action.setCheckable(True)
                        toggle_warning_action.setChecked(True)
                    # Find translation action (only for single mod selection)
                    if package_id:
                        find_translation_action = QAction()
                        find_translation_action.setText(self.tr("Find translations"))
            # Multiple items selected
            elif len(selected_items) > 1:  # Multiple items selected
                all_warnings_toggled = True
                for item_idx, source_item in enumerate(selected_items):
                    if type(source_item) is CustomListWidgetItem:
                        item_data = source_item.data(Qt.ItemDataRole.UserRole)
                        if getattr(item_data, "is_divider", False):
                            continue
                        uuid = item_data["path"]
                        all_selected_paths[item_idx] = uuid
                        # Retrieve metadata
                        mod = self.metadata_controller.get_mod(uuid)
                        if mod is None:
                            continue
                        mod_metadata = self._mod_to_context_dict(mod)
                        if all_warnings_toggled:
                            package_id = mod_metadata.get("packageid")
                            if (
                                package_id
                                and package_id not in self.ignore_warning_list
                            ):
                                all_warnings_toggled = False
                        mod_data_source = mod_metadata.get("data_source")
                        # Open folder action text
                        open_folder_action = QAction()
                        open_folder_action.setText(self.tr("Open folder(s)"))
                        if self.settings.text_editor_location:
                            open_folder_text_editor_action = QAction()
                            open_folder_text_editor_action.setText(
                                self.tr("Open folder(s) in text editor")
                            )
                        # Change mod color action
                        change_mod_color_action = QAction()
                        change_mod_color_action.setText("Change mod colors")
                        reset_mod_color_action = QAction()
                        # jscpd:ignore-start
                        reset_mod_color_action.setText("Reset mod colors")
                        # Change mod symbol action
                        change_mod_symbol_action = QAction()
                        change_mod_symbol_action.setText(self.tr("Change mod symbols"))
                        reset_mod_symbol_action = QAction()
                        reset_mod_symbol_action.setText(self.tr("Reset mod symbols"))

                        add_mod_tags_action = QAction()
                        add_mod_tags_action.setText(self.tr("Add new tags..."))
                        replace_mod_tags_action = QAction()
                        replace_mod_tags_action.setText(self.tr("Replace all tags..."))
                        remove_mod_tags_action = QAction()
                        remove_mod_tags_action.setText(self.tr("Remove all tags"))

                        # If we have a "url" or "steam_url"
                        if mod_metadata.get("url") or mod_metadata.get("steam_url"):
                            open_url_browser_action = QAction()
                            # jscpd:ignore-end
                            open_url_browser_action.setText(
                                self.tr("Open URL(s) in browser")
                            )
                        # Conversion options (local <-> SteamCMD)
                        if mod_data_source == "local":
                            mod_name = mod_metadata.get("name")
                            mod_folder_name = mod_metadata["folder"]
                            mod_folder_path = mod_metadata["path"]
                            publishedfileid = mod_metadata.get("publishedfileid")
                            _steam_db_m = self.metadata_controller.steam_db
                            _steam_db_db_m = _steam_db_m.database if _steam_db_m else {}
                            if not mod_metadata.get("steamcmd") and (
                                _steam_db_db_m
                                and publishedfileid
                                and publishedfileid in _steam_db_db_m
                            ):
                                local_steamcmd_name_to_publishedfileid[
                                    mod_folder_name
                                ] = publishedfileid
                                # Convert local mods -> steamcmd
                                if not convert_local_steamcmd_action:
                                    convert_local_steamcmd_action = QAction()
                                    convert_local_steamcmd_action.setText(
                                        self.tr("Convert local mod(s) to SteamCMD")
                                    )
                            if mod_metadata.get("steamcmd"):
                                steamcmd_mod_paths.append(mod_folder_path)
                                steamcmd_publishedfileid_to_name[publishedfileid] = (
                                    mod_name
                                )
                                # Convert steamcmd mods -> local
                                if not convert_steamcmd_local_action:
                                    convert_steamcmd_local_action = QAction()
                                    convert_steamcmd_local_action.setText(
                                        self.tr("Convert SteamCMD mod(s) to local")
                                    )
                                # Re-download steamcmd mods
                                if not re_steamcmd_action:
                                    re_steamcmd_action = QAction()
                                    re_steamcmd_action.setText(
                                        self.tr("Re-download mod(s) with SteamCMD")
                                    )
                            # Update git mods if local mod with git repo, but not steamcmd
                            if not mod_metadata.get("steamcmd") and mod_metadata.get(
                                "git_repo"
                            ):
                                git_paths.append(mod_folder_path)
                                if not re_git_action:
                                    re_git_action = QAction()
                                    re_git_action.setText(
                                        self.tr("Update mod(s) with git")
                                    )
                        # No "Edit mod rules" when multiple selected
                        # Toggle warning
                        if item_idx == len(selected_items) - 1:
                            toggle_warning_action = QAction()
                            toggle_warning_action.setText(self.tr("Toggle warning(s)"))
                            toggle_warning_action.setCheckable(True)
                            toggle_warning_action.setChecked(all_warnings_toggled)
                        # If Workshop, and pfid, allow Steam actions
                        if mod_data_source == "workshop" and mod_metadata.get(
                            "publishedfileid"
                        ):
                            mod_name = mod_metadata.get("name")
                            mod_folder_path = mod_metadata["path"]
                            publishedfileid = mod_metadata["publishedfileid"]
                            steam_mod_paths.append(mod_folder_path)
                            steam_publishedfileid_to_name[publishedfileid] = mod_name
                            # Convert steam mods -> local
                            if not convert_workshop_local_action:
                                convert_workshop_local_action = QAction()
                                convert_workshop_local_action.setText(
                                    self.tr("Convert Steam mod(s) to local")
                                )
                            # Only enable subscription actions if user has enabled Steam client integration
                            if self.settings.instances[
                                self.settings.current_instance
                            ].steam_client_integration:
                                # Re-subscribe steam mods
                                if not re_steam_action:
                                    re_steam_action = QAction()
                                    re_steam_action.setText(
                                        self.tr("Re-subscribe mod(s) with Steam")
                                    )
                                # Unsubscribe steam mods
                                if not unsubscribe_mod_steam_action:
                                    unsubscribe_mod_steam_action = QAction()
                                    unsubscribe_mod_steam_action.setText(
                                        self.tr("Unsubscribe mod(s) with Steam")
                                    )
                        # No SteamDB blacklist options when multiple selected
            # Put together our contextMenu
            if open_folder_action:
                context_menu.addAction(open_folder_action)
            if open_folder_text_editor_action:
                context_menu.addAction(open_folder_text_editor_action)
            if change_mod_color_action:
                context_menu.addAction(change_mod_color_action)
            if reset_mod_color_action:
                context_menu.addAction(reset_mod_color_action)
            if change_mod_symbol_action:
                context_menu.addAction(change_mod_symbol_action)
            if reset_mod_symbol_action:
                context_menu.addAction(reset_mod_symbol_action)

            if add_mod_tags_action or replace_mod_tags_action or remove_mod_tags_action:
                tags_menu = QMenu(title=self.tr("Tags"))
                if add_mod_tags_action:
                    tags_menu.addAction(add_mod_tags_action)
                if replace_mod_tags_action:
                    tags_menu.addAction(replace_mod_tags_action)
                if remove_mod_tags_action:
                    tags_menu.addAction(remove_mod_tags_action)
                context_menu.addMenu(tags_menu)

            if open_url_browser_action:
                context_menu.addAction(open_url_browser_action)
            if open_mod_steam_action:
                context_menu.addAction(open_mod_steam_action)
            if find_translation_action:
                context_menu.addAction(find_translation_action)
            if toggle_warning_action:
                context_menu.addAction(toggle_warning_action)

            context_menu.addMenu(self.deletion_sub_menu)
            context_menu.addSeparator()
            if (
                copy_packageid_to_clipboard_action
                or copy_url_to_clipboard_action
                or edit_mod_rules_action
                or re_git_action
            ):
                misc_options_menu = QMenu(title=self.tr("Miscellaneous options"))
                if copy_packageid_to_clipboard_action:
                    clipboard_options_menu = QMenu(title=self.tr("Clipboard options"))
                    clipboard_options_menu.addAction(copy_packageid_to_clipboard_action)
                    if copy_url_to_clipboard_action:
                        clipboard_options_menu.addAction(copy_url_to_clipboard_action)
                    misc_options_menu.addMenu(clipboard_options_menu)
                if edit_mod_rules_action:
                    misc_options_menu.addAction(edit_mod_rules_action)
                if re_git_action:
                    misc_options_menu.addAction(re_git_action)
                context_menu.addMenu(misc_options_menu)
            if (
                convert_local_steamcmd_action
                or convert_steamcmd_local_action
                or convert_workshop_local_action
                or re_steamcmd_action
                or re_steam_action
                or unsubscribe_mod_steam_action
                or add_to_steamdb_blacklist_action
                or remove_from_steamdb_blacklist_action
            ):
                local_folder = self.settings.instances[
                    self.settings.current_instance
                ].local_folder
                workshop_actions_menu = QMenu(title=self.tr("Workshop mods options"))
                if local_folder and convert_local_steamcmd_action:
                    workshop_actions_menu.addAction(convert_local_steamcmd_action)
                if local_folder and convert_steamcmd_local_action:
                    workshop_actions_menu.addAction(convert_steamcmd_local_action)
                if local_folder and convert_workshop_local_action:
                    workshop_actions_menu.addAction(convert_workshop_local_action)
                if re_steamcmd_action:
                    workshop_actions_menu.addAction(re_steamcmd_action)
                if re_steam_action:
                    workshop_actions_menu.addAction(re_steam_action)
                if unsubscribe_mod_steam_action:
                    workshop_actions_menu.addAction(unsubscribe_mod_steam_action)
                if (
                    add_to_steamdb_blacklist_action
                    or remove_from_steamdb_blacklist_action
                ):
                    workshop_actions_menu.addSeparator()
                if add_to_steamdb_blacklist_action:
                    workshop_actions_menu.addAction(add_to_steamdb_blacklist_action)
                if remove_from_steamdb_blacklist_action:
                    workshop_actions_menu.addAction(
                        remove_from_steamdb_blacklist_action
                    )
                context_menu.addMenu(workshop_actions_menu)
            # Divider option (active list only)
            add_divider_action = None
            if self.list_type == "Active":
                context_menu.addSeparator()
                add_divider_action = QAction()
                add_divider_action.setText(self.tr("Add divider here"))
                context_menu.addAction(add_divider_action)
            # Execute QMenu and return it's ACTION
            action = context_menu.exec_(self.mapToGlobal(pos_local))
            if action:  # Handle the action for all selected items
                if action == add_divider_action:
                    row = self.row(item)
                    name, ok = QInputDialog.getText(
                        self,
                        self.tr("Add Divider"),
                        self.tr("Divider name:"),
                    )
                    if ok and name.strip():
                        self.add_divider(row, name.strip())
                    return True
                if (  # ACTION: Update git mod(s)
                    action == re_git_action and len(git_paths) > 0
                ):
                    # Prompt user
                    answer = show_dialogue_conditional(
                        title=self.tr("Are you sure?"),
                        text=self.tr(
                            "You have selected {len} git mods to be updated."
                        ).format(len=len(git_paths)),
                        information=self.tr("Do you want to proceed?"),
                    )
                    if answer == QMessageBox.StandardButton.Yes:
                        logger.debug(f"Updating {len(git_paths)} git mod(s)")
                        self.update_git_mods_signal.emit(git_paths)
                    return True
                elif (  # ACTION: Convert local mod(s) -> SteamCMD
                    action == convert_local_steamcmd_action
                    and len(local_steamcmd_name_to_publishedfileid) > 0
                ):
                    local_folder = self.settings.instances[
                        self.settings.current_instance
                    ].local_folder
                    for (
                        folder_name,
                        publishedfileid,
                    ) in local_steamcmd_name_to_publishedfileid.items():
                        original_mod_path = str(Path(local_folder) / folder_name)
                        renamed_mod_path = str(Path(local_folder) / publishedfileid)
                        if os.path.exists(original_mod_path):
                            if not os.path.exists(renamed_mod_path):
                                try:
                                    os.rename(original_mod_path, renamed_mod_path)
                                    logger.debug(
                                        f'Successfully "converted" local mod -> SteamCMD by renaming from {folder_name} -> {publishedfileid}'
                                    )
                                except Exception as e:
                                    stacktrace = format_exc()
                                    logger.error(
                                        f"Failed to convert mod: {original_mod_path} - {e}"
                                    )
                                    logger.error(stacktrace)
                            else:
                                logger.warning(
                                    f"Failed to convert mod! Destination already exists: {renamed_mod_path}"
                                )
                    return self._schedule_deferred_refresh()
                elif (  # ACTION: Convert SteamCMD mod(s) -> local
                    action == convert_steamcmd_local_action
                    and len(steamcmd_publishedfileid_to_name) > 0
                ):
                    local_folder = self.settings.instances[
                        self.settings.current_instance
                    ].local_folder
                    for (
                        publishedfileid,
                        mod_name,
                    ) in steamcmd_publishedfileid_to_name.items():
                        mod_name = (
                            sanitize_filename(mod_name)
                            if mod_name
                            else f"{publishedfileid}_local"
                        )
                        original_mod_path = str(Path(local_folder) / publishedfileid)
                        renamed_mod_path = str(Path(local_folder) / mod_name)
                        if os.path.exists(original_mod_path):
                            if not os.path.exists(renamed_mod_path):
                                try:
                                    os.rename(original_mod_path, renamed_mod_path)
                                    logger.debug(
                                        f'Successfully "converted" SteamCMD mod by renaming from {publishedfileid} -> {mod_name}'
                                    )
                                except Exception as e:
                                    stacktrace = format_exc()
                                    logger.error(
                                        f"Failed to convert mod: {original_mod_path} - {e}"
                                    )
                                    logger.error(stacktrace)
                            else:
                                logger.warning(
                                    f"Failed to convert mod! Destination already exists: {renamed_mod_path}"
                                )
                    return self._schedule_deferred_refresh()
                elif (  # ACTION: Re-download SteamCMD mod(s)
                    action == re_steamcmd_action
                    and len(steamcmd_publishedfileid_to_name.keys()) > 0
                ):
                    logger.debug(
                        f"Selected mods for deleting + redownloading: {steamcmd_publishedfileid_to_name}"
                    )
                    steamcmd_publishedfileid_to_redownload = (
                        steamcmd_publishedfileid_to_name.keys()
                    )
                    logger.debug(
                        f"Selected publishedfileid for deleting + redownloading: {steamcmd_publishedfileid_to_redownload}"
                    )
                    # Prompt user
                    answer = show_dialogue_conditional(
                        title=self.tr("Are you sure?"),
                        text=self.tr(
                            "You have selected {len} mods for deletion + re-download."
                        ).format(len=len(steamcmd_publishedfileid_to_redownload)),
                        information=self.tr(
                            "<br>This operation will recursively delete all mod files, except for .dds textures found, "
                            + "and attempt to re-download the mods via SteamCMD. Do you want to proceed?"
                        ),
                    )
                    if answer == QMessageBox.StandardButton.Yes:
                        logger.debug(
                            f"Deleting + redownloading {len(steamcmd_publishedfileid_to_redownload)} SteamCMD mod(s)"
                        )
                        for path in steamcmd_mod_paths:
                            # Delete all files except .dds
                            delete_files_except_extension(
                                directory=path, extension=".dds"
                            )
                            # Calculate SteamCMD mod publishedfileids to purge from acf metadata
                            steamcmd_acf_pfid_purge = set(
                                steamcmd_publishedfileid_to_redownload
                            )
                        # Purge any deleted SteamCMD mods from acf metadata (only if auto-clear depot cache is enabled)
                        if steamcmd_acf_pfid_purge:
                            steamcmd_purge_mods(
                                metadata_controller=self.metadata_controller,
                                publishedfileids=steamcmd_acf_pfid_purge,
                                auto_clear_enabled=self.settings.instances[
                                    self.settings.current_instance
                                ].steamcmd_auto_clear_depot_cache,
                            )
                        # Emit signal to steamcmd downloader to re-download
                        logger.debug(
                            f"Emitting do_steamcmd_download for {list(steamcmd_publishedfileid_to_redownload)}"
                        )
                        EventBus().do_steamcmd_download.emit(
                            list(steamcmd_publishedfileid_to_redownload)
                        )
                    return True
                elif (  # ACTION: Convert Steam mod(s) -> local
                    action == convert_workshop_local_action
                    and len(steam_mod_paths) > 0
                    and len(steam_publishedfileid_to_name) > 0
                ):
                    for path in steam_mod_paths:
                        publishedfileid_from_folder_name = os.path.split(path)[1]
                        mod_name = steam_publishedfileid_to_name.get(
                            publishedfileid_from_folder_name
                        )
                        if mod_name:
                            mod_name = sanitize_filename(mod_name)
                        renamed_mod_path = str(
                            Path(
                                self.settings.instances[
                                    self.settings.current_instance
                                ].local_folder
                            )
                            / (
                                mod_name
                                if mod_name
                                else publishedfileid_from_folder_name
                            )
                        )
                        if os.path.exists(path):
                            try:
                                if os.path.exists(renamed_mod_path):
                                    logger.warning(
                                        "Destination exists. Removing all files except for .dds textures first..."
                                    )
                                    delete_files_except_extension(
                                        directory=renamed_mod_path, extension=".dds"
                                    )
                                try:
                                    copytree(path, renamed_mod_path)
                                except FileExistsError:
                                    for root, dirs, files in os.walk(path):
                                        dest_dir = root.replace(path, renamed_mod_path)
                                        if not os.path.isdir(dest_dir):
                                            os.makedirs(dest_dir)
                                        for file in files:
                                            src_file = os.path.join(root, file)
                                            dst_file = os.path.join(dest_dir, file)
                                            copy2(src_file, dst_file)
                                logger.debug(
                                    f'Successfully "converted" Steam mod by copying {publishedfileid_from_folder_name} -> {mod_name} and migrating mod to local mods directory'
                                )
                            except Exception as e:
                                stacktrace = format_exc()
                                logger.error(f"Failed to convert mod: {path} - {e}")
                                logger.error(stacktrace)
                    return self._schedule_deferred_refresh()
                elif (  # ACTION: Re-subscribe to mod(s) with Steam
                    action == re_steam_action and len(steam_publishedfileid_to_name) > 0
                ):
                    publishedfileids = steam_publishedfileid_to_name.keys()
                    # Prompt user
                    answer = show_dialogue_conditional(
                        title=self.tr("Are you sure?"),
                        text=self.tr(
                            "You have selected {len} mods for resubscribe:(unsubscribe + subscribe)."
                        ).format(len=len(publishedfileids)),
                        information=self.tr(
                            "<br>This operation will potentially delete .dds textures leftover. Steam is unreliable for this. Do you want to proceed?"
                        ),
                    )
                    if answer == QMessageBox.StandardButton.Yes:
                        logger.warning(
                            f"re-subscribing: (Unsubscribing + subscribing) to {len(publishedfileids)} mod(s)"
                        )
                        for path in steam_mod_paths:
                            delete_files_except_extension(
                                directory=path, extension=".dds"
                            )
                        EventBus().do_steamworks_api_call.emit(
                            [
                                "resubscribe",
                                [int(str_pfid) for str_pfid in publishedfileids],
                            ]
                        )
                    return True
                elif (  # ACTION: Unsubscribe mod(s) with steam
                    action == unsubscribe_mod_steam_action
                    and len(steam_publishedfileid_to_name) > 0
                ):
                    publishedfileids = steam_publishedfileid_to_name.keys()
                    # Prompt user
                    answer = show_dialogue_conditional(
                        title=self.tr("Are you sure?"),
                        text=self.tr(
                            "You have selected {len} mods for unsubscribe."
                        ).format(len=len(publishedfileids)),
                        information=self.tr("<br>Do you want to proceed?"),
                    )
                    if answer == QMessageBox.StandardButton.Yes:
                        logger.debug(
                            f"Unsubscribing from {len(publishedfileids)} mod(s)"
                        )
                        EventBus().do_steamworks_api_call.emit(
                            [
                                "unsubscribe",
                                [int(str_pfid) for str_pfid in publishedfileids],
                            ]
                        )
                    return True
                elif (
                    action == add_to_steamdb_blacklist_action
                ):  # ACTION: Blacklist workshop mod in SteamDB
                    _sdb_add = self.metadata_controller.steam_db
                    if _sdb_add is None or steamdb_add_blacklist is None:
                        logger.error(
                            f"Unable to add mod to SteamDB blacklist: {steamdb_remove_blacklist}"
                        )
                        show_warning(
                            "Warning",
                            "Unable to add mod to SteamDB blacklist",
                            "Metadata controller steam_db or steamdb_add_blacklist was None type",
                            parent=self,
                        )
                        return False

                    _bl_entry = _sdb_add.database.get(steamdb_add_blacklist)
                    _bl_name = (
                        _bl_entry.steamName if _bl_entry else steamdb_add_blacklist
                    )
                    args, ok = QInputDialog.getText(
                        self,
                        self.tr("Add comment"),
                        self.tr(
                            "Enter a comment providing your reasoning for wanting to blacklist this mod: "
                        )
                        + f"{_bl_name}",
                    )
                    if ok:
                        self.steamdb_blacklist_signal.emit(
                            [steamdb_add_blacklist, True, args]
                        )
                    else:
                        show_warning(
                            title=self.tr("Unable to add to blacklist"),
                            text=self.tr(
                                "Comment was not provided or entry was cancelled. Comments are REQUIRED for this action!"
                            ),
                        )
                    return True
                elif (
                    action == remove_from_steamdb_blacklist_action
                ):  # ACTION: Blacklist workshop mod in SteamDB
                    _sdb_rm = self.metadata_controller.steam_db
                    if _sdb_rm is None or steamdb_remove_blacklist is None:
                        logger.error(
                            f"Unable to remove mod from SteamDB blacklist: {steamdb_remove_blacklist}"
                        )
                        show_warning(
                            "Warning",
                            "Unable to remove mod from SteamDB blacklist",
                            "Metadata controller steam_db or steamdb_remove_blacklist was None type",
                            parent=self,
                        )
                        return False

                    _rm_entry = _sdb_rm.database.get(steamdb_remove_blacklist)
                    _rm_name = (
                        _rm_entry.steamName if _rm_entry else steamdb_remove_blacklist
                    )
                    answer = show_dialogue_conditional(
                        title=self.tr("Are you sure?"),
                        text=self.tr("This will remove the selected mod, ")
                        + f"{_rm_name}, "
                        + "from your configured Steam DB blacklist."
                        + "<br>Do you want to proceed?",
                    )
                    if answer == QMessageBox.StandardButton.Yes:
                        self.steamdb_blacklist_signal.emit(
                            [steamdb_remove_blacklist, False]
                        )
                    return True

                if action in [add_mod_tags_action, replace_mod_tags_action]:
                    selected_uuids = list(all_selected_paths.values())
                    existing_selected_tags = self.get_common_selected_tags(
                        selected_uuids
                    )

                    tag_dialog = TagEditDialog(
                        settings=self.settings,
                        title=(
                            self.tr("Replace tags")
                            if action == replace_mod_tags_action
                            else self.tr("Add tags")
                        ),
                        existing_selected_tags=existing_selected_tags,
                        parent=self,
                    )

                    if tag_dialog.exec() == QDialog.DialogCode.Accepted:
                        tags = tag_dialog.selected_tags()

                        for selected_uuid in selected_uuids:
                            if action == replace_mod_tags_action:
                                auxdb_replace_mod_tags(
                                    self.settings,
                                    selected_uuid,
                                    tags,
                                )
                            else:
                                auxdb_add_mod_tags(
                                    self.settings,
                                    selected_uuid,
                                    tags,
                                )

                            self.refresh_mod_tags_for_uuid(selected_uuid)

                        if action == replace_mod_tags_action:
                            auxdb_cleanup_unused_tags(self.settings)

                        self.tags_changed_signal.emit()
                        return True
                    return True

                if action == remove_mod_tags_action:
                    selected_uuids = list(all_selected_paths.values())
                    for selected_uuid in selected_uuids:
                        auxdb_remove_mod_tags(self.settings, selected_uuid)
                        self.refresh_mod_tags_for_uuid(selected_uuid)
                    auxdb_cleanup_unused_tags(self.settings)
                    self.tags_changed_signal.emit()
                    return True
                # If user is changing mod color, display color picker once no matter how many mods are selected
                invalid_color = True
                new_color = QColor()
                if action == change_mod_color_action:
                    color_dlg = QColorDialog(
                        options=QColorDialog.ColorDialogOption.DontUseNativeDialog
                    )
                    self.SetUserCustomColors(color_dlg)
                    new_color = color_dlg.getColor()
                    self.SaveUserCustomColors(color_dlg)
                    invalid_color = not new_color.isValid()
                # The symbol picker opens once for the whole selection, and
                # the choice applies to every selected mod
                if action == change_mod_symbol_action:
                    first_data = (
                        selected_items[0].data(Qt.ItemDataRole.UserRole)
                        if len(selected_items) == 1
                        else None
                    )
                    new_symbol = SymbolDialog.get_symbol(
                        parent=self,
                        current=getattr(first_data, "mod_symbol", None) or "",
                    )
                    if new_symbol is not None:
                        self.change_all_mod_symbols(
                            list(all_selected_paths.values()), new_symbol
                        )
                    return True
                if action == reset_mod_symbol_action:
                    self.reset_all_mod_symbols(list(all_selected_paths.values()))
                    return True
                if action in self.deletion_sub_menu.actions():
                    # Deletion menu handles whatever action it was, exit now
                    return True
                # Execute action for each selected mod
                for item_idx, source_item in enumerate(selected_items):
                    if type(source_item) is CustomListWidgetItem:
                        item_data = source_item.data(Qt.ItemDataRole.UserRole)
                        if getattr(item_data, "is_divider", False):
                            continue
                        uuid = all_selected_paths[item_idx]
                        # Retrieve metadata
                        mod_obj = self.metadata_controller.get_mod(uuid)
                        if mod_obj is None:
                            continue
                        mod_metadata = self._mod_to_context_dict(mod_obj)
                        mod_data_source = mod_metadata.get("data_source")
                        mod_path = mod_metadata["path"]
                        # Toggle warning action
                        if action == toggle_warning_action:
                            if len(selected_items) > 1:
                                # If toggling multiple items, if all of them are already toggled off then toggle back on.
                                # Otherwise if they are all off or a mix, toggled them all on.
                                if all_warnings_toggled:
                                    self.toggle_warning(mod_metadata["packageid"], uuid)
                                else:
                                    if not item_data["warning_toggled"]:
                                        self.toggle_warning(
                                            mod_metadata["packageid"], uuid
                                        )
                            else:
                                self.toggle_warning(mod_metadata["packageid"], uuid)
                        elif action == change_mod_color_action and not invalid_color:
                            if (
                                len(selected_items) > 1
                                and item_idx == len(selected_items) - 1
                            ):
                                self.change_all_mod_colors(
                                    list(all_selected_paths.values()), new_color
                                )
                            elif len(selected_items) == 1:
                                self.change_mod_color(uuid, new_color)
                        elif action == reset_mod_color_action:
                            if (
                                len(selected_items) > 1
                                and item_idx == len(selected_items) - 1
                            ):
                                self.reset_all_mod_colors(
                                    list(all_selected_paths.values())
                                )
                            elif len(selected_items) == 1:
                                self.reset_mod_color(uuid)
                        # Open folder action
                        elif action == open_folder_action:  # ACTION: Open folder
                            if os.path.exists(mod_path):  # If the path actually exists
                                logger.info(f"Opening folder: {mod_path}")
                                platform_specific_open(mod_path)
                        elif (
                            action == open_folder_text_editor_action
                        ):  # ACTION: Open folder in text editor
                            if os.path.exists(mod_path):
                                logger.info(
                                    f"Opening folder in text editor: {mod_path}"
                                )
                                launch_process(
                                    self.settings.text_editor_location,
                                    self.settings.text_editor_folder_arg.split(" ")
                                    + [mod_path],
                                    str(AppInfo().application_folder),
                                )

                        # Open url action
                        elif (
                            action == open_url_browser_action
                        ):  # ACTION: Open URL in browser
                            if mod_metadata.get("url") or mod_metadata.get(
                                "steam_url"
                            ):  # If we have some form of "url" to work with...
                                url = None
                                if (
                                    mod_data_source == "expansion"
                                    or mod_metadata.get("steamcmd")
                                    or mod_data_source == "workshop"
                                ):
                                    url = mod_metadata.get(
                                        "steam_url", mod_metadata.get("url")
                                    )
                                # jscpd:ignore-start
                                elif (
                                    mod_data_source == "local"
                                    and not mod_metadata.get("steamcmd")
                                ):
                                    url = mod_metadata.get(
                                        "url", mod_metadata.get("steam_url")
                                    )
                                if url:
                                    logger.info(f"Opening url in browser: {url}")
                                    open_url_browser(url)
                        # Open Steam URI with Steam action
                        elif (
                            action == open_mod_steam_action
                        ):  # ACTION: Open steam:// uri in Steam
                            if mod_metadata.get("steam_uri"):  # If we have steam_uri
                                platform_specific_open(mod_metadata["steam_uri"])
                        # Find translation mods action
                        elif (
                            action == find_translation_action
                        ):  # ACTION: Find translation mods
                            # jscpd:ignore-end
                            package_id = mod_metadata.get("packageid")
                            if package_id:
                                self._find_and_open_translations(
                                    package_id, mod_metadata
                                )
                        # Copy to clipboard actions
                        elif (
                            action == copy_packageid_to_clipboard_action
                        ):  # ACTION: Copy packageId to clipboard
                            copy_to_clipboard_safely(mod_metadata["packageid"])
                        elif (
                            action == copy_url_to_clipboard_action
                        ):  # ACTION: Copy URL to clipboard
                            # jscpd:ignore-start
                            if mod_metadata.get("url") or mod_metadata.get(
                                "steam_url"
                            ):  # If we have some form of "url" to work with...
                                url = None
                                if (
                                    mod_data_source == "expansion"
                                    or mod_metadata.get("steamcmd")
                                    or mod_data_source == "workshop"
                                ):
                                    url = mod_metadata.get(
                                        "steam_url", mod_metadata.get("url")
                                    )
                                # jscpd:ignore-end
                                elif (
                                    mod_data_source == "local"
                                    and not mod_metadata.get("steamcmd")
                                ):
                                    url = mod_metadata.get(
                                        "url", mod_metadata.get("steam_url")
                                    )
                                if url:
                                    copy_to_clipboard_safely(url)
                        # Edit mod rules action
                        elif action == edit_mod_rules_action:
                            self.edit_rules_signal.emit(
                                True, "user_rules", mod_metadata["packageid"]
                            )
            return True
        return super().eventFilter(object, event)

    def focusOutEvent(self, event: QFocusEvent) -> None:
        """
        Slot to handle unhighlighting any items in the
        previous list when clicking out of that list.
        """
        self.clearFocus()
        return super().focusOutEvent(event)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """
        This event occurs when the user presses a key while the mod
        list is in focus.
        """
        if event.key() == Qt.Key.Key_Delete:
            if len(self.selectedItems()) > 0:
                # Let deletion menu handle options and actual removal of mods
                menu = QMenu(self)
                for action in self.deletion_sub_menu.actions():
                    menu.addAction(action)
                self.deletion_sub_menu._refresh_actions()
                menu.exec_(QCursor.pos())
        elif (
            event.modifiers() & Qt.KeyboardModifier.ControlModifier
            and event.key() == Qt.Key.Key_Return
        ):
            self.key_press_signal.emit("Ctrl+Return")
        else:
            key_pressed = QKeySequence(event.key()).toString()
            if (
                key_pressed == "Left"
                or key_pressed == "Right"
                or key_pressed == "Return"
                or key_pressed == "Space"
            ):
                self.key_press_signal.emit(key_pressed)
            else:
                # Handle Delete key for mod deletion
                if event.key() == Qt.Key.Key_Delete:
                    # Only trigger if there are selected mods
                    if self.selectedItems():
                        self.deletion_sub_menu.delete_mod_completely()
                    return
                return super().keyPressEvent(event)

    def resizeEvent(self, e: QResizeEvent) -> None:
        """
        When the list widget is resized (as the window is resized),
        ensure that all visible items have widgets loaded.

        :param event: the resize event
        """
        self.check_widgets_visible()
        return super().resizeEvent(e)

    def SetUserCustomColors(self, color_dlg: QColorDialog) -> None:
        """
        Sets the user's custom colors in the QColorDialog from settings.json.
        """
        settings = self.settings
        colors = settings.color_picker_custom_colors
        if len(colors) != 16:
            return
        for i in range(16):
            color_dlg.setCustomColor(i, colors[i])

    def SaveUserCustomColors(self, color_dlg: QColorDialog) -> None:
        """
        Saves the user's custom colors from the QColorDialog to settings.json as list of hex strings.
        """
        settings = self.settings
        colors = []
        for i in range(16):
            color = color_dlg.customColor(i)
            colors.append(color.name())  # Store as hex string
        settings.color_picker_custom_colors = colors
        settings.save()

    def append_new_item(self, uuid: str) -> None:
        if uuid not in self.metadata_controller.mods_metadata:
            logger.error(f"Attempted to append item with uuid not in metadata: {uuid}")
            return

        mod = self.metadata_controller.get_mod(uuid)
        mod_path = str(mod.mod_path) if mod and mod.mod_path else uuid
        aux_metadata_controller = AuxMetadataController.get_or_create_cached_instance(
            self.settings.aux_db_path
        )
        with aux_metadata_controller.Session() as aux_metadata_session:
            aux_metadata_controller.get_or_create(aux_metadata_session, mod_path)
            aux_metadata_controller.update(
                aux_metadata_session, mod_path, outdated=False
            )
            data = CustomListWidgetItemMetadata(
                path=uuid,
                list_type=self.list_type,
                aux_metadata_controller=aux_metadata_controller,
                aux_metadata_session=aux_metadata_session,
                settings=self.settings,
            )
            data.__dict__["show_tags"] = self.show_tags
        # Create item without a parent first so we can set data before adding to the list.
        # This ensures handle_rows_inserted (connected via QueuedConnection) sees the data
        # when it fires after addItem, and can correctly track the UUID in self.paths.
        item = CustomListWidgetItem()
        item.setData(Qt.ItemDataRole.UserRole, data, avoid_emit=True)
        self.addItem(item)

    def get_all_mod_list_items(self) -> list[CustomListWidgetItem]:
        """
        This gets all modlist items (excludes dividers).

        :return: List of all modlist items as CustomListWidgetItem
        """
        mod_list_items = []
        for index in range(self.count()):
            item = self.item(index)
            data = item.data(Qt.ItemDataRole.UserRole)
            if getattr(data, "is_divider", False):
                continue
            mod_list_items.append(item)
        return mod_list_items

    def get_all_loaded_mod_list_items(self) -> list[ModListItemInner]:
        """
        This gets all modlist items as ModListItemInner.
        Mods that have not been loaded or lazy loaded will not be returned.

        :return: List of all modlist items as ModListItemInner
        """
        mod_list_items = []
        for index in range(self.count()):
            item = self.item(index)
            widget = self.itemWidget(item)
            if isinstance(widget, ModListItemInner):
                mod_list_items.append(widget)
        return mod_list_items

    def get_all_toggled_mod_list_items(self) -> list[CustomListWidgetItem]:
        """
        This returns all modlist items that have their warnings toggled.

        :return: List of all toggled modlist items as CustomListWidgetItem
        """
        mod_list_items = []
        for index in range(self.count()):
            item = self.item(index)
            item_data = item.data(Qt.ItemDataRole.UserRole)
            if getattr(item_data, "is_divider", False):
                continue
            if item_data["warning_toggled"]:
                mod_list_items.append(item)
        return mod_list_items

    def get_all_loaded_and_toggled_mod_list_items(self) -> list[ModListItemInner]:
        # jscpd:ignore-start
        """
        This returns all modlist items that have their warnings toggled.
        Mods that have not been loaded or lazy loaded will not be returned.

        :return: List of all toggled modlist items as ModListItemInner
        """
        mod_list_items = []
        for index in range(self.count()):
            # jscpd:ignore-end
            item = self.item(index)
            item_data = item.data(Qt.ItemDataRole.UserRole)
            if getattr(item_data, "is_divider", False):
                continue
            if item_data["warning_toggled"]:
                widget = self.itemWidget(item)
                if isinstance(widget, ModListItemInner):
                    mod_list_items.append(widget)
        return mod_list_items

    def check_item_visible(self, item: CustomListWidgetItem) -> bool:
        # Determines if the item is currently visible in the viewport.
        rect = self.visualItemRect(item)
        return rect.top() < self.viewport().height() and rect.bottom() > 0

    def create_widget_for_item(self, item: CustomListWidgetItem) -> None:
        data = item.data(Qt.ItemDataRole.UserRole)
        if data is None:
            logger.debug("Attempted to create widget for item with None data")
            return

        if getattr(data, "is_divider", False):
            divider_widget = DividerItemInner(
                uuid=data.uuid, name=data.name, collapsed=data.collapsed
            )
            divider_widget.toggle_signal.connect(self.toggle_divider_collapse)
            item.setSizeHint(divider_widget.sizeHint())
            self.setItemWidget(item, divider_widget)
            self._update_single_divider_mod_count(item)
            return

        errors_warnings = data["errors_warnings"]
        errors = data["errors"]
        warnings = data["warnings"]
        filtered = data["filtered"]
        invalid = data["invalid"]
        mismatch = data["mismatch"]
        alternative = data["alternative"]
        uuid = data["path"]
        mod_color = data["mod_color"]
        show_tags = bool(data.__dict__.get("show_tags", self.show_tags))
        if uuid:
            widget = ModListItemInner(
                errors_warnings=errors_warnings,
                errors=errors,
                warnings=warnings,
                filtered=filtered,
                invalid=invalid,
                mismatch=mismatch,
                alternative=alternative,
                settings=self.settings,
                path=uuid,
                mod_color=mod_color,
                show_tags=show_tags,
                metadata_controller=self.metadata_controller,
                soft_warning=bool(data.__dict__.get("soft_warning", False)),
            )
            widget.toggle_warning_signal.connect(self.toggle_warning)
            widget.toggle_error_signal.connect(self.toggle_warning)
            item.setSizeHint(widget.sizeHint())
            # Column 1: the widget's minimum size overflows its cell, and
            # on column 0 that overflow covered the row checkbox. Placing
            # it on the Name column keeps the checkbox fully visible.
            self.setItemWidget(item, widget)

            # Apply translation status if enabled
            if self.show_translation_status:
                _mod_tr = self.metadata_controller.get_mod(uuid)
                pkg_id = (
                    str(_mod_tr.package_id) if isinstance(_mod_tr, AboutXmlMod) else ""
                )
                has_translation = pkg_id in self.translation_lookup
                widget.update_translation_status(has_translation)

            # Ensure initial icon states reflect current item data
            widget.repolish(item)

    def check_widgets_visible(self) -> None:
        # This function checks the visibility of each item and creates a widget if the item is visible and not already setup.
        indexes = self.get_visible_indexes()
        for idx in indexes:
            item = self.item(idx)
            # Check for visible item without a widget set
            if item and self.itemWidget(item) is None:
                self.create_widget_for_item(item)

    def get_visible_indexes(self) -> set[int]:
        """This function returns the set of indexes for items that are currently visible in the viewport."""
        indexes: set[int] = set()

        top_index = self.indexAt(self.viewport().rect().topLeft())
        if not top_index.isValid():
            return indexes

        row = top_index.row()
        model = self.model()

        while row < model.rowCount():
            idx = model.index(row, 0)
            rect = self.visualRect(idx)
            if rect.top() > self.viewport().height():
                break
            elif rect.bottom() >= 0:
                indexes.add(row)

            row += 1

        return indexes

    def handle_item_data_changed(self, item: CustomListWidgetItem) -> None:
        """
        This slot is called when an item's data changes
        """
        widget = self.itemWidget(item)
        if widget is not None and isinstance(widget, ModListItemInner):
            widget.repolish(item)

    def repolish_all_items(self) -> None:
        for row in range(self.count()):
            item = self.item(row)
            if item is None:
                continue
            widget = self.itemWidget(item)
            if widget is not None and isinstance(widget, ModListItemInner):
                widget.repolish(item)

    def handle_other_list_row_added(self, uuid: str) -> None:
        """
        When a mod is moved from Inactive->Active, the uuid is removed from the Inactive list.

        When a mod is moved from Active->Inactive, the uuid is removed from the Active list.
        """
        if uuid in self.paths:
            self.paths.remove(uuid)

    def handle_rows_inserted(self, parent: QModelIndex, first: int, last: int) -> None:
        """
        This slot is called when rows are inserted.

        When mods are inserted into the mod list, either through the
        `recreate_mod_list` method above or automatically through dragging
        and dropping on the UI, this function is called. For single-item
        inserts, which happens through the above method or through dragging
        and dropping individual mods, `first` equals `last` and the below
        loop is just run once. In this loop, a custom widget is created,
        which displays the text, icons, etc, and is added to the list item.

        For dragging and dropping multiple items, the loop is run multiple
        times. Importantly, even for multiple items, the number of list items
        is set BEFORE the loop starts running, e.g. if we were dragging 3 mods
        onto a list of 100 mods, this method is called once and by the start
        of this method, `self.count()` is already 103; there are 3 "empty"
        list items that do not have widgets assigned to them.

        However, inserting the initial `n` mods with `recreate_mod_list` has
        an inefficiency: it is only able to insert one at a time. This means
        this method is called `n` times for the first `n` mods.
        One optimization here (saving about 1 second with a 200 mod list) is
        to not emit the list update signal until the number of widgets is
        equal to the number of items. If widgets < items, that means
        widgets are still being added. Only when widgets == items does it mean
        we are done with adding the initial set of mods. We can do this
        by keeping track of the number of widgets currently loaded in the list
        through a set of UUIDs which we can compare to the number of items
        directly, as this set will equate to the items in the list.

        :param parent: parent to get rows under (not used)
        :param first: index of first item inserted
        :param last: index of last item inserted
        """
        # Loop through the indexes of inserted items, load widgets if not
        # already loaded. Each item index corresponds to a UUID index.
        for idx in range(first, last + 1):
            item = self.item(idx)
            if not isinstance(item, CustomListWidgetItem):
                # Convert to CustomListWidgetItem; PySide6 6.12 dropped the
                # QListWidgetItem copy constructor, so copy roles and flags.
                plain_item = item
                item = CustomListWidgetItem()
                role_data = self.model().itemData(self.model().index(idx, 0))
                for role, value in role_data.items():
                    item.setData(role, value, avoid_emit=True)
                item.setFlags(plain_item.flags())
                self.replaceItemAtIndex(idx, item)
            if item:
                data = item.data(Qt.ItemDataRole.UserRole)
                if data is None:
                    logger.debug(f"Attempted to insert item with None data. Idx: {idx}")
                    continue
                if getattr(data, "is_divider", False):
                    uuid = data["path"]
                    self.paths.insert(idx, uuid)
                    self.create_widget_for_item(item)
                    continue
                # Ensure the item's persisted list_type matches the destination list after insertion
                try:
                    data["list_type"] = self.list_type
                    item.setData(Qt.ItemDataRole.UserRole, data)
                except Exception:  # noqa: S110
                    pass
                uuid = data["path"]
                self.paths.insert(idx, uuid)
                self.item_added_signal.emit(uuid)
        # Update list signal if all items are loaded
        if len(self.paths) == self.count():
            # Update list with the number of items
            logger.debug(
                f"Emitting {self.list_type} list update signal after rows inserted [{self.count()}]"
            )
            self.list_update_signal.emit(str(self.count()))

    def handle_rows_removed(self, parent: QModelIndex, first: int, last: int) -> None:
        """
        This slot is called when rows are removed.
        Emit a signal with the count of objects remaining to update
        the count label. For some reason this seems to call twice on
        dragging and dropping multiple mods.

        The condition is required because when we `do_clear` or `do_import`,
        the existing list needs to be "wiped", and this counts as `n`
        calls to this function. When this happens, `self.paths` is
        cleared and `self.count()` remains at the previous number, so we can
        just check for equality here.

        :param parent: parent to get rows under (not used)
        :param first: index of first item removed (not used)
        :param last: index of last item removed (not used)
        """
        # Update list signal if all items are loaded
        if len(self.paths) == self.count():
            # Update list with the number of items
            logger.debug(
                f"Emitting {self.list_type} list update signal after rows removed [{self.count()}]"
            )
            self.list_update_signal.emit(str(self.count()))

    def get_item_widget_at_index(self, idx: int) -> QWidget | None:
        item = self.item(idx)
        if item:
            return self.itemWidget(item)
        return None

    # ── Divider helpers ──────────────────────────────────────────────

    def _show_divider_context_menu(
        self,
        item: CustomListWidgetItem,
        data: DividerData,
        pos_local: Any,
    ) -> bool:
        menu = QMenu()
        rename_action = menu.addAction(self.tr("Rename divider"))
        toggle_action = menu.addAction(
            self.tr("Expand") if data.collapsed else self.tr("Collapse")
        )
        menu.addSeparator()
        delete_action = menu.addAction(self.tr("Delete divider"))
        action = menu.exec_(self.mapToGlobal(pos_local))
        if action == rename_action:
            new_name, ok = QInputDialog.getText(
                self,
                self.tr("Rename Divider"),
                self.tr("New name:"),
                text=data.name,
            )
            if ok and new_name.strip():
                self.rename_divider(data.uuid, new_name.strip())
        elif action == toggle_action:
            self.toggle_divider_collapse(data.uuid)
        elif action == delete_action:
            self.remove_divider(data.uuid)
        return True

    def add_divider(self, index: int, name: str) -> None:
        uuid = generate_divider_uuid()
        data = DividerData(uuid=uuid, name=name)
        item = CustomListWidgetItem()
        item.setData(Qt.ItemDataRole.UserRole, data, avoid_emit=True)
        try:
            self.model().rowsInserted.disconnect(self.handle_rows_inserted)
        except TypeError:
            pass
        self.insertItem(index, item)
        self.paths.insert(index, uuid)
        self.create_widget_for_item(item)
        self.model().rowsInserted.connect(
            self.handle_rows_inserted, Qt.ConnectionType.QueuedConnection
        )
        self.apply_collapse_states()
        self.list_update_signal.emit(str(self.count()))

    def remove_divider(self, uuid: str) -> None:
        if uuid not in self.paths:
            return
        idx = self.paths.index(uuid)
        # Expand hidden items first so they become visible
        next_div = self._find_next_divider_index(idx + 1)
        for i in range(idx + 1, next_div):
            self.item(i).setHidden(False)
        self.paths.pop(idx)
        self.takeItem(idx)
        self._update_divider_mod_counts()
        self.list_update_signal.emit(str(self.count()))

    def rename_divider(self, uuid: str, new_name: str) -> None:
        if uuid not in self.paths:
            return
        idx = self.paths.index(uuid)
        item = self.item(idx)
        data = item.data(Qt.ItemDataRole.UserRole)
        data.name = new_name
        item.setData(Qt.ItemDataRole.UserRole, data, avoid_emit=True)
        widget = self.itemWidget(item)
        if isinstance(widget, DividerItemInner):
            widget.set_name(new_name)

    def toggle_divider_collapse(self, uuid: str) -> None:
        if uuid not in self.paths:
            return
        idx = self.paths.index(uuid)
        item = self.item(idx)
        data = item.data(Qt.ItemDataRole.UserRole)
        data.collapsed = not data.collapsed
        item.setData(Qt.ItemDataRole.UserRole, data, avoid_emit=True)
        widget = self.itemWidget(item)
        if isinstance(widget, DividerItemInner):
            widget.set_collapsed(data.collapsed)
        next_div = self._find_next_divider_index(idx + 1)
        for i in range(idx + 1, next_div):
            self.item(i).setHidden(data.collapsed)
        self._update_single_divider_mod_count(item)

    def _find_next_divider_index(self, start: int) -> int:
        for i in range(start, self.count()):
            d = self.item(i).data(Qt.ItemDataRole.UserRole)
            if getattr(d, "is_divider", False):
                return i
        return self.count()

    def _update_single_divider_mod_count(self, item: CustomListWidgetItem) -> None:
        idx = self.row(item)
        if idx < 0:
            return
        next_div = self._find_next_divider_index(idx + 1)
        count = next_div - idx - 1
        widget = self.itemWidget(item)
        if isinstance(widget, DividerItemInner):
            widget.set_mod_count(count)

    def _update_divider_mod_counts(self) -> None:
        for i in range(self.count()):
            item = self.item(i)
            data = item.data(Qt.ItemDataRole.UserRole)
            if getattr(data, "is_divider", False):
                self._update_single_divider_mod_count(item)

    def apply_collapse_states(self) -> None:
        """Hide/show items according to their preceding divider's collapsed state."""
        collapsed = False
        for i in range(self.count()):
            item = self.item(i)
            data = item.data(Qt.ItemDataRole.UserRole)
            if getattr(data, "is_divider", False):
                collapsed = data.collapsed
                widget = self.itemWidget(item)
                if isinstance(widget, DividerItemInner):
                    widget.set_collapsed(collapsed)
            else:
                hidden_by_filter = getattr(data, "hidden_by_filter", False)
                item.setHidden(collapsed or hidden_by_filter)
        self._update_divider_mod_counts()

    def get_dividers_data(self) -> list[dict[str, Any]]:
        """Return serialisable divider info for persistence."""
        result = []
        for i in range(self.count()):
            item = self.item(i)
            data = item.data(Qt.ItemDataRole.UserRole)
            if getattr(data, "is_divider", False):
                result.append(
                    {
                        "uuid": data.uuid,
                        "name": data.name,
                        "collapsed": data.collapsed,
                        "index": i,
                    }
                )
        return result

    def restore_dividers(self, dividers: list[dict[str, Any]]) -> None:
        """Re-insert dividers at saved positions after a list rebuild."""
        if not dividers:
            return
        # Disconnect model signals to avoid handle_rows_inserted duplicating uuids
        try:
            self.model().rowsInserted.disconnect(self.handle_rows_inserted)
        except TypeError:
            pass
        sorted_dividers = sorted(dividers, key=lambda d: d.get("index", 0))
        for div in sorted_dividers:
            idx = min(div.get("index", 0), self.count())
            uuid = div.get("uuid", generate_divider_uuid())
            data = DividerData(
                uuid=uuid,
                name=div.get("name", ""),
                collapsed=div.get("collapsed", False),
            )
            item = CustomListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, data, avoid_emit=True)
            self.insertItem(idx, item)
            self.paths.insert(idx, uuid)
        # Reconnect model signals
        self.model().rowsInserted.connect(
            self.handle_rows_inserted, Qt.ConnectionType.QueuedConnection
        )
        self.check_widgets_visible()
        self.apply_collapse_states()

    # ── End divider helpers ──────────────────────────────────────────

    def mod_changed_to(
        self, current: CustomListWidgetItem, previous: CustomListWidgetItem
    ) -> None:
        """
        Method to handle clicking on a row or navigating between rows with
        the keyboard. Look up the mod's data by uuid
        """
        if current is not None:
            data = current.data(Qt.ItemDataRole.UserRole)
            if getattr(data, "is_divider", False):
                return
            self.mod_info_signal.emit(data["path"], current)

    def mod_clicked(self, current: CustomListWidgetItem) -> None:
        """
        Method to handle clicking on a row. Necessary because `mod_changed_to` does not
        properly handle clicking on a previous selected item after clicking on an item
        in another list. For example, clicking on item 1 in the inactive list, then on item 2
        in the active list, then back to item 1 in the inactive list-- this method makes
        it so that mod info is updated as expected.
        """
        if current is not None:
            data = current.data(Qt.ItemDataRole.UserRole)
            if getattr(data, "is_divider", False):
                return
            self.mod_info_signal.emit(data["path"], current)
            mod = self.metadata_controller.get_mod(data["path"])
            logger.debug(
                f"USER ACTION: mod was clicked: [{data['path']}] {mod.name if mod else 'unknown'}"
            )

    def mod_double_clicked(self, item: CustomListWidgetItem) -> None:
        """
        Method to handle double clicking on a row.
        """
        data = item.data(Qt.ItemDataRole.UserRole)
        if getattr(data, "is_divider", False):
            self.toggle_divider_collapse(data.uuid)
            return
        self.key_press_signal.emit("DoubleClick")

    def rebuild_item_widget_from_uuid(self, uuid: str) -> None:
        if is_divider_uuid(uuid):
            return
        item_index = self.paths.index(uuid)
        item = self.item(item_index)
        logger.debug(f"Rebuilding widget for item {uuid} at index {item_index}")
        # Destroy the item's previous widget immediately. Recreate if the item is visible.
        widget = self.itemWidget(item)
        if widget:
            self.removeItemWidget(item)
        # If it is visible, create a new widget. Otherwise, allow lazy loading to handle this.
        if self.check_item_visible(item):
            self.create_widget_for_item(item)
        # If the current item is selected, update the info panel
        if self.currentItem() == item:
            self.mod_info_signal.emit(uuid, item)

    def _check_missing_dependencies(
        self, mod_data: ListedMod, package_ids_set: set[str]
    ) -> tuple[set[str], set[str]]:
        """Check for missing dependencies and alternative dependencies."""
        missing_deps: set[str] = set()
        alternative_deps: set[str] = set()
        if not isinstance(mod_data, AboutXmlMod):
            return missing_deps, alternative_deps
        consider_alternatives = self.metadata_controller.settings.use_alternative_package_ids_as_satisfying_dependencies
        for dep_id, dep_mod in mod_data.overall_rules.dependencies.items():
            alt_ids: set[str] = {str(a) for a in dep_mod.alternative_package_ids}

            satisfied = str(dep_id) in package_ids_set
            if not satisfied and consider_alternatives:
                satisfied = any(alt in package_ids_set for alt in alt_ids)
            if not satisfied and self._has_replacement(
                str(mod_data.package_id), str(dep_id), package_ids_set
            ):
                satisfied = True

            if not satisfied:
                missing_deps.add(str(dep_id))
                if consider_alternatives:
                    alt_candidates = {a for a in alt_ids if a not in package_ids_set}
                    alternative_deps.update(
                        alt_candidates if alt_candidates else alt_ids
                    )
        return missing_deps, alternative_deps

    def _check_incompatibilities(
        self, mod_data: ListedMod, package_ids_set: set[str]
    ) -> tuple[set[str], set[str]]:
        """Check for conflicting incompatibilities.

        :return: (declared, reverse_only) — declared are incompatibilities this
            mod declared itself; reverse_only are ones only declared by the
            other mod.
        """
        if not isinstance(mod_data, AboutXmlMod):
            return set(), set()
        # overall_rules.incompatible_with is the merged set from all rule sources
        all_incomp = {
            str(incomp)
            for incomp in mod_data.overall_rules.incompatible_with
            if str(incomp) in package_ids_set
        }
        # about_rules.incompatible_with is what the mod itself declared
        own_declared = {
            str(incomp)
            for incomp in mod_data.about_rules.incompatible_with
            if str(incomp) in package_ids_set
        }
        declared = all_incomp & own_declared
        reverse_only = all_incomp - own_declared
        return declared, reverse_only

    def _check_load_order_violations(
        self,
        mod_data: ListedMod,
        packageid_to_path: dict[str, str],
        current_mod_index: int,
    ) -> tuple[set[str], set[str]]:
        """Check for load order violations."""
        load_before_violations: set[str] = set()
        load_after_violations: set[str] = set()
        if not isinstance(mod_data, AboutXmlMod):
            return load_before_violations, load_after_violations
        # load_before: this mod should load BEFORE the listed mods
        # violation: this mod's index >= the other mod's index
        for pid in mod_data.overall_rules.load_before:
            pid_str = str(pid)
            if pid_str in packageid_to_path:
                other_path = packageid_to_path[pid_str]
                if other_path in self.paths and current_mod_index >= self.paths.index(
                    other_path
                ):
                    load_before_violations.add(pid_str)
        # load_after: this mod should load AFTER the listed mods
        # violation: this mod's index <= the other mod's index
        for pid in mod_data.overall_rules.load_after:
            pid_str = str(pid)
            if pid_str in packageid_to_path:
                other_path = packageid_to_path[pid_str]
                if other_path in self.paths and current_mod_index <= self.paths.index(
                    other_path
                ):
                    load_after_violations.add(pid_str)
        return load_before_violations, load_after_violations

    def _check_version_mismatch(self, uuid: str) -> bool:
        """Check if mod has version mismatch."""
        return self.metadata_controller.is_version_mismatch(uuid)

    def _check_use_this_instead(self, current_item_data: dict[str, Any]) -> bool:
        """Check if use_this_instead is applicable."""
        return bool(current_item_data["alternative"])

    def recalculate_internal_errors_warnings(self) -> tuple[str, str, int, int]:
        """
        Whenever the respective mod list has items added to it, or has
        items removed from it, or has items rearranged around within it,
        calculate the internal list errors / warnings for the mod list
        """
        logger.info(f"Recalculating {self.list_type} list errors / warnings")

        all_mods_metadata = self.metadata_controller.mods_metadata

        mod_uuids = [u for u in self.paths if not is_divider_uuid(u)]
        packageid_to_uuid: dict[str, str] = {}
        for uuid in mod_uuids:
            mod = all_mods_metadata.get(uuid)
            if isinstance(mod, AboutXmlMod):
                packageid_to_uuid[str(mod.package_id)] = uuid
        package_ids_set = set(packageid_to_uuid.keys())

        package_id_to_errors: dict[str, dict[str, None | set[str] | bool]] = {
            uuid: {
                "missing_dependencies": set() if self.list_type == "Active" else None,
                "alternative_dependencies": set()
                if self.list_type == "Active"
                else None,
                "conflicting_incompatibilities": (
                    set() if self.list_type == "Active" else None
                ),
                "reverse_incompatibilities": (
                    set() if self.list_type == "Active" else None
                ),
                "load_before_violations": set() if self.list_type == "Active" else None,
                "load_after_violations": set() if self.list_type == "Active" else None,
                "version_mismatch": True,
                "use_this_instead": set()
                if self.settings.external_use_this_instead_metadata_source != "None"
                else None,
            }
            for uuid in mod_uuids
        }

        num_warnings = 0
        total_warning_text = ""
        num_errors = 0
        total_error_text = ""

        # Load latest save package ids once for this run, only if feature enabled
        save_compare_enabled: bool = self.settings.show_save_comparison_indicators
        if save_compare_enabled:
            latest_save_ids = self._get_latest_save_package_ids()
        else:
            latest_save_ids = None

        # Compute the "recently updated" cutoff once for this run, only if enabled
        updated_enabled: bool = self.settings.mod_list_updated_indicator
        updated_cutoff: float = (
            datetime.now().timestamp()  # noqa: DTZ005
            - self.settings.mod_list_updated_threshold_days * 86400
            if updated_enabled
            else 0.0
        )

        # Load the startup impact report once for this run, only if enabled
        startup_impact_report: StartupImpactReport | None = None
        if self.settings.mod_list_startup_impact:
            try:
                cfg_path = self.settings.instances[
                    self.settings.current_instance
                ].config_folder
                startup_impact_report = load_startup_impact_report(cfg_path)
            except KeyError, AttributeError:
                startup_impact_report = None

        for uuid, mod_errors in package_id_to_errors.items():
            current_mod_index = self.paths.index(uuid)
            current_item = self.item(current_mod_index)
            if current_item is None:
                continue
            current_item_data = current_item.data(Qt.ItemDataRole.UserRole)
            if getattr(current_item_data, "is_divider", False):
                continue
            current_item_data["mismatch"] = False
            current_item_data.__dict__["soft_warning"] = False
            current_item_data["errors"] = ""
            current_item_data["warnings"] = ""
            # Mark active as new if not present in latest save; mark inactive as in_save if present in save
            if save_compare_enabled:
                try:
                    mod_obj = all_mods_metadata.get(uuid)
                    pkg_id = (
                        str(mod_obj.package_id)
                        if isinstance(mod_obj, AboutXmlMod)
                        else ""
                    )
                    is_in_save = (
                        pkg_id in latest_save_ids
                        if latest_save_ids is not None and pkg_id
                        else False
                    )
                    if self.list_type == "Active":
                        current_item_data.__dict__["is_new"] = not is_in_save
                        current_item_data.__dict__["in_save"] = False
                    else:
                        current_item_data.__dict__["is_new"] = False
                        current_item_data.__dict__["in_save"] = is_in_save
                except Exception:
                    current_item_data.__dict__["is_new"] = False
                    current_item_data.__dict__["in_save"] = False
            else:
                current_item_data.__dict__["is_new"] = False
                current_item_data.__dict__["in_save"] = False
            # Mark mods whose workshop update time falls within the threshold
            if updated_enabled:
                updated_timestamp = getattr(
                    current_item_data, "updated_timestamp", None
                )
                current_item_data.__dict__["is_recently_updated"] = bool(
                    updated_timestamp and updated_timestamp >= updated_cutoff
                )
            else:
                current_item_data.__dict__["is_recently_updated"] = False
            mod_data = all_mods_metadata.get(uuid)
            if mod_data is None:
                continue
            pkg_id_str = (
                str(mod_data.package_id) if isinstance(mod_data, AboutXmlMod) else ""
            )
            # Stamp the mod's startup impact from the Loading Progress report
            impact_entry = (
                startup_impact_report.find(pkg_id_str or None, mod_data.name)
                if startup_impact_report is not None
                else None
            )
            if impact_entry is not None and startup_impact_report is not None:
                current_item_data.__dict__["startup_impact_s"] = (
                    impact_entry.total_impact_s
                )
                current_item_data.__dict__["startup_impact_tooltip"] = (
                    self._build_startup_impact_tooltip(
                        impact_entry, startup_impact_report
                    )
                )
            else:
                current_item_data.__dict__["startup_impact_s"] = None
                current_item_data.__dict__["startup_impact_tooltip"] = ""
            # Check mod supportedversions against currently loaded version of game
            mod_errors["version_mismatch"] = self._check_version_mismatch(uuid)
            # Set an item's validity dynamically based on the version mismatch value
            if (
                pkg_id_str not in self.ignore_warning_list
                and not current_item_data["warning_toggled"]
            ):
                current_item_data["mismatch"] = mod_errors["version_mismatch"]
            else:
                # If a mod has been moved for eg. inactive -> active. We keep ignoring the warnings.
                # This makes sure to add the mod to the ignore list of the new modlist.
                # TODO: Check if toggle_warning method can add a mod to the ignore list
                # of both ModListWidgets (Active and Inactive) at the same time. Then we can remove some of this confusing code...
                if not current_item_data["warning_toggled"]:
                    if pkg_id_str in self.ignore_warning_list:
                        self.ignore_warning_list.remove(pkg_id_str)
                elif pkg_id_str not in self.ignore_warning_list:
                    self.ignore_warning_list.append(pkg_id_str)
            # Check for "Active" mod list specific errors and warnings
            if (
                self.list_type == "Active"
                and pkg_id_str
                and pkg_id_str not in self.ignore_warning_list
            ):
                # Use helper functions
                (
                    mod_errors["missing_dependencies"],
                    mod_errors["alternative_dependencies"],
                ) = self._check_missing_dependencies(mod_data, package_ids_set)
                (
                    mod_errors["conflicting_incompatibilities"],
                    mod_errors["reverse_incompatibilities"],
                ) = self._check_incompatibilities(mod_data, package_ids_set)
                (
                    mod_errors["load_before_violations"],
                    mod_errors["load_after_violations"],
                ) = self._check_load_order_violations(
                    mod_data, packageid_to_uuid, current_mod_index
                )
            # Calculate any needed string for errors
            tool_tip_text = ""
            # Build tooltip sections, conditionally include alternatives
            tooltip_sections = [
                ("missing_dependencies", self.tr("\nMissing Dependencies:")),
                ("conflicting_incompatibilities", self.tr("\nIncompatibilities:")),
                (
                    "reverse_incompatibilities",
                    self.tr("\nIncompatible (per other mod's rules):"),
                ),
            ]
            if self.metadata_controller.settings.use_alternative_package_ids_as_satisfying_dependencies:
                tooltip_sections.insert(
                    1,
                    (
                        "alternative_dependencies",
                        self.tr("\nAlternative Dependencies:"),
                    ),
                )

            for error_type, tooltip_header in tooltip_sections:
                if mod_errors[error_type]:
                    tool_tip_text += tooltip_header
                    errors = mod_errors[error_type]
                    assert isinstance(errors, set)
                    for key in errors:
                        # Try to resolve name from local metadata first, then steamdb
                        resolved_path = packageid_to_uuid.get(key, "")
                        resolved_mod = (
                            all_mods_metadata.get(resolved_path)
                            if resolved_path
                            else None
                        )
                        name = (
                            resolved_mod.name
                            if resolved_mod
                            else self.metadata_controller.steamdb_packageid_to_name.get(
                                key, key
                            )
                            # jscpd:ignore-start
                        )
                        tool_tip_text += f"\n  * {name}"
            # If missing dependency and/or incompatibility, add tooltip to errors
            current_item_data["errors"] = tool_tip_text
            # Calculate any needed string for warnings
            for error_type, tooltip_header in [
                ("load_before_violations", self.tr("\nShould be Loaded Before:")),
                ("load_after_violations", self.tr("\nShould be Loaded After:")),
            ]:
                if mod_errors[error_type]:
                    tool_tip_text += tooltip_header
                    errors = mod_errors[error_type]
                    assert isinstance(errors, set)
                    for key in errors:
                        # jscpd:ignore-end
                        resolved_path = packageid_to_uuid.get(key, "")
                        resolved_mod = (
                            all_mods_metadata.get(resolved_path)
                            if resolved_path
                            else None
                        )
                        name = (
                            resolved_mod.name
                            if resolved_mod
                            else self.metadata_controller.steamdb_packageid_to_name.get(
                                key, key
                            )
                        )
                        tool_tip_text += f"\n  * {name}"
            # Handle version mismatch behavior
            if (
                mod_errors["version_mismatch"]
                and pkg_id_str not in self.ignore_warning_list
            ):
                # Add tool tip to indicate mod and game version mismatch
                tool_tip_text += self.tr("\nMod and Game Version Mismatch")
                # Only soften when the mismatch is the sole warning on this mod
                has_other_warnings = (
                    bool(mod_errors["load_before_violations"])
                    or bool(mod_errors["load_after_violations"])
                    or self._check_use_this_instead(current_item_data)
                )
                if not has_other_warnings and (
                    self.metadata_controller.is_soft_version_mismatch(uuid)
                ):
                    current_item_data.__dict__["soft_warning"] = True
                    tool_tip_text += self.tr(
                        "\nWaylith provides compatibility stubs for 1.6"
                    )
            # Handle "use this instead" behavior
            if (
                self._check_use_this_instead(current_item_data)
                and pkg_id_str not in self.ignore_warning_list
            ):
                mod_errors["use_this_instead"] = True
                tool_tip_text += self.tr(
                    "\nAn alternative updated mod is recommended:\n{alternative}"
                ).format(alternative=current_item_data["alternative"])
            # Add to error summary if any missing dependencies or incompatibilities
            if self.list_type == "Active" and any(
                mod_errors[key]
                for key in [
                    "missing_dependencies",
                    "conflicting_incompatibilities",
                    "reverse_incompatibilities",
                ]
            ):
                num_errors += 1
                total_error_text += f"\n\n{mod_data.name}"
                total_error_text += "\n" + "=" * len(mod_data.name)
                total_error_text += tool_tip_text

            # Add to warning summary if any loadBefore or loadAfter violations, or version mismatch
            # Version mismatch is determined earlier without checking if the mod is in ignore_warning_list
            # so we have to check it again here in order to not display a faulty, empty version warning
            if (
                self.list_type == "Active"
                and pkg_id_str not in self.ignore_warning_list
                and any(
                    mod_errors[key]
                    for key in [
                        "load_before_violations",
                        "load_after_violations",
                        "version_mismatch",
                        "use_this_instead",
                    ]
                )
            ):
                num_warnings += 1
                total_warning_text += f"\n\n{mod_data.name}"
                total_warning_text += "\n============================="
                total_warning_text += tool_tip_text
            # Add tooltip to item data and set the data back to the item
            current_item_data["errors_warnings"] = tool_tip_text.strip()
            current_item_data["warnings"] = tool_tip_text[
                len(current_item_data["errors"]) :
            ].strip()
            current_item_data["errors"] = current_item_data["errors"].strip()
            current_item.setData(Qt.ItemDataRole.UserRole, current_item_data)
        logger.info(f"Finished recalculating {self.list_type} list errors and warnings")
        return total_error_text, total_warning_text, num_errors, num_warnings

    def _build_startup_impact_tooltip(
        self, entry: StartupImpactMod, report: StartupImpactReport
    ) -> str:
        """Build the tooltip for a mod's startup impact label."""
        lines = [
            self.tr("Startup impact: {time}").format(
                time=format_impact(entry.total_impact_s)
            )
        ]
        if entry.off_thread_total_impact_s > 0:
            lines.append(
                self.tr("Off-thread (loading screen): {time}").format(
                    time=format_impact(entry.off_thread_total_impact_s)
                )
            )
        top_metrics = sorted(
            entry.metrics.items(), key=lambda metric: metric[1], reverse=True
        )[:3]
        for category, seconds in top_metrics:
            if seconds <= 0:
                continue
            # Category keys look like "LoadingProgress.StartupImpact.LoadModXml"
            lines.append(f"    {category.rsplit('.', 1)[-1]}: {format_impact(seconds)}")
        measured = datetime.fromtimestamp(report.file_mtime).strftime("%Y-%m-%d %H:%M")  # noqa: DTZ006
        if report.loading_time_s > 0:
            lines.append(
                self.tr("Measured {datetime} — total game startup: {time}").format(
                    datetime=measured, time=format_impact(report.loading_time_s)
                )
            )
        else:
            lines.append(self.tr("Measured {datetime}").format(datetime=measured))
        return "\n".join(lines)

    def _get_latest_save_package_ids(self) -> set[str] | None:
        """Attempt to find the latest RimWorld save file in the configured instance and extract modIds.

        Returns a set of packageIds in the save, or None on failure. Cached per list instance.
        """
        # Respect setting: fully disable feature to avoid performance impact
        if not self.settings.show_save_comparison_indicators:
            return None
        if self._latest_save_package_ids is not None:
            return self._latest_save_package_ids

        try:
            # Config path typically points to the RimWorld config folder; Saves is sibling folder
            cfg_path = self.settings.instances[
                self.settings.current_instance
            ].config_folder
            if not cfg_path:
                return None
            saves_dir = Path(cfg_path).parent / "Saves"
            if not saves_dir.exists():
                # Try common default path
                pd = PlatformDirs(appname="RimWorld by Ludeon Studios", appauthor=False)
                candidate = Path(pd.user_data_dir).parent / "Saves"
                saves_dir = candidate if candidate.exists() else saves_dir

            if not saves_dir.exists():
                return None

            # Find latest .rws by modified time
            latest: Path | None = None
            latest_mtime = -1.0
            for p in saves_dir.glob("*.rws"):
                m = p.stat().st_mtime
                if m > latest_mtime:
                    latest_mtime = m
                    latest = p
            if latest is None:
                return None

            if fast_rimworld_xml_save_validation(str(latest)):
                ids_set = extract_xml_package_ids(str(latest))
            else:
                ids_set = set("Ludeon.RimWorld")
            # Normalize to lowercase
            self._latest_save_package_ids = {str(i).lower() for i in ids_set}
            return self._latest_save_package_ids
        except Exception:
            return None

    def _has_replacement(
        self, package_id: str, dep: str, package_ids_set: set[str]
    ) -> bool:
        # Get a list of mods that can replace this mod
        replacements = KNOWN_MOD_REPLACEMENTS.get(dep, set())
        # Return true if any of the above mods (replacements) are in the mod list
        # If no replacements exist for dep, returns false
        for replacement in replacements:
            if replacement in package_ids_set:
                logger.debug(
                    f"Missing dependency [{dep}] for [{package_id}] replaced with [{replacement}]"
                )
                return True
        return False

    def recreate_mod_list_and_sort(
        self,
        list_type: str,
        uuids: list[str],
        key: ModsPanelSortKey,
        descending: bool = False,
    ) -> None:
        """
        Reconstructs and sorts a mod list based on provided UUIDs and a sorting key.

        This method takes a list of mod UUIDs, sorts them according to the specified
        sorting key, and then recreates the mod list of the given type with the sorted order.

        Args:
            list_type (str): The type of mod list to recreate. ("Active", "Inactive")
            uuids (List[str]): The list of UUIDs representing the mods.
            key (ModsPanelSortKey): An enumeration value that determines the
                                     sorting criterion for the mods.
            descending (bool, optional): Whether to sort in descending order. Defaults to False.

        Returns:
            None
        """
        sorted_uuids = sort_paths(
            uuids,
            key=key,
            descending=descending,
            settings=self.settings,
        )
        self.recreate_mod_list(list_type, sorted_uuids, filtering=True)

    def recreate_mod_list(
        self, list_type: str, uuids: list[str], filtering: bool = False
    ) -> None:
        """
        Clear all mod items and add new ones from a dict.

        :param mods: dict of mod data
        :param filtering: if True, UUIDs are already sorted; skip sorting
        """
        logger.info(f"Internally recreating {list_type} mod list")
        # Skip sorting if UUIDs are already filtered/sorted (filtering=True)
        if not filtering:
            # Sort inactive mods using saved settings if enabled
            if list_type == "Inactive" and self.settings.save_inactive_mods_sort_state:
                sort_key = ModsPanelSortKey[self.settings.inactive_mods_sort_key]
                descending = self.settings.inactive_mods_sort_descending
                uuids = sort_paths(
                    uuids,
                    key=sort_key,
                    descending=descending,
                    settings=self.settings,
                )
            else:
                if list_type == "Inactive":
                    uuids = sort_paths(
                        uuids,
                        key=ModsPanelSortKey.FILESYSTEM_MODIFIED_TIME,
                        descending=True,
                        settings=self.settings,
                    )
        # Disable updates and disconnect model signals during rebuild
        self.setUpdatesEnabled(False)
        # Temporarily disconnect model signals to avoid cascading updates and duplicate items
        try:
            self.model().rowsInserted.disconnect(self.handle_rows_inserted)
        except TypeError:
            pass  # Signal not connected
        try:
            self.model().rowsAboutToBeRemoved.disconnect(self.handle_rows_removed)
        except TypeError:
            pass  # Signal not connected

        self.clear()
        self.paths = []
        if uuids:  # Insert data...
            for uuid_key in uuids:
                if is_divider_uuid(uuid_key):
                    continue
                _mod = self.metadata_controller.get_mod(uuid_key)
                mod_path = str(_mod.mod_path) if _mod and _mod.mod_path else uuid_key
                aux_metadata_controller = (
                    AuxMetadataController.get_or_create_cached_instance(
                        self.settings.aux_db_path
                    )
                )
                with aux_metadata_controller.Session() as aux_metadata_session:
                    aux_metadata_controller.get_or_create(
                        aux_metadata_session, mod_path
                    )
                    aux_metadata_controller.update(
                        aux_metadata_session, mod_path, outdated=False
                    )
                    list_item = CustomListWidgetItem(self)
                    data = CustomListWidgetItemMetadata(
                        path=uuid_key,
                        list_type=self.list_type,
                        aux_metadata_controller=aux_metadata_controller,
                        aux_metadata_session=aux_metadata_session,
                        settings=self.settings,
                    )
                    data.__dict__["show_tags"] = self.show_tags
                list_item.setData(Qt.ItemDataRole.UserRole, data)
                self.addItem(list_item)
                # When refreshing, update entry if needed?
            # Set uuids list to match the widget after all items are added
            self.paths = list(uuids)

        else:  # ...unless we don't have mods, at which point reenable updates and exit
            self.setUpdatesEnabled(True)
            # Reconnect model signals
            self.model().rowsInserted.connect(
                self.handle_rows_inserted, Qt.ConnectionType.QueuedConnection
            )
            self.model().rowsAboutToBeRemoved.connect(
                self.handle_rows_removed, Qt.ConnectionType.QueuedConnection
            )
            return

        # Reconnect model signals
        self.model().rowsInserted.connect(
            self.handle_rows_inserted, Qt.ConnectionType.QueuedConnection
        )
        self.model().rowsAboutToBeRemoved.connect(
            self.handle_rows_removed, Qt.ConnectionType.QueuedConnection
        )
        # Enable updates and repaint
        self.setUpdatesEnabled(True)
        self.repaint()
        # Load visible widgets after rebuild completes
        self.check_widgets_visible()
        # Emit signal to update counts and errors/warnings
        self.list_update_signal.emit(str(self.count()))

    def toggle_warning(self, packageid: str, uuid: str) -> None:
        logger.debug(f"Toggled warning icon for: {packageid}")
        current_mod_index = self.paths.index(uuid)
        item = self.item(current_mod_index)
        item_data = item.data(Qt.ItemDataRole.UserRole)
        if packageid not in self.ignore_warning_list:
            self.ignore_warning_list.append(packageid)
            item_data["warning_toggled"] = True
        else:
            self.ignore_warning_list.remove(packageid)
            item_data["warning_toggled"] = False
        # Update Aux DB
        aux_metadata_controller = AuxMetadataController.get_or_create_cached_instance(
            self.settings.aux_db_path
        )
        mod_path = item_data["path"]
        if not mod_path:
            logger.error(
                "Unable to retrieve uuid when saving toggle_warning to Aux DB."
            )
            return
        with aux_metadata_controller.Session() as aux_metadata_session:
            aux_metadata_controller.update(
                aux_metadata_session,
                mod_path,
                ignore_warnings=item_data["warning_toggled"],
            )
        item.setData(Qt.ItemDataRole.UserRole, item_data)
        self.recalculate_warnings_signal.emit()

    def change_mod_color(self, uuid: str, new_color: QColor) -> None:
        current_mod_index = self.paths.index(uuid)
        item = self.item(current_mod_index)
        item_data = item.data(Qt.ItemDataRole.UserRole)
        item_data["mod_color"] = new_color
        # Manual picks outrank category colors; the flag keeps styling
        # passes from overwriting the choice on the next refresh
        item_data["mod_color_hand_picked"] = True
        item.setData(Qt.ItemDataRole.UserRole, item_data)
        auxdb_update_mod_color(self.settings, uuid, new_color)

    def change_all_mod_colors(self, uuids: list[str], new_color: QColor) -> None:
        uuid_to_color: dict[str, QColor | None] = {}
        for uuid in uuids:
            current_mod_index = self.paths.index(uuid)
            item = self.item(current_mod_index)
            item_data = item.data(Qt.ItemDataRole.UserRole)
            item_data["mod_color"] = new_color
            item_data["mod_color_hand_picked"] = True
            item.setData(Qt.ItemDataRole.UserRole, item_data)
            uuid_to_color[uuid] = new_color
        auxdb_update_all_mod_colors(self.settings, uuid_to_color)

    def reset_mod_color(self, uuid: str) -> None:
        current_mod_index = self.paths.index(uuid)
        item = self.item(current_mod_index)
        item_data = item.data(Qt.ItemDataRole.UserRole)
        item_data["mod_color"] = None
        # A reset gives the category color back its rank
        item_data["mod_color_hand_picked"] = False
        # jscpd:ignore-start
        item.setData(Qt.ItemDataRole.UserRole, item_data)
        auxdb_update_mod_color(self.settings, uuid, None)

    def reset_all_mod_colors(self, uuids: list[str]) -> None:
        uuid_to_color: dict[str, QColor | None] = {}
        for uuid in uuids:
            current_mod_index = self.paths.index(uuid)
            # jscpd:ignore-end
            item = self.item(current_mod_index)
            item_data = item.data(Qt.ItemDataRole.UserRole)
            item_data["mod_color"] = None
            item_data["mod_color_hand_picked"] = False
            item.setData(Qt.ItemDataRole.UserRole, item_data)
            uuid_to_color[uuid] = None
        auxdb_update_all_mod_colors(self.settings, uuid_to_color)

    def change_mod_symbol(self, uuid: str, symbol: str) -> None:
        self.change_all_mod_symbols([uuid], symbol)

    def change_all_mod_symbols(self, uuids: list[str], symbol: str) -> None:
        """Give mods a symbol of their own; an empty one leaves them
        with none."""
        self._apply_mod_symbols(
            {uuid: symbol or None for uuid in uuids}, hand_picked=bool(symbol)
        )

    def reset_mod_symbol(self, uuid: str) -> None:
        self.reset_all_mod_symbols([uuid])

    def reset_all_mod_symbols(self, uuids: list[str]) -> None:
        """Drop the mods' own symbols, so that the symbols of their
        categories, where they have one, return."""
        self._apply_mod_symbols({uuid: None for uuid in uuids}, hand_picked=False)

    def _apply_mod_symbols(
        self, symbols: dict[str, str | None], hand_picked: bool
    ) -> None:
        """Store each mod's symbol on its row and in the auxiliary
        database."""
        for uuid, symbol in symbols.items():
            item = self.item(self.paths.index(uuid))
            item_data = item.data(Qt.ItemDataRole.UserRole)
            # A hand-picked symbol outranks its category's; the flag keeps
            # later styling passes from replacing it
            item_data["mod_symbol"] = symbol
            item_data["mod_symbol_hand_picked"] = hand_picked
            if not hand_picked:
                item_data["mod_symbol"] = _category_symbol_for(self.settings, uuid)
            item.setData(Qt.ItemDataRole.UserRole, item_data)
        auxdb_update_mod_symbols(self.settings, symbols)

    def get_common_selected_tags(self, uuids: list[str]) -> set[str]:
        common_tags: set[str] | None = None

        for uuid in uuids:
            tags = set(auxdb_get_mod_tags(self.settings, uuid))
            if common_tags is None:
                common_tags = tags
            else:
                common_tags &= tags

        return common_tags or set()

    def refresh_mod_tags_for_uuid(self, uuid: str) -> None:
        if uuid not in self.paths:
            return

        current_mod_index = self.paths.index(uuid)
        item = self.item(current_mod_index)
        item_data = item.data(Qt.ItemDataRole.UserRole)
        item_data["mod_tags"] = auxdb_get_mod_tags(self.settings, uuid)
        item_data.__dict__["show_tags"] = bool(
            item_data.__dict__.get("show_tags", False)
        )
        item.setData(Qt.ItemDataRole.UserRole, item_data)

        widget = self.itemWidget(item)
        if isinstance(widget, ModListItemInner):
            widget.set_tags_visible(
                item_data.__dict__["show_tags"], item_data["mod_tags"]
            )
            widget.setToolTip(widget.get_tool_tip_text())
            widget._resize_text_after_icon_toggle()

        if self.currentItem() == item:
            self.mod_info_signal.emit(uuid, item)

    def set_tags_visible(self, visible: bool) -> None:
        self.show_tags = visible

        for index in range(self.count()):
            item = self.item(index)
            item_data = item.data(Qt.ItemDataRole.UserRole)
            if item_data is None:
                continue

            item_data.__dict__["show_tags"] = visible
            item.setData(Qt.ItemDataRole.UserRole, item_data)

            widget = self.itemWidget(item)
            if isinstance(widget, ModListItemInner):
                widget.set_tags_visible(visible, item_data["mod_tags"])

    def replaceItemAtIndex(self, index: int, item: CustomListWidgetItem) -> None:
        """
        IMPORTANT: This is used to replace an item without triggering the rowsInserted signal and rowsAboutToBeRemoved signal.
        :param index: The index of the item to replace.
        :param item: The new item that will replace the old one.
        """
        # The rowsInserted signal should be removed from ALL slots and then reconnected to ALL slots.
        # This will have to be manually done below, unless we start tracking which slots that signal is connected to.

        # Check if the signal is connected before disconnecting
        try:
            self.model().rowsInserted.disconnect(self.handle_rows_inserted)
        except TypeError:
            pass  # Signal was not connected
        try:
            self.model().rowsAboutToBeRemoved.disconnect(self.handle_rows_removed)
        except TypeError:
            pass  # Signal was not connected

        # Perform the replacement
        self.takeItem(index)
        self.insertItem(index, item)
        # Ensure the item's metadata reflects this list's type after replacement
        try:
            data = item.data(Qt.ItemDataRole.UserRole)
            if data is not None:
                data["list_type"] = self.list_type
                item.setData(Qt.ItemDataRole.UserRole, data)
        except Exception:  # noqa: S110
            pass

        # Reconnect to ALL slots
        self.model().rowsInserted.connect(
            self.handle_rows_inserted, Qt.ConnectionType.QueuedConnection
        )
        self.model().rowsAboutToBeRemoved.connect(
            self.handle_rows_removed, Qt.ConnectionType.QueuedConnection
        )

    def _schedule_deferred_refresh(self) -> bool:
        """Schedule a deferred refresh after the current event finishes.

        Conversion actions rebuild the mod list, which clears and recreates
        items. Doing that synchronously while the triggering event (e.g. a
        context-menu action) is still being handled can crash. Deferring to
        the next event-loop tick avoids that.

        :return: True, indicating the action was handled.
        """
        QTimer.singleShot(0, self.refresh_signal.emit)
        return True


class ModsPanel(QWidget):
    """
    This class controls the layout and functionality for the
    active/inactive mods list panel on the GUI.
    """

    check_dependencies_signal = Signal()

    # OPTIMIZATION: Class-level constant for sort text to enum mapping
    # Centralizes the text->enum conversion logic
    # jscpd:ignore-start
    SORT_TEXT_TO_KEY_MAP = {  # noqa: RUF012
        "Name": ModsPanelSortKey.MODNAME,
        "Author": ModsPanelSortKey.AUTHOR,
        "Modified Time": ModsPanelSortKey.FILESYSTEM_MODIFIED_TIME,
        "Folder Size": ModsPanelSortKey.FOLDER_SIZE,
        "Version": ModsPanelSortKey.VERSION,
        "PackageId": ModsPanelSortKey.PACKAGEID,
        "Color": ModsPanelSortKey.MOD_COLOR,
        "Tags": ModsPanelSortKey.MOD_TAGS,
        "Workshop Updated": ModsPanelSortKey.MOD_UPDATED,
    }
    # jscpd:ignore-end

    # Note: combobox items store their corresponding `ModsPanelSortKey` in
    # userData; avoid index-based mappings which are fragile if ordering
    # changes or items are hidden.

    def update_sort_ui_from_settings(self) -> None:
        """
        Update the inactive mods sort UI elements from settings.

        Restores the saved sort key and direction to the UI combobox and button.
        """
        self.inactive_mods_sort_key = self.settings.inactive_mods_sort_key
        self.inactive_mods_sort_descending = self.settings.inactive_mods_sort_descending
        # Select the combo box entry by matching stored enum name to item userData
        try:
            desired_enum = ModsPanelSortKey[self.inactive_mods_sort_key]
        except Exception:
            desired_enum = ModsPanelSortKey.FILESYSTEM_MODIFIED_TIME
        idx = self.inactive_mods_sort_combobox.findData(desired_enum)
        if idx >= 0:
            self.inactive_mods_sort_combobox.setCurrentIndex(idx)
        else:
            fallback_idx = self.inactive_mods_sort_combobox.findData(
                ModsPanelSortKey.FILESYSTEM_MODIFIED_TIME
            )
            if fallback_idx >= 0:
                self.inactive_mods_sort_combobox.setCurrentIndex(fallback_idx)
        # Update sort order button text
        self.inactive_mods_sort_order_button.setText(
            self.tr("Desc") if self.inactive_mods_sort_descending else self.tr("Asc")
        )

    def __init__(
        self, settings: Settings, metadata_controller: MetadataController
    ) -> None:
        """
        Initialize the class.
        Create a ListWidget using the dict of mods. This will
        create a row for every key-value pair in the dict.
        """
        super().__init__()

        # Cache MetadataController instance and initialize panel
        logger.debug("Initializing ModsPanel")
        self.metadata_controller = metadata_controller
        self.settings = settings

        # Load inactive mods sort settings
        if self.settings.save_inactive_mods_sort_state:
            self.inactive_mods_sort_key = self.settings.inactive_mods_sort_key
            self.inactive_mods_sort_descending = (
                self.settings.inactive_mods_sort_descending
            )
        else:
            self.inactive_mods_sort_key = "FILESYSTEM_MODIFIED_TIME"
            self.inactive_mods_sort_descending = True

        # Background folder-size sorting state
        self._size_progress_dialog: QProgressDialog | None = None
        self._size_thread: QThread | None = None
        self._size_worker: FolderSizeWorker | None = None
        self._size_current_uuids: list[str] = []

        # Debounce timer for non-heavy sort operations
        self._sort_debounce_timer = QTimer()
        self._sort_debounce_timer.setSingleShot(True)
        self._sort_debounce_timer.timeout.connect(self._execute_pending_sort)
        self._pending_sort_params: (
            tuple[str, list[str], ModsPanelSortKey, bool] | None
        ) = None

        # Base layout with a splitter for resizable mod lists
        self.panel = QVBoxLayout()
        self.lists_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.lists_splitter.setChildrenCollapsible(False)
        self.lists_splitter.setHandleWidth(4)
        self.active_panel = QVBoxLayout()
        self.inactive_panel = QVBoxLayout()
        self.inactive_container = QWidget()
        self.inactive_container.setLayout(self.inactive_panel)
        self.active_container = QWidget()
        self.active_container.setLayout(self.active_panel)
        self.lists_splitter.addWidget(self.inactive_container)
        self.lists_splitter.addWidget(self.active_container)
        self.lists_splitter.setStretchFactor(0, 1)
        self.lists_splitter.setStretchFactor(1, 1)
        self.panel.addWidget(self.lists_splitter, 1)

        # Create the buttons layout
        self.button_panel = QHBoxLayout()
        # Create buttons frame
        self.button_panel_frame: QFrame = QFrame()
        self.button_panel_frame.setObjectName("MainWindowButtons")

        # Create and add Use This Instead button
        self.use_this_instead_button = QPushButton(
            self.tr('Check "Use This Instead" Database')
        )
        self.use_this_instead_button.setObjectName("UseThisInsteadButton")
        self.use_this_instead_button.clicked.connect(
            EventBus().use_this_instead_clicked.emit
        )
        self.button_panel.addWidget(self.use_this_instead_button)

        # Create and add Check Dependencies button
        self.check_dependencies_button: QPushButton = QPushButton(
            self.tr("Check Dependencies")
        )
        self.check_dependencies_button.setObjectName("CheckDependenciesButton")
        self.button_panel.addWidget(self.check_dependencies_button)
        self.check_dependencies_button.clicked.connect(
            self.check_dependencies_signal.emit
        )
        self.button_panel_frame.setLayout(self.button_panel)

        # Add the buttons frame below the lists panel
        self.panel.addWidget(self.button_panel_frame, 0)

        self.mode_filter_icon = QIcon(
            str(AppInfo().theme_data_folder / "default-icons" / "filter.png")
        )
        self.mode_filter_tooltip = self.tr("Hide Filter Disabled")
        self.mode_nofilter_icon = QIcon(
            str(AppInfo().theme_data_folder / "default-icons" / "nofilter.png")
        )
        self.mode_nofilter_tooltip = self.tr("Hide Filter Enabled")

        # ACTIVE mod list widget
        self.active_mods_label = QLabel(self.tr("Active [0]"))
        self.active_mods_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.active_mods_label.setObjectName("summaryValue")
        self.active_mods_list = ModListWidget(
            list_type="Active",
            settings=self.settings,
            metadata_controller=self.metadata_controller,
        )
        # Active mods search widgets
        self.active_mods_search_layout = QHBoxLayout()
        self.initialize_active_mods_search_widgets()

        # Add active mods widgets to layout
        self.active_panel.addWidget(self.active_mods_label)
        self.active_panel.addLayout(self.active_mods_search_layout)
        self.active_panel.addWidget(self.active_mods_list)

        # Add the errors summary frame below the active mods list
        self.active_panel.addWidget(self.errors_summary_frame)

        # Initialize inactive mods widgets
        self.inactive_mods_label = QLabel(self.tr("Inactive [0]"))
        self.inactive_mods_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.inactive_mods_label.setObjectName("summaryValue")
        self.inactive_mods_list = ModListWidget(
            list_type="Inactive",
            settings=self.settings,
            metadata_controller=self.metadata_controller,
        )

        # Inactive mods search layout
        self.inactive_mods_search_layout = QHBoxLayout()
        self.initialize_inactive_mods_search_widgets()

        # Add inactive mods widgets to layout
        self.inactive_panel.addWidget(self.inactive_mods_label)
        self.inactive_panel.addLayout(self.inactive_mods_search_layout)
        self.inactive_panel.addWidget(self.inactive_mods_list)

        # Connect signals and slots
        self.connect_signals()

        # Connect to settings changed to update sort UI
        EventBus().settings_have_changed.connect(self.update_sort_ui_from_settings)

        # Set the main layout for the widget
        self.setLayout(self.panel)

        logger.debug("Finished ModsPanel initialization")

    def initialize_active_mods_search_widgets(self) -> None:
        """Initialize widgets for active mods search layout."""
        self.active_mods_search_filter_state = True
        self.active_mods_search_mode_filter_button = QToolButton()
        self.active_mods_search_mode_filter_button.setIcon(self.mode_filter_icon)
        self.active_mods_search_mode_filter_button.setToolTip(self.mode_filter_tooltip)
        self.active_mods_search_mode_filter_button.clicked.connect(
            self.on_active_mods_mode_filter_toggle
        )
        self.active_mods_search = QLineEdit()
        self.active_mods_search.setClearButtonEnabled(True)
        self.active_mods_search.textChanged.connect(self.on_active_mods_search)
        self.active_mods_search.inputRejected.connect(self.on_active_mods_search_clear)
        self.active_mods_search.setPlaceholderText(self.tr("Search by..."))
        # Add explicit type annotation to help mypy
        self.active_mods_search_clear_button = cast(
            QToolButton, self.active_mods_search.findChild(QToolButton)
        )
        if not isinstance(self.active_mods_search_clear_button, QToolButton):
            raise TypeError("Could not find QToolButton in QLineEdit")
        self.active_mods_search_clear_button.setEnabled(True)
        self.active_mods_search_clear_button.clicked.connect(
            self.on_active_mods_search_clear
        )
        self.active_mods_search_filter: QComboBox = QComboBox()
        self.active_mods_search_filter.setObjectName("MainUI")
        self.active_mods_search_filter.setMaximumWidth(125)
        self.active_mods_search_filter.addItems(
            [
                self.tr("Name"),
                self.tr("Notes"),
                self.tr("Tags"),
                self.tr("PackageId"),
                self.tr("Author(s)"),
                self.tr("PublishedFileId"),
                self.tr("Version"),
            ]
        )
        self.active_mods_search_filter.currentTextChanged.connect(
            lambda: self.on_active_mods_search(self.active_mods_search.text())
        )

        # FilterButton replaces old source/type/tag filter widgets
        self.active_filter_button = FilterButton(self)
        self.active_filter_button.filter_panel.filters_changed.connect(
            lambda: self.signal_search_and_filters(
                # jscpd:ignore-start
                list_type="Active",
                pattern=self.active_mods_search.text(),
            )
        )

        # Кнопка показа тегов
        self.active_mods_show_tags_button = QToolButton()
        self.active_mods_show_tags_button.setCheckable(True)
        self.active_mods_show_tags_button.setText(self.tr("Tags"))
        self.active_mods_show_tags_button.setToolTip(self.tr("Show tags in mod list"))
        self.active_mods_show_tags_button.toggled.connect(
            self.on_active_mods_show_tags_toggled
        )

        # Active mods search layouts
        # jscpd:ignore-end
        self.active_mods_search_layout.addWidget(self.active_mods_search, 45)
        self.active_mods_search_layout.addWidget(self.active_mods_search_filter, 70)
        self.active_mods_search_layout.addWidget(self.active_filter_button)
        self.active_mods_search_layout.addWidget(self.active_mods_show_tags_button)
        self.active_mods_search_layout.addWidget(
            self.active_mods_search_mode_filter_button
        )
        # Active mods list Errors/warnings widgets
        self.errors_summary_frame: QFrame = QFrame()
        self.errors_summary_frame.setObjectName("errorFrame")
        self.errors_summary_layout = QVBoxLayout()
        self.errors_summary_layout.setContentsMargins(0, 0, 0, 0)
        self.errors_summary_layout.setSpacing(2)
        # Create horizontal layout for warnings and errors
        self.warnings_errors_layout = QHBoxLayout()
        self.warnings_errors_layout.setSpacing(2)
        self.warnings_icon: QLabel = QLabel()
        self.warnings_icon.setPixmap(_indicator_pixmap(ModListIcons.warning_icon()))
        self.warnings_text: AdvancedClickableQLabel = AdvancedClickableQLabel(
            self.tr("0 warnings")
        )
        self.warnings_text.setObjectName("summaryValue")
        self.warnings_text.setToolTip(self.tr("Click to only show mods with warnings"))
        self.errors_icon: QLabel = QLabel()
        self.errors_icon.setPixmap(_indicator_pixmap(ModListIcons.error_icon()))
        self.errors_text: AdvancedClickableQLabel = AdvancedClickableQLabel("0 errors")
        self.errors_text.setObjectName("summaryValue")
        self.errors_text.setToolTip(self.tr("Click to only show mods with errors"))
        self.warnings_layout = QHBoxLayout()
        self.warnings_layout.addWidget(self.warnings_icon, 1)
        self.warnings_layout.addWidget(self.warnings_text, 99)
        self.errors_layout = QHBoxLayout()
        self.errors_layout.addWidget(self.errors_icon, 1)
        self.errors_layout.addWidget(self.errors_text, 99)
        self.warnings_errors_layout.addLayout(self.warnings_layout, 50)
        self.warnings_errors_layout.addLayout(self.errors_layout, 50)

        # Add warnings/errors layout to main vertical layout
        self.errors_summary_layout.addLayout(self.warnings_errors_layout)

        # Add to the outer frame
        self.errors_summary_frame.setLayout(self.errors_summary_layout)
        self.errors_summary_frame.setHidden(True)
        # New mods label (next to warnings/errors)
        self.news_layout = QHBoxLayout()
        self.new_icon: QLabel = QLabel()
        self.new_icon.setPixmap(
            _indicator_pixmap(
                QIcon(str(AppInfo().theme_data_folder / "default-icons" / "new.png"))
            )
        )
        self.new_text: AdvancedClickableQLabel = AdvancedClickableQLabel(
            self.tr("0 new")
        )
        self.new_text.setObjectName("summaryValue")
        self.new_text.setToolTip(
            self.tr("Click to only show active mods not in latest save")
        )
        self.news_layout.addWidget(self.new_icon, 1)
        self.news_layout.addWidget(self.new_text, 99)
        self.warnings_errors_layout.addLayout(self.news_layout, 50)
        # Recently-updated mods label (next to new mods)
        self.updated_layout = QHBoxLayout()
        self.updated_icon: QLabel = QLabel()
        self.updated_icon.setPixmap(_indicator_pixmap(ModListIcons.updated_icon()))
        self.updated_text: AdvancedClickableQLabel = AdvancedClickableQLabel(
            self.tr("0 updated")
        )
        self.updated_text.setObjectName("summaryValue")
        self.updated_text.setToolTip(
            self.tr("Click to only show recently updated mods")
        )
        self.updated_layout.addWidget(self.updated_icon, 1)
        self.updated_layout.addWidget(self.updated_text, 99)
        self.warnings_errors_layout.addLayout(self.updated_layout, 50)

    def initialize_inactive_mods_search_widgets(self) -> None:
        """Initialize widgets for inactive mods search layout."""
        self.inactive_mods_search_filter_state = True
        self.inactive_mods_search_mode_filter_button = QToolButton()
        self.inactive_mods_search_mode_filter_button.setIcon(self.mode_filter_icon)
        self.inactive_mods_search_mode_filter_button.setToolTip(
            self.mode_filter_tooltip
        )
        self.inactive_mods_search_mode_filter_button.clicked.connect(
            self.on_inactive_mods_mode_filter_toggle
        )
        self.inactive_mods_search = QLineEdit()
        self.inactive_mods_search.setClearButtonEnabled(True)
        self.inactive_mods_search.textChanged.connect(self.on_inactive_mods_search)
        self.inactive_mods_search.inputRejected.connect(
            self.on_inactive_mods_search_clear
        )
        self.inactive_mods_search.setPlaceholderText(self.tr("Search by..."))
        # Add explicit type annotation to help mypy
        self.inactive_mods_search_clear_button = cast(
            QToolButton, self.inactive_mods_search.findChild(QToolButton)
        )
        if not isinstance(self.inactive_mods_search_clear_button, QToolButton):
            raise TypeError("Could not find QToolButton in QLineEdit")
        self.inactive_mods_search_clear_button.setEnabled(True)
        self.inactive_mods_search_clear_button.clicked.connect(
            self.on_inactive_mods_search_clear
        )
        self.inactive_mods_search_filter: QComboBox = QComboBox()
        self.inactive_mods_search_filter.setParent(self)
        self.inactive_mods_search_filter.setObjectName("MainUI")
        self.inactive_mods_search_filter.setMaximumWidth(140)
        # jscpd:ignore-start
        self.inactive_mods_search_filter.addItems(
            [
                self.tr("Name"),
                self.tr("Notes"),
                self.tr("Tags"),
                self.tr("PackageId"),
                self.tr("Author(s)"),
                self.tr("PublishedFileId"),
                self.tr("Version"),
            ]
        )
        self.inactive_mods_search_filter.currentTextChanged.connect(
            lambda: self.on_inactive_mods_search(self.inactive_mods_search.text())
        )

        # FilterButton replaces old source/type/tag filter widgets
        self.inactive_filter_button = FilterButton(self)
        # jscpd:ignore-end
        self.inactive_filter_button.filter_panel.filters_changed.connect(
            lambda: self.signal_search_and_filters(
                list_type="Inactive", pattern=self.inactive_mods_search.text()
            )
        )

        # Кнопка показа тегов
        self.inactive_mods_show_tags_button = QToolButton()
        self.inactive_mods_show_tags_button.setCheckable(True)
        self.inactive_mods_show_tags_button.setText(self.tr("Tags"))
        self.inactive_mods_show_tags_button.setToolTip(self.tr("Show tags in mod list"))
        self.inactive_mods_show_tags_button.toggled.connect(
            self.on_inactive_mods_show_tags_toggled
        )

        self.inactive_mods_sort_combobox: QComboBox = QComboBox()
        self.inactive_mods_sort_combobox.setParent(self)
        self.inactive_mods_sort_combobox.setObjectName("MainUI")
        self.inactive_mods_sort_combobox.setMaximumWidth(120)
        self.inactive_mods_sort_combobox.setToolTip(self.tr("Sort inactive mods by"))
        # Populate combobox with translated text and store the corresponding
        # ModsPanelSortKey enum in the userData for each item. Using userData
        # keeps the mapping stable across locales and if the visible text changes.
        self.inactive_mods_sort_combobox.addItem(
            self.tr("Name"), ModsPanelSortKey.MODNAME
        )
        self.inactive_mods_sort_combobox.addItem(
            self.tr("Author"), ModsPanelSortKey.AUTHOR
        )
        self.inactive_mods_sort_combobox.addItem(
            self.tr("Modified Time"), ModsPanelSortKey.FILESYSTEM_MODIFIED_TIME
        )
        self.inactive_mods_sort_combobox.addItem(
            self.tr("Folder Size"), ModsPanelSortKey.FOLDER_SIZE
        )
        self.inactive_mods_sort_combobox.addItem(
            self.tr("Version"), ModsPanelSortKey.VERSION
        )
        self.inactive_mods_sort_combobox.addItem(
            self.tr("PackageId"), ModsPanelSortKey.PACKAGEID
        )
        self.inactive_mods_sort_combobox.addItem(
            self.tr("Color"), ModsPanelSortKey.MOD_COLOR
        )
        self.inactive_mods_sort_combobox.addItem(
            self.tr("Tags"), ModsPanelSortKey.MOD_TAGS
        )
        self.inactive_mods_sort_combobox.addItem(
            self.tr("Workshop Updated"), ModsPanelSortKey.MOD_UPDATED
        )
        # Set initial combo box selection based on loaded settings by matching
        # the stored enum name to the item userData. Fall back to
        # FILESYSTEM_MODIFIED_TIME if the stored value is invalid.
        try:
            desired_enum = ModsPanelSortKey[self.inactive_mods_sort_key]
        except Exception:
            desired_enum = ModsPanelSortKey.FILESYSTEM_MODIFIED_TIME
        idx = self.inactive_mods_sort_combobox.findData(desired_enum)
        if idx >= 0:
            self.inactive_mods_sort_combobox.setCurrentIndex(idx)
        else:
            # Ensure at least a sensible default is selected
            fallback_idx = self.inactive_mods_sort_combobox.findData(
                ModsPanelSortKey.FILESYSTEM_MODIFIED_TIME
            )
            if fallback_idx >= 0:
                self.inactive_mods_sort_combobox.setCurrentIndex(fallback_idx)
        # Sort order toggle (Asc/Desc)
        self.inactive_sort_descending: bool = self.inactive_mods_sort_descending
        self.inactive_mods_sort_order_button: QToolButton = QToolButton()
        self.inactive_mods_sort_order_button.setParent(self)
        self.inactive_mods_sort_order_button.setObjectName("MainUI")
        self.inactive_mods_sort_order_button.setMaximumWidth(60)
        self.inactive_mods_sort_order_button.setToolTip(self.tr("Toggle sort order"))
        self.inactive_mods_sort_order_button.setText(
            self.tr("Desc") if self.inactive_mods_sort_descending else self.tr("Asc")
        )
        self.inactive_mods_search_layout.addWidget(self.inactive_mods_search, 45)
        self.inactive_mods_search_layout.addWidget(self.inactive_mods_search_filter, 70)
        self.inactive_mods_search_layout.addWidget(self.inactive_filter_button)
        self.inactive_mods_search_layout.addWidget(self.inactive_mods_show_tags_button)
        self.inactive_mods_search_layout.addWidget(
            self.inactive_mods_search_mode_filter_button
        )
        self.inactive_mods_search_layout.addWidget(
            self.inactive_mods_sort_combobox, 120
        )
        self.inactive_mods_search_layout.addWidget(self.inactive_mods_sort_order_button)

    def connect_signals(self) -> None:
        self.active_mods_list.list_update_signal.connect(
            self.on_active_mods_list_updated
        )
        self.inactive_mods_list.list_update_signal.connect(
            self.on_inactive_mods_list_updated
        )
        self.active_mods_list.recalculate_warnings_signal.connect(
            partial(self.recalculate_list_errors_warnings, list_type="Active")
        )
        self.inactive_mods_list.recalculate_warnings_signal.connect(
            partial(self.recalculate_list_errors_warnings, list_type="Inactive")
        )
        self.active_mods_list.tags_changed_signal.connect(
            self.refresh_all_tag_filter_selectors
        )
        self.inactive_mods_list.tags_changed_signal.connect(
            self.refresh_all_tag_filter_selectors
        )
        self.inactive_mods_sort_combobox.currentTextChanged.connect(
            self.on_inactive_mods_sort_changed
        )
        self.inactive_mods_sort_order_button.clicked.connect(
            self.on_inactive_mods_sort_order_toggled
        )

    def on_inactive_mods_sort_order_toggled(self) -> None:
        """
        Handle the Asc/Desc toggle button click for inactive mods sorting.

        Toggles the sort direction, updates the button label, saves the state
        if enabled, and re-sorts the list with the new direction.
        """
        # Toggle state and update button label
        self.inactive_sort_descending = not self.inactive_sort_descending
        self.inactive_mods_sort_order_button.setText(
            self.tr("Desc") if self.inactive_sort_descending else self.tr("Asc")
        )

        # Save if enabled
        if self.settings.save_inactive_mods_sort_state:
            self.settings.inactive_mods_sort_descending = self.inactive_sort_descending
            self.settings.save()

        # Apply updated sort direction - re-sort with new descending flag
        current_text = self.inactive_mods_sort_combobox.currentText()
        # Re-sort list with updated descending flag
        self.on_inactive_mods_sort_changed(current_text)

    @Slot(int, int)
    def _on_folder_size_progress(self, current: int, total: int) -> None:
        """
        Update the progress dialog during folder size calculation.

        Slot for FolderSizeWorker.progress signal. Updates the progress dialog
        with the current progress (current/total items processed).

        Args:
            current: Current number of items processed
            total: Total number of items to process
        """
        if hasattr(self, "_size_progress_dialog") and self._size_progress_dialog:
            self._size_progress_dialog.setMaximum(total)
            self._size_progress_dialog.setValue(current)

    @Slot(dict)
    def _on_folder_size_finished(self, sizes: dict[str, int]) -> None:
        """
        Handle completion of folder size calculation.

        Slot for FolderSizeWorker.finished signal. Sorts the inactive mods list
        by computed folder sizes, rebuilds the UI with the sorted order,
        and cleans up the background worker and progress dialog.

        Args:
            sizes: Dictionary mapping mod UUID -> folder size in bytes
        """
        try:
            # Sort and rebuild with visible progress to avoid post-close pause
            current_uuids: list[str] = getattr(self, "_size_current_uuids", [])
            sorted_uuids = sorted(
                current_uuids,
                key=lambda u: sizes.get(u, 0),
                reverse=self.inactive_sort_descending,
            )
            if hasattr(self, "_size_progress_dialog") and self._size_progress_dialog:
                self._size_progress_dialog.close()
                self._size_progress_dialog = None

            lw = self.inactive_mods_list
            # Disconnect model signals during rebuild to prevent cascading updates and duplicate items
            lw.setUpdatesEnabled(False)
            try:
                lw.model().rowsInserted.disconnect(lw.handle_rows_inserted)
            except TypeError:
                pass  # Signal not connected
            try:
                lw.model().rowsAboutToBeRemoved.disconnect(lw.handle_rows_removed)
            except TypeError:
                pass  # Signal not connected

            lw.clear()
            lw.paths = []

            # Get aux controller once for performance
            aux_metadata_controller = (
                AuxMetadataController.get_or_create_cached_instance(
                    self.settings.aux_db_path
                )
            )

            # OPTIMIZATION 1: Single DB session for all mods instead of per-mod
            with aux_metadata_controller.Session() as aux_metadata_session:
                for idx, uuid_key in enumerate(sorted_uuids, start=1):
                    list_item = CustomListWidgetItem(lw)
                    # Create metadata with aux controller to reduce lookups
                    data = CustomListWidgetItemMetadata(
                        path=uuid_key,
                        list_type=lw.list_type,
                        settings=self.settings,
                        aux_metadata_controller=aux_metadata_controller,
                        aux_metadata_session=aux_metadata_session,
                    )
                    data.__dict__["show_tags"] = lw.show_tags
                    list_item.setData(Qt.ItemDataRole.UserRole, data)
                    lw.addItem(list_item)
            lw.paths = sorted_uuids

            # Reconnect model signals
            lw.model().rowsInserted.connect(
                lw.handle_rows_inserted, Qt.ConnectionType.QueuedConnection
            )
            lw.model().rowsAboutToBeRemoved.connect(
                lw.handle_rows_removed, Qt.ConnectionType.QueuedConnection
            )
            lw.setUpdatesEnabled(True)
            lw.repaint()
            # Load visible widgets after rebuild completes
            lw.check_widgets_visible()
            # Emit signal to update counts and errors/warnings
            lw.list_update_signal.emit(str(lw.count()))
            self._apply_search_and_filters("Inactive", self.inactive_mods_search.text())
        finally:
            if hasattr(self, "_size_progress_dialog") and self._size_progress_dialog:
                self._size_progress_dialog.close()
                self._size_progress_dialog = None
            QApplication.restoreOverrideCursor()
            if hasattr(self, "_size_thread") and self._size_thread:
                # Let the thread finish asynchronously and clean up safely
                self._size_thread.quit()
                self._size_thread.deleteLater()
                self._size_thread = None
            if hasattr(self, "_size_worker") and self._size_worker:
                try:
                    self._size_worker.deleteLater()
                except Exception:  # noqa: S110
                    pass
                self._size_worker = None

    def _execute_pending_sort(self) -> None:
        """
        Execute the pending sort operation after debounce timer expires.

        Non-heavy sorts (Name, Author, etc.) are debounced to prevent rapid
        rebuilds. This method executes the actual sort after the debounce delay.

        Uses _pending_sort_params stored by on_inactive_mods_sort_changed.
        """
        if self._pending_sort_params:
            list_type, uuids, key, descending = self._pending_sort_params
            self._pending_sort_params = None
            # Get the appropriate list widget and call recreate_mod_list_and_sort
            mod_list = (
                self.active_mods_list
                if list_type == "Active"
                else self.inactive_mods_list
            )
            mod_list.recreate_mod_list_and_sort(list_type, uuids, key, descending)
            search = (
                self.active_mods_search
                if list_type == "Active"
                else self.inactive_mods_search
            )
            self._apply_search_and_filters(list_type, search.text())

    @staticmethod
    def _text_to_sort_key(text: str) -> ModsPanelSortKey:
        """
        Convert combobox text to sort key enum.

        Uses SORT_TEXT_TO_KEY_MAP constant for centralized text-to-enum mapping.
        Falls back to FILESYSTEM_MODIFIED_TIME if text is not found.

        Args:
            text: The selected sort option text from the combobox
                 (e.g., "Name", "Author", "Folder Size")

        Returns:
            ModsPanelSortKey enum corresponding to the text, or
            FILESYSTEM_MODIFIED_TIME if not found
        """
        return ModsPanel.SORT_TEXT_TO_KEY_MAP.get(
            text,
            ModsPanelSortKey.FILESYSTEM_MODIFIED_TIME,  # Default fallback
        )

    def on_inactive_mods_sort_changed(self, text: str) -> None:
        """
        Handle selection change in the inactive mods sort combobox.

        Determines whether to use background calculation (for folder size sorting)
        or debounced fast sorting (for other sorts). Folder size sorting requires
        filesystem I/O and is calculated in the background. Other sorts are fast
        data-only lookups and use debouncing to prevent rapid rebuilds.

        Args:
            text: The selected sort option text from the combobox
        """
        # Prefer the enum stored in the combobox itemData (userData). This is
        # robust across locales and reordering. Fall back to the text->enum map
        # if no userData is available.
        current_data = self.inactive_mods_sort_combobox.currentData()
        if isinstance(current_data, ModsPanelSortKey):
            sort_key = current_data
        else:
            # Fallback to text-based mapping for safety
            sort_key = self._text_to_sort_key(text)
        # Ensure we have a valid fallback (align with global default)
        if not isinstance(sort_key, ModsPanelSortKey):
            sort_key = ModsPanelSortKey.FILESYSTEM_MODIFIED_TIME

        # Get current list of paths to sort
        current_uuids = self.inactive_mods_list.paths.copy()
        if current_uuids:
            # Folder size sorting requires background calculation
            # Other sorts are fast data lookups using debounce
            is_heavy = sort_key == ModsPanelSortKey.FOLDER_SIZE
            if is_heavy:
                # Background calculation required for folder size sorting
                dlg = QProgressDialog(self.window())
                dlg.setLabelText(self.tr("Calculating folder sizes..."))
                dlg.setCancelButton(None)
                dlg.setRange(0, len(current_uuids))
                dlg.setMinimumDuration(0)
                dlg.setAutoClose(True)
                dlg.setAutoReset(False)
                dlg.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
                dlg.setValue(0)
                QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
                # Start worker thread
                thr = QThread(self)
                self._size_thread = thr
                self._size_current_uuids = current_uuids
                worker = FolderSizeWorker(current_uuids)
                self._size_worker = worker
                worker.moveToThread(thr)
                worker.progress.connect(self._on_folder_size_progress)
                worker.finished.connect(self._on_folder_size_finished)
                thr.started.connect(worker.run)
                thr.start()
                self._size_progress_dialog = dlg
                dlg.show()
            else:
                # Non-heavy sorts use debouncing to prevent rapid rebuilds
                # Store pending sort parameters
                self._pending_sort_params = (
                    "Inactive",
                    current_uuids,
                    sort_key,
                    self.inactive_sort_descending,
                )

                # Cancel pending sort and start new timer (200ms debounce delay)
                self._sort_debounce_timer.stop()
                self._sort_debounce_timer.start(200)

                # Save the sort key immediately if enabled
                if self.settings.save_inactive_mods_sort_state:
                    self.settings.inactive_mods_sort_key = sort_key.name
                    self.settings.save()
                self.inactive_mods_sort_key = sort_key.name

    def mod_list_updated(
        self, count: str, list_type: str, recalculate_list_errors_warnings: bool = True
    ) -> None:
        # If count is 'drop', it indicates that the update was just a drag and drop within the list
        if count != "drop":
            logger.info(f"{list_type} mod count changed to: {count}")
            self.update_count(list_type=list_type)
        if recalculate_list_errors_warnings:
            # Update the mod list widget errors and warnings
            self.recalculate_list_errors_warnings(list_type=list_type)

    def on_active_mods_list_updated(self, count: str) -> None:
        self.mod_list_updated(count=count, list_type="Active")

    def on_active_mods_search(self, pattern: str) -> None:
        self.signal_search_and_filters(
            list_type="Active",
            pattern=pattern,
        )

    def on_active_mods_search_clear(self) -> None:
        self.signal_clear_search(
            list_type="Active",
        )

    def on_active_mods_mode_filter_toggle(self) -> None:
        self.signal_search_mode_filter(list_type="Active")

    def on_inactive_mods_list_updated(self, count: str) -> None:
        self.mod_list_updated(count=count, list_type="Inactive")

    def on_inactive_mods_search(self, pattern: str) -> None:
        self.signal_search_and_filters(
            list_type="Inactive",
            pattern=pattern,
        )

    def on_inactive_mods_search_clear(self) -> None:
        self.signal_clear_search(
            list_type="Inactive",
        )

    def on_inactive_mods_mode_filter_toggle(self) -> None:
        self.signal_search_mode_filter(list_type="Inactive")

    def refresh_all_tag_filter_selectors(self) -> None:
        """Refresh the available tags in both filter panels from the aux DB."""
        try:
            tags = auxdb_get_all_tags(self.settings)
        except Exception as e:
            logger.debug(f"Unable to load tag filter list: {e}")
            tags = []
        self.active_filter_button.filter_panel.set_available_tags(tags)
        self.inactive_filter_button.filter_panel.set_available_tags(tags)
        self.signal_search_and_filters(
            list_type="Active",
            pattern=self.active_mods_search.text(),
        )
        self.signal_search_and_filters(
            list_type="Inactive",
            pattern=self.inactive_mods_search.text(),
        )

    def reset_all_filters_and_search(self, list_type: str) -> None:
        """Clear all filters and search text for the given list type."""
        if list_type == "Active":
            self.active_filter_button.filter_panel.clear()
        elif list_type == "Inactive":
            self.inactive_filter_button.filter_panel.clear()
        self.signal_clear_search(list_type=list_type)

    def on_mod_created(self, uuid: str) -> None:
        self.inactive_mods_list.append_new_item(uuid)

    def on_mod_deleted(self, uuid: str) -> None:
        if uuid in self.active_mods_list.paths:
            index = self.active_mods_list.paths.index(uuid)
            self.active_mods_list.takeItem(index)
            self.active_mods_list.paths.pop(index)
            self.update_count(list_type="Active")
        elif uuid in self.inactive_mods_list.paths:
            index = self.inactive_mods_list.paths.index(uuid)
            self.inactive_mods_list.takeItem(index)
            self.inactive_mods_list.paths.pop(index)
            self.update_count(list_type="Inactive")

    def on_mod_metadata_updated(self, uuid: str) -> None:
        if uuid in self.active_mods_list.paths:
            self.active_mods_list.rebuild_item_widget_from_uuid(uuid=uuid)
        elif uuid in self.inactive_mods_list.paths:
            self.inactive_mods_list.rebuild_item_widget_from_uuid(uuid=uuid)

    def recalculate_list_errors_warnings(self, list_type: str) -> None:
        """
        Update the errors/warnings summary frame with current mod list status.

        For Active mods: displays errors, warnings, and new mods count.
        For Inactive mods: only recalculates internal state (no display update).

        Args:
            list_type: "Active" or "Inactive" to specify which list to process
        """
        if list_type == "Active":
            # Ensure all visible items have their widgets properly loaded
            self.active_mods_list.check_widgets_visible()

            # Calculate internal errors and warnings for all mods in the list
            total_error_text, total_warning_text, num_errors, num_warnings = (
                self.active_mods_list.recalculate_internal_errors_warnings()
            )

            # Count new mods (not in latest save). Only if save comparison is enabled
            new_count = 0
            if self.settings.show_save_comparison_indicators:
                try:
                    for item in self.active_mods_list.get_all_mod_list_items():
                        if item.data(Qt.ItemDataRole.UserRole).__dict__.get(
                            "is_new", False
                        ):
                            new_count += 1
                except Exception:  # noqa: S110
                    pass

            # Count recently-updated mods. Only if the indicator is enabled
            updated_count = 0
            if self.settings.mod_list_updated_indicator:
                try:
                    for item in self.active_mods_list.get_all_mod_list_items():
                        if item.data(Qt.ItemDataRole.UserRole).__dict__.get(
                            "is_recently_updated", False
                        ):
                            updated_count += 1
                except Exception:  # noqa: S110
                    pass

            padding = " "
            has_errors_warnings = (
                total_error_text or total_warning_text or num_errors or num_warnings
            )

            # Show summary frame only if there are errors, warnings, new or updated mods
            self.errors_summary_frame.setHidden(
                not (has_errors_warnings or new_count > 0 or updated_count > 0)
            )

            # Update error and warning counts/tooltips (show 0 if none exist)
            self.warnings_text.setText(
                self.tr("{padding}{num} warning(s)").format(
                    padding=padding, num=num_warnings
                )
            )
            self.errors_text.setText(
                self.tr("{padding}{num} error(s)").format(
                    padding=padding, num=num_errors
                )
            )
            self.errors_icon.setToolTip(
                total_error_text.lstrip() if total_error_text else ""
            )
            self.warnings_icon.setToolTip(
                total_warning_text.lstrip() if total_warning_text else ""
            )

            # Update new mods display (icon and count)
            # Hide icon and text if no new mods, otherwise show with count
            self.new_icon.setHidden(new_count == 0)
            self.new_text.setHidden(new_count == 0)
            self.new_text.setText(
                self.tr("{padding}{count} new").format(padding=padding, count=new_count)
                if new_count > 0
                else self.tr("0 new")
            )

            # Update recently-updated mods display (icon and count)
            self.updated_icon.setHidden(updated_count == 0)
            self.updated_text.setHidden(updated_count == 0)
            self.updated_text.setText(
                self.tr("{padding}{count} updated").format(
                    padding=padding, count=updated_count
                )
                if updated_count > 0
                else self.tr("0 updated")
            )

            # First time and refresh: the slot will evaluate false and do nothing.
            # Purpose: triggers the _do_save_animation slot in main_content_panel
            EventBus().list_updated_signal.emit()
        else:
            # For Inactive list: only update internal state, no display updates
            self.inactive_mods_list.check_widgets_visible()
            self.inactive_mods_list.recalculate_internal_errors_warnings()

    def signal_clear_search(
        self,
        list_type: str,
    ) -> None:
        if list_type == "Active":
            self.active_mods_search.clear()
            self.signal_search_and_filters(
                list_type=list_type,
                pattern="",
            )
            self.active_mods_search.clearFocus()
        elif list_type == "Inactive":
            self.inactive_mods_search.clear()
            self.signal_search_and_filters(
                list_type=list_type,
                pattern="",
            )
            self.inactive_mods_search.clearFocus()

    def search_mod_notes(self, pattern: str, limit: int = 5000) -> set[str]:
        """Searches mod notes using fuzzy search, returning mod paths matching search pattern."""
        if not pattern.strip():
            return set()

        pattern = pattern.strip().lower()
        SEARCH_SQL = text("""
            SELECT path, user_notes
            FROM auxiliary_metadata
            LIMIT :limit;
        """)

        aux_metadata_controller = AuxMetadataController.get_or_create_cached_instance(
            self.settings.aux_db_path
        )
        with aux_metadata_controller.engine.connect() as conn:
            result = conn.execute(SEARCH_SQL, {"limit": limit})
            rows = result.fetchall()

        # TODO: Allow user to set fuzzy threshold?
        fuzz_threshold = 80 if len(pattern) > 5 else 70
        matching_paths = set[str]()
        for path, note in rows:
            path = cast(str, path)
            note = cast(str | None, note)
            note = (note or "").lower()

            score = fuzz.partial_ratio(pattern, note)
            if score >= fuzz_threshold:
                matching_paths.add(path)

        return matching_paths

    def signal_search_and_filters(
        self,
        list_type: str,
        pattern: str,
    ) -> None:
        """
        Performs a search and/or applies filters based on the given parameters.

        Called anytime the search bar text changes or the filters change.
        Filter state (source, type, tags) is read directly from the FilterPanel.

        :param list_type: The type of list to search within (Active or Inactive).
        :param pattern: The pattern to search for.
        """
        # Notify controller when search bar text or any filters change
        if list_type == "Active":
            EventBus().filters_changed_in_active_modlist.emit()
        elif list_type == "Inactive":
            EventBus().filters_changed_in_inactive_modlist.emit()
        self._apply_search_and_filters(list_type, pattern)

    def _apply_search_and_filters(self, list_type: str, pattern: str) -> None:
        """Evaluate current filters without notifying the controller of a change."""
        _filter: QComboBox
        filter_state: bool  # The 'Hide Filter' state
        uuids: list[str]
        fs: FilterState
        # Determine which list to filter
        if list_type == "Active":
            _filter = self.active_mods_search_filter
            filter_state = self.active_mods_search_filter_state
            uuids = self.active_mods_list.paths
            fs = self.active_filter_button.filter_panel.filter_state
        elif list_type == "Inactive":
            _filter = self.inactive_mods_search_filter
            filter_state = self.inactive_mods_search_filter_state
            uuids = self.inactive_mods_list.paths
            fs = self.inactive_filter_button.filter_panel.filter_state
        else:
            raise NotImplementedError(f"Unknown list type: {list_type}")

        # Compute whether any filters are active
        filters_active = bool(fs.has_active_filters() or pattern)

        # Evaluate the search filter state for the list
        search_filter = None
        if _filter.currentText() == self.tr("Name"):
            search_filter = "name"
        if _filter.currentText() == self.tr("Notes"):
            search_filter = "notes"
        elif _filter.currentText() == self.tr("Tags"):
            search_filter = "tags"
        elif _filter.currentText() == self.tr("PackageId"):
            search_filter = "packageid"
        elif _filter.currentText() == self.tr("Author(s)"):
            search_filter = "authors"
        elif _filter.currentText() == self.tr("PublishedFileId"):
            search_filter = "publishedfileid"
        elif _filter.currentText() == self.tr("Version"):
            search_filter = "version"
        # Filter the list using any search and filter state
        num_filtered = 0
        num_unfiltered = 0
        # Ensure `matches` is defined even if we don't call `search_mod_notes`.
        matches: set[str] = set()
        if pattern.strip() and (
            search_filter == "notes"
            or (
                search_filter == "name"
                and self.settings.include_mod_notes_in_mod_name_filter
            )
        ):
            matches = self.search_mod_notes(pattern)
        for idx, uuid in enumerate(uuids):
            item = (
                self.active_mods_list.item(idx)
                if list_type == "Active"
                else self.inactive_mods_list.item(idx)
            )
            if item is None:
                continue
            if is_divider_uuid(uuid):
                continue
            item_data = item.data(Qt.ItemDataRole.UserRole)
            if getattr(item_data, "is_divider", False):
                continue
            # Check if UUID exists in metadata before accessing
            if uuid not in self.metadata_controller.mods_metadata:
                continue
            mod_obj = self.metadata_controller.get_mod(uuid)
            if mod_obj is None:
                continue
            # Hide invalid items if enabled in settings
            if self.settings.hide_invalid_mods_when_filtering:
                invalid = item_data["invalid"]
                if invalid and filters_active:
                    item_data["filtered"] = True
                    item.setHidden(True)
                    continue
                elif invalid and not filters_active:
                    item_data["filtered"] = False
                    item.setHidden(False)
            item_filtered = False

            # Search pattern filtering
            if search_filter == "version" and pattern:
                versions = (
                    sorted(mod_obj.supported_versions)
                    if mod_obj.supported_versions
                    else []
                )
                if not versions or not any(
                    pattern.lower() in v.lower() for v in versions
                ):
                    item_filtered = True
            elif search_filter == "notes":
                if not pattern.strip():
                    item_filtered = False
                else:
                    _mod_path = str(mod_obj.mod_path) if mod_obj.mod_path else ""
                    item_filtered = _mod_path not in matches
            elif search_filter == "tags":
                tags_list = item_data["mod_tags"]
                if not pattern.strip():
                    item_filtered = False
                else:
                    item_filtered = not any(
                        pattern.lower() in tag.lower() for tag in tags_list
                    )
            # Filter by name and mod notes
            elif (
                pattern.strip()
                and search_filter == "name"
                and self.settings.include_mod_notes_in_mod_name_filter
            ):
                if not pattern.strip() or (
                    pattern and mod_obj.name and pattern.lower() in mod_obj.name.lower()
                ):
                    item_filtered = False
                else:
                    _mod_path = str(mod_obj.mod_path) if mod_obj.mod_path else ""
                    item_filtered = _mod_path not in matches
            elif pattern and search_filter == "name":
                if pattern.lower() not in mod_obj.name.lower():
                    item_filtered = True
            elif (
                pattern
                and search_filter == "packageid"
                and isinstance(mod_obj, AboutXmlMod)
            ):
                if pattern.lower() not in str(mod_obj.package_id).lower():
                    item_filtered = True
            elif (
                pattern
                and search_filter == "authors"
                and (
                    not isinstance(mod_obj, AboutXmlMod)
                    or not any(
                        pattern.lower() in author.lower() for author in mod_obj.authors
                    )
                )
            ):
                item_filtered = True

            # Source filtering (set-based from FilterState)
            if not item_filtered and fs.sources != FilterState.ALL_SOURCES:
                _type_to_source = {
                    ModType.LUDEON: "expansion",
                    ModType.STEAM_WORKSHOP: "workshop",
                    ModType.LOCAL: "local",
                    ModType.GIT: "local",
                    ModType.STEAM_CMD: "local",
                    ModType.UNKNOWN: "local",
                }
                data_source = _type_to_source.get(mod_obj.mod_type, "local")
                is_git = mod_obj.mod_type == ModType.GIT
                is_steamcmd = mod_obj.mod_type == ModType.STEAM_CMD
                source_match = False
                if data_source in fs.sources:
                    source_match = True
                if "git_repo" in fs.sources and is_git:
                    source_match = True
                if "steamcmd" in fs.sources and is_steamcmd:
                    source_match = True
                if not source_match:
                    item_filtered = True

            # Type filtering (string-based from FilterState)
            if not item_filtered and fs.mod_type != "all":
                is_csharp = mod_obj.c_sharp_mod
                if (
                    fs.mod_type == "csharp"
                    and not is_csharp
                    or fs.mod_type == "xml"
                    and is_csharp
                ):
                    item_filtered = True

            # User tag filtering (from FilterState)
            if not item_filtered and (fs.tags or fs.include_no_tags):
                tags_set = set(item_data["mod_tags"])
                if not fs.matches_tags(tags_set):
                    item_filtered = True

            # Check if the item should be filtered or hidden based on filter state
            if filter_state:
                item.setHidden(item_filtered)
                if item_filtered:
                    item_data["hidden_by_filter"] = True
                    item_filtered = False
                    num_filtered += 1
                else:
                    item_data["hidden_by_filter"] = False
                    num_unfiltered += 1
            else:
                item.setHidden(False)
                item_data["hidden_by_filter"] = False
                if item_filtered:
                    num_filtered += 1
                else:
                    num_unfiltered += 1

            # Update item data
            item_data["filtered"] = item_filtered
            item.setData(Qt.ItemDataRole.UserRole, item_data)

        self.direct_update_count(list_type, num_filtered, num_unfiltered)
        if list_type == "Active":
            self.active_mods_list.check_widgets_visible()
            self.active_mods_list.apply_collapse_states()
        else:
            self.inactive_mods_list.check_widgets_visible()

    def signal_search_mode_filter(self, list_type: str) -> None:
        if list_type == "Active":
            # Toggle the mode filter state
            self.active_mods_search_filter_state = (
                not self.active_mods_search_filter_state
            )
            # Update the icon based on the current state
            if self.active_mods_search_filter_state:
                self.active_mods_search_mode_filter_button.setIcon(
                    self.mode_filter_icon
                )  # Active state icon
                self.active_mods_search_mode_filter_button.setToolTip(
                    self.mode_filter_tooltip
                )  # Active state tooltip
            else:
                self.active_mods_search_mode_filter_button.setIcon(
                    self.mode_nofilter_icon
                )  # Inactive state icon
                self.active_mods_search_mode_filter_button.setToolTip(
                    self.mode_nofilter_tooltip
                )  # Inactive state tooltip
            pattern = self.active_mods_search.text()
        elif list_type == "Inactive":
            # Toggle the mode filter state
            self.inactive_mods_search_filter_state = (
                not self.inactive_mods_search_filter_state
            )
            # Update the icon based on the current state
            if self.inactive_mods_search_filter_state:
                self.inactive_mods_search_mode_filter_button.setIcon(
                    self.mode_filter_icon
                )  # Active state icon
                self.inactive_mods_search_mode_filter_button.setToolTip(
                    self.mode_filter_tooltip
                )  # Active state tooltip
            else:
                self.inactive_mods_search_mode_filter_button.setIcon(
                    self.mode_nofilter_icon
                )  # Inactive state icon
                self.inactive_mods_search_mode_filter_button.setToolTip(
                    self.mode_nofilter_tooltip
                )  # Inactive state tooltip
            pattern = self.inactive_mods_search.text()
        else:
            raise NotImplementedError(f"Unknown list type: {list_type}")

        self.signal_search_and_filters(list_type=list_type, pattern=pattern)

    def direct_update_count(
        self, list_type: str, filtered: int, unfiltered: int
    ) -> None:
        """
        This version of update_count allows you to pass in direct values.

        It does not calculate anything, only updates the label.
        """
        if filtered > 0:
            # If any filter is active, show how many mods are displayed out of total
            list_type_label = (
                self.tr("Active") if list_type == "Active" else self.tr("Inactive")
            )
            label = (
                self.active_mods_label
                if list_type == "Active"
                else self.inactive_mods_label
            )
            label.setText(f"{list_type_label} [{unfiltered}/{filtered + unfiltered}]")
        else:
            list_type_label = (
                self.tr("Active") if list_type == "Active" else self.tr("Inactive")
            )
            label = (
                self.active_mods_label
                if list_type == "Active"
                else self.inactive_mods_label
            )
            label.setText(f"{list_type_label} [{filtered + unfiltered}]")

    def update_count(self, list_type: str) -> None:
        # Calculate filtered items
        list_type_label = (
            self.tr("Active") if list_type == "Active" else self.tr("Inactive")
        )
        label = (
            self.active_mods_label
            if list_type == "Active"
            else self.inactive_mods_label
        )
        search = (
            self.active_mods_search
            if list_type == "Active"
            else self.inactive_mods_search
        )
        uuids = (
            self.active_mods_list.paths
            if list_type == "Active"
            else self.inactive_mods_list.paths
        )
        num_filtered = 0
        num_unfiltered = 0
        for idx in range(len(uuids)):
            if is_divider_uuid(uuids[idx]):
                continue
            item = (
                self.active_mods_list.item(idx)
                if list_type == "Active"
                else self.inactive_mods_list.item(idx)
            )
            if item is None:
                continue
            item_data = item.data(Qt.ItemDataRole.UserRole)
            if getattr(item_data, "is_divider", False):
                continue
            item_filtered = item_data["filtered"]

            if item.isHidden() or item_filtered:
                num_filtered += 1
            else:
                num_unfiltered += 1
        if search.text():
            label.setText(
                f"{list_type_label} [{num_unfiltered}/{num_filtered + num_unfiltered}]"
            )
        elif num_filtered > 0:
            # If any filter is active, show how many mods are displayed out of total
            label.setText(
                f"{list_type_label} [{num_unfiltered}/{num_filtered + num_unfiltered}]"
            )
        else:
            label.setText(f"{list_type_label} [{num_filtered + num_unfiltered}]")

    def _on_toggle_translation_status(self, enabled: bool) -> None:
        """
        Toggle the visibility of translation status indicators on mod list items.

        Args:
            enabled (bool): Whether to show or hide the indicators.
        """
        logger.info(f"Toggling translation status: {enabled}")

        # Update state on list widgets
        self.active_mods_list.show_translation_status = enabled
        self.inactive_mods_list.show_translation_status = enabled

        if enabled:
            # Build translation lookup table (packageId -> bool)
            # Find which mods have translations installed
            translation_lookup = self._build_translation_lookup()
            self.active_mods_list.translation_lookup = translation_lookup
            self.inactive_mods_list.translation_lookup = translation_lookup
        else:
            self.active_mods_list.translation_lookup = set()
            self.inactive_mods_list.translation_lookup = set()

        # Update visible items
        for mod_list in [self.active_mods_list, self.inactive_mods_list]:
            for i in range(mod_list.count()):
                item = mod_list.item(i)
                widget = mod_list.itemWidget(item)
                if isinstance(widget, ModListItemInner):
                    if enabled:
                        mod_path_str = widget.path
                        meta = self.metadata_controller.get_mod(mod_path_str)
                        if meta is None:
                            continue
                        pkg_id = (
                            str(meta.package_id)
                            if isinstance(meta, AboutXmlMod)
                            else ""
                        )

                        # Official expansions/DLCs have multilingual support built-in
                        is_official_expansion = meta.mod_type == ModType.LUDEON

                        # Check if this mod itself is a translation mod
                        is_translation_mod = False
                        pfid = meta.published_file_id
                        _steam_db = self.metadata_controller.steam_db
                        _steam_db_db = _steam_db.database if _steam_db else {}
                        if pfid and _steam_db_db:
                            steam_entry = _steam_db_db.get(pfid)
                            if steam_entry:
                                tag_set = {
                                    tag_item.get("tag", "").lower()
                                    for tag_item in steam_entry.tags
                                }
                                is_translation_mod = "translation" in tag_set

                        # Mark as localized if:
                        # 1. Official expansion/DLC (has built-in multilingual support)
                        # 2. Translation mod itself
                        # 3. Has an installed translation
                        has_translation = (
                            is_official_expansion
                            or is_translation_mod
                            or (pkg_id in self.active_mods_list.translation_lookup)
                        )
                        widget.update_translation_status(has_translation)
                    else:
                        widget.hide_translation_status()

    def _build_translation_lookup(self) -> set[str]:
        """
        Identify mods that have installed translations.

        Uses the same logic as _find_and_open_translations to check Steam Workshop metadata
        for installed translation mods based on:
        1. Translation tag in steamDB
        2. Dependency relationship via publishedfileid

        Returns:
            set[str]: A set of packageIds that have at least one translation mod installed.
        """
        translated_pkg_ids: set[str] = set()

        # Check if Steam metadata is available
        steam_db = self.metadata_controller.steam_db
        steam_db_database = steam_db.database if steam_db else {}
        if not steam_db_database:
            logger.warning(
                "Steam Workshop metadata database is not loaded for translation lookup"
            )
            return translated_pkg_ids

        # Get all installed mods
        all_local_metadata = self.metadata_controller.mods_metadata

        # Build a mapping: pfid -> packageId for all installed mods
        pfid_to_packageid: dict[str, str] = {}
        for meta in all_local_metadata.values():
            pfid = meta.published_file_id
            packageid = (
                str(meta.package_id).lower() if isinstance(meta, AboutXmlMod) else ""
            )
            if pfid and packageid:
                pfid_to_packageid[pfid] = packageid

        # Iterate through all installed mods to find translations
        for meta in all_local_metadata.values():
            pfid = meta.published_file_id

            # Skip if this mod doesn't have a publishedfileid (local-only mod)
            if not pfid:
                continue

            # Check if this mod exists in Steam metadata
            if pfid not in steam_db_database:
                continue

            steam_entry = steam_db_database[pfid]

            # Build tag set for fast lookups
            tag_set = {tag_item.get("tag", "").lower() for tag_item in steam_entry.tags}

            # Check if this mod has "translation" tag
            # jscpd:ignore-start
            if "translation" not in tag_set:
                continue

            # Check dependencies to find target mods
            # For each dependency, if it's an installed mod, mark it as having a translation
            for dep_pfid in steam_entry.dependencies:
                # Check if the dependency is an installed mod
                if dep_pfid in pfid_to_packageid:
                    target_packageid = pfid_to_packageid[dep_pfid]
                    translated_pkg_ids.add(target_packageid)
                    logger.debug(
                        f"Found translation {meta.name} for mod with packageId {target_packageid}"
                    )

        return translated_pkg_ids

    def on_active_mods_show_tags_toggled(self, checked: bool) -> None:
        """Toggle visibility of tags in active mods list."""
        # jscpd:ignore-end
        self.active_mods_list.set_tags_visible(checked)

    def on_inactive_mods_show_tags_toggled(self, checked: bool) -> None:
        """Toggle visibility of tags in inactive mods list."""
        self.inactive_mods_list.set_tags_visible(checked)

    def _on_auto_add_translations(self) -> None:
        """
        Automatically find and add translation mods for active mods.
        Uses Steam Workshop metadata to reliably identify translations.
        """
        logger.info("Auto-adding translation mods...")

        # Check if Steam metadata is available
        steam_db = self.metadata_controller.steam_db
        steam_db_database = steam_db.database if steam_db else {}
        if not steam_db_database:
            logger.warning(
                "Steam Workshop metadata database is not loaded for auto-add translations"
            )
            show_warning(
                self.tr("Database not available"),
                self.tr(
                    "Steam Workshop metadata database is not loaded. "
                    "Please build the database first using the Database Builder."
                ),
            )
            return

        active_uuids = [
            u for u in self.active_mods_list.paths if not is_divider_uuid(u)
        ]
        all_local_metadata = self.metadata_controller.mods_metadata

        # Build a mapping: pfid -> path for all installed mods
        pfid_to_uuid: dict[str, str] = {}
        for mod_path, meta in all_local_metadata.items():
            pfid = meta.published_file_id
            if pfid:
                pfid_to_uuid[pfid] = mod_path

        # Get active mods' publishedfileids
        active_pfids = set()
        for uuid in active_uuids:
            mod = all_local_metadata.get(uuid)
            if mod:
                pfid = mod.published_file_id
                if pfid:
                    active_pfids.add(pfid)

        mods_to_add: list[str] = []

        # Find translations for active mods
        for uuid, meta in all_local_metadata.items():
            if uuid in active_uuids:
                continue  # Already active

            pfid = meta.published_file_id

            # Skip if this mod doesn't have a publishedfileid (local-only mod)
            if not pfid:
                continue

            # Check if this mod exists in Steam metadata
            if pfid not in steam_db_database:
                continue

            steam_entry = steam_db_database[pfid]

            # Build tag set for fast lookups
            tag_set = {tag_item.get("tag", "").lower() for tag_item in steam_entry.tags}

            # Check if this mod has "translation" tag
            if "translation" not in tag_set:
                continue

            # Check if this translation targets any active mod
            targets_active_mod = False
            target_mod_name = ""
            for dep_pfid in steam_entry.dependencies:
                if dep_pfid in active_pfids:
                    targets_active_mod = True
                    # Get the target mod's name for similarity check
                    target_uuid = pfid_to_uuid.get(dep_pfid)
                    if target_uuid and target_uuid in all_local_metadata:
                        target_mod_name = all_local_metadata[target_uuid].name
                    logger.debug(
                        f"Found translation {meta.name} for active mod with pfid {dep_pfid}"
                    )
                    break

            if targets_active_mod:
                # Calculate similarity score to filter out false positives
                trans_name = meta.name
                similarity = self.active_mods_list._calculate_translation_similarity(
                    target_mod_name, trans_name
                )

                SIMILARITY_THRESHOLD = 0.5
                if similarity >= SIMILARITY_THRESHOLD:
                    mods_to_add.append(uuid)
                    logger.debug(
                        f"Translation '{trans_name}' passed similarity check "
                        f"(score: {similarity:.2f}) for mod '{target_mod_name}'"
                    )
                else:
                    logger.debug(
                        f"Filtered out translation '{trans_name}' due to low similarity "
                        f"(score: {similarity:.2f}) with mod '{target_mod_name}'"
                    )

        if not mods_to_add:
            show_warning(
                self.tr("No Translations Found"),
                self.tr(
                    "No applicable translation mods were found for your active mod list."
                ),
            )
            return

        # Add found mods to active list
        count = 0
        added_uuids: list[str] = []
        for uuid in mods_to_add:
            if uuid not in self.active_mods_list.paths:  # noqa: SIM102
                # Need to find the item in inactive list
                if uuid in self.inactive_mods_list.paths:
                    index = self.inactive_mods_list.paths.index(uuid)
                    item = self.inactive_mods_list.takeItem(
                        index
                    )  # This removes from list widget
                    self.inactive_mods_list.paths.pop(index)

                    self.active_mods_list.addItem(item)
                    # self.active_mods_list.paths is updated via handle_rows_inserted signal

                    # Ensure item data is updated (list_type)
                    data = item.data(Qt.ItemDataRole.UserRole)
                    if data:
                        data["list_type"] = "Active"
                        item.setData(Qt.ItemDataRole.UserRole, data)

                    count += 1
                    added_uuids.append(uuid)

        if count > 0:
            logger.info(f"Added {count} translation mods.")
            show_warning(
                self.tr("Translations Added"),
                self.tr(
                    "Successfully added {count} translation mods to the active list."
                ).format(count=count),
            )

            # Also update translation status indicators if enabled
            if self.active_mods_list.show_translation_status:
                self._on_toggle_translation_status(True)
        else:
            logger.info("No new translation mods added (maybe already active).")
            show_warning(
                self.tr("No New Translations"),
                self.tr("All found translation mods are already active."),
            )
