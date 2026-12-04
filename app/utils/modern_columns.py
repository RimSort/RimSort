"""The center table's column slots: the identifier each one saves
under and the name it shows."""

from __future__ import annotations

from PySide6.QtCore import QT_TRANSLATE_NOOP, QCoreApplication

# The alerts column keeps the identifier the settings have always saved
ALERTS = "Default"
NONE_SLOT = "None"

# (identifier, name) in the settings' order; the names are translated in the dialog's context
SLOTS: tuple[tuple[str, str], ...] = (
    (ALERTS, str(QT_TRANSLATE_NOOP("SettingsDialog", "Alerts"))),
    ("Category", str(QT_TRANSLATE_NOOP("SettingsDialog", "Category"))),
    ("Mod Version", str(QT_TRANSLATE_NOOP("SettingsDialog", "Mod Version"))),
    ("Game Version", str(QT_TRANSLATE_NOOP("SettingsDialog", "Game Version"))),
    ("Author", str(QT_TRANSLATE_NOOP("SettingsDialog", "Author"))),
    ("Modified Time", str(QT_TRANSLATE_NOOP("SettingsDialog", "Modified Time"))),
    ("Workshop Updated", str(QT_TRANSLATE_NOOP("SettingsDialog", "Workshop Updated"))),
    ("Folder Size", str(QT_TRANSLATE_NOOP("SettingsDialog", "Folder Size"))),
    ("PackageId", str(QT_TRANSLATE_NOOP("SettingsDialog", "PackageId"))),
    (NONE_SLOT, str(QT_TRANSLATE_NOOP("SettingsDialog", "None"))),
)

_NAMES: dict[str, str] = dict(SLOTS)

# A saved slot that names a column the table no longer has lands on the column it belongs to
LEGACY_SLOTS: dict[str, str] = {
    # The time column showed two things and is two now
    "Modified Time/Workshop Updated": "Modified Time",
    # A build under review joined the two versions in one column; its slot is the mod's own again
    "Version": "Mod Version",
    "Mod/Game Version": "Mod Version",
}


def current_slot(slot: str) -> str:
    """The slot an identifier names today: itself, or the column the one
    an earlier build saved it under became."""
    return LEGACY_SLOTS.get(slot, slot)


def slot_label(slot: str) -> str:
    """The name a slot shows, in the settings dialog's translations."""
    return QCoreApplication.translate("SettingsDialog", _NAMES.get(slot, slot))
