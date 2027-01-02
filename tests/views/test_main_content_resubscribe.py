"""Tests for the progress, stop button and warning of a resubscribe."""

from collections.abc import Callable, Generator
from contextlib import contextmanager
from pathlib import Path
from threading import Event
from unittest.mock import Mock

import pytest
from PySide6.QtCore import Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox

from app.controllers import resubscribe_controller
from app.utils.app_info import AppInfo
from app.utils.steam.steamworks.resubscribe import ResubscribeStatus, find_unfinished
from app.utils.steam.steamworks.wrapper import WorkshopCleanup
from app.views import main_content_panel
from app.views.main_content_panel import MainContent
from app.views.resubscribe_dialog import ResubscribeDialog


@pytest.fixture
def resubscribe(
    main_content: tuple[MainContent, list[bool]],
    monkeypatch: pytest.MonkeyPatch,
    qapp: QApplication,
) -> MainContent:
    """A panel ready to resubscribe, in which only Steam is fake."""
    mc, _ = main_content
    mc.steam_browser = None
    monkeypatch.setattr(mc, "_do_refresh", Mock())
    monkeypatch.setattr(
        main_content_panel, "check_steam_available", Mock(return_value=True)
    )
    monkeypatch.setattr(
        resubscribe_controller, "find_mod_name_from_pfid", {1: "<One>"}.get
    )

    # The loading animation only ends on the last frame of its image
    monkeypatch.setattr(
        AppInfo(), "_theme_data_folder", Path(__file__).parents[2] / "themes"
    )

    # What the main window does while an action runs
    def set_all_enabled(enable: bool) -> None:
        for widget in qapp.allWidgets():
            widget.setEnabled(enable)

    mc.disable_enable_widgets_signal.connect(set_all_enabled)
    # Set by the instance, so missing from the mock
    mc.metadata_controller.metadata_mediator = Mock(workshop_mods_path=Path("mods"))
    return mc


class _FakeResubscribe:
    """Stands in for the work in Steam, which goes on until ``finish`` is set."""

    def __init__(self, failures: dict[int, str]) -> None:
        self.failures = failures
        self.finish = Event()
        self.stopped = False

    def __call__(
        self,
        _pfids: list[int],
        _cleanup: WorkshopCleanup | None,
        on_status: Callable[[ResubscribeStatus], object],
        is_stopped: Callable[[], bool],
    ) -> dict[int, str]:
        on_status(ResubscribeStatus(3, 1, 1, 0, True, 34 << 20, 88 << 20))
        while not self.finish.wait(0.01):
            if is_stopped():
                self.stopped = True
                break
        return self.failures


