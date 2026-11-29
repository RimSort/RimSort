from collections.abc import Callable, Iterator
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QPushButton
from pytestqt.qtbot import QtBot

from app.controllers.main_window_controller import MainWindowController
from app.controllers.metadata_controller import MetadataController
from app.models.instance import Instance
from app.models.metadata.metadata_factory import create_listed_mod_from_path
from app.models.metadata.metadata_structure import ListedMod
from app.models.settings import Settings
from app.utils.event_bus import EventBus
from app.views import dialogue
from app.views.main_content_panel import MainContent
from app.views.main_window import MainWindow
from app.views.status_panel import Status
from tests.game_layout_fixtures import make_game_install, make_mods_config


class _RestoreWindow(MainWindow):
    def __init__(self, content: MainContent) -> None:
        QMainWindow.__init__(self)
        content.setParent(self)
        self.setCentralWidget(content.main_layout_frame)
        self.main_content_panel = content
        self.settings = content.settings
        self.metadata_controller = content.metadata_controller
        self.menu_bar_controller = MagicMock()
        self.watchdog_event_handler = None
        self.bottom_panel = Status()
        self.bottom_panel.frame.setParent(self)
        self.game_version_label = QLabel(self)
        self.refresh_button = QPushButton(self)
        self.clear_button = QPushButton(self)
        self.restore_button = QPushButton(self)
        self.sort_button = QPushButton(self)
        self.save_button = QPushButton(self)
        self.run_button = QPushButton(self)
        self.save_button_flashing_animation = QTimer(self)
        self.controller = MainWindowController(self)
        self.controller.setParent(self)
        EventBus().do_activate_current_instance.connect(self._switch_to_instance)
        content.disable_enable_widgets_signal.connect(self._disable_enable_widgets)


@dataclass(frozen=True)
class _InstanceMods:
    config: Path
    core: str
    royalty: str
    metadata: dict[str, ListedMod]


type _RestoreWorkflow = tuple[
    Callable[[], _RestoreWindow], _InstanceMods, _InstanceMods
]


