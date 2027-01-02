"""The choices the Modern UI's settings offer: the label a combobox shows
and the identifier it saves."""

from __future__ import annotations

from typing import NamedTuple

from PySide6.QtCore import QT_TRANSLATE_NOOP

# (label, identifier): each label is marked for the translators and translated by the dialog
ROW_STYLES: tuple[tuple[str, str], ...] = (
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Plain")), "plain"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Striped")), "striped"),
)

CATEGORY_STYLES: tuple[tuple[str, str], ...] = (
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Solid")), "solid"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Neon")), "neon"),
)

CATEGORY_ALIGNS: tuple[tuple[str, str], ...] = (
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Left")), "left"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Center")), "center"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Right")), "right"),
)

ACTIVE_MOD_STYLES: tuple[tuple[str, str], ...] = (
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Default")), "default"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Double Gradient")), "double_gradient"),
)

PANEL_WIDTHS: tuple[tuple[str, str], ...] = (
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Fixed")), "fixed"),
    (
        str(QT_TRANSLATE_NOOP("SettingsDialog", "Horizontal Scrollbar")),
        "horizontal_scrollbar",
    ),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Both")), "both"),
)

COLUMN_SIZES: tuple[tuple[str, str], ...] = (
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Manual")), "manual"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Automatic")), "automatic"),
)


class ColumnPreset(NamedTuple):
    """A column preset above the six slots: its identifier, the label on
    its button, the line under the button naming its use, and the columns
    it is built with. The label and the line are marked for the
    translators."""

    identifier: str
    label: str
    description: str
    slots: tuple[str, ...]


COLUMN_PRESETS: tuple[ColumnPreset, ...] = (
    ColumnPreset(
        "default",
        str(QT_TRANSLATE_NOOP("SettingsDialog", "Default")),
        str(
            QT_TRANSLATE_NOOP(
                "SettingsDialog",
                "The everyday set: the alerts, the mod's version, its author, "
                "when it changed and its size.",
            )
        ),
        ("Default", "Mod Version", "Author", "Modified Time", "Folder Size"),
    ),
    ColumnPreset(
        "versions",
        str(QT_TRANSLATE_NOOP("SettingsDialog", "Versions")),
        str(
            QT_TRANSLATE_NOOP(
                "SettingsDialog",
                "For keeping mods current: both versions beside the alerts, "
                "with wide names.",
            )
        ),
        ("Default", "Mod Version", "Game Version"),
    ),
    ColumnPreset(
        "full",
        str(QT_TRANSLATE_NOOP("SettingsDialog", "Full")),
        str(
            QT_TRANSLATE_NOOP(
                "SettingsDialog",
                "Every detail at once in six columns, for a wide window.",
            )
        ),
        (
            "Default",
            "Mod Version",
            "Game Version",
            "Author",
            "Folder Size",
            "PackageId",
        ),
    ),
)

DEFAULT_COLUMN_PRESET = COLUMN_PRESETS[0].identifier
