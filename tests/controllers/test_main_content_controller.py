from pathlib import Path
from unittest.mock import MagicMock

import pytest

from app.controllers import main_content_controller
from app.controllers.main_content_controller import MainContentController
from app.utils.git_worker import GitCheckResults


@pytest.mark.parametrize("has_updates", [True, False])
def test_update_check_error_does_not_hide_updates_for_other_repositories(
    monkeypatch: pytest.MonkeyPatch, has_updates: bool
) -> None:
    information = MagicMock()
    choice = MagicMock()
    choice.return_value.exec_is_positive.return_value = True
    monkeypatch.setattr(main_content_controller, "InformationBox", information)
    monkeypatch.setattr(main_content_controller, "BinaryChoiceDialog", choice)
    controller = MagicMock(tr=lambda text: text)
    updated = Path("updated")
    results = GitCheckResults(
        updates={updated: ["New commit"]} if has_updates else {},
        invalid_paths=[],
        error={Path("failing"): "token expired"},
    )

    MainContentController._handle_check_updates_results(controller, results)

    information.assert_called_once()
    assert information.call_args.kwargs["details"] == "failing: token expired"
    if has_updates:
        controller._on_update_repos.assert_called_once_with([updated])
    else:
        choice.assert_not_called()
