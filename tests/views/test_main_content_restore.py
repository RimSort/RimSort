import sys
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from unittest.mock import DEFAULT, MagicMock
from xml.etree import ElementTree

import pytest
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
)
from pytestqt.qtbot import QtBot

from app.controllers.main_window_controller import MainWindowController
from app.controllers.metadata_controller import MetadataController
from app.controllers.settings_controller import SettingsController
from app.models.instance import Instance
from app.models.metadata.metadata_factory import create_listed_mod_from_path
from app.models.metadata.metadata_structure import ListedMod
from app.models.settings import Settings
from app.utils import xml
from app.utils.app_info import AppInfo
from app.utils.event_bus import EventBus
from app.views import dialogue, main_content_panel
from app.views.main_content_panel import MainContent
from app.views.main_window import MainWindow
from app.views.settings_dialog import SettingsDialog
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
        self.save_button = QPushButton("Save", self)
        self.run_button = QPushButton(self)
        self.save_button_flashing_animation = QTimer(self)
        self.save_button_flashing_animation.timeout.connect(
            partial(EventBus().do_button_animation.emit, self.save_button)
        )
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
    layout = {"darwin": "mac-sibling", "win32": "windows"}.get(sys.platform, "linux")
    fixtures = {}
    for name in ("Default", "Other"):
        root = tmp_path / name
        install = make_game_install(root / "RimWorld", layout, dlcs=("Royalty",))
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


def _create_settings_controller(
    window: _RestoreWindow, monkeypatch: pytest.MonkeyPatch, qtbot: QtBot
) -> SettingsController:
    resources = Path(__file__).resolve().parents[2]
    monkeypatch.setattr(AppInfo(), "_theme_data_folder", resources / "themes")
    monkeypatch.setattr(AppInfo(), "_language_data_folder", resources / "locales")
    window.settings.save()
    dialog = SettingsDialog()
    qtbot.addWidget(dialog)
    return SettingsController(window.settings, dialog)


