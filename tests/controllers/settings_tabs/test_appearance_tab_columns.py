"""Regression tests for the Active Columns slot identifiers.

The slot comboboxes translate their display labels, so the saved
settings must carry the stable identifier from item data; loading must
resolve the identifier (and, for settings saved by older versions, the
plain label, or the name of a column that was split or joined since)
regardless of the UI language.
"""

from __future__ import annotations

from typing import Any, ClassVar

import pytest
from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QComboBox, QWidget

from app.controllers.settings_controller import SettingsController
from app.utils.constants import MODERN_PROFILE
from app.views.settings_dialog import SettingsDialog

COLUMN_CHOICES: tuple[str, ...] = (
    "Default",
    "Category",
    "Mod Version",
    "Game Version",
    "Author",
    "Modified Time",
    "Workshop Updated",
    "Folder Size",
    "PackageId",
    "None",
)


def _slot_boxes(dialog: Any) -> list[QComboBox]:
    return list(dialog.active_columns_comboboxes)


def _translate_slot_labels(dialog: Any) -> None:
    """Stand in for a translated run: every label differs, the item data
    keeps the identifier."""
    for box in _slot_boxes(dialog):
        for index in range(box.count()):
            box.setItemText(index, f"译{index}")


class TestActiveColumnsIdentifiers:
    def test_save_stores_identifiers_not_labels(self, profile_block: Any) -> None:
        controller, dialog, settings = profile_block
        boxes = _slot_boxes(dialog)
        _translate_slot_labels(dialog)
        for box, identifier in zip(
            boxes,
            ("Default", "Category", "Default", "None", "None", "None"),
            strict=True,
        ):
            box.setCurrentIndex(box.findData(identifier))
        controller._update_model_from_view()

        assert settings.active_columns == [
            "Default",
            "Category",
            "Default",
            "None",
            "None",
            "None",
        ]

    def test_load_selects_by_identifier(self, profile_block: Any) -> None:
        controller, dialog, settings = profile_block
        _translate_slot_labels(dialog)
        settings.active_columns = [
            "Category",
            "Default",
            "None",
            "None",
            "None",
            "None",
        ]
        controller._update_view_from_model()

        assert [box.currentData() for box in _slot_boxes(dialog)] == [
            "Category",
            "Default",
            "None",
            "None",
            "None",
            "None",
        ]

    def test_load_falls_back_to_label_match(self, profile_block: Any) -> None:
        # Settings an older version wrote may carry the label itself; the text lookup resolves it
        controller, dialog, settings = profile_block
        boxes = _slot_boxes(dialog)
        for box in boxes:
            box.setItemText(box.findData("None"), "无")
        settings.active_columns = ["无", "无", "无", "无", "无", "无"]
        controller._update_view_from_model()

        assert all(box.currentData() == "None" for box in boxes)

    def test_every_slot_offers_every_column(self, profile_block: Any) -> None:
        _controller, dialog, _settings = profile_block

        for box in _slot_boxes(dialog):
            assert tuple(box.itemData(i) for i in range(box.count())) == COLUMN_CHOICES

    def test_the_alerts_column_keeps_its_identifier_under_its_new_name(
        self, profile_block: Any
    ) -> None:
        controller, dialog, _settings = profile_block
        box = _slot_boxes(dialog)[0]
        box.setCurrentIndex(box.findData("Default"))

        assert box.itemText(box.currentIndex()) == "Alerts"
        controller._update_model_from_view()
        assert box.currentData() == "Default"

    def test_load_lands_an_old_column_name_on_its_column(
        self, profile_block: Any
    ) -> None:
        # An earlier build saved two things in one time column; it lands on the first of them
        controller, dialog, settings = profile_block
        settings.active_columns = [
            "Modified Time/Workshop Updated",
            "None",
            "None",
            "None",
            "None",
            "None",
        ]

        controller._update_view_from_model()

        assert [box.currentData() for box in _slot_boxes(dialog)] == [
            "Modified Time",
            "None",
            "None",
            "None",
            "None",
            "None",
        ]

    def test_load_lands_the_old_version_names_on_their_own_columns(
        self, profile_block: Any
    ) -> None:
        """A build under review joined the two version columns; a setting
        saved under its joined name lands on the mod's own version, and
        the split names on the column each version has again."""
        controller, dialog, settings = profile_block
        settings.active_columns = [
            "Version",
            "Game Version",
            "Mod/Game Version",
            "None",
            "None",
            "None",
        ]

        controller._update_view_from_model()

        assert [box.currentData() for box in _slot_boxes(dialog)] == [
            "Mod Version",
            "Game Version",
            "Mod Version",
            "None",
            "None",
            "None",
        ]


def _tab_page_of(dialog: Any, widget: Any) -> QWidget:
    """The tab page `widget` sits somewhere inside."""
    pages = [
        dialog.tab_widget.widget(index) for index in range(dialog.tab_widget.count())
    ]
    while widget is not None and widget not in pages:
        widget = widget.parentWidget()
    assert widget is not None
    return widget


def _shown_slots(dialog: Any) -> list[str]:
    return [str(box.currentData()) for box in _slot_boxes(dialog)]


