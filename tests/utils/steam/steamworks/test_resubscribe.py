"""Tests for resubscribing, with the Steam process faked."""

from collections.abc import Callable
from pathlib import Path
from unittest.mock import Mock

import pytest

from app.utils.app_info import AppInfo
from app.utils.steam.steamworks import resubscribe as module
from app.utils.steam.steamworks.resubscribe import (
    ResubscribeStatus,
    find_unfinished,
    forget_unfinished,
    resubscribe,
)
from app.utils.steam.steamworks.wrapper import SubscriptionEvent


def _fake_steam(
    monkeypatch: pytest.MonkeyPatch, events: list[SubscriptionEvent]
) -> None:
    def run(
        _action: str,
        _pfids: list[int],
        on_event: Callable[[SubscriptionEvent], object],
        *_: object,
    ) -> None:
        for event in events:
            on_event(event)

    monkeypatch.setattr(module, "run_subscription_action", run)


def test_reports_progress(monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_steam(
        monkeypatch,
        [
            SubscriptionEvent("requested", "unsubscribe", 1),
            SubscriptionEvent("finished", "unsubscribe", 1),
            SubscriptionEvent("requested", "download", 1),
            SubscriptionEvent("progress", "download", 1),
            SubscriptionEvent("progress", "download", 1, downloaded=1, total=2),
            SubscriptionEvent("finished", "download", 1),
            SubscriptionEvent("requested", "unsubscribe", 2),
            SubscriptionEvent("finished", "download", 2),
        ],
    )
    statuses: list[ResubscribeStatus] = []
    assert resubscribe([1, 2, 1], None, statuses.append, lambda: False) == {}
    assert statuses[0] == ResubscribeStatus(2)
    assert [
        (s.number, s.current, s.is_downloading, s.download_size, s.fraction)
        for s in statuses[1:]
    ] == [
        (1, 1, False, 0, 0),
        (1, 1, False, 0, 0),
        (1, 1, True, 0, 0),
        (1, 1, True, 0, 0),
        (1, 1, True, 2, 0.25),
        (1, 1, True, 0, 0.5),
        (2, 2, False, 0, 0.5),
        (2, 2, False, 0, 1),
    ]


def test_only_failing_to_unsubscribe_is_fine(monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_steam(
        monkeypatch,
        [
            SubscriptionEvent("finished", "unsubscribe", 1, "not subscribed"),
            SubscriptionEvent("finished", "download", 1),
        ],
    )
    assert resubscribe([1], None, Mock(), lambda: False) == {}


def test_mods_without_a_result_count_as_failed(monkeypatch: pytest.MonkeyPatch) -> None:
    """Such as when the process could not connect to Steam, or crashed."""
    _fake_steam(monkeypatch, [SubscriptionEvent("finished", "download", 1, "refused")])
    failures = resubscribe([1, 2], None, Mock(), lambda: False)
    assert failures.keys() == {1, 2}
    assert failures[1] == "refused"


def test_progress_is_recorded(monkeypatch: pytest.MonkeyPatch) -> None:
    run = Mock()
    monkeypatch.setattr(module, "run_subscription_action", run)
    resubscribe([1], None, Mock(), lambda: False)
    assert run.call_args.args[-1] == AppInfo().resubscribe_journal_file


def test_textures_that_were_kept_do_not_count_as_files(tmp_path: Path) -> None:
    AppInfo().resubscribe_journal_file.write_text("1 subscribed\n2 subscribed\n")
    for pfid, name in (("1", "a.dds"), ("2", "a.png")):
        (tmp_path / pfid).mkdir()
        (tmp_path / pfid / name).touch()
    assert find_unfinished(tmp_path) == [1]


def test_an_unusable_record_is_no_problem(tmp_path: Path) -> None:
    AppInfo().resubscribe_journal_file.mkdir()
    assert find_unfinished(tmp_path) == []
    forget_unfinished([1])
