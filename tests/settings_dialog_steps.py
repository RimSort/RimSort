"""Steps the settings dialog's tests share."""

from __future__ import annotations

from app.views.settings_dialog import SettingsDialog


def select_by_identifier(dialog: SettingsDialog, name: str, identifier: str) -> None:
    """Choose, in the combobox `name`, the item that carries `identifier`."""
    box = getattr(dialog, name)
    index = box.findData(identifier)
    assert index >= 0, f"{name} has no item {identifier!r}"
    box.setCurrentIndex(index)
