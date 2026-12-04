"""Switching how mod colors are painted must not store those colors: a
category gives a mod its color, and a shared category file can change it
again later. The switch once sent every colored mod through the
hand-picked path, which stores the color in the aux database as a user
choice and keeps the category file from recoloring that mod again."""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtTest import QSignalSpy
from pytestqt.qtbot import QtBot

from app.controllers.metadata_controller import MetadataController
from app.controllers.mods_panel_controller import ModsPanelController
from app.controllers.settings_controller import SettingsController
from app.controllers.settings_tabs.sorting_tab_controller import SortingTabController
from app.controllers.theme_controller import ThemeController
from app.models.metadata.metadata_structure import (
    AboutXmlMod,
    CaseInsensitiveStr,
    ModType,
)
from app.models.settings import Settings
from app.utils.custom_list_widget_item_metadata import CustomListWidgetItemMetadata
from app.utils.event_bus import EventBus
from app.views.mods_panel import ModListItemInner, ModsPanel
from app.views.settings_dialog import SettingsDialog

CATEGORY_COLOR = QColor("#3b82f6")


def _settings_controller(
    qtbot: QtBot,
    monkeypatch: pytest.MonkeyPatch,
    *,
    background_coloring: bool,
) -> tuple[SettingsController, SettingsDialog, Settings]:
    """The real dialog and controller over a model with the paint mode
    saved as given, built the way the app builds them."""
    monkeypatch.setattr(ThemeController, "apply_selected_theme", MagicMock())
    monkeypatch.setattr(ThemeController, "set_font", MagicMock())
    settings = Settings()
    settings.color_background_instead_of_text_toggle = background_coloring
    dialog = SettingsDialog()
    qtbot.addWidget(dialog)
    controller = SettingsController(settings, dialog)
    return controller, dialog, settings


def _sorting_tab(controller: SettingsController) -> SortingTabController:
    return controller._tab_controllers["sorting"]  # type: ignore[return-value]


class TestWhenTheRecolorRuns:
    def test_filling_the_dialog_from_saved_settings_does_not_recolor(
        self, qtbot: QtBot, monkeypatch: pytest.MonkeyPatch, fresh_event_bus: None
    ) -> None:
        controller, _dialog, _settings = _settings_controller(
            qtbot, monkeypatch, background_coloring=True
        )
        recolors = QSignalSpy(EventBus().do_change_mod_coloring_mode)

        controller._update_view_from_model()

        assert recolors.count() == 0

    def test_a_settings_write_does_not_recolor(
        self,
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
        fresh_event_bus: None,
    ) -> None:
        _controller, _dialog, settings = _settings_controller(
            qtbot, monkeypatch, background_coloring=True
        )
        recolors = QSignalSpy(EventBus().do_change_mod_coloring_mode)

        settings.modern_ui_category_style = "neon"

        assert recolors.count() == 0

    def test_a_changed_paint_mode_recolors_once_after_it_is_stored(
        self,
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
        fresh_event_bus: None,
    ) -> None:
        controller, dialog, settings = _settings_controller(
            qtbot, monkeypatch, background_coloring=False
        )
        recolors = QSignalSpy(EventBus().do_change_mod_coloring_mode)
        stored_when_fired: list[bool] = []

        def note_stored_mode() -> None:
            stored_when_fired.append(settings.color_background_instead_of_text_toggle)

        EventBus().do_change_mod_coloring_mode.connect(note_stored_mode)
        dialog.color_background_instead_of_text_checkbox.click()
        # Another sorting option changed in the same visit; it is stored
        # before the paint mode is
        dialog.check_deps_checkbox.setChecked(
            not dialog.check_deps_checkbox.isChecked()
        )

        _sorting_tab(controller).update_model_from_view()
        # Saving the same view again is not another change
        _sorting_tab(controller).update_model_from_view()

        assert recolors.count() == 1
        assert stored_when_fired == [True]

    def test_clicking_the_checkbox_back_recolors_nothing(
        self,
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
        fresh_event_bus: None,
    ) -> None:
        controller, dialog, _settings = _settings_controller(
            qtbot, monkeypatch, background_coloring=False
        )
        recolors = QSignalSpy(EventBus().do_change_mod_coloring_mode)
        dialog.color_background_instead_of_text_checkbox.click()
        dialog.color_background_instead_of_text_checkbox.click()

        _sorting_tab(controller).update_model_from_view()

        assert recolors.count() == 0


