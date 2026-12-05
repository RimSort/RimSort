"""Regression tests for the Active Columns slot identifiers.

The slot comboboxes translate their display labels, so the saved
settings must carry the stable identifier from item data; loading must
resolve the identifier (and, for settings saved by older versions, the
plain label) regardless of the UI language.
"""

from __future__ import annotations

from typing import Any

from PySide6.QtWidgets import QComboBox

COLUMN_CHOICES: tuple[str, ...] = (
    "Default",
    "Category",
    "Mod/Game Version",
    "Author",
    "Modified Time/Workshop Updated",
    "Folder Size",
    "Version",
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
        # Settings written by an older version may carry the label
        # itself; the text lookup still resolves the slot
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
