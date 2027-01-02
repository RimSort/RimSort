"""The Modern UI profile's left panel.

The classic profile mounts ModInfoPanel itself. Everything the Modern UI
adds to the left panel (card sections, collapsible headers, row
separators, the scroll area, the Incompatibilities card, and cards a
user can drag into an order that is kept) lives in this subclass, so the
classic panel is left as it is.
"""

from __future__ import annotations

import weakref
from collections.abc import Callable
from typing import Any, cast

from PySide6.QtCore import QCoreApplication, QEvent, QObject, QPoint, Qt
from PySide6.QtGui import QMouseEvent, QResizeEvent
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLayout,
    QScrollArea,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.models.animations import LoadingAnimation
from app.models.metadata.metadata_structure import AboutXmlMod, ModType
from app.utils.custom_list_widget_item import CustomListWidgetItem
from app.views.mod_info_panel import ModInfoPanel
from app.views.modern.modern_theme import current_palette

# The panel's cards by key, in the order they are built; a drag keeps another order by these
CARD_KEYS = ("mod_information", "notes", "description", "incompatibilities")

# The card that stands folded while a mod has no notes
NOTES_CARD = "notes"


def _active_incompatibilities(
    mod: Any, active_pids: set[str]
) -> tuple[set[str], set[str]]:
    """(declared, reverse-only) incompatibility package ids that are in
    the active list, from the same rule sets the active-list summary
    reads. Declared are ones this mod declared itself; reverse-only are
    ones carried by community or user rules."""
    overall = {
        str(pid)
        for pid in mod.overall_rules.incompatible_with
        if str(pid) in active_pids
    }
    about = {
        str(pid) for pid in mod.about_rules.incompatible_with if str(pid) in active_pids
    }
    return overall & about, overall - about


def _separator_style() -> str:
    """A thin line in the theme's border color."""
    return (
        f"background: {current_palette().border.name()}; border: none; max-height: 1px;"
    )


def _drop_line_style() -> str:
    """The line a dragged card lands on, in the theme's selection color."""
    return f"background: {current_palette().selection.name()}; border: none;"


