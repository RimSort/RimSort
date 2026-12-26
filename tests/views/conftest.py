"""Shared fixtures for view and widget tests."""

from __future__ import annotations

import os
import sys
import uuid as uuid_module
from collections.abc import Callable, Generator, Iterator
from types import ModuleType, SimpleNamespace
from typing import TYPE_CHECKING, Any
from unittest.mock import MagicMock, Mock

import pytest
from PySide6.QtCore import QCoreApplication, QObject, Qt, Signal
from PySide6.QtGui import QColor, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
)
from pytestqt.qtbot import QtBot

from app.controllers.settings_controller import SettingsController
from app.models.instance import Instance
from app.models.settings import Settings
from app.views import dialogue
from app.views.modern.modern_mods_table import ModernModsTable

# Ensure the steamworks module is mockable for the MainWindow import chain.
# This must run at import time, before any test imports MainWindow.
if "steamworks" not in sys.modules:
    sys.modules["steamworks"] = ModuleType("steamworks")
    sys.modules["steamworks"].STEAMWORKS = MagicMock()  # type: ignore[attr-defined]

from app.views.main_window import MainWindow

if TYPE_CHECKING:
    from app.views.main_content_panel import MainContent


class _StubMainWindow(QMainWindow):
    """MainWindow stand-in borrowing only the methods under test.

    PySide6 6.12 aborts when ``QMainWindow.__init__`` is called on an
    instance created via ``MainWindow.__new__``, so borrow the methods
    under test onto a properly constructed QMainWindow instead. The
    borrowed methods touch only the attributes attached by
    ``make_stub_main_window``.
    """

    main_content_panel: Any
    watchdog_event_handler: Any
    metadata_controller: Any

    closeEvent = MainWindow.closeEvent
    shutdown_watchdog = MainWindow.shutdown_watchdog


def make_stub_main_window(metadata_controller: MagicMock | None = None) -> MainWindow:
    """Create a Qt-valid MainWindow stand-in with minimal test state."""
    instance = _StubMainWindow()
    instance.main_content_panel = MagicMock()
    instance.watchdog_event_handler = None
    instance.metadata_controller = metadata_controller or MagicMock()
    return instance  # type: ignore[return-value]


