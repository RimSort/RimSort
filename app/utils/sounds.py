"""RimSort's own alert sounds.

A message box brings no sound of RimSort's own. On Windows the system's
alert sound plays through the accessibility channel, at the volume the
system chooses, and elsewhere a message box is silent. A RimSort sound
set plays small generated tones at the chosen volume in its place, and
the "windows_default" set leaves the system's own behavior.
"""

from __future__ import annotations

import ctypes
import math
import struct
import sys
import wave
from pathlib import Path
from typing import TYPE_CHECKING

from loguru import logger
from PySide6.QtCore import QT_TRANSLATE_NOOP, QEvent, QObject, QTimer, QUrl
from PySide6.QtWidgets import QApplication, QMessageBox

from app.utils.app_info import AppInfo
from app.utils.event_bus import EventBus

if TYPE_CHECKING:
    from PySide6.QtMultimedia import QSoundEffect

    from app.models.settings import Settings

# Saved settings hold this name, so it stays though the set is the
# default on every system
WINDOWS_DEFAULT = "windows_default"

# The sound sets: the label the menu shows and the identifier it stores.
# The labels are marked for the translation tool; the settings dialog
# translates them
SOUND_SETS: tuple[tuple[str, str], ...] = (
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "System default")), WINDOWS_DEFAULT),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Soft")), "soft"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Standard")), "standard"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Loud")), "loud"),
)

_SAMPLE_RATE = 22050

# Each kind of alert: the notes of its chime as (frequency in Hz, seconds)
_TONES: dict[str, tuple[tuple[float, float], ...]] = {
    "information": ((1318.5, 0.10), (1760.0, 0.20)),
    "warning": ((880.0, 0.12), (659.3, 0.22)),
    "critical": ((587.3, 0.14), (392.0, 0.30)),
    "question": ((1046.5, 0.10), (1568.0, 0.22)),
}

# Each RimSort set: amplitude, the share of each harmonic beside the
# fundamental, and the attack and release in seconds
_SET_VOICES: dict[str, tuple[float, tuple[float, ...], float, float]] = {
    "soft": (0.35, (), 0.030, 0.120),
    "standard": (0.60, (0.15,), 0.008, 0.070),
    "loud": (0.90, (0.25, 0.10), 0.003, 0.040),
}

_EFFECT_CLASS: type[QSoundEffect] | None = None
_EFFECT_CLASS_MISSING = False


def kind_for_icon(icon: QMessageBox.Icon) -> str:
    """The tone a message box's icon asks for."""
    return {
        QMessageBox.Icon.Warning: "warning",
        QMessageBox.Icon.Critical: "critical",
        QMessageBox.Icon.Question: "question",
    }.get(icon, "information")


def _samples(set_id: str, kind: str) -> bytes:
    """The wave frames of one tone, 16-bit signed mono."""
    amplitude, harmonics, attack, release = _SET_VOICES[set_id]
    frames: list[int] = []
    for frequency, seconds in _TONES[kind]:
        for index in range(round(seconds * _SAMPLE_RATE)):
            time = index / _SAMPLE_RATE
            # The release reaches silence on the tone's last frame
            remaining = seconds - time - 1 / _SAMPLE_RATE
            envelope = max(0.0, min(1.0, time / attack, remaining / release))
            phase = math.tau * frequency * time
            frame = math.sin(phase)
            for number, share in enumerate(harmonics, start=2):
                frame += share * math.sin(number * phase)
            frames.append(
                round(3267 * amplitude * envelope * frame / (1 + sum(harmonics)))
            )
    return struct.pack(f"<{len(frames)}h", *frames)


