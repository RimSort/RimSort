from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, cast

from PySide6.QtCore import QCoreApplication, QEvent, QObject, Qt, Signal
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
from app.utils.event_bus import EventBus
from app.views.main_content_panel import MainContent
from app.views.modern.modern_mod_info_panel import ModernModInfoPanel
from app.views.modern.modern_mods_table import (
    CheckOutlineDelegate,
    GradientColor,
    ModernModsTable,
)
from app.views.modern.modern_theme import current_palette, forget_palette
from app.views.mods_panel import ModListItemInner
from app.views.search_guide import make_search_guide_button

if TYPE_CHECKING:
    from app.controllers.metadata_controller import MetadataController
    from app.models.settings import Settings
    from app.views.mods_panel import CustomListWidgetItem, ModListWidget
    from app.views.settings_dialog import SettingsDialog

# The three panels' designed widths; Panel Width lets the table grow only to the center's share
_PANE_WIDTHS = (400, 820, 300)


class ModernShell(QFrame):
    """The Modern UI's outer frame.

    It fills its stylesheet from the theme RimSort is showing and
    refills it whenever Qt announces a style change, so switching
    themes restyles the profile without a restart.
    """

    theme_changed = Signal()

    # True while the frame adopts a stylesheet, which announces a style change of its own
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
        # Adopting a stylesheet announces a style change of its own, already the new theme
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
        # Narrow enough to give the table room, wide enough for a mod's path to stay on its line
        self.mod_info_container.setMinimumWidth(320)

    def _build_modern_shell(self) -> None:
        # The classic frame stays referenced: unmounted, but the data wiring still leads into it
        self._classic_frame = self.main_layout_frame

        shell = ModernShell()
        # The shell claims the whole window: its size hint alone leaves the bottom half empty

        shell.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        shell_layout = QVBoxLayout(shell)
        shell_layout.setContentsMargins(8, 8, 8, 8)
        shell_layout.setSpacing(0)

        # All three sections resize by drag on their shared edges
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

        # Below the table: the Use This Instead and Check Dependencies buttons, kept to the right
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

        # The active list's own search field and filter button, driven by the classic search
        right_search_row = QHBoxLayout()
        right_search_row.setSpacing(4)
        # Under a theme the classic search box is one line tall; it takes the table's height here
        self.mods_panel.active_mods_search.setFixedHeight(28)
        right_search_row.addWidget(self.mods_panel.active_mods_search, 1)
        # A prefix before a word names the field it searches, in place of the classic search-by box
        self.active_search_guide_button = make_search_guide_button(right_panel)
        right_search_row.addWidget(self.active_search_guide_button)
        right_search_row.addWidget(self.mods_panel.active_filter_button)
        right_layout.addLayout(right_search_row)
        # RimSort's own rows, each drawn with the table's clear outline round its checkbox
        self.mods_panel.active_mods_list.setItemDelegate(
            CheckOutlineDelegate(self.mods_panel.active_mods_list)
        )
        right_layout.addWidget(self.mods_panel.active_mods_list, 1)

        # The classic Warnings, Errors, New and Updated icons and labels, at the bottom of the panel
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
        shell_splitter.setSizes(list(_PANE_WIDTHS))
        shell_layout.addWidget(shell_splitter)
        # The center's share follows the window's width, so the table is told again at each resize
        self.shell_splitter = shell_splitter
        shell_splitter.installEventFilter(self)
        self._tell_the_table_its_share()

        # Wire the table into the same info-panel slot the classic lists use
        self.mods_table.mod_info_signal.connect(
            getattr(self, "_MainContent__mod_list_slot")  # noqa: B009
        )
        self.mods_table.active_count_changed.connect(
            lambda count: self.active_count_label.setText(f"{count}")
        )
        self.mods_table.refresh_finished.connect(self._tint_active_rows)
        # The list makes a row's widget when the row comes into view; it takes the same paint then
        self.mods_panel.active_mods_list.widget_made.connect(self._tint_row_made)
        # A saved change of the lists' colors or the table's columns reaches them on a refresh
        EventBus().do_change_mod_coloring_mode.connect(self.mods_table.schedule_refresh)
        EventBus().settings_have_changed.connect(self.mods_table.schedule_refresh)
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

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if watched is self.shell_splitter and event.type() == QEvent.Type.Resize:
            self._tell_the_table_its_share()
        return super().eventFilter(watched, event)

    def _tell_the_table_its_share(self) -> None:
        """Hand the table the center panel's designed width at the
        splitter's width now: the share Panel Width lets it grow to."""
        splitter = self.shell_splitter
        panes = splitter.width() - splitter.handleWidth() * (splitter.count() - 1)
        share = round(panes * _PANE_WIDTHS[1] / sum(_PANE_WIDTHS))
        self.mods_table.set_panel_limit(share)

    def _sync_active_count(self) -> None:
        count = len(self.mods_panel.active_mods_list.paths)
        self.active_count_label.setText(f"{count}")

    def _tint_active_rows(self) -> None:
        """Give each active row its category's color, painted as the
        settings say, its place in the load order, and keep the row's
        widget clear of the checkbox column. A color the user picked keeps
        its classic paint while Classic Color Visibility shows it; hidden,
        it stays stored and the row wears its category's color."""
        list_widget = self.mods_panel.active_mods_list
        place = 0
        for row in range(list_widget.count()):
            item = list_widget.item(row)
            if item is None:
                continue
            data = item.data(Qt.ItemDataRole.UserRole)
            if getattr(data, "is_divider", False):
                continue
            place += 1
            widget = list_widget.itemWidget(item)
            if isinstance(widget, ModListItemInner):
                self._tint_active_row(list_widget, item, widget, place)

    def _place_of(self, item: CustomListWidgetItem) -> int | None:
        """The place a row holds in the active order: the mods are counted
        from the list's top, the dividers left out."""
        list_widget = self.mods_panel.active_mods_list
        row = list_widget.row(item)
        place = 0
        for index in range(row + 1):
            before = list_widget.item(index)
            data = before.data(Qt.ItemDataRole.UserRole) if before is not None else None
            if not getattr(data, "is_divider", False):
                place += 1
        return place if row >= 0 else None

    def _tint_row_made(self, item: CustomListWidgetItem) -> None:
        """Paint a row whose widget the list has just made, as the pass
        paints the others: a list makes a row's widget when the row comes
        into view, long after the pass has run."""
        list_widget = self.mods_panel.active_mods_list
        widget = list_widget.itemWidget(item)
        if isinstance(widget, ModListItemInner):
            self._tint_active_row(list_widget, item, widget, self._place_of(item))

    def _tint_active_row(
        self,
        list_widget: ModListWidget,
        item: CustomListWidgetItem,
        widget: ModListItemInner,
        place: int | None = None,
    ) -> None:
        widget.show_order(place)
        data = item.data(Qt.ItemDataRole.UserRole)
        if data is None:
            return
        category = self.mods_table.resolve_category(data.path)
        # Push the row content past the checkbox column, which the widget body else overlaps
        layout = widget.layout()
        if layout is not None:
            margins = layout.contentsMargins()
            layout.setContentsMargins(
                4, margins.top(), margins.right(), margins.bottom()
            )
        # Placed by the row's own geometry, so repeated passes do not move the widget further
        row_rect = list_widget.visualItemRect(item)
        if row_rect.isValid():
            widget.move(row_rect.left() - 2, row_rect.y())
        widget.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        # A color of the mod's own that the setting shows keeps its classic paint, on its symbol too
        own = bool(getattr(data, "mod_color_hand_picked", False))
        if own and mod_marks.classic_colors_are_shown(self.settings):
            widget.handle_mod_color_change(item)
            widget.show_symbol(getattr(data, "mod_symbol", None))
            return
        if category["name"] == "Uncategorized":
            # A hidden color of the mod's own stays in the metadata for the day it is shown
            data.mod_color_plain = None
            data["mod_color_row"] = None
            if not own:
                data["mod_color"] = None
            widget.mod_color = None
            widget.setStyleSheet("")
        else:
            has_symbol = bool(getattr(data, "mod_symbol", None))
            if self.settings.modern_ui_active_mod_style == "default":
                # The default style takes a plain QColor: a gradient in this path paints black bars
                color = QColor(category["color"])
            else:
                # Keep the color's own brightness; only the excess saturation is drained
                hue, sat, val, _ = cast(
                    tuple[float, float, float, float],
                    QColor(category["color"]).getHsvF(),
                )
                if hue < 0:
                    hue, sat = 0.0, 0.0
                color = QColor.fromHsvF(
                    hue, min(sat * 0.75, 0.60), max(val, 0.45)
                ).lighter(110)
            # The plain color rides along for the center table's rows
            data.mod_color_plain = color
            row_color: QColor = color
            stylesheet = None
            if self.settings.modern_ui_active_mod_style == "double_gradient":
                # Centered fade: strongest at the row's middle, fading to nothing toward both edges
                css = (
                    "qlineargradient(x1:0, y1:0, x2:1, y2:0,"
                    f" stop:0 rgba({color.red()}, {color.green()}, {color.blue()}, 0),"
                    f" stop:0.5 rgba({color.red()}, {color.green()}, {color.blue()}, 60),"
                    f" stop:1 rgba({color.red()}, {color.green()}, {color.blue()}, 0))"
                )
                row_color = GradientColor(css)
                stylesheet = f"background: {css};"
            # The gradient takes the plain color's place; a row painting none keeps the plain color
            widget.show_mod_color(color, has_symbol, stylesheet)
            if stylesheet is None or mod_marks.color_stays_on_the_row(
                self.settings, has_symbol
            ):
                widget.mod_color = row_color
            # A hidden color of the mod's own stays in the metadata for the day it is shown
            if own:
                # The row's own color is kept beside it, for every later repaint of the row
                data["mod_color_row"] = row_color
            else:
                data["mod_color"] = row_color
                data["mod_color_row"] = None
        if own:
            # The symbol took the mod's own color at the row's making, and the row's now
            widget.show_symbol(getattr(data, "mod_symbol", None))