@pytest.fixture
def mock_dialogue(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """Patch dialogue.show_dialogue_conditional with a Mock returning None."""
    mock_dialog = Mock()
    mock_dialog.return_value = None
    monkeypatch.setattr(dialogue, "show_dialogue_conditional", mock_dialog)
    return mock_dialog


@pytest.fixture
def main_content(
    monkeypatch: pytest.MonkeyPatch,
    qapp: QApplication,
    mock_settings_controller: MagicMock,
    mock_metadata_controller: MagicMock,
    mock_steamcmd_interface: MagicMock,
) -> Generator[tuple[MainContent, list[bool]]]:
    """MainContent with a fake instance path and a stubbed essential-paths check."""
    from app.views.main_content_panel import MainContent

    # Ensure active_mods_dividers is set on the settings object
    QObject.__setattr__(mock_settings_controller.settings, "active_mods_dividers", [])
    # Set game_folder and run_args on the instance to match test expectations
    instance = mock_settings_controller.settings.instances["Default"]
    instance.game_folder = "/fake/path"
    instance.run_args = "--test"
    # Initialize MainContent with settings from the mock settings controller
    mc = MainContent(
        mock_settings_controller.settings, metadata_controller=mock_metadata_controller
    )
    # Patch _do_save to capture calls
    save_calls: list[bool] = []

    def save_stub(*, for_launch: bool = False) -> bool:
        save_calls.append(True)
        return True

    monkeypatch.setattr(mc, "_do_save", save_stub)
    monkeypatch.setattr(
        mc, "_confirm_direct_launch", lambda game_path: True, raising=False
    )
    # Mock check_if_essential_paths_are_set to return True
    monkeypatch.setattr(
        mc, "check_if_essential_paths_are_set", lambda prompt=True: True
    )
    mc.todds_controller = MagicMock()

    yield mc, save_calls

    # Cleanup: delete the widget to avoid Qt object reuse issues
    mc.deleteLater()
    qapp.processEvents()
    # Reset singleton for next test
    MainContent._instance = None


@pytest.fixture
def mock_settings_controller(
    tmp_path: Any,
    mock_app_info: None,
    fresh_event_bus: None,
    qapp: QApplication | QCoreApplication,
) -> MagicMock:
    """MagicMock(spec=SettingsController) with a real Settings model."""
    settings = Settings()

    instance = Instance(
        name="Default",
        game_folder=str(tmp_path / "game"),
        config_folder=str(tmp_path / "config"),
        local_folder=str(tmp_path / "local_mods"),
        workshop_folder=str(tmp_path / "workshop"),
    )
    QObject.__setattr__(settings, "instances", {"Default": instance})
    QObject.__setattr__(settings, "current_instance", "Default")

    controller = MagicMock(spec=SettingsController)
    controller.settings = settings
    controller.active_instance = instance
    return controller


def make_mod_data(
    name: str = "Test Mod",
    package_id: str = "test.author.testmod",
    uuid: str | None = None,
    data_source: str = "local",
    authors: str = "Test Author",
    path: str = "/fake/mods/TestMod",
    publishedfileid: str = "",
    version: str = "1.0",
    supported_versions: list[str] | None = None,
    dependencies: list[Any] | None = None,
    load_after: list[Any] | None = None,
    load_before: list[Any] | None = None,
    incompatibilities: list[str] | None = None,
    csharp: bool | None = None,
    git_repo: bool = False,
    steamcmd: bool = False,
    invalid: bool = False,
    url: str = "",
    description: str = "A test mod.",
    mod_color: QColor | None = None,
) -> dict[str, Any]:
    """Factory for mod metadata dicts (legacy format, used by context menu code)."""
    if uuid is None:
        uuid = str(uuid_module.uuid4())

    return {
        "uuid": uuid,
        "name": name,
        "packageid": package_id,
        "authors": authors,
        "path": path,
        "data_source": data_source,
        "publishedfileid": publishedfileid,
        "version": version,
        "supported_versions": supported_versions or ["1.5"],
        "dependencies": dependencies or [],
        "loadTheseBefore": load_before or [],
        "loadTheseAfter": load_after or [],
        "incompatibilities": incompatibilities or [],
        "csharp": csharp,
        "git_repo": git_repo,
        "steamcmd": steamcmd,
        "invalid": invalid,
        "url": url,
        "description": description,
        "mod_color": mod_color,
        "alternative": None,
    }


class _FakeModList(QObject):
    """A mod list carrying the signals and calls the Modern mods table
    makes on the classic lists."""

    list_update_signal = Signal(str)
    refresh_signal = Signal()
    recalculate_warnings_signal = Signal()
    tags_changed_signal = Signal()

    def __init__(self, name: str) -> None:
        super().__init__()
        self.name = name
        self.widget = QListWidget()
        self.paths: list[str] = []

    def get_all_mod_list_items(self) -> list[QListWidgetItem]:
        return [self.widget.item(i) for i in range(self.widget.count())]

    def toggle_warning(self, packageid: str, uuid: str) -> None:
        return None

    def rebuild_item_widget_from_uuid(self, uuid: str) -> None:
        return None


def _refuse_hard_exit(code: object) -> None:
    raise AssertionError(f"os._exit({code}) was called during a test")


# Each icon the status icon set caches, and the file it is kept in
_STATUS_ICON_FILES = {
    "_error_icon": "error.png",
    "_warning_icon": "warning.png",
    "_updated_icon": "updated.png",
    "_clear_icon": "clear.png",
    "_new_icon": "new.png",
    "_local_icon": "local_icon.png",
}


@pytest.fixture
def status_icons(monkeypatch: pytest.MonkeyPatch) -> QIcon:
    """The real status icons, whatever an earlier test left cached: the
    icon set reads its folder once, when it is first imported. The
    error icon is handed back."""
    from pathlib import Path

    from app.views.mods_panel import ModListIcons

    folder = Path(__file__).resolve().parents[2] / "themes" / "default-icons"
    icons: dict[str, QIcon] = {}
    for cached, file_name in _STATUS_ICON_FILES.items():
        icon = QIcon(str(folder / file_name))
        assert not icon.isNull(), file_name
        monkeypatch.setattr(ModListIcons, cached, icon)
        icons[cached] = icon
    return icons["_error_icon"]


@pytest.fixture
def modern_table_factory(
    qtbot: QtBot, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Callable[..., ModernModsTable]]:
    """Builds a Modern mods table over fake lists holding the given mods.

    A hard exit fails the test instead of ending the test run, and every
    table's threads are stopped before the next test.
    """
    built: list[ModernModsTable] = []
    monkeypatch.setattr(os, "_exit", _refuse_hard_exit)

    def _build(
        mods: dict[str, object],
        *,
        settings: dict[str, Any] | None = None,
        categories: dict[str, Any] | None = None,
        list_type: str = "Inactive",
        tags: dict[str, list[str]] | None = None,
        symbols: dict[str, str] | None = None,
    ) -> ModernModsTable:
        options: dict[str, Any] = {
            "active_columns": ["Default", "Version", "PackageId"],
            "modern_ui_striped_rows": False,
            "modern_ui_category_style": "solid",
            "modern_ui_category_text_align": "left",
            "mod_type_filter": False,
            "categories_file": "",
        }
        options.update(settings or {})
        active, inactive = _FakeModList("Active"), _FakeModList("Inactive")
        holder = active if list_type == "Active" else inactive
        for uuid in mods:
            item = QListWidgetItem(list_type)
            item.setData(
                Qt.ItemDataRole.UserRole,
                SimpleNamespace(
                    path=uuid,
                    list_type=list_type,
                    mod_tags=(tags or {}).get(uuid, []),
                    mod_color=None,
                    # A symbol the row was given counts as its own
                    mod_symbol=(symbols or {}).get(uuid),
                    mod_symbol_hand_picked=uuid in (symbols or {}),
                    errors="",
                    warnings="",
                    mismatch=False,
                    invalid=False,
                    errors_warnings="",
                    warning_toggled=False,
                    updated_timestamp=None,
                ),
            )
            holder.widget.addItem(item)
        mods_panel = SimpleNamespace(
            active_mods_list=active,
            inactive_mods_list=inactive,
            metadata_controller=SimpleNamespace(get_mod=mods.get),
            update_count=lambda **_kwargs: None,
        )
        table = ModernModsTable(
            SimpleNamespace(**options),  # type: ignore[arg-type]
            mods_panel,  # type: ignore[arg-type]
            categories if categories is not None else {"categories": []},
        )
        built.append(table)
        qtbot.addWidget(table)
        return table

    yield _build

    for table in built:
        table._stop_csharp_scan_thread()
        table._stop_folder_size_thread()