@pytest.mark.parametrize(
    "scenario",
    [
        "themed",
        "system",
        "normalized_font",
        "canceled_sorting",
        "rejected_location",
        "unavailable_mods",
        "unavailable_workshop",
    ],
)
def test_disabling_save_button_blinking_keeps_pending_changes(
    restore_workflow: _RestoreWorkflow,
    monkeypatch: pytest.MonkeyPatch,
    qtbot: QtBot,
    scenario: str,
) -> None:
    open_window, instance, _ = restore_workflow
    window = open_window()
    window.settings.enable_themes = scenario != "system"
    if scenario == "normalized_font":
        window.settings.font_size = 24
    workshop = instance.config.parent / "workshop"
    workshop_mods = workshop / "content" / "294100"
    workshop_manifest = workshop / "appworkshop_294100.acf"
    if scenario == "unavailable_workshop":
        workshop_mods.mkdir(parents=True)
        workshop_manifest.touch()
        steam_settings = window.settings.instances[window.settings.current_instance]
        steam_settings.workshop_folder = str(workshop_mods)
        steam_settings.steam_client_integration = True
        steam_settings.launch_via_steam_protocol = True
    settings_controller = _create_settings_controller(window, monkeypatch, qtbot)
    dialog = settings_controller.settings_dialog
    if scenario == "canceled_sorting":
        settings_controller.show_settings_dialog("Sorting")
        dialog.use_moddependencies_as_loadTheseBefore.click()
        dialog.global_cancel_button.click()
    if scenario == "rejected_location":
        warning = MagicMock()
        monkeypatch.setattr(QMessageBox, "warning", warning)
        settings_controller.show_settings_dialog("Locations")
        dialog.config_folder_location.setText(
            str(instance.config.parent / "MissingConfig")
        )
        dialog.global_ok_button.click()
        warning.assert_called_once()
        dialog.global_cancel_button.click()
    settings_controller.show_settings_dialog("Appearance")
    assert dialog.tab_widget.tabText(dialog.tab_widget.currentIndex()) == "Appearance"
    assert not dialog.disable_save_button_blinking_checkbox.isChecked()

    original_config = instance.config.read_bytes()
    window.main_content_panel._insert_data_into_lists(
        [instance.core, instance.royalty], []
    )
    timer = window.save_button_flashing_animation
    assert timer.isActive()
    timer.timeout.emit()
    assert window.save_button.objectName() == "indicator"

    dialog.disable_save_button_blinking_checkbox.click()
    dialog.global_cancel_button.click()
    assert timer.isActive()
    if scenario == "unavailable_mods":
        missing = Path(settings_controller.active_instance.local_folder)
        missing.rename(missing.with_name("UnavailableMods"))
        monkeypatch.setattr(QMessageBox, "warning", MagicMock())
    settings_controller.show_settings_dialog("Appearance")
    assert not dialog.disable_save_button_blinking_checkbox.isChecked()

    if scenario == "unavailable_workshop":
        workshop_manifest.unlink()
    dialog.disable_save_button_blinking_checkbox.click()
    dialog.global_ok_button.click()

    assert not timer.isActive()
    assert window.save_button.objectName() == ""
    assert window.save_button.text() == "Save (unsaved changes)"
    assert _paths(window) == ([instance.core, instance.royalty], [])
    assert instance.config.read_bytes() == original_config
    if scenario == "unavailable_workshop":
        workshop_manifest.touch()
    reloaded_settings = Settings()
    reloaded_settings.load()
    reloaded_instance = reloaded_settings.instances[reloaded_settings.current_instance]
    assert reloaded_settings.disable_save_button_blinking
    assert reloaded_instance.config_folder == str(instance.config.parent)
    assert not reloaded_settings.use_moddependencies_as_loadTheseBefore
    assert reloaded_settings.font_size == (24 if scenario == "normalized_font" else 12)
    if scenario == "unavailable_workshop":
        assert reloaded_instance.workshop_folder == str(workshop_mods)
        assert reloaded_instance.steam_client_integration
        assert reloaded_instance.launch_via_steam_protocol

    settings_controller.show_settings_dialog("Appearance")
    assert dialog.disable_save_button_blinking_checkbox.isChecked()
    dialog.disable_save_button_blinking_checkbox.click()
    dialog.global_ok_button.click()

    assert timer.isActive()
    assert window.save_button.text() == "Save"
    assert _paths(window) == ([instance.core, instance.royalty], [])

    if scenario == "themed":
        settings_controller.show_settings_dialog("Appearance")
        dialog.disable_save_button_blinking_checkbox.click()
        themes = dialog.themes_combobox
        themes.setItemText(themes.currentIndex(), "Replacement")
        monkeypatch.setattr(
            settings_controller.theme_controller, "apply_selected_theme", MagicMock()
        )
        with qtbot.waitSignal(EventBus().do_refresh_mods_lists):
            dialog.global_ok_button.click()
        assert window.settings.disable_save_button_blinking
        assert window.settings.theme_name == "Replacement"


@pytest.mark.parametrize("contents", [None, "[", "[]"])
def test_blinking_preference_save_can_be_retried(
    restore_workflow: _RestoreWorkflow,
    monkeypatch: pytest.MonkeyPatch,
    qtbot: QtBot,
    contents: str | None,
) -> None:
    open_window, instance, _ = restore_workflow
    window = open_window()
    controller = _create_settings_controller(window, monkeypatch, qtbot)
    dialog = controller.settings_dialog
    window.main_content_panel._insert_data_into_lists(
        [instance.core, instance.royalty], []
    )
    controller.show_settings_dialog("Appearance")
    dialog.disable_save_button_blinking_checkbox.click()
    settings_file = AppInfo().app_settings_file
    original_settings = settings_file.read_bytes()
    if contents is None:
        settings_file.unlink()
    else:
        settings_file.write_text(contents, encoding="utf-8")
    warning = MagicMock()
    monkeypatch.setattr(QMessageBox, "warning", warning)

    dialog.global_ok_button.click()

    warning.assert_called_once()
    assert dialog.isVisible()
    assert not window.settings.disable_save_button_blinking
    assert window.save_button_flashing_animation.isActive()
    assert _paths(window) == ([instance.core, instance.royalty], [])

    settings_file.write_bytes(original_settings)
    dialog.global_ok_button.click()

    assert not dialog.isVisible()
    assert window.save_button.text() == "Save (unsaved changes)"
    assert _paths(window) == ([instance.core, instance.royalty], [])


