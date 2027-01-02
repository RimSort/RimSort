import json
import sys
from functools import partial
from pathlib import Path
from unittest.mock import MagicMock, patch
from xml.etree import ElementTree

import pytest
from PySide6.QtWidgets import QFileDialog, QMessageBox
from pytestqt.qtbot import QtBot

from app.controllers.metadata_controller import MetadataController
from app.controllers.settings_controller import SettingsController
from app.controllers.theme_controller import ThemeController
from app.models.metadata.metadata_factory import (
    create_listed_mod_from_path,
    read_rules_db,
)
from app.models.metadata.metadata_mediator import MetadataMediator
from app.models.metadata.metadata_structure import AboutXmlMod, CaseInsensitiveStr
from app.services.import_export_service import ExportData, ImportExportService
from app.utils.app_info import AppInfo
from app.views import dialogue
from app.views.main_content_panel import MainContent
from app.views.settings_dialog import SettingsDialog
from tests.game_layout_fixtures import make_game_install, make_mods_config


@pytest.mark.parametrize("use_picker", [True, False])
def test_discovery_in_an_empty_config_directory_waits_for_save(
    main_content: tuple[MainContent, list[bool]],
    mock_metadata_controller: MagicMock,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    qtbot: QtBot,
    use_picker: bool,
) -> None:
    mc, _ = main_content
    layout = {"darwin": "mac-sibling", "win32": "windows"}.get(sys.platform, "linux")
    install = make_game_install(tmp_path / "RimWorld", layout)
    config_dir = tmp_path / "Config"
    config_dir.mkdir()
    config = config_dir / "ModsConfig.xml"
    instance = mc.settings.instances[mc.settings.current_instance]
    instance.game_folder = str(install.launch_location)
    instance.local_folder = str(install.mods_path)
    instance.config_folder = ""
    instance.workshop_folder = ""
    mc.settings.steam_mods_update_check = False
    mediator = MetadataMediator(
        tmp_path / "rules.json",
        None,
        None,
        None,
        install.mods_path,
        install.launch_location,
    )

    def discover() -> None:
        mediator.refresh_metadata()
        mock_metadata_controller.mods_metadata = mediator.mods_metadata
        mock_metadata_controller.get_mod.side_effect = mediator.mods_metadata.get
        mock_metadata_controller.game_version = mediator.game_version

    mock_metadata_controller.refresh_metadata.side_effect = discover
    mock_metadata_controller.settings = mc.settings
    mock_metadata_controller.get_mods_from_list.side_effect = partial(
        MetadataController.get_mods_from_list, mock_metadata_controller
    )
    monkeypatch.setattr(
        mc, "do_threaded_loading_animation", lambda **kwargs: kwargs["target"]()
    )
    monkeypatch.setattr(type(mc.settings), "load", MagicMock())
    monkeypatch.setattr(ThemeController, "apply_selected_theme", MagicMock())
    monkeypatch.setattr(ThemeController, "set_font", MagicMock())
    dialog = SettingsDialog()
    qtbot.addWidget(dialog)
    controller = SettingsController(mc.settings, dialog)
    warning = MagicMock()
    information = MagicMock()
    monkeypatch.setattr(QMessageBox, "warning", warning)
    monkeypatch.setattr(QMessageBox, "information", information)
    if use_picker:
        monkeypatch.setattr(
            QFileDialog, "getExistingDirectory", MagicMock(return_value=str(config_dir))
        )
        dialog.config_folder_location_choose_button.click()
    else:
        dialog.config_folder_location.setText(str(config_dir))

    assert dialog.config_folder_location.text() == str(config_dir)
    dialog.global_ok_button.click()

    assert controller.active_instance is instance
    warning.assert_not_called()
    information.assert_not_called()
    mock_metadata_controller.refresh_metadata.assert_called_once()
    assert instance.config_folder == str(config_dir)
    assert mc.mods_panel.active_mods_list.paths == [str(install.data_path / "Core")]
    assert not config.exists()
    assert mc.active_mods_uuids_last_save is None

    assert MainContent._do_save(mc) is True
    assert mc.active_mods_uuids_last_save == mc.mods_panel.active_mods_list.paths
    active = ElementTree.parse(config).findall("activeMods/li")
    assert [item.text for item in active] == ["ludeon.rimworld"]


@pytest.fixture
def history_spy() -> MagicMock:
    return MagicMock()