@pytest.fixture
def restore_workflow(
    mock_settings_controller: MagicMock,
    mock_metadata_controller: MagicMock,
    mock_steamcmd_interface: MagicMock,
    tmp_path: Path,
    qtbot: QtBot,
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[_RestoreWorkflow]:
    settings = mock_settings_controller.settings
    settings.steam_mods_update_check = False
    settings.modlist_history_enabled = False
    fixtures = {}
    for name in ("Default", "Other"):
        root = tmp_path / name
        install = make_game_install(root / "RimWorld", "linux", dlcs=("Royalty",))
        config_dir = root / "Config"
        config_dir.mkdir()
        settings.instances[name] = Instance(
            name=name,
            game_folder=str(install.launch_location),
            config_folder=str(config_dir),
            local_folder=str(install.mods_path),
        )
        core = install.data_path / "Core"
        royalty = install.data_path / "Royalty"
        mods = {}
        for folder in (core, royalty):
            valid, mod = create_listed_mod_from_path(
                folder, "1.7", install.mods_path, install.content_root, None
            )
            assert valid
            mods[str(folder)] = mod
        fixtures[name] = _InstanceMods(
            config_dir / "ModsConfig.xml", str(core), str(royalty), mods
        )
    make_mods_config(fixtures["Default"].config, ["ludeon.rimworld"])

    metadata = mock_metadata_controller
    metadata.settings = settings
    metadata.game_version = "1.7.4976"
    metadata.get_mod.side_effect = lambda path: metadata.mods_metadata.get(path)
    metadata.get_mods_from_list.side_effect = partial(
        MetadataController.get_mods_from_list, metadata
    )

    def discover() -> None:
        metadata.mods_metadata = fixtures[settings.current_instance].metadata

    metadata.refresh_metadata.side_effect = discover
    windows: list[_RestoreWindow] = []

    def close_window() -> None:
        if windows:
            previous = windows.pop()
            previous.close()
            with qtbot.waitSignal(previous.destroyed):
                previous.deleteLater()
            MainContent._instance = None

    def open_window() -> _RestoreWindow:
        close_window()
        metadata.is_abort_requested = False
        content = MainContent(settings, metadata)
        monkeypatch.setattr(
            content,
            "do_threaded_loading_animation",
            lambda **kwargs: kwargs["target"](),
        )
        window = _RestoreWindow(content)
        windows.append(window)
        window.initialize_content()
        return window

    try:
        yield open_window, fixtures["Default"], fixtures["Other"]
    finally:
        close_window()


def _paths(window: _RestoreWindow) -> tuple[list[str], list[str]]:
    mods_panel = window.main_content_panel.mods_panel
    return mods_panel.active_mods_list.paths, mods_panel.inactive_mods_list.paths


def test_restore_when_every_mod_was_active(
    restore_workflow: _RestoreWorkflow,
) -> None:
    open_window, instance, _ = restore_workflow
    window = open_window()
    window.main_content_panel._insert_data_into_lists(
        [instance.core, instance.royalty], []
    )
    window.save_button.click()
    original = instance.config.read_bytes()
    window.main_content_panel._insert_data_into_lists(
        [instance.core], [instance.royalty]
    )

    window.restore_button.click()

    assert _paths(window) == ([instance.core, instance.royalty], [])
    assert (
        window.main_content_panel.mods_panel.inactive_mods_label.text()
        == "Inactive [0]"
    )
    assert window.bottom_panel.status_text.text() == (
        "Restored mod list to last saved ModsConfig.xml state"
    )
    assert instance.config.read_bytes() == original


def test_restore_saved_empty_active_list_after_reopening(
    restore_workflow: _RestoreWorkflow,
) -> None:
    open_window, instance, _ = restore_workflow
    window = open_window()
    window.main_content_panel._insert_data_into_lists(
        [], [instance.core, instance.royalty]
    )
    window.save_button.click()
    original = instance.config.read_bytes()

    reopened = open_window()
    assert _paths(reopened)[0] == []
    reopened.main_content_panel._insert_data_into_lists(
        [instance.core], [instance.royalty]
    )
    reopened.restore_button.click()

    active, inactive = _paths(reopened)
    assert active == []
    assert (
        reopened.main_content_panel.mods_panel.active_mods_label.text() == "Active [0]"
    )
    assert set(inactive) == {instance.core, instance.royalty}
    assert instance.config.read_bytes() == original


def test_restore_after_switching_uses_the_new_instances_config(
    restore_workflow: _RestoreWorkflow,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    open_window, first, second = restore_workflow
    first_bytes = first.config.read_bytes()
    second_bytes = make_mods_config(
        second.config, ["ludeon.rimworld.royalty"]
    ).read_bytes()
    window = open_window()
    save_settings = type(window.settings).save
    restore_available: list[bool] = []

    def check_restore_while_switching(settings: Settings) -> None:
        restore_available.append(window.restore_button.isEnabled())
        EventBus().do_restore_active_mods_list.emit()
        save_settings(settings)

    monkeypatch.setattr(type(window.settings), "save", check_restore_while_switching)
    EventBus().do_activate_current_instance.emit("Other")
    assert restore_available == [False]
    assert not window.bottom_panel.status_text.text()
    assert _paths(window) == ([second.royalty], [second.core])
    window.main_content_panel._insert_data_into_lists([second.core], [second.royalty])

    window.restore_button.click()

    assert _paths(window) == ([second.royalty], [second.core])
    assert first.config.read_bytes() == first_bytes
    assert second.config.read_bytes() == second_bytes


def test_restore_uses_the_config_loaded_on_refresh(
    restore_workflow: _RestoreWorkflow,
) -> None:
    open_window, instance, _ = restore_workflow
    window = open_window()
    original = make_mods_config(
        instance.config, ["ludeon.rimworld.royalty"]
    ).read_bytes()
    window.refresh_button.click()
    window.main_content_panel._insert_data_into_lists(
        [instance.core], [instance.royalty]
    )

    window.restore_button.click()

    assert _paths(window) == ([instance.royalty], [instance.core])
    assert instance.config.read_bytes() == original


def test_restore_reconciles_the_saved_list_with_watcher_updates(
    restore_workflow: _RestoreWorkflow,
    qapp: QApplication,
) -> None:
    open_window, instance, _ = restore_workflow
    original = make_mods_config(
        instance.config, ["ludeon.rimworld", "ludeon.rimworld.royalty"]
    ).read_bytes()
    window = open_window()
    content = window.main_content_panel
    mods = content.metadata_controller.mods_metadata
    mods.pop(instance.royalty)
    content.mods_panel.on_mod_deleted(instance.royalty)

    game_dir = Path(instance.core).parents[1]
    mods_dir = game_dir / "Mods"
    added = mods_dir / "NewMod"
    about = added / "About"
    about.mkdir(parents=True)
    (about / "About.xml").write_text(
        "<ModMetaData><name>New Mod</name><packageId>test.newmod</packageId>"
        "<supportedVersions><li>1.7</li></supportedVersions></ModMetaData>",
        encoding="utf-8",
    )
    valid, mod = create_listed_mod_from_path(added, "1.7", mods_dir, game_dir, None)
    assert valid
    mods[str(added)] = mod
    content.mods_panel.on_mod_created(str(added))
    qapp.processEvents()
    assert _paths(window) == ([instance.core], [str(added)])

    window.restore_button.click()

    assert _paths(window) == ([instance.core], [str(added)])
    assert instance.config.read_bytes() == original


@pytest.mark.parametrize("contents", [None, b"<ModsConfigData><activeMods>"])
def test_restore_without_a_valid_config_after_switch_is_a_noop(
    restore_workflow: _RestoreWorkflow,
    monkeypatch: pytest.MonkeyPatch,
    contents: bytes | None,
) -> None:
    open_window, first, second = restore_workflow
    original = first.config.read_bytes()
    if contents is not None:
        second.config.write_bytes(contents)
    monkeypatch.setattr(dialogue, "show_warning", MagicMock())
    window = open_window()
    EventBus().do_activate_current_instance.emit("Other")
    expected = ([second.royalty], [second.core])
    window.main_content_panel._insert_data_into_lists(*expected)

    EventBus().do_restore_active_mods_list.emit()

    assert not window.restore_button.isEnabled()
    assert _paths(window) == expected
    assert not window.bottom_panel.status_text.text()
    assert first.config.read_bytes() == original
    if contents is None:
        assert not second.config.exists()
    else:
        assert second.config.read_bytes() == contents
