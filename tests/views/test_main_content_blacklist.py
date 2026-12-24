from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtCore import QObject

from app.views.main_content_panel import MainContent


@pytest.mark.parametrize("file_written", [True, False])
def test_blacklist_action_refreshes_or_warns(
    monkeypatch: pytest.MonkeyPatch, file_written: bool
) -> None:
    monkeypatch.setattr(MainContent, "_instance", None)
    panel = MainContent.__new__(MainContent)
    QObject.__init__(panel)
    panel.metadata_controller = MagicMock()
    panel.metadata_controller.set_steam_db_blacklist.return_value = file_written

    with (
        patch.object(panel, "_do_refresh") as refresh,
        patch("app.views.main_content_panel.dialogue.show_warning") as warning,
    ):
        panel._do_blacklist_action_steamdb(["123", True, "reason"])

    assert refresh.called is file_written
    assert warning.called is not file_written