@pytest.fixture
def save_context(
    main_content: tuple[MainContent, list[bool]],
    history_spy: MagicMock,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[MainContent, Path, MagicMock]:
    mc, _calls = main_content
    install = make_game_install(tmp_path / "RimWorld", "linux")
    config_dir = tmp_path / "Config"
    config_dir.mkdir()
    config = make_mods_config(
        config_dir / "ModsConfig.xml", ["ludeon.rimworld", "ludeon.rimworld.royalty"]
    )
    instance = mc.settings.instances[mc.settings.current_instance]
    instance.game_folder = str(install.launch_location)
    instance.config_folder = str(config_dir)
    metadata = MagicMock()
    core = install.data_path / "Core"
    valid, mod = create_listed_mod_from_path(
        core, "1.7", install.mods_path, install.content_root, None
    )
    assert valid
    metadata.mods_metadata = {str(core): mod}
    metadata.game_version = "1.7.4976"
    metadata.get_mods_from_list.return_value = ([str(core)], ["inactive"], {}, {})
    monkeypatch.setattr(mc, "metadata_controller", metadata)
    service = ImportExportService(metadata, mc.settings)
    monkeypatch.setattr(
        service,
        "collect_active_mods",
        lambda uuids, duplicate_mods: ExportData(active_mods=["ludeon.rimworld"]),
    )
    monkeypatch.setattr(mc, "_import_export_service", service)
    monkeypatch.setattr(mc, "_modlist_history_service", history_spy)
    monkeypatch.setattr(mc.settings, "save", MagicMock())
    mc.settings.modlist_history_enabled = True
    mc.settings.active_mods_dividers = [{"uuid": "previous-divider"}]
    mc.active_mods_uuids_last_save = ["previous-saved"]
    mc._remember_restore_snapshot(mc.settings.current_instance, ["previous-active"])
    return mc, config, metadata


def assert_save_state_unchanged(mc: MainContent, history_spy: MagicMock) -> None:
    assert mc.active_mods_uuids_last_save == ["previous-saved"]
    snapshot = mc._restore_snapshot
    assert snapshot is not None
    assert snapshot.active == ("previous-active",)
    assert mc.settings.active_mods_dividers == [{"uuid": "previous-divider"}]
    history_spy.write_snapshot.assert_not_called()


def test_cancel_preserves_original_list_and_state(
    save_context: tuple[MainContent, Path, MagicMock],
    history_spy: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mc, config, _metadata = save_context
    original = config.read_bytes()
    confirm = MagicMock(return_value=False)
    monkeypatch.setattr(
        dialogue, "confirm_content_discovery_override", confirm, raising=False
    )
    assert MainContent._do_save(mc) is False
    assert confirm.call_args.kwargs["action_text"] == "Save anyway"
    assert config.read_bytes() == original
    assert_save_state_unchanged(mc, history_spy)


def test_real_save_warning_supports_qobject_controller(
    save_context: tuple[MainContent, Path, MagicMock],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mc, _config, _metadata = save_context
    monkeypatch.setattr(QMessageBox, "exec", lambda box: 0)
    assert mc._confirm_official_content_save() is False


def test_explicit_override_saves_only_proposed_ids(
    save_context: tuple[MainContent, Path, MagicMock],
    history_spy: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mc, config, _metadata = save_context
    confirm = MagicMock(return_value=True)
    monkeypatch.setattr(
        dialogue, "confirm_content_discovery_override", confirm, raising=False
    )
    assert MainContent._do_save(mc) is True
    confirm.assert_called_once()
    root = ElementTree.parse(config).getroot()
    assert [element.text for element in root.findall("activeMods/li")] == [
        "ludeon.rimworld"
    ]
    snapshot = mc._restore_snapshot
    assert snapshot is not None
    assert mc.active_mods_uuids_last_save == list(snapshot.active)
    history_spy.write_snapshot.assert_called_once()


def test_safe_save_allows_intentionally_disabling_discovered_dlc(
    save_context: tuple[MainContent, Path, MagicMock],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mc, config, metadata = save_context
    game = Path(mc.settings.instances[mc.settings.current_instance].game_folder)
    install = make_game_install(game, "linux", dlcs=("Royalty",))
    royalty = install.data_path / "Royalty"
    valid, mod = create_listed_mod_from_path(
        royalty, "1.7", install.mods_path, install.content_root, None
    )
    assert valid
    metadata.mods_metadata[str(royalty)] = mod
    confirm = MagicMock()
    monkeypatch.setattr(
        dialogue, "confirm_content_discovery_override", confirm, raising=False
    )
    assert MainContent._do_save(mc) is True
    confirm.assert_not_called()
    assert [
        item.text for item in ElementTree.parse(config).findall("activeMods/li")
    ] == ["ludeon.rimworld"]


@pytest.mark.parametrize("field", ["game_folder", "config_folder"])
def test_unconfigured_save_cannot_write_via_cwd_or_stale_metadata(
    save_context: tuple[MainContent, Path, MagicMock],
    history_spy: MagicMock,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    field: str,
) -> None:
    mc, config, _metadata = save_context
    original = config.read_bytes()
    setattr(mc.settings.instances[mc.settings.current_instance], field, "")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        dialogue,
        "confirm_content_discovery_override",
        lambda **kwargs: True,
        raising=False,
    )
    assert MainContent._do_save(mc) is False
    assert config.read_bytes() == original
    assert not (tmp_path / "ModsConfig.xml").exists()
    assert_save_state_unchanged(mc, history_spy)


def test_actual_xml_write_failure_does_not_advance_saved_state(
    save_context: tuple[MainContent, Path, MagicMock],
    history_spy: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mc, config, _metadata = save_context
    make_mods_config(config, ["ludeon.rimworld"])
    original = config.read_bytes()
    monkeypatch.setattr(
        dialogue,
        "confirm_content_discovery_override",
        lambda **kwargs: True,
        raising=False,
    )
    with patch(
        "app.utils.xml.open", side_effect=PermissionError("denied"), create=True
    ):
        assert MainContent._do_save(mc) is False
    assert config.read_bytes() == original
    assert_save_state_unchanged(mc, history_spy)


@pytest.mark.parametrize(
    ("rule", "package"), [("loadTop", "example.mod"), ("loadBottom", "Example.Mod")]
)
@pytest.mark.parametrize("last_rule", [False, True])
def test_rule_editor_saves_unchecked_force_rule(
    main_content: tuple[MainContent, list[bool]],
    mock_metadata_controller: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
    qtbot: QtBot,
    rule: str,
    package: str,
    last_rule: bool,
) -> None:
    mc, _ = main_content
    path = AppInfo().user_rules_file
    expected: dict[str, dict[str, object]] = {
        "other.mod": {rule: {"value": True, "extra": "keep"}}
    }
    if not last_rule:
        expected[package] = {
            "loadAfter": {"third.mod": {"name": "Third", "extra": "keep"}},
            "custom": "keep",
        }
    rules = {**expected, package: {**expected.get(package, {}), rule: {"value": True}}}
    path.write_text(json.dumps({"rules": rules}), encoding="utf-8")
    original = path.read_bytes()
    mock_metadata_controller.mods_metadata = {
        name: AboutXmlMod(name=name, package_id=CaseInsensitiveStr(name))
        for name in rules
    }

    def reload_rules() -> None:
        mock_metadata_controller.user_rules = read_rules_db(path)

    reload_rules()
    monkeypatch.setattr(mc, "_do_refresh", reload_rules)
    confirm = MagicMock(return_value=QMessageBox.StandardButton.No)
    monkeypatch.setattr(dialogue, "show_dialogue_conditional", confirm)
    mc._do_open_rule_editor(False, "user_rules", package.lower())
    editor = mc.rule_editor
    qtbot.addWidget(editor)
    checkbox_name = f"external_user_rules_{rule}_checkbox"
    checkbox = getattr(editor, checkbox_name)
    assert checkbox.isChecked()
    checkbox.click()
    editor.editor_save_user_rules_button.click()
    assert path.read_bytes() == original

    editor._open_mod_in_editor(editor.mods_list.item(0))
    assert checkbox.isChecked()
    editor._open_mod_in_editor(editor.mods_list.item(0))
    assert not checkbox.isChecked()
    confirm.return_value = QMessageBox.StandardButton.Yes
    for _ in range(2):
        editor.editor_save_user_rules_button.click()
        assert json.loads(path.read_text(encoding="utf-8"))["rules"] == expected

    editor.close()
    mc._do_open_rule_editor(False, "user_rules", package.lower())
    qtbot.addWidget(mc.rule_editor)
    assert not getattr(mc.rule_editor, checkbox_name).isChecked()