@pytest.mark.parametrize("action", ["save", "restore", "failed_save"])
def test_steady_save_indicator_tracks_unsaved_changes(
    restore_workflow: _RestoreWorkflow,
    monkeypatch: pytest.MonkeyPatch,
    action: str,
) -> None:
    open_window, instance, _ = restore_workflow
    window = open_window()
    window.settings.disable_save_button_blinking = True

    window.main_content_panel._insert_data_into_lists(
        [instance.core, instance.royalty], []
    )

    assert not window.save_button_flashing_animation.isActive()
    assert window.save_button.text() == "Save (unsaved changes)"

    if action == "failed_save":
        monkeypatch.setattr(
            window.main_content_panel._import_export_service,
            "save_to_mods_config",
            MagicMock(side_effect=OSError("Could not write ModsConfig.xml")),
        )
        monkeypatch.setattr(dialogue, "show_fatal_error", MagicMock())

    if action == "restore":
        window.restore_button.click()
    else:
        window.save_button.click()

    assert not window.save_button_flashing_animation.isActive()
    expected_label = "Save (unsaved changes)" if action == "failed_save" else "Save"
    assert window.save_button.text() == expected_label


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


@pytest.mark.parametrize("save_and_run", [False, True], ids=["save", "save-and-run"])
@pytest.mark.parametrize(
    "failure", ["cancel", "replace", "settings", "history", "both"]
)
def test_save_reports_config_outcome(
    restore_workflow: _RestoreWorkflow,
    monkeypatch: pytest.MonkeyPatch,
    qtbot: QtBot,
    save_and_run: bool,
    failure: str,
) -> None:
    open_window, instance, _ = restore_workflow
    window = open_window()
    content = window.main_content_panel
    original = instance.config.read_bytes()
    draft = [instance.core, instance.royalty]
    content._insert_data_into_lists(draft, [])
    indicator = window.save_button_flashing_animation
    qtbot.waitUntil(indicator.isActive)

    confirm = MagicMock(return_value=False)
    fatal = MagicMock()
    warning = MagicMock()
    launch = MagicMock()
    monkeypatch.setattr(dialogue, "confirm_content_discovery_override", confirm)
    monkeypatch.setattr(dialogue, "show_fatal_error", fatal)
    monkeypatch.setattr(dialogue, "show_warning", warning)
    monkeypatch.setattr(
        dialogue, "show_dialogue_conditional", MagicMock(return_value="Save and Run")
    )
    monkeypatch.setattr(main_content_panel, "launch_game_process", launch)
    monkeypatch.setattr(main_content_panel, "create_backup_in_thread", MagicMock())
    window.settings.modlist_history_enabled = True
    snapshots_at_write: dict[str, tuple[str, ...] | None] = {}

    def observe_snapshot(operation: str) -> object:
        snapshot = content._restore_snapshot
        snapshots_at_write[operation] = snapshot.active if snapshot else None
        if failure in (operation, "both"):
            raise OSError(f"{operation} write denied")
        return DEFAULT

    save_settings = MagicMock(
        wraps=Settings.save, side_effect=lambda settings: observe_snapshot("settings")
    )
    write_history = MagicMock(
        wraps=content._modlist_history_service.write_snapshot,
        side_effect=lambda active, inactive: observe_snapshot("history"),
    )
    monkeypatch.setattr(Settings, "save", lambda settings: save_settings(settings))
    monkeypatch.setattr(
        content._modlist_history_service, "write_snapshot", write_history
    )
    replace = MagicMock(wraps=xml._replace_with_retry)
    monkeypatch.setattr(xml, "_replace_with_retry", replace)
    core = Path(instance.core)
    hidden_core = core.with_name("MissingCore")
    if failure == "cancel":
        core.rename(hidden_core)
    if failure == "replace":
        replace.side_effect = PermissionError("XML replacement denied")

    (window.run_button if save_and_run else window.save_button).click()

    if failure == "cancel":
        hidden_core.rename(core)
        confirm.assert_called_once()
        replace.assert_not_called()
    else:
        confirm.assert_not_called()
        replace.assert_called_once()

    committed = failure in ("settings", "history", "both")
    config_bytes = instance.config.read_bytes()
    assert _paths(window) == (draft, [])
    if committed:
        assert config_bytes != original
        assert [
            entry.text
            for entry in ElementTree.fromstring(config_bytes).findall("activeMods/li")
        ] == ["ludeon.rimworld", "ludeon.rimworld.royalty"]
        assert not indicator.isActive()
        fatal.assert_not_called()
        warning.assert_called_once()
        assert warning.call_args.kwargs["text"] == "Your RimWorld mod list was saved."
        operations = warning.call_args.kwargs["information"]
        assert ("Try <b>Save</b> again before quitting" in operations) == (
            failure in ("settings", "both")
        )
        assert ("Try <b>Save</b> again if you want to record it." in operations) == (
            failure in ("history", "both")
        )
        assert (
            "Click <b>OK</b> to continue launching RimWorld." in operations
        ) == save_and_run
        save_settings.assert_called_once()
        write_history.assert_called_once()
        assert snapshots_at_write == {"settings": tuple(draft), "history": tuple(draft)}
        if save_and_run:
            launch.assert_called_once()
        else:
            launch.assert_not_called()
        content._insert_data_into_lists([instance.core], [instance.royalty])
    else:
        assert config_bytes == original
        assert indicator.isActive()
        assert fatal.call_count == (failure == "replace")
        warning.assert_not_called()
        save_settings.assert_not_called()
        write_history.assert_not_called()
        launch.assert_not_called()

    window.restore_button.click()

    expected = (draft, []) if committed else ([instance.core], [instance.royalty])
    assert _paths(window) == expected
    assert not indicator.isActive()
    assert instance.config.read_bytes() == config_bytes


