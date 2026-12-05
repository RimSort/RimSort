"""Tests for the Appearance tab's Accessibility Settings group.

Font and language live inside the group beside the animation setting,
so nothing that had a group of its own before is lost: the same
controls are reached through the same attributes, only parented under
it.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from PySide6.QtWidgets import QLabel, QLayout, QWidget
from pytestqt.qtbot import QtBot

from app.utils.app_info import AppInfo
from app.views.settings_dialog import SettingsDialog

RESOURCES = Path(__file__).resolve().parents[2]

THE_GROUP_HOLDS: tuple[str, ...] = (
    "font_family_combobox",
    "font_size_spinbox",
    "language_combobox",
    "sound_set_combobox",
    "sound_volume_slider",
    "disable_save_button_blinking_checkbox",
    "color_vision_combobox",
    "sorting_method_combobox",
    "colored_symbols_checkbox",
)


@pytest.fixture()
def dialog(qtbot: QtBot, monkeypatch: pytest.MonkeyPatch) -> SettingsDialog:
    monkeypatch.setattr(AppInfo(), "_theme_data_folder", RESOURCES / "themes")
    monkeypatch.setattr(AppInfo(), "_language_data_folder", RESOURCES / "locales")
    built = SettingsDialog()
    qtbot.addWidget(built)
    return built


def _is_inside(widget: QWidget, ancestor: QWidget) -> bool:
    parent = widget.parentWidget()
    while parent is not None:
        if parent is ancestor:
            return True
        parent = parent.parentWidget()
    return False


def _row_of(layout: QLayout, target: QWidget) -> int:
    """The index of the layout's row holding a widget, or -1."""
    for index in range(layout.count()):
        item = layout.itemAt(index)
        if item is not None and item.widget() is target:
            return index
    return -1


def _tab_layout(dialog: SettingsDialog) -> QLayout:
    """The layout of the Appearance tab's page, which holds the group."""
    tab = dialog.accessibility_group_box.parentWidget()
    assert tab is not None
    layout = tab.layout()
    assert layout is not None
    return layout


class TestTheAccessibilityGroup:
    def test_font_language_and_animation_live_inside_it(
        self, dialog: SettingsDialog
    ) -> None:
        for name in THE_GROUP_HOLDS:
            widget = getattr(dialog, name)
            assert _is_inside(widget, dialog.accessibility_group_box), name

    def test_its_sections_run_font_language_sound_animation_then_color_vision(
        self, dialog: SettingsDialog
    ) -> None:
        layout = dialog.accessibility_group_box.layout()
        assert layout is not None
        headings = {
            label.text(): _row_of(layout, label)
            for label in dialog.accessibility_group_box.findChildren(QLabel)
        }
        assert headings["Font"] < headings["Language"]
        assert headings["Language"] < headings["Sound"]
        assert headings["Sound"] < headings["Animation Reductions"]
        assert headings["Animation Reductions"] < headings["Color Vision"]

    def test_its_title_stands_right_above_it(self, dialog: SettingsDialog) -> None:
        tab_layout = _tab_layout(dialog)
        title = next(
            label
            for label in dialog.findChildren(QLabel)
            if label.text() == "Accessibility Settings"
        )
        assert _row_of(tab_layout, title) + 1 == _row_of(
            tab_layout, dialog.accessibility_group_box
        )

    def test_the_two_old_groups_are_folded_in(self, dialog: SettingsDialog) -> None:
        texts = {label.text() for label in dialog.findChildren(QLabel)}
        assert "Font Settings" not in texts
        assert "Language Setting" not in texts

    def test_the_blink_option_is_no_longer_loose_on_the_tab(
        self, dialog: SettingsDialog
    ) -> None:
        tab_layout = _tab_layout(dialog)
        assert _row_of(tab_layout, dialog.disable_save_button_blinking_checkbox) == -1
