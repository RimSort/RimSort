"""RimSort's own alert sounds.

A message box brings no sound of RimSort's own. On Windows the system's
alert sound plays through the accessibility channel, at the volume the
system chooses, and elsewhere a message box is silent. A RimSort sound
set plays small generated tones at the chosen volume in its place, and
the "windows_default" set leaves the system's own behavior. Each of
RimSort's sets is a sound of its own: chimes, standard, melodic and
softer.
"""

from __future__ import annotations

import ctypes
import math
import struct
import sys
import wave
from dataclasses import dataclass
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

# Saved settings hold this name, so it stays though the set is the default on every system
WINDOWS_DEFAULT = "windows_default"

# The sound sets: the label the menu shows and the identifier it stores
SOUND_SETS: tuple[tuple[str, str], ...] = (
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "System default")), WINDOWS_DEFAULT),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Chimes")), "chimes"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Standard")), "standard"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Melodic")), "melodic"),
    (str(QT_TRANSLATE_NOOP("SettingsDialog", "Softer")), "softer"),
)

# RimSort's own sets, the system's default left out
RIMSORT_SETS: tuple[str, ...] = tuple(
    identifier for _label, identifier in SOUND_SETS if identifier != WINDOWS_DEFAULT
)

_SAMPLE_RATE = 22050


@dataclass(frozen=True)
class SoundSet:
    """One of RimSort's sound sets. Each kind of alert has its notes, as
    (frequency in Hz, seconds) played one after another, and the set
    plays them all in one voice: its amplitude, the shares of its
    overtones, and its attack and release in seconds"""

    tones: dict[str, tuple[tuple[float, float], ...]]
    amplitude: float
    harmonics: tuple[float, ...]
    attack: float
    release: float


