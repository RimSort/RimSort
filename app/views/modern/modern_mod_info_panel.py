"""The Modern UI profile's left panel.

The classic profile mounts ModInfoPanel itself. Everything the Modern UI
adds to the left panel (card sections, collapsible headers, row
separators, the scroll area, the Incompatibilities and Quick Actions
cards) lives in this subclass, so the classic panel is left as it is.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLayout,
    QScrollArea,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.models.metadata.metadata_structure import AboutXmlMod
from app.views.mod_info_panel import ModInfoPanel
from app.views.modern.modern_theme import current_palette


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
        # The active list's uuids drive the incompatibilities card; the
        # panel never reaches into the mods panel itself
        self._active_uuids_provider = active_uuids_provider
        self._row_separators: list[tuple[QFrame, QWidget | None]] = []
        self._modernize_layout()

    def display_mod_info(self, uuid: str) -> None:
        super().display_mod_info(uuid)
        self._update_incompatibilities(uuid)
        self._sync_row_separators()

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
            # Only active mods go through the rules analysis, matching
            # the active-list summary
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

        # The scroll area takes care of small screens; the margins stay
        # narrow so that the cover fills the panel's width.
        self.info_layout.setContentsMargins(4, 4, 4, 4)
        self.info_layout.addLayout(self.image_layout)

        self._make_card_section(self.tr("Mod Information"), self.mod_info_layout)

        self._make_card_section(self.tr("Notes"), self.notes_layout)

        self._make_card_section(self.tr("Description"), self.description_layout)

        # An Incompatibilities card of the Modern UI's own, filled in
        # _update_incompatibilities
        incompat_layout = QVBoxLayout()
        incompat_layout.setContentsMargins(0, 0, 0, 0)
        self.incompatibilities_label = QLabel(self.tr("No incompatibilities detected"))
        self.incompatibilities_label.setWordWrap(True)
        self.incompatibilities_label.setObjectName("summaryValue")
        incompat_layout.addWidget(self.incompatibilities_label)
        self._make_card_section(self.tr("Incompatibilities"), incompat_layout)

        # The Quick Actions card, a placeholder so far
        quick_layout = QVBoxLayout()
        quick_layout.setContentsMargins(0, 0, 0, 0)
        self.quick_actions_placeholder = QLabel(self.tr("Placeholder"))
        self.quick_actions_placeholder.setObjectName("summaryValue")
        quick_layout.addWidget(self.quick_actions_placeholder)
        self._make_card_section(self.tr("Quick Actions"), quick_layout)

        self._add_row_separators()

        # The panel goes into a scroll area, so that it scrolls on a small
        # screen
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
        self.panel.addWidget(scroll_area)

    def _add_row_separators(self) -> None:
        """Insert a separator after each row layout in the Mod
        Information card, walking the built layout in order."""
        index = 0
        while index < self.mod_info_layout.count():
            item = self.mod_info_layout.itemAt(index)
            row_layout = item.layout() if item is not None else None
            if isinstance(row_layout, QHBoxLayout):
                self._add_row_separator(row_layout, index + 1)
                index += 2  # skip the separator just inserted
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
        self, title: str, content_layout: QLayout
    ) -> tuple[QToolButton, QFrame]:
        """A card of a collapsible header and its content; a collapsed card
        shows the header alone."""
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