def _reopen(qtbot: Any, settings: Any) -> tuple[Any, Any]:
    """The dialog and its controller as a restart shows them over `settings`."""
    dialog = SettingsDialog()
    qtbot.addWidget(dialog)
    controller = SettingsController(settings, dialog)
    settings.profile_format = MODERN_PROFILE
    controller._update_view_from_model()
    return controller, dialog


class TestColumnPresets:
    """Three column presets stand above the six slots, each with a line
    under it naming its use. A click fills the slots with the preset's
    columns, the slots then set are kept as that preset's, every preset
    keeps its own columns over a restart, and the one chosen is the one
    shown again."""

    BUILT: ClassVar[dict[str, list[str]]] = {
        "default": [
            "Default",
            "Mod Version",
            "Author",
            "Modified Time",
            "Folder Size",
            "None",
        ],
        "versions": ["Default", "Mod Version", "Game Version", "None", "None", "None"],
        "full": [
            "Default",
            "Mod Version",
            "Game Version",
            "Author",
            "Folder Size",
            "PackageId",
        ],
    }

    @pytest.fixture
    def modern(self, profile_block: Any) -> tuple[Any, Any, Any]:
        controller, dialog, settings = profile_block
        settings.profile_format = MODERN_PROFILE
        controller._update_view_from_model()
        return controller, dialog, settings

    def test_three_presets_stand_above_the_slots_with_a_line_under_each(
        self, modern: tuple[Any, Any, Any], qtbot: Any
    ) -> None:
        _controller, dialog, _settings = modern
        buttons = dialog.column_preset_buttons
        assert list(buttons) == ["default", "versions", "full"]
        assert all(button.isCheckable() for button in buttons.values())
        assert dialog.column_preset_group.exclusive()
        assert all(dialog.column_preset_notes[name].text() for name in buttons)

        page = _tab_page_of(dialog, dialog.modern_profile_group_box)
        dialog.tab_widget.setCurrentWidget(page)
        dialog.show()
        qtbot.waitUntil(lambda: buttons["default"].isVisible())

        def top(widget: Any) -> int:
            return widget.mapTo(dialog, QPoint(0, 0)).y()

        first_slot = _slot_boxes(dialog)[0]
        for name, button in buttons.items():
            assert top(button) < top(first_slot)
            notes = dialog.column_preset_notes
            assert top(notes[name]) >= top(button) + button.height()

    def test_a_click_fills_the_slots_with_the_preset_s_columns(
        self, modern: tuple[Any, Any, Any]
    ) -> None:
        _controller, dialog, _settings = modern
        for name, columns in self.BUILT.items():
            dialog.column_preset_buttons[name].click()

            assert _shown_slots(dialog) == columns
            assert dialog.column_preset_buttons[name].isChecked()

    def test_saving_keeps_the_slots_as_the_chosen_preset_s_columns(
        self, modern: tuple[Any, Any, Any]
    ) -> None:
        """The slots as they stand when the dialog is saved belong to the
        preset chosen, and are what the table shows."""
        controller, dialog, settings = modern
        dialog.column_preset_buttons["full"].click()
        box = _slot_boxes(dialog)[3]
        box.setCurrentIndex(box.findData("PackageId"))

        controller._update_model_from_view()

        kept = [
            "Default",
            "Mod Version",
            "Game Version",
            "PackageId",
            "Folder Size",
            "PackageId",
        ]
        assert settings.modern_ui_column_preset == "full"
        assert settings.modern_ui_column_presets["full"] == kept
        assert settings.active_columns == kept

    def test_every_preset_keeps_its_own_columns_and_the_chosen_one_opens(
        self, modern: tuple[Any, Any, Any], qtbot: Any
    ) -> None:
        controller, dialog, settings = modern
        dialog.column_preset_buttons["versions"].click()
        box = _slot_boxes(dialog)[3]
        box.setCurrentIndex(box.findData("Author"))
        controller._update_model_from_view()

        controller, dialog = _reopen(qtbot, settings)

        edited = ["Default", "Mod Version", "Game Version", "Author", "None", "None"]
        assert dialog.column_preset_buttons["versions"].isChecked()
        assert _shown_slots(dialog) == edited == settings.active_columns
        dialog.column_preset_buttons["full"].click()
        assert _shown_slots(dialog) == self.BUILT["full"]
        dialog.column_preset_buttons["default"].click()
        assert _shown_slots(dialog) == self.BUILT["default"]

        controller._update_model_from_view()

        assert settings.modern_ui_column_preset == "default"
        assert settings.modern_ui_column_presets["versions"] == edited
        assert settings.modern_ui_column_presets["default"] == self.BUILT["default"]

    def test_columns_saved_before_the_presets_open_under_the_default(
        self, modern: tuple[Any, Any, Any]
    ) -> None:
        """A setting saved by an earlier build has no presets: its columns
        are shown under Default, and saved as Default's."""
        controller, dialog, settings = modern
        settings.active_columns = ["Category", "None", "None", "None", "None", "None"]
        settings.modern_ui_column_presets = {}
        settings.modern_ui_column_preset = "default"

        controller._update_view_from_model()

        assert dialog.column_preset_buttons["default"].isChecked()
        assert _shown_slots(dialog) == settings.active_columns

        controller._update_model_from_view()

        assert settings.modern_ui_column_presets == {"default": settings.active_columns}