def _two_local_mods(root: Path) -> MagicMock:
    """A metadata controller holding two local mods, each in a real
    folder under ``root``."""
    folders = [root / name for name in ("alpha", "beta")]
    for folder in folders:
        folder.mkdir()
    mods = {
        str(folder): AboutXmlMod(
            name=folder.name.title(),
            package_id=CaseInsensitiveStr(f"example.{folder.name}"),
            authors=["Author"],
            _mod_path=folder,
            _mod_type=ModType.LOCAL,
        )
        for folder in folders
    }
    metadata = MagicMock(mods_metadata=mods, game_version="1.6")
    metadata.get_mod.side_effect = mods.get
    metadata.is_version_mismatch.return_value = False
    metadata.has_alternative_mod.return_value = None
    return metadata


@pytest.fixture
def category_colored_panel(
    qtbot: QtBot,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    fresh_event_bus: None,
) -> Generator[ModsPanel]:
    """A real mods panel whose active rows are colored by their category
    and carry no color the user picked."""
    settings = Settings()
    settings.color_background_instead_of_text_toggle = False
    metadata = _two_local_mods(tmp_path)
    monkeypatch.setattr(MetadataController, "instance", lambda: metadata)
    panel = ModsPanel(settings, metadata)
    qtbot.addWidget(panel)
    active = panel.active_mods_list
    active.recreate_mod_list("Active", list(metadata.mods_metadata), filtering=True)
    qtbot.waitUntil(lambda: active.count() == 2)
    for row in range(active.count()):
        item = active.item(row)
        assert item is not None
        data = item.data(Qt.ItemDataRole.UserRole)
        data.mod_color = CATEGORY_COLOR
        data.mod_color_hand_picked = False
    yield panel


def _shown_row(
    panel: ModsPanel,
) -> tuple[ModListItemInner, CustomListWidgetItemMetadata]:
    """Give the first active row its real row widget, as the list does
    for rows in view."""
    active = panel.active_mods_list
    item = active.item(0)
    assert item is not None
    row_data: CustomListWidgetItemMetadata = item.data(Qt.ItemDataRole.UserRole)
    with patch("app.views.mods_panel.auxdb_get_mod_tags", return_value=[]):
        widget = ModListItemInner(
            errors_warnings="",
            errors="",
            warnings="",
            filtered=False,
            invalid=False,
            mismatch=False,
            alternative=False,
            settings=panel.settings,
            path=row_data.path,
            mod_color=CATEGORY_COLOR,
            metadata_controller=active.metadata_controller,
        )
    active.setItemWidget(item, widget)
    return widget, row_data


class TestTheRecolorItself:
    def test_rows_repaint_in_the_new_mode_without_storing_their_colors(
        self, category_colored_panel: ModsPanel
    ) -> None:
        panel = category_colored_panel
        ModsPanelController(panel, panel.settings)
        widget, data = _shown_row(panel)
        assert "color: #3b82f6" in widget.styleSheet()

        panel.settings.color_background_instead_of_text_toggle = True
        with (
            patch("app.views.mods_panel.auxdb_update_mod_color") as store_one,
            patch("app.views.mods_panel.auxdb_update_all_mod_colors") as store_many,
        ):
            EventBus().do_change_mod_coloring_mode.emit()

        assert store_one.call_count == 0
        assert store_many.call_count == 0
        assert data.mod_color_hand_picked is False
        assert data.mod_color == CATEGORY_COLOR
        assert "background: #3b82f6" in widget.styleSheet()

    def test_a_row_without_a_color_keeps_none(
        self, category_colored_panel: ModsPanel
    ) -> None:
        panel = category_colored_panel
        ModsPanelController(panel, panel.settings)
        active = panel.active_mods_list
        plain = active.item(1)
        assert plain is not None
        data = plain.data(Qt.ItemDataRole.UserRole)
        data.mod_color = None
        data.mod_color_hand_picked = False
        panel.settings.color_background_instead_of_text_toggle = True

        EventBus().do_change_mod_coloring_mode.emit()

        assert data.mod_color is None
        assert data.mod_color_hand_picked is False