def test_save_indicator_stays_clear_after_unchanged_retry_fails(
    restore_workflow: _RestoreWorkflow,
    mock_settings_controller: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
    qtbot: QtBot,
) -> None:
    open_window, instance, _ = restore_workflow
    mock_settings_controller.settings.duplicate_mods_warning = False
    game = Path(instance.core).parents[1]
    mods = game / "Mods"
    preferred, selected = mods / "ExampleMod", mods / "ExampleModBackup"
    for folder in (preferred, selected):
        about = folder / "About"
        about.mkdir(parents=True)
        (about / "About.xml").write_text(
            "<ModMetaData><name>Example</name><packageId>test.example</packageId>"
            "<supportedVersions><li>1.7</li></supportedVersions></ModMetaData>",
            encoding="utf-8",
        )
        valid, mod = create_listed_mod_from_path(folder, "1.7", mods, game, None)
        assert valid
        instance.metadata[str(folder)] = mod
    window = open_window()
    draft = [instance.core, str(selected)]
    window.main_content_panel._insert_data_into_lists(
        draft, [instance.royalty, str(preferred)]
    )
    indicator = window.save_button_flashing_animation
    qtbot.waitUntil(indicator.isActive)

    window.save_button.click()

    assert [
        entry.text
        for entry in ElementTree.parse(instance.config).findall("activeMods/li")
    ] == ["ludeon.rimworld", "test.example"]
    assert _paths(window)[0] == draft
    assert not indicator.isActive()

    committed = instance.config.read_bytes()
    monkeypatch.setattr(
        xml, "_replace_with_retry", MagicMock(side_effect=PermissionError("denied"))
    )
    fatal = MagicMock()
    monkeypatch.setattr(dialogue, "show_fatal_error", fatal)

    window.save_button.click()

    fatal.assert_called_once()
    assert instance.config.read_bytes() == committed
    assert _paths(window)[0] == draft
    assert not indicator.isActive()
    window.restore_button.click()
    assert _paths(window)[0] == [instance.core, str(preferred)]
