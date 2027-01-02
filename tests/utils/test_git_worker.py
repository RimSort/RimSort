from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtCore import QThreadPool
from pytestqt.qtbot import QtBot
from requests.exceptions import ConnectionError

from app.utils import git_utils
from app.utils.git_utils import GitOperationConfig, GitPullResult, GitPushResult
from app.utils.git_worker import (
    GitBatchPushWorker,
    GitBatchUpdateResults,
    GitBatchUpdateWorker,
    GitCheckResults,
    GitCheckUpdatesWorker,
)
from app.utils.pygit2_loader import Repository, pygit2


def test_offline_startup_update_reports_failure_without_showing_dialog(
    qtbot: QtBot, tmp_path: Path
) -> None:
    pygit2.init_repository(str(tmp_path), initial_head="main")
    repo = Repository(str(tmp_path))
    signature = pygit2.Signature("Test", "test@example.invalid")
    repo.create_commit(
        "HEAD", signature, signature, "Initial commit", repo.index.write_tree(), []
    )
    repo.remotes.create("origin", "https://example.invalid/database.git")
    repo.free()

    worker = GitBatchUpdateWorker([tmp_path], config=GitOperationConfig.create_silent())
    pool = QThreadPool()
    with (
        patch("app.utils.generic.http.head", side_effect=ConnectionError),
        patch(
            "app.utils.generic.dialogue.show_internet_connection_error"
        ) as show_error,
        qtbot.waitSignal(worker.signals.finished) as finished,
    ):
        pool.start(worker)

    show_error.assert_not_called()
    assert finished.args is not None
    (results,) = finished.args
    assert isinstance(results, GitBatchUpdateResults)
    assert results.successful == []
    assert results.failed == [(tmp_path, str(GitPullResult.GIT_ERROR))]


@pytest.mark.parametrize(
    ("worker_type", "expected", "error"),
    [
        (GitBatchUpdateWorker, GitPullResult.GIT_ERROR, "reference unavailable"),
        (GitBatchPushWorker, GitPushResult.GIT_ERROR, "push rejected"),
    ],
    ids=["pull", "push"],
)
@pytest.mark.parametrize(
    ("notify_errors", "retry"),
    [(False, False), (True, False), (True, True)],
    ids=["silent", "manual", "after-repair"],
)
def test_batch_failure_reports_without_dialog(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    qtbot: QtBot,
    worker_type: type[GitBatchPushWorker | GitBatchUpdateWorker],
    expected: GitPullResult | GitPushResult,
    error: str,
    notify_errors: bool,
    retry: bool,
) -> None:
    remote = MagicMock()
    remote.name = "origin"
    repo = MagicMock(path=str(tmp_path), remotes=[remote], _has_hanging_threads=False)
    repo.head.shorthand = "main"
    discover = MagicMock(return_value=repo)
    if retry:
        discover.side_effect = [RuntimeError("bad object"), repo]
    monkeypatch.setattr(git_utils, "git_discover", discover)
    monkeypatch.setattr(git_utils, "_attempt_repository_repair", lambda *a, **kw: True)
    dialog = MagicMock()
    monkeypatch.setattr(git_utils, "InformationBox", dialog)

    monkeypatch.setattr(git_utils, "check_internet_connection", lambda **kw: True)
    fetch = MagicMock(return_value=True)
    monkeypatch.setattr(git_utils, "_fetch_with_timeout", fetch)
    repo.lookup_reference.side_effect = pygit2.GitError("reference unavailable")
    remote.push.side_effect = pygit2.GitError("push rejected")

    config = GitOperationConfig(notify_errors=notify_errors, fetch_timeout=17)
    worker = worker_type([tmp_path], config=config)
    pool = QThreadPool()
    with qtbot.waitSignal(worker.signals.finished, timeout=3000) as signal:
        pool.start(worker)

    assert signal.args
    result = signal.args[0]
    assert not result.successful
    assert len(result.failed) == 1
    path, reason = result.failed[0]
    assert path == tmp_path
    assert str(expected) in reason
    assert error in reason
    dialog.assert_not_called()
    assert config.notify_errors is notify_errors
    if worker_type is GitBatchUpdateWorker:
        fetch.assert_called_once_with(repo, remote, config.fetch_timeout)


@pytest.mark.parametrize(
    ("fetch_result", "reference_error", "reason"),
    [
        (pygit2.GitError("token expired"), None, "token expired"),
        (False, None, "timed out after 17 seconds"),
        (True, pygit2.GitError("reference unavailable"), "reference unavailable"),
    ],
    ids=["fetch-error", "timeout", "git-error"],
)
def test_check_updates_reports_only_the_failed_repository(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    qtbot: QtBot,
    fetch_result: Exception | bool,
    reference_error: Exception | None,
    reason: str,
) -> None:
    failing, current = tmp_path / "failing", tmp_path / "current"
    repos = {}
    for path in (failing, current):
        repo = MagicMock(
            path=str(path), head_is_unborn=False, _has_hanging_threads=False
        )
        repo.remotes = {"origin": MagicMock()}
        reference = repo.references.__getitem__
        reference.return_value.resolve.return_value.target = repo.head.target
        repos[path] = repo
    repos[failing].references.__getitem__.side_effect = reference_error
    monkeypatch.setattr(git_utils, "git_discover", lambda path, config: repos[path])
    fetch = MagicMock(side_effect=[fetch_result, True])
    monkeypatch.setattr(git_utils, "_fetch_with_timeout", fetch)
    dialog = MagicMock()
    monkeypatch.setattr(git_utils, "InformationBox", dialog)

    config = GitOperationConfig(fetch_timeout=17)
    worker = GitCheckUpdatesWorker([failing, current], config=config)
    pool = QThreadPool()
    with qtbot.waitSignal(worker.signals.finished, timeout=3000) as signal:
        pool.start(worker)

    assert signal.args
    results = signal.args[0]
    assert isinstance(results, GitCheckResults)
    assert list(results.errors) == [failing]
    assert reason in results.errors[failing]
    assert results.updates == {}
    dialog.assert_not_called()
