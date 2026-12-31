"""Application updates are verified against the SHA-256 digest GitHub publishes."""

import hashlib
from collections.abc import Iterator
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PySide6.QtWidgets import QApplication, QMessageBox
from pytestqt.qtbot import QtBot

from app.models.settings import Settings
from app.utils import update_utils
from app.utils.app_info import AppInfo
from app.utils.update_utils import UpdateDownloadError, UpdateManager
from app.views.task_progress_window import TaskProgressWindow

PAYLOAD = b"release" * 1000
DIGEST = hashlib.sha256(PAYLOAD).hexdigest()
OTHER_DIGEST = hashlib.sha256(b"something else").hexdigest()
URL = "https://example.invalid/RimSort-v99.0.0-x86_64.AppImage"


@pytest.fixture
def manager(qtbot: QtBot, monkeypatch: pytest.MonkeyPatch) -> Iterator[UpdateManager]:
    settings = Settings()
    settings.enable_backup_before_update = False
    updater = UpdateManager(settings, None)

    response = MagicMock()
    response.iter_content.return_value = [PAYLOAD]
    monkeypatch.setattr(update_utils.http, "get", MagicMock(return_value=response))
    monkeypatch.setattr(updater, "_get_file_size", lambda url: 0)
    yield updater
    for widget in QApplication.topLevelWidgets():
        if isinstance(widget, TaskProgressWindow):
            qtbot.addWidget(widget)
            widget.close()


