from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, cast

from PySide6.QtCore import QCoreApplication, QEvent, Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from app.utils import mod_marks
from app.utils.categories_utils import load_categories
from app.views.main_content_panel import MainContent
from app.views.modern.modern_mod_info_panel import ModernModInfoPanel
from app.views.modern.modern_mods_table import (
    GradientColor,
    ModernModsTable,
)
from app.views.modern.modern_theme import current_palette, forget_palette
from app.views.mods_panel import ModListItemInner

if TYPE_CHECKING:
    from app.controllers.metadata_controller import MetadataController
    from app.models.settings import Settings
    from app.views.settings_dialog import SettingsDialog


class ModernShell(QFrame):
    """The Modern UI's outer frame.

    It fills its stylesheet from the theme RimSort is showing and
    refills it whenever Qt announces a style change, so switching
    themes restyles the profile without a restart.
    """

    theme_changed = Signal()

    # True while the frame adopts a stylesheet, which announces a
    # style change of its own
    _restyling = False

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("ModernMainPanel")

    def apply_theme(self) -> None:
        """Probe the theme in effect and adopt its colors."""
        stylesheet = current_palette().stylesheet()
        self._restyling = True
        try:
            if stylesheet != self.styleSheet():
                self.setStyleSheet(stylesheet)
        finally:
            self._restyling = False
        self.theme_changed.emit()

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() not in (
            QEvent.Type.StyleChange,
            QEvent.Type.PaletteChange,
        ):
            return
        # Adopting a stylesheet announces a style change of its own;
        # that one is already the new theme
        if self._restyling:
            return
        forget_palette()
        self.apply_theme()


