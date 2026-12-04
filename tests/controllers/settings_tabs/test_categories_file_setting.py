"""The categories file setting.

The field holds the file's path, the default included. Open shows the
folder that holds it and Choose picks another file, the way the Locations
tab works with a configured folder.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from app.controllers.settings_tabs import appearance_tab_controller as module
from app.utils.app_info import AppInfo
from app.utils.categories_utils import default_categories_path
from app.utils.constants import MODERN_PROFILE

Setting = tuple[Any, Any, Any]


@pytest.fixture
def setting(profile_block: Any) -> Setting:
    """The dialog with the Modern UI profile selected, since its settings
    sit in a box that is enabled only under that profile."""
    controller, dialog, settings = profile_block
    settings.profile_format = MODERN_PROFILE
    controller._update_view_from_model()
    return controller, dialog, settings


class TestTheField:
    def test_the_default_path_is_entered_when_none_is_configured(
        self, setting: Setting
    ) -> None:
        controller, dialog, settings = setting
        settings.categories_file = ""

        controller._update_view_from_model()

        assert dialog.categories_file_input.text() == str(default_categories_path())

    def test_a_configured_path_shows_as_itself(
        self, setting: Setting, tmp_path: Path
    ) -> None:
        controller, dialog, settings = setting
        chosen = tmp_path / "shared" / "categories.json"
        settings.categories_file = str(chosen)

        controller._update_view_from_model()

        assert dialog.categories_file_input.text() == str(chosen)

    def test_saving_the_default_keeps_the_setting_empty(self, setting: Setting) -> None:
        controller, dialog, settings = setting
        settings.categories_file = ""
        controller._update_view_from_model()
        assert dialog.categories_file_input.text() != ""

        controller._update_model_from_view()

        assert settings.categories_file == ""

    def test_saving_another_path_stores_it(
        self, setting: Setting, tmp_path: Path
    ) -> None:
        controller, dialog, settings = setting
        chosen = tmp_path / "shared" / "categories.json"

        dialog.categories_file_input.setText(str(chosen))
        controller._update_model_from_view()

        assert settings.categories_file == str(chosen)


class TestTheButtons:
    def test_open_shows_the_folder_of_the_named_file(
        self, setting: Setting, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        _controller, dialog, _settings = setting
        opened = MagicMock()
        monkeypatch.setattr(module, "platform_specific_open", opened)
        shared = tmp_path / "shared" / "categories.json"
        shared.parent.mkdir()
        dialog.categories_file_input.setText(str(shared))

        dialog.categories_file_open_button.click()

        opened.assert_called_once_with(str(shared.parent))

    def test_open_falls_back_to_the_databases_folder_for_a_missing_one(
        self, setting: Setting, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        _controller, dialog, _settings = setting
        opened = MagicMock()
        monkeypatch.setattr(module, "platform_specific_open", opened)
        dialog.categories_file_input.setText(
            str(tmp_path / "nowhere" / "categories.json")
        )

        dialog.categories_file_open_button.click()

        opened.assert_called_once_with(str(AppInfo().databases_folder))

    def test_choose_fills_the_field_from_the_file_dialog(
        self, setting: Setting, tmp_path: Path
    ) -> None:
        _controller, dialog, _settings = setting
        chosen = tmp_path / "shared" / "categories.json"
        with patch.object(
            module.QFileDialog, "getOpenFileName", return_value=(str(chosen), "")
        ):
            dialog.categories_file_choose_button.click()

        assert dialog.categories_file_input.text() == str(chosen)

    def test_choose_leaves_the_field_alone_when_nothing_is_picked(
        self, setting: Setting
    ) -> None:
        _controller, dialog, _settings = setting
        before = dialog.categories_file_input.text()
        with patch.object(module.QFileDialog, "getOpenFileName", return_value=("", "")):
            dialog.categories_file_choose_button.click()

        assert dialog.categories_file_input.text() == before

    def test_the_buttons_carry_the_base_program_s_labels(
        self, setting: Setting
    ) -> None:
        _controller, dialog, _settings = setting

        assert dialog.categories_file_open_button.text() == "Open…"
        assert dialog.categories_file_choose_button.text() == "Choose…"
