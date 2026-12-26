"""Tests for SortingTabController view↔model sync."""

from unittest.mock import MagicMock

import pytest

from app.controllers.settings_controller import SettingsController
from app.controllers.settings_tabs.sorting_tab_controller import SortingTabController
from app.models.settings import Settings
from app.utils.constants import SortMethod


class TestSortingTabUpdateView:
    """Test update_view_from_model pushes model state into dialog widgets."""

    def test_topological_algorithm_sets_topological_radio(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        controller, settings, dialog = sorting_tab
        settings.sorting_algorithm = SortMethod.TOPOLOGICAL

        controller.update_view_from_model()

        dialog.sorting_topological_radio.setChecked.assert_called_with(True)

    def test_alphabetical_algorithm_sets_alphabetical_radio(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        controller, settings, dialog = sorting_tab
        settings.sorting_algorithm = SortMethod.ALPHABETICAL

        controller.update_view_from_model()

        dialog.sorting_alphabetical_radio.setChecked.assert_called_with(True)

    def test_unconditional_checkboxes_pushed_to_view(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        """Checkboxes using unconditional setChecked(value) are always synced."""
        controller, settings, dialog = sorting_tab
        settings.try_download_missing_mods = True
        settings.duplicate_mods_warning = False
        settings.save_inactive_mods_sort_state = False

        controller.update_view_from_model()

        dialog.download_missing_mods_checkbox.setChecked.assert_called_with(True)
        dialog.show_duplicate_mods_warning_checkbox.setChecked.assert_called_with(False)
        dialog.save_inactive_mods_sort_state_checkbox.setChecked.assert_called_with(
            False
        )

    def test_recently_updated_indicator_pushed_to_view(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        """The indicator checkbox, threshold spinbox and its enabled state are synced."""
        controller, settings, dialog = sorting_tab
        settings.mod_list_updated_indicator = True
        settings.mod_list_updated_threshold_days = 7

        controller.update_view_from_model()

        dialog.mod_list_updated_indicator_checkbox.setChecked.assert_called_with(True)
        dialog.mod_list_updated_threshold_spinbox.setValue.assert_called_with(7)
        dialog.mod_list_updated_threshold_spinbox.setEnabled.assert_called_with(True)

    def test_if_guarded_checkboxes_only_set_when_true(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        """Some checkboxes use if-guard: only call setChecked(True) when model value is True.
        When False, setChecked is never called (matches existing SettingsController behavior)."""
        controller, settings, dialog = sorting_tab
        settings.use_moddependencies_as_loadTheseBefore = False
        settings.use_alternative_package_ids_as_satisfying_dependencies = False
        settings.prefer_versioned_about_tags = False

        controller.update_view_from_model()

        dialog.use_moddependencies_as_loadTheseBefore.setChecked.assert_not_called()
        dialog.use_alternative_package_ids_as_satisfying_dependencies_checkbox.setChecked.assert_not_called()
        dialog.prefer_versioned_about_tags_checkbox.setChecked.assert_not_called()


class TestSortingTabUpdateModel:
    """Test update_model_from_view reads dialog widget state into model."""

    def test_alphabetical_radio_sets_algorithm(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        controller, settings, dialog = sorting_tab
        settings.sorting_algorithm = SortMethod.TOPOLOGICAL
        dialog.sorting_alphabetical_radio.isChecked.return_value = True
        dialog.sorting_topological_radio.isChecked.return_value = False

        controller.update_model_from_view()

        assert settings.sorting_algorithm == SortMethod.ALPHABETICAL

    def test_topological_radio_sets_algorithm(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        controller, settings, dialog = sorting_tab
        settings.sorting_algorithm = SortMethod.ALPHABETICAL
        dialog.sorting_alphabetical_radio.isChecked.return_value = False
        dialog.sorting_topological_radio.isChecked.return_value = True

        controller.update_model_from_view()

        assert settings.sorting_algorithm == SortMethod.TOPOLOGICAL

    def test_checkbox_values_read_into_model(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        controller, settings, dialog = sorting_tab
        dialog.sorting_alphabetical_radio.isChecked.return_value = False
        dialog.sorting_topological_radio.isChecked.return_value = True
        dialog.use_moddependencies_as_loadTheseBefore.isChecked.return_value = True
        dialog.use_alternative_package_ids_as_satisfying_dependencies_checkbox.isChecked.return_value = False
        dialog.check_deps_checkbox.isChecked.return_value = False
        dialog.prefer_versioned_about_tags_checkbox.isChecked.return_value = True
        dialog.download_missing_mods_checkbox.isChecked.return_value = False
        dialog.show_duplicate_mods_warning_checkbox.isChecked.return_value = True
        dialog.hide_invalid_mods_when_filtering_checkbox.isChecked.return_value = True
        dialog.save_inactive_mods_sort_state_checkbox.isChecked.return_value = True

        controller.update_model_from_view()

        assert settings.use_moddependencies_as_loadTheseBefore is True
        assert settings.use_alternative_package_ids_as_satisfying_dependencies is False
        assert settings.check_dependencies_on_sort is False
        assert settings.prefer_versioned_about_tags is True
        assert settings.try_download_missing_mods is False
        assert settings.duplicate_mods_warning is True
        assert settings.hide_invalid_mods_when_filtering is True
        assert settings.save_inactive_mods_sort_state is True

    def test_recently_updated_indicator_read_into_model(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        """The indicator checkbox and threshold spinbox are read back into the model."""
        controller, settings, dialog = sorting_tab
        dialog.sorting_alphabetical_radio.isChecked.return_value = True
        dialog.sorting_topological_radio.isChecked.return_value = False
        dialog.mod_list_updated_indicator_checkbox.isChecked.return_value = True
        dialog.mod_list_updated_threshold_spinbox.value.return_value = 14

        controller.update_model_from_view()

        assert settings.mod_list_updated_indicator is True
        assert settings.mod_list_updated_threshold_days == 14


class TestClearIgnoredDuplicateMods:
    """The clear button empties the ignore list only when settings are applied."""

    def test_button_enabled_only_with_ignores(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        controller, settings, dialog = sorting_tab
        settings.ignored_duplicate_mods = {}
        controller.update_view_from_model()
        dialog.clear_ignored_duplicate_mods_button.setEnabled.assert_called_with(False)

        settings.ignored_duplicate_mods = {"a.mod": ["/x", "/y"]}
        controller.update_view_from_model()
        dialog.clear_ignored_duplicate_mods_button.setEnabled.assert_called_with(True)

    def test_clear_applied_on_save(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        controller, settings, _dialog = sorting_tab
        settings.ignored_duplicate_mods = {"a.mod": ["/x", "/y"]}

        controller._on_clear_ignored_duplicate_mods_clicked()
        controller.update_model_from_view()
        controller.apply_pending_clear()

        assert settings.ignored_duplicate_mods == {}

    def test_model_update_alone_keeps_ignores(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        controller, settings, _dialog = sorting_tab
        settings.ignored_duplicate_mods = {"a.mod": ["/x", "/y"]}

        controller._on_clear_ignored_duplicate_mods_clicked()
        controller.update_model_from_view()

        assert settings.ignored_duplicate_mods == {"a.mod": ["/x", "/y"]}

    def test_reopening_dialog_discards_pending_clear(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        controller, settings, _dialog = sorting_tab
        settings.ignored_duplicate_mods = {"a.mod": ["/x", "/y"]}

        controller._on_clear_ignored_duplicate_mods_clicked()
        controller.update_view_from_model()
        controller.update_model_from_view()
        controller.apply_pending_clear()

        assert settings.ignored_duplicate_mods == {"a.mod": ["/x", "/y"]}

    def test_no_clear_keeps_ignores(
        self, sorting_tab: tuple[SortingTabController, Settings, MagicMock]
    ) -> None:
        controller, settings, _dialog = sorting_tab
        settings.ignored_duplicate_mods = {"a.mod": ["/x", "/y"]}

        controller.update_model_from_view()

        assert settings.ignored_duplicate_mods == {"a.mod": ["/x", "/y"]}


def test_clear_button_click_is_connected(
    sorting_tab: tuple[SortingTabController, Settings, MagicMock],
) -> None:
    controller, _settings, dialog = sorting_tab

    controller.connect_signals()

    dialog.clear_ignored_duplicate_mods_button.clicked.connect.assert_called_once_with(
        controller._on_clear_ignored_duplicate_mods_clicked
    )


def _clear_then_ok(
    sorting_tab: tuple[SortingTabController, Settings, MagicMock],
    monkeypatch: pytest.MonkeyPatch,
    game_folder: str,
) -> tuple[SettingsController, MagicMock, list[dict[str, list[str]]]]:
    """Click Clear, then OK, on a SettingsController whose only tab is sorting.

    A game folder of ``"/bad"`` fails validation. Returns the controller, its
    mock dialog, and the ignore list as seen by each ``settings.save()`` call.
    """
    tab, settings, _dialog = sorting_tab
    settings.ignored_duplicate_mods = {"a.mod": ["/x", "/y"]}
    saved: list[dict[str, list[str]]] = []
    settings_dialog = MagicMock()
    settings_dialog.game_location.text.return_value = game_folder
    settings_dialog.config_folder_location.text.return_value = ""
    settings_dialog.local_mods_folder_location.text.return_value = ""
    settings_dialog.disable_save_button_blinking_checkbox.isChecked.return_value = (
        settings.disable_save_button_blinking
    )
    controller = SettingsController.__new__(SettingsController)
    controller.settings = settings
    controller.settings_dialog = settings_dialog
    controller.theme_controller = MagicMock()
    controller._sorting_tab_controller = tab
    controller._tab_controllers = {"sorting": tab}
    controller._settings_inputs_at_open = None
    monkeypatch.setattr(
        controller, "_validate_game_location", lambda path: (path != "/bad", "bad")
    )
    monkeypatch.setattr("app.controllers.settings_controller.QMessageBox", MagicMock())
    monkeypatch.setattr(
        settings,
        "save",
        lambda: saved.append(dict(settings.ignored_duplicate_mods)),
    )
    monkeypatch.setattr(
        settings, "_validate_steam_integration_config", MagicMock(return_value=False)
    )

    tab._on_clear_ignored_duplicate_mods_clicked()
    controller._on_global_ok_button_clicked()
    return controller, settings_dialog, saved


class TestClearIgnoredDuplicateModsOnOk:
    """The pending clear lands only when the settings dialog is accepted."""

    def test_failed_validation_then_cancel_keeps_ignores(
        self,
        sorting_tab: tuple[SortingTabController, Settings, MagicMock],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        tab, settings, _dialog = sorting_tab
        controller, _, saved = _clear_then_ok(sorting_tab, monkeypatch, "/bad")

        assert settings.ignored_duplicate_mods == {"a.mod": ["/x", "/y"]}
        assert saved == []

        controller._on_global_cancel_button_clicked()
        tab.apply_pending_clear()

        assert settings.ignored_duplicate_mods == {"a.mod": ["/x", "/y"]}

    def test_accepted_ok_clears_before_saving(
        self,
        sorting_tab: tuple[SortingTabController, Settings, MagicMock],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        _tab, settings, _dialog = sorting_tab
        _controller, _, saved = _clear_then_ok(sorting_tab, monkeypatch, "")

        assert settings.ignored_duplicate_mods == {}
        assert saved == [{}]

    def test_clear_survives_failed_ok_and_lands_on_retry(
        self,
        sorting_tab: tuple[SortingTabController, Settings, MagicMock],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        _tab, settings, _dialog = sorting_tab
        controller, settings_dialog, saved = _clear_then_ok(
            sorting_tab, monkeypatch, "/bad"
        )

        settings_dialog.game_location.text.return_value = ""
        controller._on_global_ok_button_clicked()

        assert settings.ignored_duplicate_mods == {}
        assert saved == [{}]

    def test_blinking_only_shortcut_does_not_drop_pending_clear(
        self,
        sorting_tab: tuple[SortingTabController, Settings, MagicMock],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Clear plus a blinking toggle must take the full save path."""
        _tab, settings, _dialog = sorting_tab
        controller, settings_dialog, saved = _clear_then_ok(
            sorting_tab, monkeypatch, "/bad"
        )
        settings_dialog.game_location.text.return_value = ""
        settings_dialog.disable_save_button_blinking_checkbox.isChecked.return_value = (
            not settings.disable_save_button_blinking
        )
        controller._settings_inputs_at_open = {}
        settings_dialog.other_settings_values.return_value = {}

        controller._on_global_ok_button_clicked()

        assert settings.ignored_duplicate_mods == {}
        assert saved == [{}]
