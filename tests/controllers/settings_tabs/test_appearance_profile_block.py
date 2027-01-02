"""Regression tests for the Appearance tab's profile block.

The profile format box and the Modern UI style boxes translate their
display labels, so the saved settings must carry the identifiers from
item data. The Modern UI settings sit in a group that shows under its
own profile only, the switch for Classic Color Visibility with them, and
OK saves every tab together, offering a single restart when a setting
that needs one changed.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

import pytest
from PySide6.QtTest import QSignalSpy
from PySide6.QtWidgets import QComboBox, QLayout, QWidget

from app.controllers.settings_tabs import appearance_tab_controller as module
from app.controllers.settings_tabs.appearance_tab_controller import (
    AppearanceTabController,
)
from app.utils.constants import CLASSIC_PROFILE, MODERN_PROFILE
from app.utils.event_bus import EventBus
from app.views.settings_dialog import SettingsDialog
from tests.settings_dialog_steps import select_by_identifier

PROFILE_COMBOBOXES: tuple[str, ...] = (
    "profile_format_combobox",
    "modern_row_style_combobox",
    "modern_category_style_combobox",
    "modern_category_align_combobox",
    "modern_active_style_combobox",
    "modern_panel_width_combobox",
    "modern_column_sizes_combobox",
)

STYLE_BOXES: tuple[tuple[str, str, str], ...] = (
    # combobox, identifier, the model attribute it feeds
    ("modern_row_style_combobox", "striped", "modern_ui_striped_rows"),
    ("modern_category_style_combobox", "neon", "modern_ui_category_style"),
    ("modern_category_align_combobox", "right", "modern_ui_category_text_align"),
    ("modern_active_style_combobox", "default", "modern_ui_active_mod_style"),
    ("modern_panel_width_combobox", "horizontal_scrollbar", "modern_ui_panel_width"),
    ("modern_column_sizes_combobox", "manual", "modern_ui_column_sizes"),
)


def _box(dialog: SettingsDialog, name: str) -> QComboBox:
    return getattr(dialog, name)


def _is_inside(widget: QWidget, ancestor: QWidget) -> bool:
    parent = widget.parentWidget()
    while parent is not None:
        if parent is ancestor:
            return True
        parent = parent.parentWidget()
    return False


def _row_of(outer: QLayout, target: QWidget) -> int:
    """The index of the outer layout's row holding a widget: the row
    itself or a nested layout that contains it."""
    for index in range(outer.count()):
        item = outer.itemAt(index)
        if item is None:
            continue
        if item.widget() is target:
            return index
        nested = item.layout()
        if nested is not None and nested.indexOf(target) >= 0:
            return index
    return -1


def _translate_labels(dialog: SettingsDialog) -> None:
    """Stand in for a translated run: every display label differs, the
    item data keeps the identifier."""
    for name in PROFILE_COMBOBOXES:
        box = _box(dialog, name)
        for index in range(box.count()):
            box.setItemText(index, f"译{index}")


@pytest.fixture()
def restart_spy(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    spy = MagicMock()
    monkeypatch.setattr(module, "restart_application", spy)
    return spy


@pytest.fixture()
def restart_question(
    monkeypatch: pytest.MonkeyPatch,
) -> MagicMock:
    """The restart prompt, answering Yes by default."""
    question = MagicMock(return_value=True)
    monkeypatch.setattr(module, "show_dialogue_conditional", question)
    return question


class TestTranslatedRun:
    def test_saves_identifiers_never_labels(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
    ) -> None:
        # A translated run: Modern UI was selected, every label differs
        controller, dialog, settings = profile_block
        _translate_labels(dialog)
        settings.profile_format = MODERN_PROFILE
        controller._update_view_from_model()
        for name, identifier, _attribute in STYLE_BOXES:
            select_by_identifier(dialog, name, identifier)
        controller._update_model_from_view()

        assert settings.profile_format == "RimSort - Modern UI"
        assert settings.modern_ui_striped_rows is True
        assert settings.modern_ui_category_style == "neon"
        assert settings.modern_ui_category_text_align == "right"
        assert settings.modern_ui_active_mod_style == "default"
        assert settings.modern_ui_panel_width == "horizontal_scrollbar"
        assert settings.modern_ui_column_sizes == "manual"
        restart_spy.assert_not_called()

    def test_saving_an_untouched_modern_selection_keeps_it(
        self,
        profile_block: Any,
    ) -> None:
        # Appearance in a translated run must not write the classic profile over a Modern selection
        controller, dialog, settings = profile_block
        _translate_labels(dialog)
        settings.profile_format = MODERN_PROFILE
        controller._update_view_from_model()
        controller._update_model_from_view()

        assert settings.profile_format == MODERN_PROFILE

    def test_saved_identifiers_reload_under_translated_labels(
        self,
        profile_block: Any,
    ) -> None:
        controller, dialog, _settings = profile_block
        _translate_labels(dialog)
        for name, identifier, _attribute in STYLE_BOXES:
            select_by_identifier(dialog, name, identifier)
        select_by_identifier(dialog, "profile_format_combobox", MODERN_PROFILE)
        controller._update_model_from_view()
        # A later run: the boxes start on their first item, the view rebuilt from what was saved
        for name in PROFILE_COMBOBOXES:
            _box(dialog, name).setCurrentIndex(0)
        controller._update_view_from_model()

        assert _box(dialog, "profile_format_combobox").currentData() == MODERN_PROFILE
        for name, identifier, _attribute in STYLE_BOXES:
            assert _box(dialog, name).currentData() == identifier


class TestModernGroupFollowsProfileFormat:
    def test_shown_only_while_modern_is_selected(self, profile_block: Any) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()
        group = dialog.modern_profile_group_box

        # The profile format box alone switches the profile: the group is a title, not a checkbox
        assert not group.isCheckable()
        assert not group.isChecked()
        assert group.isHidden()

        select_by_identifier(dialog, "profile_format_combobox", MODERN_PROFILE)

        assert not group.isHidden()
        assert not group.isChecked()
        for name, _identifier, _attribute in STYLE_BOXES:
            assert _box(dialog, name).isEnabled()

    def test_a_saved_classic_profile_starts_with_the_group_hidden(
        self, profile_block: Any
    ) -> None:
        controller, dialog, settings = profile_block
        dialog.modern_profile_group_box.setVisible(True)

        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()

        assert dialog.modern_profile_group_box.isHidden()

    def test_shown_for_a_saved_modern_profile(self, profile_block: Any) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = MODERN_PROFILE
        controller._update_view_from_model()

        assert not dialog.modern_profile_group_box.isHidden()

    def test_the_group_switches_nothing(self, profile_block: Any) -> None:
        """A click on the group's title is no switch: the profile format
        box alone chooses the profile."""
        controller, dialog, settings = profile_block
        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()

        dialog.modern_profile_group_box.setChecked(True)
        assert _box(dialog, "profile_format_combobox").currentData() == CLASSIC_PROFILE

        settings.profile_format = MODERN_PROFILE
        controller._update_view_from_model()
        dialog.modern_profile_group_box.setChecked(False)

        assert _box(dialog, "profile_format_combobox").currentData() == MODERN_PROFILE
        assert not dialog.modern_profile_group_box.isHidden()

    def test_the_group_follows_the_box_both_ways(self, profile_block: Any) -> None:
        _controller, dialog, _settings = profile_block
        for identifier in (MODERN_PROFILE, CLASSIC_PROFILE, MODERN_PROFILE):
            select_by_identifier(dialog, "profile_format_combobox", identifier)
            assert dialog.modern_profile_group_box.isHidden() == (
                identifier != MODERN_PROFILE
            )


class TestOkSavesEveryTabTogether:
    def test_selections_wait_for_ok(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
    ) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()
        select_by_identifier(dialog, "profile_format_combobox", MODERN_PROFILE)
        select_by_identifier(dialog, "modern_category_style_combobox", "neon")

        assert settings.profile_format == CLASSIC_PROFILE
        assert settings.modern_ui_category_style == "solid"
        restart_spy.assert_not_called()

    def test_ok_saves_the_block_with_the_other_tabs_and_offers_one_restart(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        restart_question: MagicMock,
    ) -> None:
        """Several selections in one visit, on more than one tab, are
        saved together; a save of the profile block alone once dropped
        the others."""
        controller, dialog, settings = profile_block
        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()
        select_by_identifier(dialog, "profile_format_combobox", MODERN_PROFILE)
        select_by_identifier(dialog, "modern_row_style_combobox", "striped")
        select_by_identifier(dialog, "modern_category_style_combobox", "neon")
        select_by_identifier(dialog, "modern_category_align_combobox", "right")
        select_by_identifier(dialog, "sound_set_combobox", "chimes")

        dialog.global_ok_button.click()

        assert settings.profile_format == MODERN_PROFILE
        assert settings.modern_ui_striped_rows is True
        assert settings.modern_ui_category_style == "neon"
        assert settings.modern_ui_category_text_align == "right"
        assert settings.sound_set == "chimes"
        restart_question.assert_called_once()
        restart_spy.assert_called_once()

    def test_a_switch_back_and_forth_in_one_visit_needs_no_restart(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        restart_question: MagicMock,
    ) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()
        select_by_identifier(dialog, "profile_format_combobox", MODERN_PROFILE)
        select_by_identifier(dialog, "profile_format_combobox", CLASSIC_PROFILE)

        dialog.global_ok_button.click()

        assert settings.profile_format == CLASSIC_PROFILE
        restart_question.assert_not_called()
        restart_spy.assert_not_called()

    def test_a_declined_restart_keeps_the_saved_block(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        _controller, dialog, settings = profile_block
        monkeypatch.setattr(
            module, "show_dialogue_conditional", MagicMock(return_value=False)
        )
        select_by_identifier(dialog, "profile_format_combobox", MODERN_PROFILE)

        dialog.global_ok_button.click()

        assert settings.profile_format == MODERN_PROFILE
        restart_spy.assert_not_called()


class TestOkPath:
    def test_ok_offers_restart_when_the_profile_format_switched(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        restart_question: MagicMock,
    ) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()
        select_by_identifier(dialog, "profile_format_combobox", MODERN_PROFILE)

        dialog.global_ok_button.click()

        assert settings.profile_format == MODERN_PROFILE
        restart_question.assert_called_once()
        restart_spy.assert_called_once()

    def test_ok_offers_restart_when_the_language_changed(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        restart_question: MagicMock,
    ) -> None:
        """The language needs a restart too, as its own label says."""
        controller, dialog, settings = profile_block
        controller._update_view_from_model()
        box = dialog.language_combobox
        box.addItem("English", "en_US")
        box.addItem("Français", "fr_FR")
        box.setCurrentIndex(0)
        controller._update_model_from_view()
        box.setCurrentIndex(1)

        dialog.global_ok_button.click()

        assert settings.language == "fr_FR"
        restart_question.assert_called_once()
        restart_spy.assert_called_once()

    def test_an_empty_language_box_saves_nothing_over_the_language(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        restart_question: MagicMock,
    ) -> None:
        """With no language to pick, OK leaves the saved language as it was."""
        controller, dialog, settings = profile_block
        controller._update_view_from_model()
        dialog.language_combobox.clear()

        dialog.global_ok_button.click()

        assert settings.language == "en_US"
        restart_question.assert_not_called()
        restart_spy.assert_not_called()

    def test_ok_stays_quiet_when_nothing_needing_a_restart_changed(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        restart_question: MagicMock,
    ) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = MODERN_PROFILE
        controller._update_view_from_model()
        select_by_identifier(dialog, "modern_category_style_combobox", "neon")

        dialog.global_ok_button.click()

        assert settings.profile_format == MODERN_PROFILE
        assert settings.modern_ui_category_style == "neon"
        restart_question.assert_not_called()
        restart_spy.assert_not_called()

    def test_the_flag_tracks_the_save(
        self,
        profile_block: Any,
    ) -> None:
        controller, dialog, _settings = profile_block
        appearance = controller._tab_controllers["appearance"]
        assert isinstance(appearance, AppearanceTabController)
        select_by_identifier(dialog, "profile_format_combobox", MODERN_PROFILE)
        appearance.update_model_from_view()
        assert appearance.restart_needed() is True

        appearance.update_model_from_view()
        assert appearance.restart_needed() is False


class TestUnknownSavedValues:
    def test_unknown_values_land_on_their_defaults(
        self,
        profile_block: Any,
    ) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = "RimSort - Old Layout"
        settings.modern_ui_category_style = "hologram"
        settings.modern_ui_category_text_align = "diagonal"
        settings.modern_ui_active_mod_style = "lava"
        settings.modern_ui_panel_width = "sideways"
        settings.modern_ui_column_sizes = "by hand"
        controller._update_view_from_model()
        controller._update_model_from_view()

        assert settings.profile_format == CLASSIC_PROFILE
        assert settings.modern_ui_category_style == "solid"
        assert settings.modern_ui_category_text_align == "center"
        assert settings.modern_ui_active_mod_style == "default"
        assert settings.modern_ui_panel_width == "both"
        assert settings.modern_ui_column_sizes == "automatic"
        assert dialog.modern_profile_group_box.isHidden()


class TestClassicColorVisibility:
    def test_the_switch_rests_under_the_classic_profile(
        self, profile_block: Any
    ) -> None:
        """The classic lists always draw a color the user picked, so the
        switch for it stands under the Modern UI alone."""
        controller, dialog, settings = profile_block
        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()
        assert dialog.classic_color_visibility_checkbox.isHidden()

        select_by_identifier(dialog, "profile_format_combobox", MODERN_PROFILE)

        assert not dialog.classic_color_visibility_checkbox.isHidden()

    def test_the_switch_is_loaded_and_saved(self, profile_block: Any) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = MODERN_PROFILE
        settings.modern_ui_classic_color_visibility = True
        controller._update_view_from_model()
        assert dialog.classic_color_visibility_checkbox.isChecked()

        dialog.classic_color_visibility_checkbox.setChecked(False)
        appearance = controller._tab_controllers["appearance"]
        assert isinstance(appearance, AppearanceTabController)
        appearance.update_model_from_view()

        assert settings.modern_ui_classic_color_visibility is False

    def test_a_change_recolors_the_lists_once_after_it_is_stored(
        self, profile_block: Any, fresh_event_bus: None
    ) -> None:
        """The colors the user picked come back on the rows, or leave
        them, as soon as the setting is saved; filling the dialog and a
        save that leaves it alone repaint nothing."""
        controller, dialog, settings = profile_block
        recolors = QSignalSpy(EventBus().do_change_mod_coloring_mode)
        stored_when_fired: list[bool] = []
        EventBus().do_change_mod_coloring_mode.connect(
            lambda: stored_when_fired.append(
                settings.modern_ui_classic_color_visibility
            )
        )
        appearance = controller._tab_controllers["appearance"]
        assert isinstance(appearance, AppearanceTabController)

        controller._update_view_from_model()
        dialog.classic_color_visibility_checkbox.click()
        appearance.update_model_from_view()
        # Saving the same view again is not another change
        appearance.update_model_from_view()

        assert recolors.count() == 1
        assert stored_when_fired == [True]


class TestTheRestartNote:
    def test_note_names_ok_and_the_restart(self, profile_block: Any) -> None:
        _controller, dialog, _settings = profile_block
        note = dialog.profile_apply_note

        assert note.wordWrap()
        assert "OK" in note.text()
        assert "restart" in note.text()

    def test_note_and_group_sit_under_the_profile_format_row(
        self,
        profile_block: Any,
    ) -> None:
        _controller, dialog, _settings = profile_block
        outer = dialog.profile_format_combobox.parentWidget().layout()
        assert outer is not None

        format_row = _row_of(outer, dialog.profile_format_combobox)
        assert format_row == 0
        assert _row_of(outer, dialog.profile_apply_note) == format_row + 1
        assert _row_of(outer, dialog.modern_profile_group_box) > format_row

    def test_modern_settings_live_inside_the_group(
        self,
        profile_block: Any,
    ) -> None:
        _controller, dialog, _settings = profile_block
        group = dialog.modern_profile_group_box

        for name in PROFILE_COMBOBOXES[1:]:
            assert _is_inside(_box(dialog, name), group)
        assert _is_inside(dialog.categories_file_input, group)
        for box in dialog.active_columns_comboboxes:
            assert _is_inside(box, group)

    def test_classic_theme_settings_stay_outside_the_group(
        self,
        profile_block: Any,
    ) -> None:
        # The theme applies to both profiles, so it stays reachable while the Modern group is off
        _controller, dialog, _settings = profile_block

        assert not _is_inside(
            dialog.enable_themes_checkbox, dialog.modern_profile_group_box
        )
        assert not _is_inside(dialog.themes_combobox, dialog.modern_profile_group_box)