@pytest.fixture
def shown(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """The message boxes shown, as ``shown.information`` and ``shown.warning``."""
    shown = Mock()
    for kind in ("information", "warning"):
        monkeypatch.setattr(
            resubscribe_controller.dialogue, f"show_{kind}", getattr(shown, kind)
        )
    return shown


@contextmanager
def _while_dialog_is_open(
    mc: MainContent, action: Callable[[ResubscribeDialog], object]
) -> Generator[None]:
    """Do something once the dialog is open, while the resubscribe waits."""

    def check() -> None:
        dialog = mc.resubscribe_controller._dialog
        if dialog is not None and dialog.isVisible():
            timer.stop()
            action(dialog)

    timer = QTimer(interval=20)
    timer.timeout.connect(check)
    timer.start()
    yield
    assert not timer.isActive(), "the dialog did not open"


def _resubscribe(mc: MainContent) -> None:
    mc._do_steamworks_api_call_animated(["resubscribe", [1, 2, 3]])


def test_stopping(
    resubscribe: MainContent, monkeypatch: pytest.MonkeyPatch, shown: Mock
) -> None:
    mc = resubscribe
    work = _FakeResubscribe({1: "left", 3: "not reached"})
    monkeypatch.setattr(resubscribe_controller, "resubscribe", work)
    events: list[object] = []
    refresh = Mock(side_effect=lambda **_: events.append("refresh"))
    monkeypatch.setattr(mc, "_do_refresh", refresh)
    shown.warning.side_effect = lambda **_: events.append("warning")

    def stop(dialog: ResubscribeDialog) -> None:
        events.append(dialog.progress_bar.text())
        assert mc.steamworks_in_use
        assert str(Path("mods") / "1") in mc.metadata_controller.mods_being_resubscribed
        # A real click, which does nothing if the button is disabled
        QTest.mouseClick(dialog.stop_button, Qt.MouseButton.LeftButton)
        assert dialog.isVisible()
        assert not dialog.stop_button.isEnabled()

    with _while_dialog_is_open(mc, stop):
        _resubscribe(mc)
    assert work.stopped
    assert events == [
        "Downloading 1 of 3 (34 MB of 88 MB): <One>",
        "refresh",
        "warning",
    ]
    assert mc.resubscribe_controller._dialog is None
    assert not mc.steamworks_in_use
    assert not mc.metadata_controller.mods_being_resubscribed


def test_stopping_does_not_affect_the_next_one(
    resubscribe: MainContent, monkeypatch: pytest.MonkeyPatch, shown: Mock
) -> None:
    resubscribe.resubscribe_controller.stop()
    work = _FakeResubscribe({})
    monkeypatch.setattr(resubscribe_controller, "resubscribe", work)
    with _while_dialog_is_open(resubscribe, lambda _: work.finish.set()):
        _resubscribe(resubscribe)
    assert not work.stopped
    assert not shown.mock_calls


def test_failed_mods_are_named(
    resubscribe: MainContent, monkeypatch: pytest.MonkeyPatch, shown: Mock
) -> None:
    work = _FakeResubscribe({1: "stalled", 3: "refused"})
    monkeypatch.setattr(resubscribe_controller, "resubscribe", work)
    with _while_dialog_is_open(resubscribe, lambda _: work.finish.set()):
        _resubscribe(resubscribe)
    shown.warning.assert_called_once()
    message = shown.warning.call_args.kwargs
    assert message["information"].endswith("&lt;One&gt;<br>3")
    assert message["details"] == "<One> (1): stalled\n3 (3): refused"
    shown.information.assert_not_called()


def test_closing_stops_the_work(
    resubscribe: MainContent, monkeypatch: pytest.MonkeyPatch, shown: Mock
) -> None:
    work = _FakeResubscribe({1: "skipped"})
    monkeypatch.setattr(resubscribe_controller, "resubscribe", work)

    def close(_: ResubscribeDialog) -> None:
        resubscribe.resubscribe_controller.stop()
        resubscribe.abort_loading()

    with _while_dialog_is_open(resubscribe, close):
        _resubscribe(resubscribe)
    assert work.stopped
    assert not shown.mock_calls
    resubscribe._do_refresh.assert_not_called()  # type: ignore[attr-defined]


@pytest.mark.parametrize(
    ("delete", "expected"),
    [
        ([], None),
        (["all"], WorkshopCleanup(Path("mods"), keep_dds=False)),
        (["all_but_dds"], WorkshopCleanup(Path("mods"), keep_dds=True)),
    ],
)
def test_which_files_are_deleted(
    resubscribe: MainContent,
    monkeypatch: pytest.MonkeyPatch,
    delete: list[str],
    expected: WorkshopCleanup | None,
) -> None:
    run = Mock(return_value={})
    monkeypatch.setattr(resubscribe_controller, "resubscribe", run)
    resubscribe._dispatch_steamworks_api_call(["resubscribe", [1], *delete])
    assert run.call_args.args[:2] == ([1], expected)


@pytest.fixture
def unfinished(resubscribe: MainContent, tmp_path: Path) -> MainContent:
    """A panel in which resubscribing to mods 1 and 2 was interrupted."""
    mediator = resubscribe.metadata_controller.metadata_mediator
    mediator.workshop_mods_path = tmp_path
    AppInfo().resubscribe_journal_file.write_text("1\n2 subscribed\n3 subscribed\n")
    (tmp_path / "3").mkdir()
    (tmp_path / "3" / "About.xml").touch()
    return resubscribe


@pytest.mark.parametrize(
    ("answer", "again", "left"),
    [
        ("Resubscribe", [1, 2], [1, 2]),
        ("Don't ask again", [], []),
        (QMessageBox.StandardButton.Cancel, [], [1, 2]),
    ],
)
def test_unfinished_mods_are_offered_once(
    unfinished: MainContent,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    answer: object,
    again: list[int],
    left: list[int],
) -> None:
    ask = Mock(return_value=answer)
    monkeypatch.setattr(
        resubscribe_controller.dialogue, "show_dialogue_conditional", ask
    )
    controller = unfinished.resubscribe_controller
    assert controller.offer_unfinished() == again
    assert ask.call_args.kwargs["information"].endswith("&lt;One&gt;<br>2")
    assert controller.offer_unfinished() == []
    ask.assert_called_once()
    assert find_unfinished(tmp_path) == left


def test_mods_are_offered_again_if_the_next_attempt_fails(
    unfinished: MainContent, monkeypatch: pytest.MonkeyPatch
) -> None:
    ask = Mock(return_value="Resubscribe")
    monkeypatch.setattr(
        resubscribe_controller.dialogue, "show_dialogue_conditional", ask
    )
    controller = unfinished.resubscribe_controller
    pfids = controller.offer_unfinished()
    controller.prepare(pfids)
    controller.finish()
    controller.forget_finished()
    assert controller.offer_unfinished() == pfids


def test_a_refresh_repairs_unfinished_mods(
    main_content: tuple[MainContent, list[bool]], monkeypatch: pytest.MonkeyPatch
) -> None:
    mc, _ = main_content
    monkeypatch.setattr(
        mc, "check_if_essential_paths_are_set", lambda prompt=True: False
    )
    offer = Mock(return_value=[1])
    monkeypatch.setattr(mc.resubscribe_controller, "offer_unfinished", offer)
    call = Mock()
    monkeypatch.setattr(mc, "_do_steamworks_api_call_animated", call)
    mc._do_refresh(offer_resubscribe=False)
    offer.assert_not_called()
    mc._do_refresh()
    call.assert_called_once_with(["resubscribe", [1], "all_but_dds"])


def test_finished_mods_are_no_longer_tracked(
    unfinished: MainContent, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Or unsubscribing from them later would look like a problem."""
    work = _FakeResubscribe({})
    monkeypatch.setattr(resubscribe_controller, "resubscribe", work)
    with _while_dialog_is_open(unfinished, lambda _: work.finish.set()):
        _resubscribe(unfinished)
    unfinished._do_refresh.assert_called_once_with(offer_resubscribe=False)  # type: ignore[attr-defined]
    (tmp_path / "3" / "About.xml").unlink()
    assert find_unfinished(tmp_path) == [1, 2]