@pytest.fixture
def dialogs(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    mock = MagicMock()
    mock.show_dialogue_conditional.return_value = QMessageBox.StandardButton.Yes
    monkeypatch.setattr(update_utils, "dialogue", mock)
    return mock


@pytest.fixture
def launch(
    manager: UpdateManager, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> MagicMock:
    """Stage the download as a single file and record whether it would be run."""
    staged = tmp_path / "RimSort_Update"

    def extract(*_args: object) -> None:
        assert manager._update_content is not None
        staged.write_bytes(manager._update_content)
        manager._extracted_path = staged

    def prepare_appimage() -> Path:
        extract()
        return staged

    mock = MagicMock()
    monkeypatch.setattr(manager, "_extract_update_with_progress", extract)
    monkeypatch.setattr(manager, "_prepare_appimage_update", prepare_appimage)
    monkeypatch.setattr(manager, "_check_needs_elevation", lambda: False)
    monkeypatch.setattr(manager, "_prepare_update_log", lambda _: tmp_path / "log")
    monkeypatch.setattr(manager, "_launch_update_script", mock)
    return mock


def _install(manager: UpdateManager, sha256: str | None, **kind: bool) -> None:
    manager._handle_update_process(
        {"download_url": URL, "tag_name": "v99.0.0", "sha256": sha256, **kind}
    )


@pytest.mark.parametrize(
    ("digest", "expected"),
    [
        (f"sha256:{DIGEST}", DIGEST),
        (f"SHA256:{DIGEST.upper()}", DIGEST),
        (None, None),
        (f"sha512:{DIGEST}", None),
        (DIGEST, None),
        ("sha256:abc123", None),
        (f"sha256:{DIGEST}0", None),
    ],
)
def test_asset_selection_keeps_only_a_usable_sha256(
    manager: UpdateManager, digest: str | None, expected: str | None
) -> None:
    asset = {
        "name": "RimSort-v99.0.0-x86_64.AppImage",
        "browser_download_url": URL,
        "digest": digest,
    }
    selected = manager._find_appimage_asset([asset], ["x86_64"])
    assert selected is not None
    assert selected["sha256"] == expected


@pytest.mark.parametrize("published", [DIGEST, OTHER_DIGEST], ids=["right", "wrong"])
def test_update_check_verifies_the_published_digest(
    manager: UpdateManager,
    dialogs: MagicMock,
    launch: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    published: str,
) -> None:
    """From the release response to the installer, with nothing passed by hand."""
    asset = {
        "name": "RimSort-v99.0.0-Ubuntu-24.04_x86_64.tar.gz",
        "browser_download_url": URL,
        "digest": f"sha256:{published}",
    }
    release = MagicMock()
    release.json.return_value = {"tag_name": "v99.0.0", "assets": [asset]}
    download = update_utils.http.get(URL)
    monkeypatch.setattr(
        update_utils.http,
        "get",
        lambda url, **_: release if url == update_utils.GITHUB_API_URL else download,
    )
    monkeypatch.setattr(update_utils, "__compiled__", True, raising=False)
    monkeypatch.delenv("RIMSORT_DISABLE_UPDATER", raising=False)
    monkeypatch.delenv("APPIMAGE", raising=False)
    monkeypatch.setattr(AppInfo(), "_app_version", "1.0.0")
    monkeypatch.setattr(manager, "_system", "Linux")
    monkeypatch.setattr(manager, "_arch", "x64")
    monkeypatch.setattr(
        manager, "_cached_patterns", manager._platform_patterns["Linux"]
    )
    manager.main_content = MagicMock()
    manager.main_content.do_threaded_loading_animation.side_effect = lambda **kwargs: (
        kwargs["target"]()
    )

    manager.do_check_for_update()

    if published == DIGEST:
        launch.assert_called_once()
        question = dialogs.show_dialogue_conditional.call_args.kwargs["information"]
        assert "could not be verified" not in question
        dialogs.show_warning.assert_not_called()
    else:
        launch.assert_not_called()
        assert not (tmp_path / "RimSort_Update").exists()
        assert "checksum" in dialogs.show_warning.call_args.kwargs["information"]


@pytest.mark.parametrize("sha256", [DIGEST, None], ids=["matching", "no-digest"])
def test_download_is_accepted(manager: UpdateManager, sha256: str | None) -> None:
    manager._expected_sha256 = sha256
    manager._download_update(URL)
    assert manager._update_content == PAYLOAD


def test_wrong_download_is_rejected(manager: UpdateManager) -> None:
    manager._expected_sha256 = OTHER_DIGEST
    with pytest.raises(UpdateDownloadError, match="checksum"):
        manager._download_update(URL)
    assert manager._update_content is None


@pytest.mark.parametrize("sha256", [DIGEST, None], ids=["verified", "no-digest"])
def test_user_is_told_when_a_download_could_not_be_verified(
    manager: UpdateManager,
    dialogs: MagicMock,
    launch: MagicMock,
    sha256: str | None,
) -> None:
    _install(manager, sha256)

    question = dialogs.show_dialogue_conditional.call_args.kwargs["information"]
    assert ("could not be verified" in question) is (sha256 is None)
    launch.assert_called_once()


@pytest.mark.parametrize("kind", ["is_msi", "is_appimage"])
def test_file_replaced_while_the_dialog_is_open_is_not_run(
    manager: UpdateManager,
    dialogs: MagicMock,
    launch: MagicMock,
    tmp_path: Path,
    kind: str,
) -> None:
    staged = tmp_path / "RimSort_Update"

    def replace_then_confirm(**_kwargs: object) -> QMessageBox.StandardButton:
        staged.write_bytes(b"replaced" * 1000)
        return QMessageBox.StandardButton.Yes

    dialogs.show_dialogue_conditional.side_effect = replace_then_confirm

    _install(manager, DIGEST, **{kind: True})

    launch.assert_not_called()
    assert not staged.exists()
    assert "checksum" in dialogs.show_warning.call_args.kwargs["information"]


@pytest.mark.parametrize("kind", ["is_msi", "is_appimage"])
def test_unchanged_file_is_run(
    manager: UpdateManager, dialogs: MagicMock, launch: MagicMock, kind: str
) -> None:
    _install(manager, DIGEST, **{kind: True})

    launch.assert_called_once()
    dialogs.show_warning.assert_not_called()
