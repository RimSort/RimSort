"""Tests for RimSort's own alert sounds.

The tones are written as short mono waves on first use and loaded ahead
of the next alert. A tone plays at the chosen volume once it is loaded
and then asks the system's alert sound to stop. The default set, a tone
still loading, and a build that cannot load tones all leave the system
sound alone.
"""

from __future__ import annotations

import struct
import wave
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import Any, ClassVar

import pytest
from PySide6.QtCore import QEvent, QObject, QUrl, Signal
from PySide6.QtWidgets import QApplication, QMessageBox, QWidget
from pytestqt.qtbot import QtBot

from app.models.settings import Settings
from app.utils import sounds as module
from app.utils.event_bus import EventBus
from app.utils.sounds import (
    _SETS,
    RIMSORT_SETS,
    WINDOWS_DEFAULT,
    AlertSounds,
    SoundPreview,
    kind_for_icon,
    tone_path,
)

KINDS = ("information", "warning", "critical", "question")


def _frames(path: Path) -> tuple[tuple[int, ...], float]:
    """A tone's samples and its length in seconds."""
    with wave.open(str(path), "rb") as wave_file:
        rate = wave_file.getframerate()
        raw = wave_file.readframes(wave_file.getnframes())
    samples = tuple(value for (value,) in struct.iter_unpack("<h", raw))
    return samples, len(samples) / rate


def _peak(folder: Path, set_id: str) -> int:
    """The loudest sample of a set's warning tone."""
    samples, _seconds = _frames(tone_path(set_id, "warning", folder=folder))
    return max(abs(value) for value in samples)


class TestTheTones:
    @pytest.mark.parametrize("set_id", RIMSORT_SETS)
    @pytest.mark.parametrize("kind", KINDS)
    def test_every_tone_is_a_short_mono_wave(
        self, tmp_path: Path, set_id: str, kind: str
    ) -> None:
        path = tone_path(set_id, kind, folder=tmp_path)
        assert path.name == f"{set_id}-{kind}.wav"
        with wave.open(str(path), "rb") as wave_file:
            assert wave_file.getnchannels() == 1
            assert wave_file.getsampwidth() == 2
            assert wave_file.getframerate() == 22050
        _samples, seconds = _frames(path)
        assert 0.2 <= seconds <= 0.8

    def test_a_tone_starts_and_ends_in_silence(self, tmp_path: Path) -> None:
        samples, _seconds = _frames(tone_path("chimes", "critical", folder=tmp_path))
        assert samples[0] == 0
        assert samples[-1] == 0

    def test_a_tone_is_written_once_and_kept(self, tmp_path: Path) -> None:
        first = tone_path("softer", "information", folder=tmp_path)
        stamp = first.stat().st_mtime_ns
        again = tone_path("softer", "information", folder=tmp_path)
        assert again == first
        assert again.stat().st_mtime_ns == stamp

    @pytest.mark.parametrize("kind", KINDS)
    def test_each_set_is_a_sound_of_its_own(self, tmp_path: Path, kind: str) -> None:
        """No two sets play the same notes for a kind of alert, nor the
        same wave: variety is in the notes and the voice, not the loudness
        alone."""
        notes = [_SETS[set_id].tones[kind] for set_id in RIMSORT_SETS]
        assert len(set(notes)) == len(RIMSORT_SETS)
        waves = [
            tone_path(set_id, kind, folder=tmp_path).read_bytes()
            for set_id in RIMSORT_SETS
        ]
        assert len(set(waves)) == len(RIMSORT_SETS)

    def test_no_set_clips_and_the_quiet_one_stays_quiet(self, tmp_path: Path) -> None:
        for set_id in RIMSORT_SETS:
            peak = _peak(tmp_path, set_id)
            assert 0 < peak <= 0.90 * 32767, set_id
        assert _peak(tmp_path, "softer") <= 0.35 * 32767

    @pytest.mark.parametrize("set_id", RIMSORT_SETS)
    def test_each_kind_has_its_own_tone(self, tmp_path: Path, set_id: str) -> None:
        lengths = {
            kind: _frames(tone_path(set_id, kind, folder=tmp_path))[1] for kind in KINDS
        }
        assert len(set(lengths.values())) == len(KINDS)

    def test_the_kinds_follow_the_icon(self) -> None:
        assert kind_for_icon(QMessageBox.Icon.Warning) == "warning"
        assert kind_for_icon(QMessageBox.Icon.Critical) == "critical"
        assert kind_for_icon(QMessageBox.Icon.Question) == "question"
        assert kind_for_icon(QMessageBox.Icon.Information) == "information"
        assert kind_for_icon(QMessageBox.Icon.NoIcon) == "information"


