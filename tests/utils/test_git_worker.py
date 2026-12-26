from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import QThreadPool
from pytestqt.qtbot import QtBot
from requests.exceptions import ConnectionError

from app.utils.git_utils import GitOperationConfig, GitPullResult
from app.utils.git_worker import GitBatchUpdateResults, GitBatchUpdateWorker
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