class ModernMainContent(MainContent):
    """The "RimSort - Modern UI" profile's main content panel.

    It subclasses the classic MainContent, so every signal, controller
    hook and attribute the main window wires keeps working. The classic
    pieces move into a three-panel layout: the ModInfoPanel on the left,
    the ModernModsTable in the center, and the active mod list on the
    right.

    The classic ModsPanel stays alive without being mounted, since its
    inactive list holds the data behind the table's checkboxes; the
    window's footer buttons (Refresh, Sort, Save, Run) act on the same
    lists as before.
    """

    def __init__(
        self,
        settings: Settings,
        metadata_controller: MetadataController,
        show_settings_dialog: Callable[..., None] | None = None,
        settings_dialog: SettingsDialog | None = None,
    ) -> None:
        super().__init__(
            settings=settings,
            metadata_controller=metadata_controller,
            show_settings_dialog=show_settings_dialog,
            settings_dialog=settings_dialog,
        )
        self.categories = load_categories(settings.categories_file)
        self._swap_in_modern_info_panel()
        self._build_modern_shell()

    def _swap_in_modern_info_panel(self) -> None:
        """Put the Modern profile's own ModInfoPanel subclass in the left
        panel's place. It keeps the classic panel's attributes and
        signals, so the classic profile, which mounts the base class, is
        left as it is."""
        self.mod_info_panel = ModernModInfoPanel(
            settings=self.settings,
            metadata_controller=self.metadata_controller,
            active_uuids_provider=lambda: list(self.mods_panel.active_mods_list.paths),
        )
        self.mod_info_container = QWidget()
        self.mod_info_container.setLayout(self.mod_info_panel.panel)
        self.mod_info_container.setMinimumWidth(280)

    def _build_modern_shell(self) -> None:
        # The classic frame stays referenced: it is unmounted, but parts of
        # the data wiring still lead into it.
        self._classic_frame = self.main_layout_frame

        shell = ModernShell()
        # The shell claims the whole window: left to its size hint, it would
        # leave the bottom half empty.

        shell.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        shell_layout = QVBoxLayout(shell)
        shell_layout.setContentsMargins(8, 8, 8, 8)
        shell_layout.setSpacing(0)

        # All three sections resize by drag on their shared edges.
        shell_splitter = QSplitter(Qt.Orientation.Horizontal)
        shell_splitter.setChildrenCollapsible(False)
        shell_splitter.setHandleWidth(6)

        # Left panel: the mod information panel
        left_panel = QFrame()
        left_panel.setObjectName("ModernLeftPanel")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(10, 10, 10, 10)
        left_layout.setSpacing(6)
        left_layout.addWidget(self.mod_info_container, 1)

        # Center panel: the all-mods table
        center_panel = QFrame()
        center_panel.setObjectName("ModernCenterPanel")
        center_layout = QVBoxLayout(center_panel)
        center_layout.setContentsMargins(0, 0, 0, 0)
        self.mods_table = ModernModsTable(
            self.settings, self.mods_panel, self.categories
        )
        center_layout.addWidget(self.mods_table)

        # Below the table: the Use This Instead and Check Dependencies
        # buttons, kept to the right half of the width with a margin from
        # the frame
        center_footer = QHBoxLayout()
        center_footer.setContentsMargins(0, 0, 6, 6)
        center_footer.setSpacing(4)
        center_footer.addStretch(2)
        for button in (
            self.mods_panel.use_this_instead_button,
            self.mods_panel.check_dependencies_button,
        ):
            button.setMinimumWidth(0)
            policy = button.sizePolicy()
            policy.setHorizontalPolicy(QSizePolicy.Policy.Expanding)
            button.setSizePolicy(policy)
            center_footer.addWidget(button, 1)
            center_footer.setStretchFactor(button, 1)
        center_layout.addLayout(center_footer)

        # Right panel: the active list, dragged into load order as before
        right_panel = QFrame()
        right_panel.setObjectName("ModernRightPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(10, 10, 10, 10)
        right_layout.setSpacing(6)
        right_header_row = QHBoxLayout()
        # The classic panel's own words for these, read through its class
        right_header = QLabel(QCoreApplication.translate("ModsPanel", "Active"))
        right_header.setObjectName("ModernPanelHeader")
        self.active_count_label = QLabel("")
        self.active_count_label.setObjectName("ModernPanelSublabel")
        right_header_row.addWidget(right_header)
        right_header_row.addSpacing(8)
        right_header_row.addWidget(self.active_count_label)
        right_header_row.addStretch()
        right_layout.addLayout(right_header_row)

        # The active list's own search widgets, so the classic search drives
        # it unchanged; the tag filter button and the hide-filter eye are
        # left out.
        right_search_row = QHBoxLayout()
        right_search_row.setSpacing(4)
        right_search_row.addWidget(self.mods_panel.active_mods_search, 1)
        right_search_row.addWidget(self.mods_panel.active_mods_search_filter)
        # The field list drops the classic "Notes" option
        notes_index = self.mods_panel.active_mods_search_filter.findText(
            QCoreApplication.translate("ModsPanel", "Notes")
        )
        if notes_index >= 0:
            self.mods_panel.active_mods_search_filter.removeItem(notes_index)
        # The search filter button, wired as the classic active list wires
        # it
        right_search_row.addWidget(self.mods_panel.active_filter_button)
        right_layout.addLayout(right_search_row)
        right_layout.addWidget(self.mods_panel.active_mods_list, 1)

        # The classic Warnings, Errors, New and Updated icons and labels, at
        # the bottom of the panel
        summary_row = QHBoxLayout()
        summary_row.setSpacing(10)
        for icon_name, text_name in (
            ("warnings_icon", "warnings_text"),
            ("errors_icon", "errors_text"),
            ("new_icon", "new_text"),
            ("updated_icon", "updated_text"),
        ):
            icon = getattr(self.mods_panel, icon_name, None)
            text = getattr(self.mods_panel, text_name, None)
            if icon is not None:
                summary_row.addWidget(icon)
            if text is not None:
                summary_row.addWidget(text)
        summary_row.addStretch()
        right_layout.addLayout(summary_row)

        shell_splitter.addWidget(left_panel)
        shell_splitter.addWidget(center_panel)
        shell_splitter.addWidget(right_panel)
        shell_splitter.setSizes([320, 880, 320])
        shell_layout.addWidget(shell_splitter)

        # Wire the table into the same info-panel slot the classic lists use
        self.mods_table.mod_info_signal.connect(
            getattr(self, "_MainContent__mod_list_slot")  # noqa: B009
        )
        self.mods_table.active_count_changed.connect(
            lambda count: self.active_count_label.setText(f"{count}")
        )
        self.mods_table.refresh_finished.connect(self._tint_active_rows)
        self._sync_active_count()
        # The colors come from the theme, after the panels exist
        shell.theme_changed.connect(self._on_theme_changed)
        shell.apply_theme()

        # The main window mounts main_layout_frame; hand it the shell
        self.main_layout_frame = shell

    def _on_theme_changed(self) -> None:
        """Hand a new theme's colors to the panels that paint their
        own details."""
        self.mods_table.retheme()
        if isinstance(self.mod_info_panel, ModernModInfoPanel):
            self.mod_info_panel.retheme()

    def _sync_active_count(self) -> None:
        count = len(self.mods_panel.active_mods_list.paths)
        self.active_count_label.setText(f"{count}")

    def _tint_active_rows(self) -> None:
        """Give each active row its category's color, painted as the
        settings say, and keep the row's widget clear of the checkbox
        column."""
        list_widget = self.mods_panel.active_mods_list
        for row in range(list_widget.count()):
            item = list_widget.item(row)
            if item is None:
                continue
            widget = list_widget.itemWidget(item)
            if not isinstance(widget, ModListItemInner):
                continue
            data = item.data(Qt.ItemDataRole.UserRole)
            if data is None:
                continue
            uuid = data.path
            category = self.mods_table.resolve_category(uuid)
            # Push the row content past the checkbox column, which the
            # widget body otherwise overlaps
            layout = widget.layout()
            if layout is not None:
                margins = layout.contentsMargins()
                layout.setContentsMargins(
                    4, margins.top(), margins.right(), margins.bottom()
                )
            # The widget sits two pixels left of the row, toward the
            # checkboxes; its place is taken from the row's own geometry, so
            # repeated passes do not move it further.
            row_rect = list_widget.visualItemRect(item)
            if row_rect.isValid():
                widget.move(row_rect.left() - 2, row_rect.y())
            widget.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            # A row with a hand-picked color keeps it; the pass has only
            # moved its geometry so far.
            if getattr(data, "mod_color_hand_picked", False):
                continue
            if category["name"] == "Uncategorized":
                data["mod_color"] = None
                widget.mod_color = None
                widget.setStyleSheet("")
                continue
            has_symbol = bool(getattr(data, "mod_symbol", None))
            if self.settings.modern_ui_active_mod_style == "default":
                # The default style takes the category's color as a plain
                # QColor: a gradient in this path paints black bars.
                color = QColor(category["color"])
                widget.show_mod_color(color, has_symbol)
                data["mod_color"] = color
                data.mod_color_plain = color
                continue
            # Keep the chosen color's own brightness; only drain the
            # excess saturation so bright colors stay bright
            hue, sat, val, _ = cast(
                tuple[float, float, float, float],
                QColor(category["color"]).getHsvF(),
            )
            if hue < 0:
                hue, sat = 0.0, 0.0
            color = QColor.fromHsvF(hue, min(sat * 0.75, 0.60), max(val, 0.45)).lighter(
                110
            )
            # The plain color rides along for the center table's rows
            data.mod_color_plain = color
            data["mod_color"] = color
            stylesheet = None
            if self.settings.modern_ui_active_mod_style == "double_gradient":
                # Centered fade: strongest at the middle of the row,
                # fading to nothing toward both edges
                css = (
                    "qlineargradient(x1:0, y1:0, x2:1, y2:0,"
                    f" stop:0 rgba({color.red()}, {color.green()}, {color.blue()}, 0),"
                    f" stop:0.5 rgba({color.red()}, {color.green()}, {color.blue()}, 60),"
                    f" stop:1 rgba({color.red()}, {color.green()}, {color.blue()}, 0))"
                )
                data["mod_color"] = GradientColor(css)
                stylesheet = f"background: {css};"
            # The row paints the plain color the way its settings say,
            # and the gradient takes the plain color's place on it. Where
            # the color has moved onto the row's symbol the row keeps the
            # plain color, since it paints no gradient
            widget.show_mod_color(color, has_symbol, stylesheet)
            if stylesheet is None or mod_marks.color_stays_on_the_row(
                self.settings, has_symbol
            ):
                widget.mod_color = data["mod_color"]
