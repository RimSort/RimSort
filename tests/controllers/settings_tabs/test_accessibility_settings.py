"""Tests for the Accessibility settings the Appearance tab saves.

The sound set, the color blindness and the sorting method are saved by
their identifiers, never by their translated labels, and the volume bar
belongs to RimSort's own sounds only.
"""

from __future__ import annotations

from pytestqt.qtbot import QtBot

from app.controllers.settings_controller import SettingsController
from app.models.settings import Settings
from app.utils.color_vision import DEFICIENCIES, NO_CORRECTION
from app.utils.mod_marks import SORTING_METHODS
from app.utils.sounds import SOUND_SETS, WINDOWS_DEFAULT
from app.views.settings_dialog import SettingsDialog

Block = tuple[SettingsController, SettingsDialog, Settings]


def _select(dialog: SettingsDialog, name: str, identifier: str) -> None:
    box = getattr(dialog, name)
    index = box.findData(identifier)
    assert index >= 0, f"{name} has no item {identifier!r}"
    box.setCurrentIndex(index)


class TestSoundSettings:
    def test_the_set_and_volume_load_and_save(self, profile_block: Block) -> None:
        controller, dialog, settings = profile_block
        appearance = controller._tab_controllers["appearance"]
        settings.sound_set = "soft"
        settings.sound_volume = 35

        appearance.update_view_from_model()

        assert dialog.sound_set_combobox.currentData() == "soft"
        assert dialog.sound_volume_slider.value() == 35
        assert dialog.sound_volume_value_label.text() == "35"
        _select(dialog, "sound_set_combobox", "loud")
        dialog.sound_volume_slider.setValue(80)

        appearance.update_model_from_view()

        assert settings.sound_set == "loud"
        assert settings.sound_volume == 80

    def test_the_volume_bar_rests_under_the_default_set(
        self, profile_block: Block
    ) -> None:
        _controller, dialog, _settings = profile_block
        assert dialog.sound_set_combobox.currentData() == WINDOWS_DEFAULT
        assert not dialog.sound_volume_slider.isEnabled()
        _select(dialog, "sound_set_combobox", "standard")
        assert dialog.sound_volume_slider.isEnabled()
        _select(dialog, "sound_set_combobox", WINDOWS_DEFAULT)
        assert not dialog.sound_volume_slider.isEnabled()

    def test_the_volume_bar_counts_as_a_setting_change(
        self, profile_block: Block
    ) -> None:
        _controller, dialog, _settings = profile_block
        dialog.sound_volume_slider.setValue(55)
        assert dialog.other_settings_values().get(dialog.sound_volume_slider) == 55

    def test_the_menu_offers_the_system_sound_and_three_sets(
        self, profile_block: Block
    ) -> None:
        _controller, dialog, _settings = profile_block
        box = dialog.sound_set_combobox
        identifiers = [box.itemData(index) for index in range(box.count())]
        assert identifiers == [identifier for _label, identifier in SOUND_SETS]

    def test_a_translated_label_never_reaches_the_saved_set(
        self, profile_block: Block, qtbot: QtBot
    ) -> None:
        controller, dialog, settings = profile_block
        box = dialog.sound_set_combobox
        for index in range(box.count()):
            box.setItemText(index, f"译{index}")
        _select(dialog, "sound_set_combobox", "standard")

        controller._tab_controllers["appearance"].update_model_from_view()

        assert settings.sound_set == "standard"


class TestColorVisionSettings:
    def test_the_deficiency_the_method_and_the_switch_load_and_save(
        self, profile_block: Block
    ) -> None:
        controller, dialog, settings = profile_block
        appearance = controller._tab_controllers["appearance"]
        settings.color_vision_deficiency = "tritanomaly"
        settings.sorting_method = "symbols"
        settings.colored_symbols = True

        appearance.update_view_from_model()

        assert dialog.color_vision_combobox.currentData() == "tritanomaly"
        assert dialog.sorting_method_combobox.currentData() == "symbols"
        assert dialog.colored_symbols_checkbox.isChecked()
        _select(dialog, "color_vision_combobox", "deuteranopia")
        _select(dialog, "sorting_method_combobox", "colors")
        dialog.colored_symbols_checkbox.setChecked(False)

        appearance.update_model_from_view()

        assert settings.color_vision_deficiency == "deuteranopia"
        assert settings.sorting_method == "colors"
        assert settings.colored_symbols is False

    def test_stored_values_the_menus_do_not_know_load_as_the_defaults(
        self, profile_block: Block
    ) -> None:
        controller, dialog, settings = profile_block
        settings.color_vision_deficiency = "blurple"
        settings.sorting_method = "by size"

        controller._tab_controllers["appearance"].update_view_from_model()

        assert dialog.color_vision_combobox.currentData() == NO_CORRECTION
        assert dialog.sorting_method_combobox.currentData() == "both"

    def test_the_menus_list_the_deficiencies_and_the_methods(
        self, profile_block: Block
    ) -> None:
        _controller, dialog, _settings = profile_block
        for name, items in (
            ("color_vision_combobox", DEFICIENCIES),
            ("sorting_method_combobox", SORTING_METHODS),
        ):
            box = getattr(dialog, name)
            identifiers = [box.itemData(index) for index in range(box.count())]
            assert identifiers == [identifier for _label, identifier in items]

    def test_a_translated_label_never_reaches_the_saved_deficiency(
        self, profile_block: Block, qtbot: QtBot
    ) -> None:
        controller, dialog, settings = profile_block
        box = dialog.color_vision_combobox
        for index in range(box.count()):
            box.setItemText(index, f"译{index}")
        _select(dialog, "color_vision_combobox", "protanopia")

        controller._tab_controllers["appearance"].update_model_from_view()

        assert settings.color_vision_deficiency == "protanopia"
