import os
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PySide6.QtWidgets import QApplication

from app.models.instance import Instance
from app.models.settings import Settings
from app.services import instance_service
from app.services.instance_service import InstanceService
from app.utils.symlink import create_symlink
from tests.game_layout_fixtures import make_game_install


def _make_clone_service(
    monkeypatch: pytest.MonkeyPatch, source: Instance, destination: Path
) -> tuple[InstanceService, MagicMock, MagicMock]:
    """Create a service that clones "source" to destination without dialogs.

    :param monkeypatch: Used to replace the dialogs and the event bus.
    :param source: The instance to clone.
    :param destination: The folder of the new instance.
    :return: The service and the mocks of EventBus and create_new_instance.
    """
    settings = Settings()
    settings.instances = {"source": source}
    settings.current_instance = "source"
    service = InstanceService.__new__(InstanceService)
    service.settings = settings
    service.steamcmd_wrapper = MagicMock()
    bus = MagicMock()
    bus.do_threaded_loading_animation.emit.side_effect = lambda icon, callback, text: (
        callback()
    )
    monkeypatch.setattr(instance_service, "EventBus", lambda: bus)
    monkeypatch.setattr(
        instance_service.QInputDialog, "getText", lambda *args: ("clone", True)
    )
    monkeypatch.setattr(
        instance_service,
        "BinaryChoiceDialog",
        lambda **kwargs: MagicMock(exec_is_positive=lambda: True),
    )
    monkeypatch.setattr(
        instance_service.InstanceController,
        "get_instance_folder_path",
        lambda *args: destination,
    )
    created = MagicMock()
    monkeypatch.setattr(service, "create_new_instance", created)
    return service, bus, created


@pytest.mark.parametrize("kind", ["mac-sibling", "mac-internal", "linux", "windows"])
def test_clone_copies_content_once_and_preserves_launch_location(
    qapp: QApplication,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    kind: str,
) -> None:
    install = make_game_install(
        tmp_path / "Source" / "RimWorld", kind, dlcs=("Odyssey",)
    )
    (install.mods_path / "local-mod.txt").write_text("local content")
    if kind == "mac-sibling":
        (install.launch_location / "Mods").symlink_to(
            install.mods_path, target_is_directory=True
        )
    unrelated = tmp_path / "Source" / "unrelated.txt"
    unrelated.write_text("do not copy")
    config = tmp_path / "Config"
    config.mkdir()
    (config / "ModsConfig.xml").write_text("original config")
    destination = tmp_path / "Clone"
    source = Instance(
        name="source",
        game_folder=str(install.launch_location),
        local_folder=str(install.mods_path),
        config_folder=str(config),
        steamcmd_install_path=str(tmp_path / "no-steamcmd"),
    )
    service, bus, created = _make_clone_service(monkeypatch, source, destination)
    before = source.game_folder, source.local_folder
    service.clone_existing_instance("source")
    data = created.call_args.kwargs["instance_data"]
    target_root = destination / install.content_root.name
    target_launch = target_root / install.launch_location.relative_to(
        install.content_root
    )
    assert data["game_folder"] == str(target_launch)
    assert data["local_folder"] == str(target_root / "Mods")
    assert (target_root / "Data" / "Core" / "About" / "About.xml").is_file()
    assert (target_root / "Data" / "Odyssey" / "About" / "About.xml").is_file()
    assert (target_root / "Mods" / "local-mod.txt").read_text() == "local content"
    assert not (target_root / "unrelated.txt").exists()
    assert (source.game_folder, source.local_folder) == before
    assert (install.mods_path / "local-mod.txt").read_text() == "local content"
    assert bus.do_threaded_loading_animation.emit.call_count == 1


@pytest.mark.parametrize("stale", [False, True], ids=["live-link", "stale-link"])
def test_clone_recreates_steamcmd_link_without_copying_it(
    qapp: QApplication,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    stale: bool,
) -> None:
    install = make_game_install(tmp_path / "Source" / "RimWorld", "windows")
    (install.mods_path / "local-mod.txt").write_text("local content")
    workshop = tmp_path / "Source" / "steam" / "steamapps" / "workshop"
    (workshop / "content").mkdir(parents=True)
    (workshop / "appworkshop_294100.acf").write_text("acf content")
    linked_mods = tmp_path / "OldMods" if stale else install.mods_path
    linked_mods.mkdir(exist_ok=True)
    create_symlink(str(linked_mods), str(workshop / "content" / "294100"))
    if stale:
        linked_mods.rmdir()
    config = tmp_path / "Config"
    config.mkdir()
    destination = tmp_path / "Clone"
    source = Instance(
        name="source",
        game_folder=str(install.launch_location),
        local_folder=str(install.mods_path),
        config_folder=str(config),
        steamcmd_install_path=str(tmp_path / "Source"),
    )
    service, _, created = _make_clone_service(monkeypatch, source, destination)
    copied: list[bool] = []

    def create_link(src: str, dst: str, show_dialogues: bool, force: bool) -> None:
        copied.append(os.path.lexists(dst))
        create_symlink(src, dst, force=force)

    monkeypatch.setattr(service.steamcmd_wrapper, "create_symlink", create_link)
    service.clone_existing_instance("source")
    assert copied == [False]
    cloned_workshop = destination / "steam" / "steamapps" / "workshop"
    assert (cloned_workshop / "appworkshop_294100.acf").read_text() == "acf content"
    assert (cloned_workshop / "content" / "294100").samefile(
        destination / "RimWorld" / "Mods"
    )
    created.assert_called_once()


def test_unresolved_clone_mapping_does_not_select_a_parent(tmp_path: Path) -> None:
    install = make_game_install(tmp_path / "RimWorld", "linux")
    missing_bundle = install.content_root / "Missing.app"
    assert (
        instance_service._get_clone_game_paths(missing_bundle, tmp_path / "Clone")
        is None
    )
