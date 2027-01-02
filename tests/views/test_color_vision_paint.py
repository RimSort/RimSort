"""Tests for the colors RimSort paints outside its mod lists. Each one
follows the color vision deficiency in effect, and leaves the color it
was given as it was."""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Any, ClassVar, cast
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QRect
from PySide6.QtGui import (
    QColor,
    QImage,
    QPainter,
    QStandardItem,
    QStandardItemModel,
    QTextDocument,
)
from PySide6.QtWidgets import QLabel, QStyleOptionViewItem, QWidget
from pytestqt.qtbot import QtBot

from app.utils import color_vision
from app.utils.app_info import AppInfo
from app.utils.color_vision import correct_color
from app.utils.custom_qlabels import AdvancedClickableQLabel
from app.views.acf_log_reader import ActiveModDelegate
from app.views.file_search_dialog import FileSearchDialog
from app.views.mod_info_panel import ClickablePathLabel, ModInfoPanel
from app.views.player_log_tab import LogHighlighter
from app.views.settings_dialog import SettingsDialog
from app.windows.base_mods_panel import ColumnIndex
from app.windows.github_mods_panel import update_highlight
from app.windows.missing_dependencies_dialog import MissingDependenciesDialog

DEUTANOPIA = "deuteranopia"
RESOURCES = Path(__file__).resolve().parents[2]
SeenAs = Callable[[str], AbstractContextManager[None]]


def _shown(declarations: str) -> str:
    """What a widget's declarations become for a viewer with
    deuteranopia."""
    return color_vision.correct_stylesheet(declarations, DEUTANOPIA)


SEARCH_READY = (
    "font-weight: bold; background-color: green; color: white;"
    " border: 2px solid darkgreen;"
)
SEARCH_RUNNING = (
    "font-weight: bold; background-color: lightgray; color: darkgray;"
    " border: 2px solid gray;"
)
STOP_READY = SEARCH_RUNNING
STOP_RUNNING = (
    "font-weight: bold; background-color: red; color: white; border: 2px solid darkred;"
)


class TestTheSearchButtons:
    @pytest.fixture()
    def dialog(self, qtbot: QtBot) -> FileSearchDialog:
        built = FileSearchDialog()
        qtbot.addWidget(built)
        return built

    def test_the_ready_buttons_are_shown_corrected(
        self, dialog: FileSearchDialog, seen_as: SeenAs
    ) -> None:
        with seen_as(DEUTANOPIA):
            dialog._on_search_complete()

        assert dialog.search_button.styleSheet() == _shown(SEARCH_READY)
        assert dialog.stop_button.styleSheet() == _shown(STOP_READY)

    def test_the_running_buttons_are_shown_corrected(
        self, dialog: FileSearchDialog, seen_as: SeenAs
    ) -> None:
        with seen_as(DEUTANOPIA):
            dialog._on_search_start()

        assert dialog.search_button.styleSheet() == _shown(SEARCH_RUNNING)
        assert dialog.stop_button.styleSheet() == _shown(STOP_RUNNING)
        # Red, the one color here the correction moves, did move
        assert dialog.stop_button.styleSheet() != STOP_RUNNING


class TestTheClickableLabel:
    def test_the_active_background_is_shown_corrected(
        self, qtbot: QtBot, seen_as: SeenAs
    ) -> None:
        plain = AdvancedClickableQLabel("a filter")
        corrected = AdvancedClickableQLabel("another filter")
        qtbot.addWidget(plain)
        qtbot.addWidget(corrected)
        plain.is_clicked = True
        corrected.is_clicked = True
        plain.update_style()

        with seen_as(DEUTANOPIA):
            corrected.update_style()

        assert corrected.styleSheet() != plain.styleSheet()
        assert corrected.styleSheet() == _shown(plain.styleSheet())


class TestTheLogHighlighter:
    def test_the_formats_are_shown_corrected(self, qapp: None, seen_as: SeenAs) -> None:
        document = QTextDocument()

        with seen_as(DEUTANOPIA):
            highlighter = LogHighlighter(document)

        assert highlighter.error_format.foreground().color() == correct_color(
            QColor("#FF0000"), DEUTANOPIA
        )
        assert highlighter.warning_format.foreground().color() == correct_color(
            QColor("#FF8C00"), DEUTANOPIA
        )
        assert highlighter.timestamp_format.foreground().color() == correct_color(
            QColor("#15FF00"), DEUTANOPIA
        )

    def test_the_picked_color_is_kept_and_shown_corrected(
        self, qapp: None, seen_as: SeenAs
    ) -> None:
        # A highlighter belongs to its document, so the document is kept while it is read
        document = QTextDocument()
        highlighter = LogHighlighter(document)
        picked = QColor("#ff0000")

        with seen_as(DEUTANOPIA):
            highlighter.set_highlight_color(picked)

        # The color dialog opens on the color that was picked, not on the form it is shown in
        assert highlighter.highlight_color == picked
        assert highlighter.search_format.background().color() == correct_color(
            picked, DEUTANOPIA
        )

    def test_accepting_the_picked_color_again_corrects_it_no_further(
        self, qapp: None, seen_as: SeenAs
    ) -> None:
        document = QTextDocument()
        highlighter = LogHighlighter(document)

        with seen_as(DEUTANOPIA):
            highlighter.set_highlight_color(QColor("#ff0000"))
            highlighter.set_highlight_color(highlighter.highlight_color)

        assert highlighter.search_format.background().color() == correct_color(
            QColor("#ff0000"), DEUTANOPIA
        )


