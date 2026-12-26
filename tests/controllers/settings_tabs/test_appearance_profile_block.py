"""Regression tests for the Appearance tab's profile block.

The profile format box and the Modern UI style boxes translate their
display labels, so the saved settings must carry the identifiers from
item data. The Modern UI settings sit in a checkable group box that
follows the profile format, and one Confirm saves the block and offers
a single restart.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

import pytest
from PySide6.QtWidgets import QComboBox, QLayout, QWidget

from app.controllers.settings_tabs import appearance_tab_controller as module
from app.controllers.settings_tabs.appearance_tab_controller import (
    AppearanceTabController,
)
from app.utils.constants import CLASSIC_PROFILE, MODERN_PROFILE
from app.views.settings_dialog import SettingsDialog

PROFILE_COMBOBOXES: tuple[str, ...] = (
    "profile_format_combobox",
    "modern_row_style_combobox",
    "modern_category_style_combobox",
    "modern_category_align_combobox",
    "modern_active_style_combobox",
)

STYLE_BOXES: tuple[tuple[str, str, str], ...] = (
    # combobox, identifier, the model attribute it feeds
    ("modern_row_style_combobox", "striped", "modern_ui_striped_rows"),
    ("modern_category_style_combobox", "neon", "modern_ui_category_style"),
    ("modern_category_align_combobox", "right", "modern_ui_category_text_align"),
    ("modern_active_style_combobox", "default", "modern_ui_active_mod_style"),
)


def _box(dialog: SettingsDialog, name: str) -> QComboBox:
    return getattr(dialog, name)


def _select(dialog: SettingsDialog, name: str, identifier: str) -> None:
    index = _box(dialog, name).findData(identifier)
    assert index >= 0, f"{name} has no item {identifier!r}"
    _box(dialog, name).setCurrentIndex(index)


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
            _select(dialog, name, identifier)
        controller._update_model_from_view()

        assert settings.profile_format == "RimSort - Modern UI"
        assert settings.modern_ui_striped_rows is True
        assert settings.modern_ui_category_style == "neon"
        assert settings.modern_ui_category_text_align == "right"
        assert settings.modern_ui_active_mod_style == "default"
        restart_spy.assert_not_called()

    def test_saving_an_untouched_modern_selection_keeps_it(
        self,
        profile_block: Any,
    ) -> None:
        # Opening Appearance in a translated run and pressing OK must
        # not write the classic profile over a Modern UI selection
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
            _select(dialog, name, identifier)
        _select(dialog, "profile_format_combobox", MODERN_PROFILE)
        controller._update_model_from_view()
        # A later run: the boxes start on their first item and the view is
        # rebuilt from what was saved
        for name in PROFILE_COMBOBOXES:
            _box(dialog, name).setCurrentIndex(0)
        controller._update_view_from_model()

        assert _box(dialog, "profile_format_combobox").currentData() == MODERN_PROFILE
        for name, identifier, _attribute in STYLE_BOXES:
            assert _box(dialog, name).currentData() == identifier


class TestModernGroupFollowsProfileFormat:
    def test_shown_and_enabled_only_while_modern_is_selected(
        self, profile_block: Any
    ) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()
        group = dialog.modern_profile_group_box

        assert group.isCheckable()
        assert not group.isChecked()
        assert group.isHidden()
        for name, _identifier, _attribute in STYLE_BOXES:
            assert not _box(dialog, name).isEnabled()

        _select(dialog, "profile_format_combobox", MODERN_PROFILE)

        assert group.isChecked()
        assert not group.isHidden()
        for name, _identifier, _attribute in STYLE_BOXES:
            assert _box(dialog, name).isEnabled()

    def test_a_saved_classic_profile_starts_with_the_box_hidden(
        self, profile_block: Any
    ) -> None:
        controller, dialog, settings = profile_block
        dialog.modern_profile_group_box.setVisible(True)

        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()

        assert dialog.modern_profile_group_box.isHidden()

    def test_checked_for_a_saved_modern_profile(self, profile_block: Any) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = MODERN_PROFILE
        controller._update_view_from_model()

        assert dialog.modern_profile_group_box.isChecked()
        assert not dialog.modern_profile_group_box.isHidden()

    def test_checkbox_selects_the_profile_format(self, profile_block: Any) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()

        dialog.modern_profile_group_box.setChecked(True)
        assert _box(dialog, "profile_format_combobox").currentData() == MODERN_PROFILE

        dialog.modern_profile_group_box.setChecked(False)
        assert _box(dialog, "profile_format_combobox").currentData() == CLASSIC_PROFILE

    def test_clearing_the_checkbox_hides_the_box_again(
        self, profile_block: Any
    ) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = MODERN_PROFILE
        controller._update_view_from_model()
        assert not dialog.modern_profile_group_box.isHidden()

        dialog.modern_profile_group_box.setChecked(False)

        assert _box(dialog, "profile_format_combobox").currentData() == CLASSIC_PROFILE
        assert dialog.modern_profile_group_box.isHidden()

    def test_checkbox_and_box_stay_in_sync(
        self,
        profile_block: Any,
    ) -> None:
        _controller, dialog, _settings = profile_block
        for identifier in (MODERN_PROFILE, CLASSIC_PROFILE, MODERN_PROFILE):
            _select(dialog, "profile_format_combobox", identifier)
            assert dialog.modern_profile_group_box.isChecked() == (
                identifier == MODERN_PROFILE
            )
            assert dialog.modern_profile_group_box.isHidden() == (
                identifier != MODERN_PROFILE
            )


class TestOneConfirmOneRestart:
    def test_selections_wait_for_confirm(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
    ) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()
        _select(dialog, "profile_format_combobox", MODERN_PROFILE)
        _select(dialog, "modern_category_style_combobox", "neon")

        assert settings.profile_format == CLASSIC_PROFILE
        assert settings.modern_ui_category_style == "solid"
        restart_spy.assert_not_called()

    def test_confirm_saves_the_block_and_restarts_once(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        restart_question: MagicMock,
    ) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = CLASSIC_PROFILE
        controller._update_view_from_model()
        # Several selections in one visit, where each once asked for its own
        # restart
        _select(dialog, "profile_format_combobox", MODERN_PROFILE)
        _select(dialog, "modern_row_style_combobox", "striped")
        _select(dialog, "modern_category_style_combobox", "neon")
        _select(dialog, "modern_category_align_combobox", "right")

        dialog.modern_theme_confirm_button.click()

        assert settings.profile_format == MODERN_PROFILE
        assert settings.modern_ui_striped_rows is True
        assert settings.modern_ui_category_style == "neon"
        assert settings.modern_ui_category_text_align == "right"
        restart_question.assert_called_once()
        restart_spy.assert_called_once()

    def test_declined_restart_keeps_the_saved_block(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        _controller, dialog, settings = profile_block
        monkeypatch.setattr(
            module, "show_dialogue_conditional", MagicMock(return_value=False)
        )
        _select(dialog, "profile_format_combobox", MODERN_PROFILE)

        dialog.modern_theme_confirm_button.click()

        assert settings.profile_format == MODERN_PROFILE
        restart_spy.assert_not_called()

    def test_confirm_alone_never_restarts_twice(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        restart_question: MagicMock,
    ) -> None:
        _controller, dialog, _settings = profile_block
        # The default profile is classic, so every click applies a
        # switch to Modern UI and asks once
        _select(dialog, "profile_format_combobox", MODERN_PROFILE)
        dialog.modern_theme_confirm_button.click()
        _select(dialog, "profile_format_combobox", CLASSIC_PROFILE)
        dialog.modern_theme_confirm_button.click()

        # One question per click, and one restart per question
        assert restart_question.call_count == 2
        assert restart_spy.call_count == 2


class TestConfirmStaysReachable:
    def test_confirm_is_enabled_under_both_profiles(
        self,
        profile_block: Any,
    ) -> None:
        _controller, dialog, _settings = profile_block
        for identifier in (CLASSIC_PROFILE, MODERN_PROFILE, CLASSIC_PROFILE):
            _select(dialog, "profile_format_combobox", identifier)
            assert dialog.modern_theme_confirm_button.isEnabled(), identifier

    def test_confirm_applies_a_switch_back_to_classic(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        restart_question: MagicMock,
    ) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = MODERN_PROFILE
        controller._update_view_from_model()
        _select(dialog, "profile_format_combobox", CLASSIC_PROFILE)

        dialog.modern_theme_confirm_button.click()

        assert settings.profile_format == CLASSIC_PROFILE
        restart_question.assert_called_once()
        restart_spy.assert_called_once()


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
        _select(dialog, "profile_format_combobox", MODERN_PROFILE)

        dialog.global_ok_button.click()

        assert settings.profile_format == MODERN_PROFILE
        restart_question.assert_called_once()
        restart_spy.assert_called_once()

    def test_ok_stays_quiet_when_the_profile_format_stayed(
        self,
        profile_block: Any,
        restart_spy: MagicMock,
        restart_question: MagicMock,
    ) -> None:
        controller, dialog, settings = profile_block
        settings.profile_format = MODERN_PROFILE
        controller._update_view_from_model()
        _select(dialog, "modern_category_style_combobox", "neon")

        dialog.global_ok_button.click()

        assert settings.profile_format == MODERN_PROFILE
        assert settings.modern_ui_category_style == "neon"
        restart_question.assert_not_called()
        restart_spy.assert_not_called()

    def test_switched_flag_tracks_the_save(
        self,
        profile_block: Any,
    ) -> None:
        controller, dialog, _settings = profile_block
        appearance = controller._tab_controllers["appearance"]
        assert isinstance(appearance, AppearanceTabController)
        _select(dialog, "profile_format_combobox", MODERN_PROFILE)
        appearance.update_model_from_view()
        assert appearance.profile_format_switched() is True

        appearance.update_model_from_view()
        assert appearance.profile_format_switched() is False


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
        controller._update_view_from_model()
        controller._update_model_from_view()

        assert settings.profile_format == CLASSIC_PROFILE
        assert settings.modern_ui_category_style == "solid"
        assert settings.modern_ui_category_text_align == "center"
        assert settings.modern_ui_active_mod_style == "default"
        assert not dialog.modern_profile_group_box.isChecked()


class TestConfirmNote:
    def test_note_names_confirm_and_the_restart(self, profile_block: Any) -> None:
        _controller, dialog, _settings = profile_block
        note = dialog.profile_apply_note

        assert note.wordWrap()
        assert "Confirm" in note.text()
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
        # The theme applies to both profiles, so it stays reachable
        # while the Modern UI group is disabled
        _controller, dialog, _settings = profile_block

        assert not _is_inside(
            dialog.enable_themes_checkbox, dialog.modern_profile_group_box
        )
        assert not _is_inside(dialog.themes_combobox, dialog.modern_profile_group_box)