def tone_path(set_id: str, kind: str, folder: Path | None = None) -> Path:
    """Where a tone's wave file lives, written on first use."""
    folder = folder if folder is not None else AppInfo().app_storage_folder / "sounds"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{set_id}-{kind}.wav"
    if not path.exists():
        with wave.open(str(path), "wb") as wave_file:
            wave_file.setnchannels(1)
            wave_file.setsampwidth(2)
            wave_file.setframerate(_SAMPLE_RATE)
            wave_file.writeframes(_samples(set_id, kind))
    return path


def cancel_system_alert() -> None:
    """Stop the system alert sound this process just started; it is
    played asynchronously through the same audio interface, so a stop
    request from here ends it."""
    if sys.platform != "win32":
        return
    try:
        winmm = ctypes.WinDLL("winmm")
    except OSError:
        return
    winmm.PlaySoundW(None, None, 0x00000040)


def _sound_effect_class() -> type[QSoundEffect] | None:
    """Qt's sound effect class, or None where Qt came without its
    multimedia module."""
    global _EFFECT_CLASS, _EFFECT_CLASS_MISSING
    if _EFFECT_CLASS is None and not _EFFECT_CLASS_MISSING:
        try:
            from PySide6.QtMultimedia import QSoundEffect
        except ImportError:
            _EFFECT_CLASS_MISSING = True
            logger.debug("Qt has no multimedia module here; alert tones stay silent")
        else:
            _EFFECT_CLASS = QSoundEffect
    return _EFFECT_CLASS


class AlertSounds(QObject):
    """An application-wide event filter that plays RimSort's tone as a
    message box appears and cancels the system's alert sound."""

    def __init__(self, settings: Settings, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._settings = settings
        self._effects: dict[tuple[str, str], QSoundEffect] = {}
        self._loaded_set: str | None = None
        self.prepare()

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if event.type() == QEvent.Type.Show and isinstance(watched, QMessageBox):
            self.dialog_shown(watched.icon())
        return super().eventFilter(watched, event)

    def dialog_shown(self, icon: QMessageBox.Icon) -> None:
        """A message box appeared: play RimSort's tone in place of the
        system sound, when the chosen set is RimSort's own and its tone
        is loaded."""
        if self._settings.sound_set not in _SET_VOICES:
            return
        if self.play(kind_for_icon(icon)):
            # The system sound started this moment, asynchronously; the
            # next turn of the event loop is the earliest it can be
            # stopped
            QTimer.singleShot(0, cancel_system_alert)

    def prepare(self) -> None:
        """Load the chosen set's tones ahead of the next alert."""
        set_id = self._settings.sound_set
        if set_id not in _SET_VOICES or set_id == self._loaded_set:
            return
        self._loaded_set = set_id
        for kind in _TONES:
            self._effect(set_id, kind)

    def play(self, kind: str) -> bool:
        """Play the chosen set's tone at the chosen volume; False while
        the tone is still loading or where this build cannot load it, so
        the system's sound stays."""
        effect = self._effects.get((self._settings.sound_set, kind))
        if effect is None or effect.status() != type(effect).Status.Ready:
            return False
        effect.setVolume(max(0, min(100, self._settings.sound_volume)) / 100)
        effect.play()
        return True

    def _effect(self, set_id: str, kind: str) -> QSoundEffect | None:
        """The player for one tone of the chosen set, or None where no
        tone can be written here."""
        effect_class = _sound_effect_class()
        if effect_class is None:
            return None
        effect = self._effects.get((set_id, kind))
        if effect is None:
            try:
                path = tone_path(set_id, kind)
            except OSError as e:
                logger.warning(f"Could not write the alert tone: {e}")
                return None
            effect = effect_class(self)
            effect.setSource(QUrl.fromLocalFile(str(path)))
            self._effects[(set_id, kind)] = effect
        return effect


def install_alert_sounds(app: QApplication, settings: Settings) -> AlertSounds:
    """Start RimSort's alert sounds for this application."""
    sounds = AlertSounds(settings, parent=app)
    app.installEventFilter(sounds)
    EventBus().settings_have_changed.connect(sounds.prepare)
    return sounds