# Each set is a sound of its own: chimes ring, melodic plays a phrase, softer speaks once
_SETS: dict[str, SoundSet] = {
    "chimes": SoundSet(
        tones={
            "information": ((1046.5, 0.14), (1318.5, 0.14), (1568.0, 0.26)),
            "warning": ((880.0, 0.16), (1046.5, 0.30)),
            "critical": ((784.0, 0.16), (622.3, 0.16), (493.9, 0.30)),
            "question": ((880.0, 0.14), (1174.7, 0.28)),
        },
        amplitude=0.80,
        harmonics=(0.40, 0.18, 0.06),
        attack=0.003,
        release=0.090,
    ),
    "standard": SoundSet(
        tones={
            "information": ((1318.5, 0.10), (1760.0, 0.20)),
            "warning": ((880.0, 0.12), (659.3, 0.22)),
            "critical": ((587.3, 0.14), (392.0, 0.30)),
            "question": ((1046.5, 0.10), (1568.0, 0.22)),
        },
        amplitude=0.60,
        harmonics=(0.15,),
        attack=0.008,
        release=0.070,
    ),
    "melodic": SoundSet(
        tones={
            "information": (
                (523.3, 0.12),
                (659.3, 0.12),
                (784.0, 0.12),
                (1046.5, 0.24),
            ),
            "warning": ((784.0, 0.12), (659.3, 0.12), (523.3, 0.30)),
            "critical": ((466.2, 0.14), (440.0, 0.14), (415.3, 0.34)),
            "question": ((659.3, 0.12), (784.0, 0.12), (987.8, 0.14), (1174.7, 0.20)),
        },
        amplitude=0.55,
        harmonics=(0.10,),
        attack=0.012,
        release=0.090,
    ),
    "softer": SoundSet(
        tones={
            "information": ((1046.5, 0.26),),
            "warning": ((784.0, 0.14), (659.3, 0.24)),
            "critical": ((659.3, 0.16), (523.3, 0.32)),
            "question": ((880.0, 0.16), (987.8, 0.26)),
        },
        amplitude=0.30,
        harmonics=(),
        attack=0.050,
        release=0.180,
    ),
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
    sound_set = _SETS[set_id]
    harmonics = sound_set.harmonics
    frames: list[int] = []
    for frequency, seconds in sound_set.tones[kind]:
        for index in range(round(seconds * _SAMPLE_RATE)):
            time = index / _SAMPLE_RATE
            # The release reaches silence on the tone's last frame
            remaining = seconds - time - 1 / _SAMPLE_RATE
            envelope = max(
                0.0,
                min(
                    1.0,
                    time / sound_set.attack,
                    remaining / sound_set.release,
                ),
            )
            phase = math.tau * frequency * time
            frame = math.sin(phase)
            for number, share in enumerate(harmonics, start=2):
                frame += share * math.sin(number * phase)
            frames.append(
                round(
                    32767
                    * sound_set.amplitude
                    * envelope
                    * frame
                    / (1 + sum(harmonics))
                )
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


def system_alert_available() -> bool:
    """Whether this system has an alert sound RimSort can play by itself;
    elsewhere only a message box brings one."""
    return sys.platform == "win32"


def play_system_alert() -> bool:
    """Play the system's own alert sound once, where the system offers
    one; False where it does not."""
    # Asked here too, so a type checker on any system sees the call is Windows' own
    if sys.platform != "win32":
        return False
    try:
        ctypes.WinDLL("user32").MessageBeep(0x00000040)
    except OSError:
        return False
    return True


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


def _tone_effect(
    cache: dict[tuple[str, str], QSoundEffect],
    set_id: str,
    kind: str,
    parent: QObject,
) -> QSoundEffect | None:
    """The player for one tone of one set, made once and kept in `cache`,
    or None where no tone can be written here."""
    effect_class = _sound_effect_class()
    if effect_class is None:
        return None
    effect = cache.get((set_id, kind))
    if effect is None:
        try:
            path = tone_path(set_id, kind)
        except OSError as e:
            logger.warning(f"Could not write the alert tone: {e}")
            return None
        effect = effect_class(parent)
        effect.setSource(QUrl.fromLocalFile(str(path)))
        cache[(set_id, kind)] = effect
    return effect


def _volume(volume: int) -> float:
    """A volume from the 0 to 100 scale, kept between silence and full."""
    return max(0, min(100, volume)) / 100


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
        if self._settings.sound_set not in _SETS:
            return
        if self.play(kind_for_icon(icon)):
            # The system sound started this moment; the next turn of the event loop can stop it
            QTimer.singleShot(0, cancel_system_alert)

    def prepare(self) -> None:
        """Load the chosen set's tones ahead of the next alert."""
        set_id = self._settings.sound_set
        if set_id not in _SETS or set_id == self._loaded_set:
            return
        self._loaded_set = set_id
        for kind in _SETS[set_id].tones:
            self._effect(set_id, kind)

    def play(self, kind: str) -> bool:
        """Play the chosen set's tone at the chosen volume; False while
        the tone is still loading or where this build cannot load it, so
        the system's sound stays."""
        effect = self._effects.get((self._settings.sound_set, kind))
        if effect is None or effect.status() != type(effect).Status.Ready:
            return False
        effect.setVolume(_volume(self._settings.sound_volume))
        effect.play()
        return True

    def _effect(self, set_id: str, kind: str) -> QSoundEffect | None:
        """The player for one tone of the chosen set, or None where no
        tone can be written here."""
        return _tone_effect(self._effects, set_id, kind, self)


class SoundPreview(QObject):
    """Plays a chosen set's tone at a chosen volume, for the settings
    dialog's preview."""

    PREVIEW_KIND = "information"

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._effects: dict[tuple[str, str], QSoundEffect] = {}

    def _effect(self, set_id: str) -> QSoundEffect | None:
        """The player for the preview tone of one set, or None where no
        tone can be written here."""
        return _tone_effect(self._effects, set_id, self.PREVIEW_KIND, self)

    @staticmethod
    def can_play(set_id: str) -> bool:
        """Whether `set_id` can be previewed on this system: a RimSort set
        needs Qt's sound player, and the system default needs a system
        with an alert sound of its own."""
        if set_id in _SETS:
            return _sound_effect_class() is not None
        return system_alert_available()

    def play(self, set_id: str, volume: int) -> bool:
        """Play the preview of `set_id` at `volume`; a tone still loading
        plays the moment it is ready. False where nothing can be played."""
        if set_id not in _SETS:
            return play_system_alert()
        effect = self._effect(set_id)
        if effect is None:
            return False
        effect.setVolume(_volume(volume))
        if effect.status() == type(effect).Status.Ready:
            effect.play()
            return True

        def play_when_ready() -> None:
            if effect.status() == type(effect).Status.Ready:
                effect.play()

        effect.statusChanged.connect(play_when_ready)
        return True


def install_alert_sounds(app: QApplication, settings: Settings) -> AlertSounds:
    """Start RimSort's alert sounds for this application."""
    sounds = AlertSounds(settings, parent=app)
    app.installEventFilter(sounds)
    EventBus().settings_have_changed.connect(sounds.prepare)
    return sounds
