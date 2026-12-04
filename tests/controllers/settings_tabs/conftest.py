"""Shared fixtures for settings tab controller tests."""

from collections.abc import Generator, Iterator
from unittest.mock import MagicMock, patch

import pytest
from pytestqt.qtbot import QtBot

from app.controllers.settings_controller import SettingsController
from app.controllers.settings_tabs.sorting_tab_controller import SortingTabController
from app.controllers.theme_controller import ThemeController
from app.models.settings import Settings
from app.views.settings_dialog import SettingsDialog


@pytest.fixture()
def _mock_settings_deps() -> Generator[None]:
    """Patch QApplication and AppInfo so Settings() can be instantiated in tests."""
    with (
        patch("app.models.settings.QApplication") as mock_qapp,
        patch("app.models.settings.AppInfo") as mock_app_info,
    ):
        mock_qapp.font.return_value.family.return_value = "monospace"
        mock_app_info.return_value.app_storage_folder = MagicMock()
        mock_app_info.return_value.app_settings_file = MagicMock()
        yield


@pytest.fixture()
def sorting_tab(
    _mock_settings_deps: None,
) -> tuple[SortingTabController, Settings, MagicMock]:
    """Create a SortingTabController with a fresh Settings model and mock dialog."""
    settings = Settings()
    dialog = MagicMock()
    controller = SortingTabController(settings, dialog)
    return controller, settings, dialog


@pytest.fixture()
def profile_block(
    qtbot: QtBot, monkeypatch: pytest.MonkeyPatch
) -> Iterator[tuple[SettingsController, SettingsDialog, Settings]]:
    """The real settings dialog with its controller over a fresh model.

    The test app has no themes folder, so applying a theme is stubbed out
    before the controller is built (it applies the saved theme on
    construction).
    """
    monkeypatch.setattr(ThemeController, "apply_selected_theme", MagicMock())
    monkeypatch.setattr(ThemeController, "set_font", MagicMock())
    settings = Settings()
    dialog = SettingsDialog()
    qtbot.addWidget(dialog)
    controller = SettingsController(settings, dialog)
    yield controller, dialog, settings
