from pathlib import Path
from unittest.mock import MagicMock

import pytest

from app.controllers.settings_tabs.internal_tools_tab_controller import (
    InternalToolsTabController,
)
from app.models.settings import Settings
from app.utils.event_bus import EventBus


@pytest.mark.usefixtures("fresh_event_bus")
def test_changing_only_steamcmd_location_notifies_listeners(tmp_path: Path) -> None:
    settings = Settings()
    instance = settings.instances[settings.current_instance]
    dialog = MagicMock()
    tab = InternalToolsTabController(settings, dialog)
    dialog.steamcmd_install_location.text.return_value = str(tmp_path / "old")
    tab.update_model_from_view()

    paths: list[str] = []
    EventBus().settings_have_changed.connect(
        lambda: paths.append(instance.steamcmd_install_path)
    )
    dialog.steamcmd_install_location.text.return_value = str(tmp_path / "new")
    tab.update_model_from_view()
    tab.update_model_from_view()

    assert paths == [str(tmp_path / "new")]