def _active_mod_cell() -> QColor:
    """The color an active mod's cell is filled with. The cell's text is
    empty, so the fill is the only thing painted."""
    model = QStandardItemModel(1, len(ColumnIndex))
    model.setItem(0, 0, QStandardItem(""))
    model.setItem(0, ColumnIndex.PUBLISHED_FILE_ID.value, QStandardItem("12345"))
    # The delegate reads the reader it is attached to for the table and the active mods
    reader = cast(Any, QWidget())
    reader.editor_model = model
    reader.active_pfids = {"12345"}
    # Unparented: as the reader's child the delegate holds it in a cycle for the collector to free
    delegate = ActiveModDelegate()
    delegate.acf_log_reader = reader
    image = QImage(80, 20, QImage.Format.Format_ARGB32)
    image.fill(QColor("#ffffff"))
    painter = QPainter(image)
    option = QStyleOptionViewItem()
    option.rect = QRect(0, 0, 80, 20)
    delegate.paint(painter, option, model.index(0, 0))
    painter.end()
    return image.pixelColor(79, 10)


class TestTheActiveModRow:
    STORED = QColor(0, 100, 0)

    def test_an_active_mod_s_row_is_green(self) -> None:
        assert _active_mod_cell() == self.STORED

    def test_the_green_is_shown_corrected(self, seen_as: SeenAs) -> None:
        with seen_as(DEUTANOPIA):
            shown = _active_mod_cell()

        assert shown != self.STORED
        assert shown == correct_color(self.STORED, DEUTANOPIA)


class TestTheDependencyBadges:
    SUMMARY: ClassVar[dict[str, dict[str, set[str]]]] = {
        "partial.mod": {
            "satisfied": {"dep.one"},
            "local": {"dep.local"},
            "download": set(),
        },
        "whole.mod": {"satisfied": {"dep.two"}, "local": set(), "download": set()},
    }

    @pytest.fixture()
    def dialog(self, qtbot: QtBot) -> MissingDependenciesDialog:
        controller = MagicMock()
        controller.get_mod_name_from_package_id.side_effect = lambda pkg_id: pkg_id
        built = MissingDependenciesDialog(controller)
        qtbot.addWidget(built)
        return built

    def test_both_badges_are_shown_corrected(
        self, dialog: MissingDependenciesDialog, seen_as: SeenAs
    ) -> None:
        dialog.show_satisfied_checkbox.setChecked(True)

        with seen_as(DEUTANOPIA):
            dialog._populate_dependencies(self.SUMMARY)

        texts = [label.text() for label in dialog.findChildren(QLabel)]
        amber = correct_color(QColor("#cc8800"), DEUTANOPIA).name()
        green = correct_color(QColor("green"), DEUTANOPIA).name()
        assert any(
            f"<span style='color:{amber};'>  [1 fulfilled, 1 missing]</span>" in text
            for text in texts
        )
        assert any(
            f"<span style='color:{green};'>  [1 fulfilled]</span>" in text
            for text in texts
        )


class TestTheInvalidPath:
    def test_the_invalid_path_is_shown_corrected(self, seen_as: SeenAs) -> None:
        """Only the labels the styling touches are stood up."""
        panel = ModInfoPanel.__new__(ModInfoPanel)
        for name in (
            "mod_info_name_value",
            "mod_info_author_value",
            "mod_info_package_id_value",
        ):
            setattr(panel, name, QLabel())
        panel.mod_info_path_value = ClickablePathLabel()

        with seen_as(DEUTANOPIA):
            panel._set_widget_styling(True)

        assert panel.mod_info_path_value.styleSheet() == _shown(
            "color: #cc0000; text-decoration: none;"
        )


class TestTheDeprecatedSortingWarning:
    STORED = "color: #e8a838; font-style: italic;"

    @pytest.fixture()
    def resources(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """The theme and locale folders the settings dialog reads."""
        monkeypatch.setattr(AppInfo(), "_theme_data_folder", RESOURCES / "themes")
        monkeypatch.setattr(AppInfo(), "_language_data_folder", RESOURCES / "locales")

    @staticmethod
    def _warning(dialog: SettingsDialog) -> QLabel:
        return next(
            label
            for label in dialog.findChildren(QLabel)
            if "Deprecated" in label.text()
        )

    def test_a_dialog_built_without_a_deficiency_shows_the_warning_as_it_is(
        self, qtbot: QtBot, resources: None
    ) -> None:
        dialog = SettingsDialog()
        qtbot.addWidget(dialog)

        assert self._warning(dialog).styleSheet() == self.STORED

    def test_a_dialog_built_under_a_deficiency_shows_the_warning_corrected(
        self, qtbot: QtBot, resources: None, seen_as: SeenAs
    ) -> None:
        with seen_as(DEUTANOPIA):
            dialog = SettingsDialog()
        qtbot.addWidget(dialog)

        assert self._warning(dialog).styleSheet() == _shown(self.STORED)


class TestTheUpdateHighlight:
    STORED = QColor(255, 200, 50, 60)

    def test_it_is_the_translucent_amber_as_it_was(self) -> None:
        brush = update_highlight()

        assert brush.color() == self.STORED
        assert brush.isOpaque() is False

    def test_it_is_shown_corrected(self, seen_as: SeenAs) -> None:
        with seen_as(DEUTANOPIA):
            shown = update_highlight().color()

        assert shown == correct_color(self.STORED, DEUTANOPIA)
        assert shown.alpha() == 60