class _FakeEffect(QObject):
    """Stands in for Qt's sound effect and remembers what it was asked."""

    # The states Qt's sound effect reports while it loads a source
    Status = SimpleNamespace(Loading="loading", Ready="ready", Error="error")
    statusChanged = Signal()
    made: ClassVar[list[_FakeEffect]] = []

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.source = ""
        self.state = _FakeEffect.Status.Loading
        self.volume = -1.0
        self.plays = 0
        _FakeEffect.made.append(self)

    def setSource(self, url: QUrl) -> None:
        self.source = url.toLocalFile()

    def status(self) -> str:
        return self.state

    def load(self, state: str | None = None) -> None:
        self.state = _FakeEffect.Status.Ready if state is None else state
        self.statusChanged.emit()

    def setVolume(self, volume: float) -> None:
        self.volume = volume

    def play(self) -> None:
        self.plays += 1


class _StopRequests:
    """Remembers each request to stop the system's alert sound."""

    def __init__(self) -> None:
        self.count = 0

    def __call__(self) -> None:
        self.count += 1


@pytest.fixture()
def effects(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> list[_FakeEffect]:
    _FakeEffect.made = []
    monkeypatch.setattr(module, "_EFFECT_CLASS", _FakeEffect)
    monkeypatch.setattr(
        module, "AppInfo", lambda: SimpleNamespace(app_storage_folder=tmp_path)
    )
    return _FakeEffect.made


@pytest.fixture()
def stops(monkeypatch: pytest.MonkeyPatch) -> _StopRequests:
    requests = _StopRequests()
    monkeypatch.setattr(module, "cancel_system_alert", requests)
    return requests


@pytest.fixture()
def settings() -> Settings:
    return Settings()


def _played(effects: list[_FakeEffect]) -> list[_FakeEffect]:
    return [effect for effect in effects if effect.plays]


def _loaded_sounds(settings: Settings, effects: list[_FakeEffect]) -> AlertSounds:
    """Sounds made for the chosen set, whose tones have finished loading."""
    sounds = AlertSounds(settings)
    for effect in effects:
        effect.load()
    return sounds


class TestAlertSounds:
    def test_the_chosen_set_loads_its_four_tones_ahead_of_any_alert(
        self, settings: Settings, effects: list[_FakeEffect]
    ) -> None:
        settings.sound_set = "chimes"
        AlertSounds(settings)
        names = sorted(Path(effect.source).name for effect in effects)
        assert names == sorted(f"chimes-{kind}.wav" for kind in KINDS)

    def test_the_default_set_leaves_the_system_sound_alone(
        self,
        qtbot: QtBot,
        settings: Settings,
        effects: list[_FakeEffect],
        stops: _StopRequests,
    ) -> None:
        settings.sound_set = WINDOWS_DEFAULT
        _loaded_sounds(settings, effects).dialog_shown(QMessageBox.Icon.Warning)
        qtbot.wait(5)
        assert effects == []
        assert stops.count == 0

    def test_a_rimsort_set_plays_its_tone_at_the_chosen_volume(
        self,
        qtbot: QtBot,
        settings: Settings,
        effects: list[_FakeEffect],
        stops: _StopRequests,
    ) -> None:
        settings.sound_set = "chimes"
        settings.sound_volume = 40
        _loaded_sounds(settings, effects).dialog_shown(QMessageBox.Icon.Warning)
        qtbot.wait(5)
        assert len(_played(effects)) == 1
        played = _played(effects)[0]
        assert played.source.endswith("chimes-warning.wav")
        assert played.volume == 0.4
        assert played.plays == 1
        assert stops.count == 1

    @pytest.mark.parametrize(
        ("volume", "expected"), [(150, 1.0), (-5, 0.0), (100, 1.0), (0, 0.0)]
    )
    def test_the_volume_stays_between_silent_and_full(
        self,
        settings: Settings,
        effects: list[_FakeEffect],
        volume: int,
        expected: float,
    ) -> None:
        settings.sound_set = "softer"
        settings.sound_volume = volume
        _loaded_sounds(settings, effects).dialog_shown(QMessageBox.Icon.Information)
        assert _played(effects)[0].volume == expected

    @pytest.mark.parametrize(
        "state",
        [_FakeEffect.Status.Loading, _FakeEffect.Status.Error],
        ids=["still loading", "failed to load"],
    )
    def test_a_tone_that_is_not_loaded_leaves_the_system_sound(
        self,
        qtbot: QtBot,
        settings: Settings,
        effects: list[_FakeEffect],
        stops: _StopRequests,
        state: str,
    ) -> None:
        settings.sound_set = "standard"
        sounds = AlertSounds(settings)
        for effect in effects:
            effect.load(state)
        sounds.dialog_shown(QMessageBox.Icon.Critical)
        qtbot.wait(5)
        assert _played(effects) == []
        assert stops.count == 0

    def test_a_tone_is_reused_until_the_set_changes(
        self,
        qtbot: QtBot,
        settings: Settings,
        effects: list[_FakeEffect],
        stops: _StopRequests,
    ) -> None:
        settings.sound_set = "softer"
        sounds = _loaded_sounds(settings, effects)
        sounds.dialog_shown(QMessageBox.Icon.Information)
        sounds.dialog_shown(QMessageBox.Icon.Information)
        settings.sound_set = "standard"
        sounds.prepare()
        assert len(effects) == 2 * len(KINDS)
        for effect in effects[len(KINDS) :]:
            effect.load()
        sounds.dialog_shown(QMessageBox.Icon.Information)
        qtbot.wait(5)
        played = _played(effects)
        assert [effect.plays for effect in played] == [2, 1]
        assert played[1].source.endswith("standard-information.wav")
        assert stops.count == 3

    def test_without_a_player_the_system_sound_stays(
        self,
        qtbot: QtBot,
        settings: Settings,
        stops: _StopRequests,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        settings.sound_set = "standard"
        monkeypatch.setattr(module, "_sound_effect_class", lambda: None)
        AlertSounds(settings).dialog_shown(QMessageBox.Icon.Critical)
        qtbot.wait(5)
        assert stops.count == 0

    def test_a_tone_that_cannot_be_written_leaves_the_system_sound(
        self,
        qtbot: QtBot,
        settings: Settings,
        effects: list[_FakeEffect],
        stops: _StopRequests,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        settings.sound_set = "standard"

        def refuse(set_id: str, kind: str, folder: Path | None = None) -> Path:
            raise OSError("disk full")

        monkeypatch.setattr(module, "tone_path", refuse)
        AlertSounds(settings).dialog_shown(QMessageBox.Icon.Critical)
        qtbot.wait(5)
        assert effects == []
        assert stops.count == 0


class _Heard:
    """Remembers each message box the filter hands over."""

    def __init__(self) -> None:
        self.icons: list[QMessageBox.Icon] = []

    def dialog_shown(self, icon: QMessageBox.Icon) -> None:
        self.icons.append(icon)


def _app() -> QApplication:
    app = QApplication.instance()
    assert isinstance(app, QApplication)
    return app


@pytest.fixture()
def installed(settings: Settings) -> Iterator[AlertSounds]:
    """The filter installed on the application for the test's settings,
    and taken off again afterwards."""
    sounds = module.install_alert_sounds(_app(), settings)
    yield sounds
    _app().removeEventFilter(sounds)
    EventBus().settings_have_changed.disconnect(sounds.prepare)


class TestTheInstalledFilter:
    def test_it_hears_each_message_box_once_and_nothing_else(
        self,
        qtbot: QtBot,
        installed: AlertSounds,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        heard = _Heard()
        monkeypatch.setattr(AlertSounds, "dialog_shown", heard.dialog_shown)
        box = QMessageBox()
        qtbot.addWidget(box)
        box.show()
        plain = QWidget()
        qtbot.addWidget(plain)
        plain.show()
        qtbot.wait(20)
        assert heard.icons == [QMessageBox.Icon.NoIcon]

    def test_a_hidden_box_is_not_an_alert(
        self,
        qtbot: QtBot,
        installed: AlertSounds,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        heard = _Heard()
        monkeypatch.setattr(AlertSounds, "dialog_shown", heard.dialog_shown)
        box = QMessageBox()
        box.hide()
        QApplication.sendEvent(box, QEvent(QEvent.Type.Hide))
        qtbot.wait(10)
        assert heard.icons == []

    def test_it_loads_the_new_sets_tones_when_the_setting_changes(
        self,
        settings: Settings,
        installed: AlertSounds,
        effects: list[_FakeEffect],
    ) -> None:
        # Each saved setting announces the change to the application
        settings.sound_set = "softer"
        settings.sound_set = "standard"
        names = sorted(Path(effect.source).name for effect in effects)
        assert names == sorted(
            f"{set_id}-{kind}.wav"
            for set_id in ("softer", "standard")
            for kind in KINDS
        )


def test_the_settings_start_on_the_system_sound(qtbot: Any) -> None:
    assert Settings().sound_set == WINDOWS_DEFAULT
    assert Settings().sound_volume == 70


class TestThePreview:
    """The settings dialog's preview of a chosen set at a chosen volume."""

    def test_it_loads_no_tone_until_asked(self, effects: list[_FakeEffect]) -> None:
        SoundPreview()

        assert effects == []

    def test_a_tone_still_loading_plays_once_it_is_ready(
        self, effects: list[_FakeEffect]
    ) -> None:
        preview = SoundPreview()

        assert preview.play("chimes", 70) is True
        assert _played(effects) == []
        for effect in effects:
            effect.load()

        assert len(_played(effects)) == 1
        played = _played(effects)[0]
        assert played.source.endswith("chimes-information.wav")
        assert played.volume == 0.7

    def test_a_loaded_tone_plays_at_once_at_the_new_volume(
        self, effects: list[_FakeEffect]
    ) -> None:
        preview = SoundPreview()
        preview.play("softer", 100)
        for effect in effects:
            effect.load()
        played = _played(effects)[0]
        assert played.plays == 1

        assert preview.play("softer", 50) is True

        assert played.plays == 2
        assert played.volume == 0.5

    def test_one_player_serves_every_preview_of_a_set(
        self, effects: list[_FakeEffect]
    ) -> None:
        preview = SoundPreview()
        preview.play("standard", 10)
        for effect in effects:
            effect.load()
        preview.play("standard", 20)

        assert len(effects) == 1

    def test_the_system_default_plays_the_system_s_own_sound(
        self, monkeypatch: pytest.MonkeyPatch, effects: list[_FakeEffect]
    ) -> None:
        asked: list[bool] = []

        def _ask_system() -> bool:
            asked.append(True)
            return True

        monkeypatch.setattr(module, "play_system_alert", _ask_system)

        assert SoundPreview().play(WINDOWS_DEFAULT, 30) is True

        assert asked == [True]
        assert effects == []

    def test_where_no_tone_can_be_written_nothing_plays(
        self, monkeypatch: pytest.MonkeyPatch, effects: list[_FakeEffect]
    ) -> None:
        def refuse(set_id: str, kind: str, folder: Path | None = None) -> Path:
            raise OSError("disk full")

        monkeypatch.setattr(module, "tone_path", refuse)

        assert SoundPreview().play("standard", 30) is False
        assert effects == []

    @pytest.mark.parametrize(
        ("system_has_a_sound", "set_id", "expected"),
        [
            (True, WINDOWS_DEFAULT, True),
            (False, WINDOWS_DEFAULT, False),
            (True, "softer", True),
            (False, "chimes", True),
        ],
    )
    def test_what_can_be_previewed_here(
        self,
        monkeypatch: pytest.MonkeyPatch,
        system_has_a_sound: bool,
        set_id: str,
        expected: bool,
    ) -> None:
        # Qt's player is given, as a machine may lack it: the logic alone is asked here
        player = type("AQtSoundEffect", (), {})
        monkeypatch.setattr(module, "_sound_effect_class", lambda: player)
        monkeypatch.setattr(
            module, "system_alert_available", lambda: system_has_a_sound
        )

        assert SoundPreview.can_play(set_id) is expected

    def test_without_qt_s_player_no_rimsort_set_can_be_previewed(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(module, "_sound_effect_class", lambda: None)

        assert SoundPreview.can_play("chimes") is False

    def test_the_system_sound_is_asked_for_by_its_message_box_call(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The system's information sound is what a message box brings."""
        calls: list[int] = []

        class _User32:
            def MessageBeep(self, code: int) -> None:
                calls.append(code)

        # As on a system that has no such call: the attribute itself is missing there
        monkeypatch.delattr(module.ctypes, "WinDLL", raising=False)
        monkeypatch.setattr(
            module.ctypes, "WinDLL", lambda name: _User32(), raising=False
        )
        monkeypatch.setattr(module.sys, "platform", "win32")

        assert module.play_system_alert() is True

        assert calls == [0x00000040]