class _LoadingPage(QWidget):
    """The panel's content while a loading runs: RimSort's turning symbol
    at the top as a square of the room the panel has, and its text under
    it. Its children are placed by hand, so a panel that shrinks while the
    loading runs is never held open around the symbol of an earlier size"""

    def __init__(self) -> None:
        super().__init__()
        self._view: QWidget | None = None
        self._text: QWidget | None = None

    def stand(self, widget: QWidget, is_view: bool) -> None:
        """Stand `widget` on the page: the view, or the text under it"""
        widget.setParent(self)
        widget.show()
        if is_view:
            self._view = widget
        else:
            self._text = widget
        self._lay_out()

    def take(self, widget: QWidget) -> bool:
        """Take `widget` off the page; True once no view is left on it"""
        if widget is self._view:
            self._view = None
        elif widget is self._text:
            self._text = None
        widget.setParent(None)
        return self._view is None

    def discard(self) -> None:
        """Let go of whatever is still standing on the page"""
        for widget in (self._view, self._text):
            if widget is not None:
                widget.setParent(None)
        self._view = None
        self._text = None

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._lay_out()

    def _lay_out(self) -> None:
        """The view as the square of the room left once the text has its line"""
        if self._view is None:
            return
        line = 0
        if self._text is not None:
            if self._text.sizePolicy().hasHeightForWidth():
                line = self._text.heightForWidth(self.width())
            else:
                line = self._text.sizeHint().height()
        side = max(1, min(self.width(), self.height() - line - 8))
        self._view.setGeometry((self.width() - side) // 2, 0, side, side)
        if self._text is not None:
            self._text.setGeometry(0, side + 8, self.width(), line)


class _CardDragWatcher(QObject):
    """Hands the mouse events of the cards' headers to the panel, which
    owns layouts and frames but is no widget itself."""

    def __init__(self, panel: ModernModInfoPanel) -> None:
        super().__init__(panel.info_panel_frame)
        # Held weakly, so a panel nobody holds is freed at once and never by the cycle collector
        self._panel: weakref.ReferenceType[ModernModInfoPanel] = weakref.ref(panel)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        header = watched if isinstance(watched, QToolButton) else None
        panel = self._panel()
        if header is None or panel is None:
            return False
        return panel._header_event(header, event)

    def card_toggled(self, key: str, is_open: bool) -> None:
        """Hand a card's fold, or its opening, to the panel it belongs to"""
        panel = self._panel()
        if panel is not None:
            panel._card_state_chosen(key, is_open)


class ModernModInfoPanel(ModInfoPanel):
    """ModInfoPanel restyled for the Modern UI: the same metadata, arranged
    as collapsible cards under a full-width cover image, with a
    separator line under each metadata row."""

    def __init__(
        self,
        active_uuids_provider: Callable[[], list[str]] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        # The active list's uuids drive the card, so the panel never reaches into the mods panel
        self._active_uuids_provider = active_uuids_provider
        self._row_separators: list[tuple[QFrame, QWidget | None]] = []
        self._cards: list[tuple[QToolButton, QWidget]] = []
        self._card_keys: dict[QToolButton, str] = {}
        self._card_frames: dict[QToolButton, QFrame] = {}
        self._dragged: QToolButton | None = None
        self._drag_from = QPoint()
        self._dragging = False
        self._drop_index = 0
        self._watcher = _CardDragWatcher(self)
        self._loading_page: _LoadingPage | None = None
        self._applying_card_states = False
        # The rows Core and the official expansions have nothing to show in
        self._official_rows = (
            self.mod_info_mod_version_label,
            self.mod_info_mod_version_value,
            self.mod_info_supported_versions_label,
            self.mod_info_supported_versions_value,
            self.mod_info_tags_label,
            self.mod_info_tags_value,
            self.mod_info_steam_url_label,
            self.mod_info_steam_url_value,
        )
        self._modernize_layout()

    def display_mod_info(self, uuid: str) -> None:
        super().display_mod_info(uuid)
        self._hide_official_rows(uuid)
        self._name_the_link()
        self._update_incompatibilities(uuid)
        self._sync_row_separators()
        self._apply_card_states()

    def show_user_mod_notes(self, item: CustomListWidgetItem) -> None:
        """The notes reach the panel just after their mod does, and Notes
        folds while they are empty"""
        super().show_user_mod_notes(item)
        self._apply_card_states()

    def _hide_official_rows(self, uuid: str) -> None:
        """Core and the official expansions carry no mod version,
        supported versions, tags or Workshop page; their rows stay out of
        the way. The next ordinary mod shows its own again, since the
        classic panel shows every row for one."""
        mod = self.metadata_controller.get_mod(uuid)
        if getattr(mod, "mod_type", None) != ModType.LUDEON:
            return
        for widget in self._official_rows:
            widget.setVisible(False)

    def _name_the_link(self) -> None:
        """The link row is named for what it opens: RimSort builds a
        Workshop page from a mod's published file id, and shows the mod's
        own URL otherwise, which leads to a website or a repository."""
        link = self.mod_info_steam_url_value.path
        if link.startswith("https://steamcommunity.com/"):
            self.mod_info_steam_url_label.setText(
                QCoreApplication.translate("ModInfoPanel", "Steam URL:")
            )
            return
        self.mod_info_steam_url_label.setText(self.tr("URL:"))
        if link:
            self.mod_info_steam_url_value.setToolTip(
                self.tr("Click to open: {link}").format(link=link)
            )

    def _update_incompatibilities(self, uuid: str) -> None:
        """Show in the Incompatibilities card what the rules analysis finds
        for the selected mod."""
        clean_text = self.tr("No incompatibilities detected")
        mod = self.metadata_controller.get_mod(uuid)
        if self._active_uuids_provider is None:
            self.incompatibilities_label.setText(clean_text)
            return
        active_uuids = self._active_uuids_provider()
        if not isinstance(mod, AboutXmlMod) or uuid not in active_uuids:
            # Only active mods go through the rules analysis, matching the active-list summary
            self.incompatibilities_label.setText(clean_text)
            return
        pid_to_name: dict[str, str] = {}
        active_pids: set[str] = set()
        for active_uuid in active_uuids:
            active_mod = self.metadata_controller.get_mod(active_uuid)
            if isinstance(active_mod, AboutXmlMod):
                pid = str(active_mod.package_id)
                active_pids.add(pid)
                pid_to_name[pid] = active_mod.name
        declared, reverse_only = _active_incompatibilities(mod, active_pids)
        lines: list[str] = []
        if declared:
            names = ", ".join(sorted(pid_to_name.get(pid, pid) for pid in declared))
            lines.append(self.tr("Incompatible with: {names}").format(names=names))
        if reverse_only:
            names = ", ".join(sorted(pid_to_name.get(pid, pid) for pid in reverse_only))
            lines.append(
                self.tr("Declared incompatible by other mods: {names}").format(
                    names=names
                )
            )
        self.incompatibilities_label.setText("\n".join(lines) or clean_text)

    def _modernize_layout(self) -> None:
        """Rearrange the classic panel's sections as the Modern UI's cards."""
        sections: list[QLayout] = []
        while self.info_layout.count():
            item = self.info_layout.takeAt(0)
            if item is None:
                break
            row_layout = item.layout()
            if row_layout is not None:
                sections.append(row_layout)
        if not sections:
            return

        # The scroll area takes care of small screens; narrow margins let the cover fill the width
        self.info_layout.setContentsMargins(4, 4, 4, 4)
        self.info_layout.setSpacing(8)
        self.info_layout.addLayout(self.image_layout)

        self._make_card_section(
            self.tr("Mod Information"), self.mod_info_layout, "mod_information"
        )

        self._make_card_section(self.tr("Notes"), self.notes_layout, "notes")

        self._make_card_section(
            self.tr("Description"), self.description_layout, "description"
        )

        # An Incompatibilities card of the Modern UI's own, filled in _update_incompatibilities
        incompat_layout = QVBoxLayout()
        # The text stands in from the card's edge, as a header's title does
        incompat_layout.setContentsMargins(12, 4, 12, 8)
        self.incompatibilities_label = QLabel(self.tr("No incompatibilities detected"))
        self.incompatibilities_label.setWordWrap(True)
        self.incompatibilities_label.setObjectName("summaryValue")
        incompat_layout.addWidget(self.incompatibilities_label)
        self._make_card_section(
            self.tr("Incompatibilities"), incompat_layout, "incompatibilities"
        )

        self._add_row_separators()

        # A card dragged by its header lands on this line
        self._drop_line = QFrame(self.info_panel_frame)
        self._drop_line.setObjectName("cardDropLine")
        self._drop_line.setStyleSheet(_drop_line_style())
        self._drop_line.hide()
        self._apply_card_order(self._kept_card_order())

        # The panel goes into a scroll area, so that it scrolls on a small screen
        while self.panel.count():
            item = self.panel.takeAt(0)
            if item is None:
                break
            if item.widget() is not None:
                break
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setWidget(self.info_panel_frame)
        self._scroll_area = scroll_area
        self.panel.addWidget(scroll_area)

        # Nothing is selected at first: every card stands folded to its name until a mod fills it
        self._set_cards_expanded(False)

    def show_loading(self, widget: QWidget) -> None:
        """Stand a loading view at the top of the panel: the cards give
        their room to it until hide_loading takes the last one away"""
        if self._loading_page is None:
            self._loading_page = _LoadingPage()
            self._scroll_area.hide()
            self.panel.addWidget(self._loading_page, 1)
            self._loading_page.show()
        self._loading_page.stand(widget, isinstance(widget, LoadingAnimation))

    def hide_loading(self, widget: QWidget) -> None:
        """Take a loading view away, and give the panel back to the cards
        with the last one"""
        page = self._loading_page
        if page is None:
            return
        if not page.take(widget):
            return
        page.discard()
        self.panel.removeWidget(page)
        page.hide()
        page.deleteLater()
        self._loading_page = None
        self._scroll_area.show()

    def _set_cards_expanded(self, expanded: bool) -> None:
        """Fold every card to its header, or open them all."""
        self._applying_card_states = True
        try:
            for header, _content in self._cards:
                header.setChecked(expanded)
        finally:
            self._applying_card_states = False

    def _apply_card_states(self) -> None:
        """Open and fold the cards as the user left them, the same for
        every mod; Notes stands folded while its text is empty, until a
        hand opens it"""
        chosen: dict[str, bool] = dict(
            getattr(self.settings, "modern_ui_card_states", None) or {}
        )
        notes_empty = not self.notes.toPlainText().strip()
        self._applying_card_states = True
        try:
            for header, _content in self._cards:
                key = self._card_keys[header]
                header.setChecked(chosen.get(key, key != NOTES_CARD or not notes_empty))
        finally:
            self._applying_card_states = False

    def _card_state_chosen(self, key: str, is_open: bool) -> None:
        """Keep a fold, or an opening, that a hand made: every mod shows
        it from now on, across restarts"""
        if self._applying_card_states:
            return
        states: dict[str, bool] = dict(
            getattr(self.settings, "modern_ui_card_states", None) or {}
        )
        states[key] = is_open
        self.settings.modern_ui_card_states = states
        self.settings.save()

    def _add_row_separators(self) -> None:
        """Insert a separator after each row layout in the Mod
        Information card, walking the built layout in order."""
        index = 0
        while index < self.mod_info_layout.count():
            item = self.mod_info_layout.itemAt(index)
            row_layout = item.layout() if item is not None else None
            if isinstance(row_layout, QHBoxLayout):
                self._add_row_separator(row_layout, index + 1)
                index += 2  # Skip the separator just inserted
            else:
                index += 1

    def _add_row_separator(self, row_layout: QHBoxLayout, insert_at: int) -> None:
        """A thin line under a metadata row. The line follows its row's
        visibility, which QWidget announces by no signal, so
        _sync_row_separators keeps them in step at each display update."""
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet(_separator_style())
        first = row_layout.itemAt(0)
        first_widget = first.widget() if first is not None else None
        self._row_separators.append((separator, first_widget))
        self.mod_info_layout.insertWidget(insert_at, separator)

    def retheme(self) -> None:
        """Repaint the separators from the theme in effect."""
        style = _separator_style()
        for separator, _first_widget in self._row_separators:
            separator.setStyleSheet(style)
        drop_line = getattr(self, "_drop_line", None)
        if drop_line is not None:
            drop_line.setStyleSheet(_drop_line_style())

    def _header_event(self, header: QToolButton, event: QEvent) -> bool:
        """A card's header, pressed and dragged past Qt's own drag
        distance, moves its card to where it is let go; a press that
        never travels that far stays a click and folds its card"""
        if header not in self._card_keys:
            return False
        kind = event.type()
        if kind == QEvent.Type.MouseButtonPress:
            press = cast(QMouseEvent, event)
            if press.button() == Qt.MouseButton.LeftButton:
                self._dragged = header
                self._drag_from = press.position().toPoint()
                self._dragging = False
            return False
        if header is not self._dragged:
            return False
        if kind == QEvent.Type.MouseMove:
            move = cast(QMouseEvent, event)
            if not move.buttons() & Qt.MouseButton.LeftButton:
                return False
            if not self._dragging:
                travelled = move.position().toPoint() - self._drag_from
                if travelled.manhattanLength() < QApplication.startDragDistance():
                    return False
                self._dragging = True
                header.setDown(False)
            self._show_drop_place(move.globalPosition().toPoint())
            return True
        if kind == QEvent.Type.MouseButtonRelease:
            dragged = self._dragging
            place = self._drop_index
            self._dragged = None
            self._dragging = False
            self._drop_line.hide()
            if not dragged:
                return False
            # The button never hears this release, so a drag folds nothing
            header.setDown(False)
            self._move_card(header, place)
            return True
        return False

    def _show_drop_place(self, cursor: QPoint) -> None:
        """Put the drop line where letting go at `cursor` would land the
        dragged card"""
        y = self.info_panel_frame.mapFromGlobal(cursor).y()
        self._drop_index = self._drop_index_at(y)
        others = [
            self._card_frames[header]
            for header, _content in self._cards
            if header is not self._dragged
        ]
        if self._drop_index < len(others):
            edge = others[self._drop_index].geometry().top()
        else:
            edge = others[-1].geometry().bottom() + 2
        self._drop_line.setGeometry(0, edge - 1, self.info_panel_frame.width(), 2)
        self._drop_line.raise_()
        self._drop_line.show()

    def _drop_index_at(self, y: int) -> int:
        """The place among the other cards where a height `y` of the
        panel lands the dragged card: before the first card whose middle
        lies below it, else at the end"""
        index = 0
        for header, _content in self._cards:
            if header is self._dragged:
                continue
            if y < self._card_frames[header].geometry().center().y():
                break
            index += 1
        return index

    def _kept_card_order(self) -> list[str]:
        """Every card's key: the keys the settings keep lead, each once,
        and the cards they leave out follow in their built order"""
        kept = [
            key
            for key in getattr(self.settings, "modern_ui_info_panel_order", [])
            if key in CARD_KEYS
        ]
        return kept + [key for key in CARD_KEYS if key not in kept]

    def _apply_card_order(self, order: list[str]) -> None:
        """Lay the cards out in `order`, which names each of them once"""
        by_key = {
            self._card_keys[header]: (header, content)
            for header, content in self._cards
        }
        self._cards = [by_key[key] for key in order]
        for header, _content in self._cards:
            self.info_layout.removeWidget(self._card_frames[header])
        for header, _content in self._cards:
            card = self._card_frames[header]
            self.info_layout.addWidget(card)
            card.show()

    def card_order(self) -> list[str]:
        """The cards' keys, first to last."""
        return [self._card_keys[header] for header, _content in self._cards]

    def _move_card(self, header: QToolButton, to_index: int) -> None:
        """Move one card to a place among the cards and keep the order"""
        keys = self.card_order()
        key = self._card_keys[header]
        keys.remove(key)
        keys.insert(min(max(to_index, 0), len(keys)), key)
        self._apply_card_order(keys)
        self.settings.modern_ui_info_panel_order = keys
        self.settings.save()

    def _sync_row_separators(self) -> None:
        """Show each separator only while its row's labels are visible -
        hidden rows (GitHub, Summary on non-matching mods) leave no
        orphan lines."""
        for separator, first_widget in self._row_separators:
            if first_widget is None:
                separator.setVisible(False)
                continue
            parent = first_widget.parentWidget()
            separator.setVisible(
                parent is not None and first_widget.isVisibleTo(parent)
            )

    def _make_card_section(
        self, title: str, content_layout: QLayout, key: str
    ) -> tuple[QToolButton, QFrame]:
        """A card of a collapsible header and its content, known by
        `key` when the cards are ordered; a collapsed card shows the
        header alone."""
        card = QFrame()
        card.setObjectName("sectionCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(0, 0, 0, 0)
        card_layout.setSpacing(0)
        header = self._make_section_header(title)
        content = QWidget()
        content.setLayout(content_layout)
        card_layout.addWidget(header)
        card_layout.addWidget(content)

        def _toggle(checked: bool) -> None:
            content.setVisible(checked)
            header.setArrowType(
                Qt.ArrowType.DownArrow if checked else Qt.ArrowType.RightArrow
            )

        header.toggled.connect(_toggle)
        # Through the watcher, which holds the panel weakly, as the drag does
        header.toggled.connect(
            lambda is_open, watcher=self._watcher, key=key: watcher.card_toggled(
                key, is_open
            )
        )
        header.installEventFilter(self._watcher)
        self._cards.append((header, content))
        self._card_keys[header] = key
        self._card_frames[header] = card
        self.info_layout.addWidget(card)
        return header, card

    def _make_section_header(self, title: str) -> QToolButton:
        """A flat, checkable section header with a collapse arrow; the
        caller folds its own content when it toggles."""
        header = QToolButton()
        header.setText(title)
        header.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        header.setArrowType(Qt.ArrowType.DownArrow)
        header.setCheckable(True)
        header.setChecked(True)
        header.setStyleSheet("text-align: left; font-weight: 600; border: none;")
        return header
