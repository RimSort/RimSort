"""Tests for the settings dialog's Accessibility and Appearance tabs.

Accessibility is a tab of its own, holding the font, the color vision,
the animation setting, the alert sounds and the language in its
sections; no tab is named Sounds or Language. Appearance keeps the
profile, the theme and the windows. The new settings carry a tooltip
that says what they do, the font size has no reset button of its own,
and the profile block has no Confirm button: OK saves every tab
together.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock
from xml.etree import ElementTree

import pytest
from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontDatabase,
    QFontInfo,
    QFontMetrics,
    QImage,
    QPainter,
)
from PySide6.QtWidgets import (
    QLabel,
    QPushButton,
    QStyle,
    QStyleOptionViewItem,
    QWidget,
)
from pytestqt.qtbot import QtBot

from app.utils import sounds
from app.utils.app_info import AppInfo
from app.utils.modern_settings import COLUMN_PRESETS
from app.utils.sounds import WINDOWS_DEFAULT
from app.views.font_family_delegate import FontFamilyDelegate
from app.views.settings_dialog import SettingsDialog
from tests.settings_dialog_steps import select_by_identifier
from tests.views.translated_run import Dictionary

RESOURCES = Path(__file__).resolve().parents[2]

ACCESSIBILITY_HOLDS: tuple[str, ...] = (
    "font_family_combobox",
    "font_size_spinbox",
    "color_vision_combobox",
    "sorting_method_combobox",
    "colored_symbols_checkbox",
    "classic_color_visibility_checkbox",
    "disable_save_button_blinking_checkbox",
    "sound_set_combobox",
    "sound_volume_slider",
    "sound_volume_value_label",
    "sound_preview_button",
    "language_combobox",
)
# The tab's sections, in the order they are read
ACCESSIBILITY_SECTIONS: tuple[str, ...] = (
    "Font Settings",
    "Color Vision",
    "Animation Reductions",
    "Alert Sounds",
    "Language Setting",
)
APPEARANCE_HOLDS: tuple[str, ...] = (
    "profile_format_combobox",
    "enable_themes_checkbox",
    "themes_combobox",
    "main_launch_maximized_radio",
    "browser_custom_width_spinbox",
    "settings_custom_width_spinbox",
)
# Every setting this profile adds, each with a tooltip of its own
DESCRIBED: tuple[str, ...] = (
    "profile_format_combobox",
    "modern_row_style_combobox",
    "modern_category_style_combobox",
    "modern_category_align_combobox",
    "modern_active_style_combobox",
    "modern_panel_width_combobox",
    "modern_column_sizes_combobox",
    "font_family_combobox",
    "font_size_spinbox",
    "color_vision_combobox",
    "sorting_method_combobox",
    "colored_symbols_checkbox",
    "classic_color_visibility_checkbox",
    "disable_save_button_blinking_checkbox",
    "sound_set_combobox",
    "sound_volume_slider",
    "sound_preview_button",
    "language_combobox",
)


@pytest.fixture()
def dialog(qtbot: QtBot, monkeypatch: pytest.MonkeyPatch) -> SettingsDialog:
    monkeypatch.setattr(AppInfo(), "_theme_data_folder", RESOURCES / "themes")
    monkeypatch.setattr(AppInfo(), "_language_data_folder", RESOURCES / "locales")
    built = SettingsDialog()
    qtbot.addWidget(built)
    return built


def _tab_title(dialog: SettingsDialog, widget: QWidget) -> str:
    """The title of the tab the widget sits on."""
    parent = widget.parentWidget()
    while parent is not None and dialog.tab_widget.indexOf(parent) == -1:
        parent = parent.parentWidget()
    assert parent is not None
    return dialog.tab_widget.tabText(dialog.tab_widget.indexOf(parent))


def _is_inside(widget: QWidget, ancestor: QWidget) -> bool:
    parent = widget.parentWidget()
    while parent is not None:
        if parent is ancestor:
            return True
        parent = parent.parentWidget()
    return False


class TestTheTabs:
    def test_accessibility_holds_the_font_the_colors_the_sounds_and_the_language(
        self, dialog: SettingsDialog
    ) -> None:
        for name in ACCESSIBILITY_HOLDS:
            assert _tab_title(dialog, getattr(dialog, name)) == "Accessibility", name

    def test_no_tab_is_named_sounds_or_language(self, dialog: SettingsDialog) -> None:
        titles = [
            dialog.tab_widget.tabText(i) for i in range(dialog.tab_widget.count())
        ]
        assert "Sounds" not in titles
        assert "Language" not in titles

    def test_its_sections_run_font_color_vision_animation_sounds_language(
        self, dialog: SettingsDialog
    ) -> None:
        tab = dialog.font_family_combobox.parentWidget()
        while tab is not None and dialog.tab_widget.indexOf(tab) == -1:
            tab = tab.parentWidget()
        assert tab is not None
        page = tab.findChild(QWidget, "qt_scrollarea_viewport")
        assert page is not None
        headings = [label.text() for label in page.findChildren(QLabel)]
        at = [headings.index(section) for section in ACCESSIBILITY_SECTIONS]
        assert at == sorted(at)

    def test_appearance_keeps_the_profile_the_theme_and_the_windows(
        self, dialog: SettingsDialog
    ) -> None:
        for name in APPEARANCE_HOLDS:
            assert _tab_title(dialog, getattr(dialog, name)) == "Appearance", name

    def test_accessibility_follows_appearance(self, dialog: SettingsDialog) -> None:
        titles = [
            dialog.tab_widget.tabText(index)
            for index in range(dialog.tab_widget.count())
        ]
        at = titles.index("Appearance")
        assert titles[at + 1] == "Accessibility"


class TestTheTooltips:
    @pytest.mark.parametrize("name", DESCRIBED)
    def test_each_new_setting_says_what_it_does(
        self, dialog: SettingsDialog, name: str
    ) -> None:
        tooltip = getattr(dialog, name).toolTip()

        assert tooltip.strip() == tooltip and len(tooltip.split()) >= 4, tooltip

    def test_every_active_columns_slot_is_described(
        self, dialog: SettingsDialog
    ) -> None:
        for box in dialog.active_columns_comboboxes:
            assert box.toolTip()

    def test_the_category_file_field_is_described(self, dialog: SettingsDialog) -> None:
        assert dialog.categories_file_input.toolTip()

    def test_the_visibility_switch_says_what_it_shows(
        self, dialog: SettingsDialog
    ) -> None:
        tooltip = dialog.classic_color_visibility_checkbox.toolTip()

        assert "picked" in tooltip
        assert "hidden" in tooltip


class TestPanelCustomization:
    def test_the_section_stands_in_the_modern_group_with_its_two_settings(
        self, dialog: SettingsDialog
    ) -> None:
        select_by_identifier(dialog, "profile_format_combobox", "RimSort - Modern UI")
        group = dialog.modern_profile_group_box
        texts = {label.text() for label in group.findChildren(QLabel)}
        assert "Panel Customization" in texts
        assert "Panel Width" in texts
        assert "Column Sizes" in texts
        assert _is_inside(dialog.modern_panel_width_combobox, group)
        assert _is_inside(dialog.modern_column_sizes_combobox, group)

    def test_panel_width_offers_fixed_a_scrollbar_or_both(
        self, dialog: SettingsDialog
    ) -> None:
        box = dialog.modern_panel_width_combobox
        assert [box.itemText(index) for index in range(box.count())] == [
            "Fixed",
            "Horizontal Scrollbar",
            "Both",
        ]
        assert box.itemData(2) == "both"

    def test_column_sizes_offers_manual_or_automatic(
        self, dialog: SettingsDialog
    ) -> None:
        box = dialog.modern_column_sizes_combobox
        assert [box.itemText(index) for index in range(box.count())] == [
            "Manual",
            "Automatic",
        ]
        assert box.itemData(1) == "automatic"


# Every Modern UI choice box with the labels it offers, in order
MODERN_CHOICES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("modern_row_style_combobox", ("Plain", "Striped")),
    ("modern_category_style_combobox", ("Solid", "Neon")),
    ("modern_category_align_combobox", ("Left", "Center", "Right")),
    ("modern_active_style_combobox", ("Default", "Double Gradient")),
    ("modern_panel_width_combobox", ("Fixed", "Horizontal Scrollbar", "Both")),
    ("modern_column_sizes_combobox", ("Manual", "Automatic")),
)


class TestTheLabelsReachTheTranslators:
    @pytest.mark.parametrize(("name", "labels"), MODERN_CHOICES)
    def test_a_choice_is_shown_in_the_user_s_language(
        self,
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
        dictionary: Dictionary,
        name: str,
        labels: tuple[str, ...],
    ) -> None:
        """In a translated run a choice shows its label translated, and
        saves its identifier."""
        monkeypatch.setattr(AppInfo(), "_theme_data_folder", RESOURCES / "themes")
        monkeypatch.setattr(AppInfo(), "_language_data_folder", RESOURCES / "locales")
        built = SettingsDialog()
        qtbot.addWidget(built)
        box = getattr(built, name)

        assert [box.itemText(index) for index in range(box.count())] == [
            f"‹{label}›" for label in labels
        ]

    def test_every_choice_s_label_is_filed_for_the_translators(self) -> None:
        """The extractor files a label only where it is marked for
        translation; built inside the dialog, a label never reached the
        locale files and stayed English in every language."""
        catalog = (RESOURCES / "locales" / "en_US.ts").read_text(encoding="utf-8")
        for _name, labels in MODERN_CHOICES:
            for label in labels:
                assert f"<source>{label}</source>" in catalog, label

    def test_a_preset_s_button_and_line_are_shown_in_the_user_s_language(
        self,
        qtbot: QtBot,
        monkeypatch: pytest.MonkeyPatch,
        dictionary: Dictionary,
    ) -> None:
        monkeypatch.setattr(AppInfo(), "_theme_data_folder", RESOURCES / "themes")
        monkeypatch.setattr(AppInfo(), "_language_data_folder", RESOURCES / "locales")
        built = SettingsDialog()
        qtbot.addWidget(built)

        for preset in COLUMN_PRESETS:
            assert built.column_preset_buttons[preset.identifier].text() == (
                f"‹{preset.label}›"
            )
            assert built.column_preset_notes[preset.identifier].text() == (
                f"‹{preset.description}›"
            )

    def test_every_preset_s_button_and_line_are_filed_for_the_translators(self) -> None:
        # The catalog is XML, where an apostrophe is written escaped; the texts are read as parsed
        catalog = ElementTree.parse(RESOURCES / "locales" / "en_US.ts")
        filed = {source.text for source in catalog.iter("source")}
        for preset in COLUMN_PRESETS:
            for text in (preset.label, preset.description):
                assert text in filed, text


class TestWhatWasTakenOut:
    def test_the_font_size_has_no_reset_button_of_its_own(
        self, dialog: SettingsDialog
    ) -> None:
        # Reset to Defaults, the dialog's own button, stays
        assert "Reset" not in [
            button.text() for button in dialog.findChildren(QPushButton)
        ]

    def test_the_profile_block_has_no_confirm_button(
        self, dialog: SettingsDialog
    ) -> None:
        assert "Confirm" not in [
            button.text() for button in dialog.findChildren(QPushButton)
        ]

    def test_nothing_is_shown_as_the_classic_profile_under_modern(
        self, dialog: SettingsDialog
    ) -> None:
        select_by_identifier(dialog, "profile_format_combobox", "RimSort - Modern UI")
        texts = {label.text() for label in dialog.findChildren(QLabel)}
        assert not any("classic" in text.casefold() for text in texts)

    def test_the_categories_file_has_no_picker(self, dialog: SettingsDialog) -> None:
        """The categories file has one fixed place: the field says where
        it is, and only Open leads to it."""
        assert not hasattr(dialog, "categories_file_choose_button")
        assert dialog.categories_file_input.isReadOnly()
        assert dialog.categories_file_open_button.isEnabled()


def _latin_family() -> str:
    """The first family this machine lists that also writes Latin."""
    for family in QFontDatabase.families():
        if QFontDatabase.WritingSystem.Latin in QFontDatabase.writingSystems(family):
            return family
    pytest.skip("this machine lists no font that writes Latin")


class TestTheFontList:
    """Qt's own font box sets the same font-format symbol before every
    name; RimSort's rows draw the name alone, in its own typeface."""

    def test_the_dialog_hands_the_rows_to_rimsort_s_delegate(
        self, dialog: SettingsDialog
    ) -> None:
        assert isinstance(
            dialog.font_family_combobox.view().itemDelegate(), FontFamilyDelegate
        )

    def test_a_row_paints_the_name_and_nothing_of_another_color(
        self, dialog: SettingsDialog
    ) -> None:
        box = dialog.font_family_combobox
        font = QFont(_latin_family())
        font.setPointSize(10)
        # Hard edges, so the name itself makes greys only and a symbol shows by its color
        font.setStyleStrategy(QFont.StyleStrategy.NoAntialias)
        option = QStyleOptionViewItem()
        option.font = font
        option.rect = QRect(0, 0, 400, 40)
        option.state = QStyle.StateFlag.State_Enabled
        option.direction = Qt.LayoutDirection.LeftToRight
        option.displayAlignment = (
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        image = QImage(400, 40, QImage.Format.Format_RGB32)
        image.fill(QColor("white"))
        painter = QPainter(image)
        painter.setPen(QColor("black"))
        try:
            box.view().itemDelegate().paint(painter, option, box.model().index(0, 0))
        finally:
            painter.end()

        colored = sum(
            1
            for y in range(image.height())
            for x in range(image.width())
            if (color := image.pixelColor(x, y)).red() - color.blue() > 60
        )
        assert colored == 0

    def test_each_name_keeps_its_own_typeface(self) -> None:
        family = _latin_family()
        base = QFont(family)
        base.setPointSize(10)

        drawn = FontFamilyDelegate.name_font(base, family)

        assert drawn.families()[0] == family
        # Half again the list's size, as Qt's own rows are drawn
        assert drawn.pointSize() == QFontInfo(base).pointSize() * 3 // 2

    def test_a_row_asks_for_the_room_its_name_takes(
        self, dialog: SettingsDialog
    ) -> None:
        """As in Qt's own rows, the room is the name's at half again the list's size."""
        box = dialog.font_family_combobox
        option = QStyleOptionViewItem()
        option.font = QFont(_latin_family())
        option.font.setPointSize(10)
        index = box.model().index(0, 0)
        text = str(index.data(Qt.ItemDataRole.DisplayRole) or "")
        sized = QFont(option.font)
        sized.setPointSize(QFontInfo(option.font).pointSize() * 3 // 2)
        metrics = QFontMetrics(sized)

        assert box.view().itemDelegate().sizeHint(option, index) == QSize(
            metrics.horizontalAdvance(text), metrics.height()
        )


@pytest.fixture()
def playable(monkeypatch: pytest.MonkeyPatch) -> None:
    """Qt's sound player stands in, and the system has no alert sound."""
    monkeypatch.setattr(sounds, "_EFFECT_CLASS", MagicMock())
    monkeypatch.setattr(sounds, "_EFFECT_CLASS_MISSING", False)
    monkeypatch.setattr(sounds, "system_alert_available", lambda: False)


class TestThePreviewButton:
    @pytest.mark.parametrize("set_id", sounds.RIMSORT_SETS)
    def test_the_preview_plays_the_chosen_set_at_the_chosen_volume(
        self,
        dialog: SettingsDialog,
        playable: None,
        monkeypatch: pytest.MonkeyPatch,
        set_id: str,
    ) -> None:
        played: list[tuple[str, int]] = []

        def _play(chosen: str, volume: int, *_rest: object) -> bool:
            played.append((chosen, volume))
            return True

        monkeypatch.setattr(dialog._sound_preview, "play", _play)
        select_by_identifier(dialog, "sound_set_combobox", set_id)
        dialog.sound_volume_slider.setValue(40)

        dialog.sound_preview_button.click()

        assert played == [(set_id, 40)]

    def test_the_sets_are_named_and_each_can_be_previewed(
        self, dialog: SettingsDialog, playable: None
    ) -> None:
        box = dialog.sound_set_combobox
        assert [box.itemText(index) for index in range(box.count())] == [
            "System default",
            "Chimes",
            "Standard",
            "Melodic",
            "Softer",
        ]
        for identifier in sounds.RIMSORT_SETS:
            select_by_identifier(dialog, "sound_set_combobox", identifier)
            assert dialog.sound_preview_button.isEnabled(), identifier

    def test_the_system_default_previews_only_where_the_system_has_a_sound(
        self, dialog: SettingsDialog, playable: None, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        select_by_identifier(dialog, "sound_set_combobox", "softer")
        select_by_identifier(dialog, "sound_set_combobox", WINDOWS_DEFAULT)
        assert not dialog.sound_preview_button.isEnabled()

        monkeypatch.setattr(sounds, "system_alert_available", lambda: True)
        select_by_identifier(dialog, "sound_set_combobox", "softer")
        select_by_identifier(dialog, "sound_set_combobox", WINDOWS_DEFAULT)

        assert dialog.sound_preview_button.isEnabled()
        assert not dialog.sound_volume_slider.isEnabled()


class TestTheListStylesSection:
    def test_the_section_is_named_for_what_it_holds(
        self, dialog: SettingsDialog
    ) -> None:
        """The row and category styles were called theme settings, though
        no theme is chosen there: the colors come from the theme above"""
        labels = dialog.findChildren(QLabel)
        texts = [label.text() for label in labels]
        assert "List Styles" in texts
        assert "Theme Settings (Modern UI)" not in texts
        named = next(label for label in labels if label.text() == "List Styles")
        assert "Theme Settings" in named.toolTip()
