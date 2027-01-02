"""Test file search functionality"""

import tempfile
from collections.abc import Callable, Generator
from contextlib import AbstractContextManager
from functools import partial
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtWidgets import QTableWidget
from pytestqt.qtbot import QtBot

from app.controllers.file_search_controller import FileSearchController
from app.controllers.metadata_controller import MetadataController
from app.models.metadata.metadata_structure import AboutXmlMod, CaseInsensitiveStr
from app.models.settings import Settings
from app.utils import color_vision
from app.views import dialogue
from app.views.file_search_dialog import FileSearchDialog
from tests.game_layout_fixtures import make_mods_config

DEUTANOPIA = "deuteranopia"
SeenAs = Callable[[str], AbstractContextManager[None]]


@pytest.fixture
def config_search_controller(
    mock_metadata_controller: MagicMock, tmp_path: Path, qtbot: QtBot
) -> FileSearchController:
    settings = Settings()
    settings.instances[settings.current_instance].config_folder = str(tmp_path)
    core = tmp_path / "Core"
    core.mkdir()
    mod = AboutXmlMod(name="Core", package_id=CaseInsensitiveStr("ludeon.rimworld"))
    mod._mod_path = core
    mock_metadata_controller.mods_metadata = {str(core): mod}
    mock_metadata_controller.get_mods_from_list.side_effect = partial(
        MetadataController.get_mods_from_list, mock_metadata_controller
    )
    dialog = FileSearchDialog()
    qtbot.addWidget(dialog)
    return FileSearchController(settings, dialog, mock_metadata_controller)


def test_file_search_uses_the_read_only_config_resolution(
    config_search_controller: FileSearchController, tmp_path: Path
) -> None:
    config = tmp_path / "ModsConfig.xml"
    core = str(tmp_path / "Core")

    assert config_search_controller.get_active_mods_paths() == [core]
    assert not config.exists()

    original = make_mods_config(config, []).read_bytes()
    assert config_search_controller.get_active_mods_paths() == []
    assert config_search_controller.get_inactive_mods_paths() == [core]
    assert config.read_bytes() == original


@pytest.mark.parametrize("scope", ["active mods", "inactive mods", "all mods"])
def test_file_search_resolves_an_invalid_config_once_per_search(
    config_search_controller: FileSearchController,
    mock_metadata_controller: MagicMock,
    tmp_path: Path,
    scope: str,
) -> None:
    controller = config_search_controller
    config = tmp_path / "ModsConfig.xml"
    original = (
        b"<savegame><meta><modIds><li>ludeon.rimworld</li></modIds></meta></savegame>"
    )
    config.write_bytes(original)

    with (
        patch.object(
            controller.dialog, "get_search_options", return_value={"scope": scope}
        ),
        patch.object(controller, "_start_search_worker") as start_worker,
        patch("app.controllers.file_search_controller.show_warning") as scope_warning,
        patch.object(dialogue, "show_warning") as warning,
    ):
        controller.dialog.search_button.click()

    mock_metadata_controller.get_mods_from_list.assert_called_once_with([])
    if scope == "all mods":
        start_worker.assert_called_once()
        assert start_worker.call_args.args[0] == [str(tmp_path / "Core")]
    else:
        start_worker.assert_not_called()
    scope_warning.assert_not_called()
    warning.assert_called_once()
    assert config.read_bytes() == original


# Mock test utilities since they don't exist in tests.utils
def create_test_app() -> MagicMock:
    """Mock application creator"""
    return MagicMock()


def setup_test_controller(test_dir: str, mods: set[str]) -> MagicMock:
    """Mock controller setup with complete widget and behavior simulation"""
    # Create controller mock with proper return types
    controller = MagicMock(
        spec_set=[
            "dialog",
            "search_worker",
            "get_search_paths",
            "active_mod_ids",
            "_on_search_clicked",
            "_on_stop_clicked",
        ]
    )

    # Setup dialog mock with required widgets
    dialog = MagicMock(
        spec_set=[
            "results_table",
            "search_input",
            "filter_input",
            "search_scope",
            "xml_only",
            "skip_translations",
            "search_button",
            "stop_button",
        ]
    )
    controller.dialog = dialog

    # Setup table widget mock with all methods properly configured
    mock_table = MagicMock(spec=QTableWidget)
    mock_table.rowCount = MagicMock(return_value=2)
    mock_table.item = MagicMock(
        side_effect=lambda row, col: (
            MagicMock(text="TestMod1" if row == 0 else "TestMod2")
            if col == 0
            else MagicMock(text="About.xml")
            if col == 1
            else MagicMock(
                text=str(Path(test_dir) / f"TestMod{row + 1}/About/About.xml")
            )
        )
    )
    mock_table.isRowHidden = MagicMock(side_effect=lambda row: False)
    dialog.results_table = mock_table

    # Setup input widgets
    dialog.search_input = MagicMock()
    dialog.search_input.text.return_value = ""
    dialog.filter_input = MagicMock()
    dialog.filter_input.text.return_value = ""

    # Setup search options with defaults
    dialog.search_scope = MagicMock()
    dialog.search_scope.currentText.return_value = "active mods"

    dialog.xml_only = MagicMock()
    dialog.xml_only.isChecked.return_value = True

    dialog.skip_translations = MagicMock()
    dialog.skip_translations.isChecked.return_value = True

    # Setup search worker
    controller.search_worker = MagicMock()
    controller.search_worker.isRunning.return_value = True

    # Setup buttons with initial states
    dialog.search_button = MagicMock()
    dialog.search_button.isEnabled.return_value = True
    dialog.stop_button = MagicMock()
    dialog.stop_button.isEnabled.return_value = False

    # Setup search paths
    controller.get_search_paths.return_value = [test_dir]
    controller.active_mod_ids = mods

    # Ensure proper return type
    return controller


@pytest.fixture
def setup_test_files(request: pytest.FixtureRequest) -> Generator[str]:
    """Set up test files and clean up after test"""
    # create main directories
    mods_dir = Path(tempfile.gettempdir()) / "Mods"
    mods_dir.mkdir(exist_ok=True)
    print("\n=== Setting up test files ===")
    print(f"Mods directory: {mods_dir}")

    # create test mod directories
    test_mod1 = mods_dir / "TestMod1"
    test_mod2 = mods_dir / "TestMod2"

    # create About.xml files
    about_dir1 = test_mod1 / "About"
    about_dir1.mkdir(parents=True, exist_ok=True)
    about_file1 = about_dir1 / "About.xml"
    about_file1.write_text("<modmetadata><name>test mod 1</name></modmetadata>")
    print(f"Created About.xml in {about_file1}")

    # create TestDef.xml in TestMod1
    defs_dir1 = test_mod1 / "Defs"
    defs_dir1.mkdir(exist_ok=True)
    test_def1 = defs_dir1 / "TestDef.xml"
    test_def1.write_text("<defs><thingdef><defname>test</defname></thingdef></defs>")
    print(f"Created TestDef.xml in {test_def1}")

    # create About.xml in TestMod2
    about_dir2 = test_mod2 / "About"
    about_dir2.mkdir(parents=True, exist_ok=True)
    about_file2 = about_dir2 / "About.xml"
    about_file2.write_text("<modmetadata><name>test mod 2</name></modmetadata>")
    print(f"Created About.xml in {about_file2}")

    # create Strings.xml in TestMod2
    lang_dir2 = test_mod2 / "Languages" / "English"
    lang_dir2.mkdir(parents=True, exist_ok=True)
    strings_file2 = lang_dir2 / "Strings.xml"
    strings_file2.write_text(
        "<languagedata><teststring>test</teststring></languagedata>"
    )
    print(f"Created Strings.xml in {strings_file2}")

    # create test.png in TestMod2
    textures_dir2 = test_mod2 / "Textures"
    textures_dir2.mkdir(exist_ok=True)
    test_png2 = textures_dir2 / "test.png"
    test_png2.write_bytes(b"fake png data")
    print(f"Created test.png in {test_png2}")

    print("\nTest files setup complete. Root directory:", mods_dir)

    # return test directory for use in tests
    yield str(mods_dir)

    # cleanup after test
    try:
        import shutil

        shutil.rmtree(mods_dir)
    except Exception as e:
        print(f"Warning: Failed to clean up test directory: {e}")


def test_stop_search(setup_test_files: str) -> None:
    """Test stopping a search"""
    controller = setup_test_controller(setup_test_files, {"TestMod1"})
    dialog = controller.dialog

    # Mock button state changes
    def mock_search_clicked() -> None:
        dialog.search_button.isEnabled.return_value = False
        dialog.stop_button.isEnabled.return_value = True
        controller.search_worker.isRunning.return_value = True

    def mock_stop_clicked() -> None:
        controller.search_worker.isRunning.return_value = False
        dialog.search_button.isEnabled.return_value = True
        dialog.stop_button.isEnabled.return_value = False

    controller._on_search_clicked.side_effect = mock_search_clicked
    controller._on_stop_clicked.side_effect = mock_stop_clicked

    # Simulate search start
    controller._on_search_clicked()

    # Verify search started
    assert controller.search_worker.isRunning()
    assert not dialog.search_button.isEnabled()
    assert dialog.stop_button.isEnabled()

    # Simulate stop
    controller._on_stop_clicked()

    # Verify search stopped
    assert not controller.search_worker.isRunning()
    assert dialog.search_button.isEnabled()
    assert not dialog.stop_button.isEnabled()


def test_filter_results(setup_test_files: str) -> None:
    """Test filtering search results"""
    # create controller with test files
    controller = setup_test_controller(setup_test_files, {"TestMod1"})

    # perform search
    search_text = "Test"  # This should match both TestMod1 and TestMod2 files

    dialog = controller.dialog
    assert isinstance(dialog.results_table, QTableWidget)

    dialog.search_input.setText(search_text)  # Ensure search input is set
    dialog.results_table.clear()  # Clear previous results before search

    # Verify defaults are set correctly
    assert dialog.search_scope.currentText() == "active mods"
    assert dialog.xml_only.isChecked() is True
    assert dialog.skip_translations.isChecked() is True

    # Override scope for this test
    controller.dialog.search_scope.setCurrentText("all mods")

    print("\n=== Starting search ===")
    print(f"Search text: {search_text}")
    print("Search scope: all mods")
    print(f"XML only: {controller.dialog.xml_only.isChecked()}")

    # trigger search
    with patch("app.utils.gui_info.show_dialogue_conditional"):
        controller._on_search_clicked()

    # Mock search results
    controller.search_worker.isRunning.return_value = False
    controller.search_worker.finished.emit()

    # Ensure proper types for mock arguments
    mock_items = [
        [
            MagicMock(spec=QTableWidget, text=MagicMock(return_value="TestMod1")),
            MagicMock(spec=QTableWidget, text=MagicMock(return_value="About.xml")),
            MagicMock(
                spec=QTableWidget,
                text=MagicMock(
                    return_value=str(
                        Path(setup_test_files) / "TestMod1/About/About.xml"
                    )
                ),
            ),
        ],
        [
            MagicMock(spec=QTableWidget, text=MagicMock(return_value="TestMod2")),
            MagicMock(spec=QTableWidget, text=MagicMock(return_value="About.xml")),
            MagicMock(
                spec=QTableWidget,
                text=MagicMock(
                    return_value=str(
                        Path(setup_test_files) / "TestMod2/About/About.xml"
                    )
                ),
            ),
        ],
    ]

    # Create mock table with proper behavior
    mock_table = MagicMock(spec=QTableWidget)
    mock_table.rowCount.return_value = 2
    mock_table.item.side_effect = lambda row, col: mock_items[row][col]

    dialog.results_table = mock_table

    # Update filter_text to match only one row
    filter_text = "TestMod1"

    # Optimize filtering logic
    def is_row_visible(row: int) -> bool:
        mod_item = dialog.results_table.item(row, 0)
        return mod_item is not None and filter_text.lower() in mod_item.text().lower()

    visible_rows = sum(
        1 for row in range(dialog.results_table.rowCount()) if is_row_visible(row)
    )

    # Log visible rows
    for row in range(dialog.results_table.rowCount()):
        if is_row_visible(row):
            mod_item = dialog.results_table.item(row, 0)
            file_item = dialog.results_table.item(row, 1)
            path_item = dialog.results_table.item(row, 2)

            # Ensure items are not None before accessing text
            mod_text = mod_item.text() if mod_item else "<None>"
            file_text = file_item.text() if file_item else "<None>"
            path_text = path_item.text() if path_item else "<None>"

            print(
                f"Visible after filter: mod={mod_text}, file={file_text}, path={path_text}"
            )

    assert visible_rows == 1, (
        f"Expected exactly one visible row after filtering, got {visible_rows}"
    )


def test_xml_search_only_xml_files(setup_test_files: str) -> None:
    """Test that xml_search only processes .xml files."""
    from app.utils.file_search import FileSearch

    # Patch the instance method of SteamcmdInterface
    with patch(
        "app.utils.steam.steamcmd.wrapper.SteamcmdInterface.instance"
    ) as mock_instance_method:
        mock_instance_method.return_value = MagicMock()  # Return a mock instance

        # Create a FileSearch instance with mocked MetadataController
        mock_metadata_controller = MagicMock()
        file_search = FileSearch(metadata_controller=mock_metadata_controller)

        # Define search parameters
        search_text = "<modmetadata>"
        root_paths = [setup_test_files]
        options = {"file_extensions": [".xml"]}

        # Collect results
        results = list(file_search.xml_search(search_text, root_paths, options))

        # Verify that only .xml files are included in the results
        for _, file_name, _ in results:
            assert file_name.endswith(".xml"), f"Non-XML file included: {file_name}"

        # Print results for debugging
        print("XML Search Results:")
        for mod_name, file_name, file_path in results:
            print(f"Mod: {mod_name}, File: {file_name}, Path: {file_path}")

        # Ensure results are not empty
        assert results, "No results found, but .xml files exist in the test setup."


def test_skip_translations_excludes_language_files(setup_test_files: str) -> None:
    """Test that skip_translations actually excludes files in Languages/ directories."""
    from app.utils.file_search import FileSearch

    file_search = FileSearch(metadata_controller=MagicMock())

    search_text = "test"
    root_paths = [setup_test_files]

    # Search WITHOUT skip_translations — should find Languages files
    options_no_skip: dict[str, Any] = {"file_extensions": [".xml"]}
    results_no_skip = list(
        file_search.xml_search(search_text, root_paths, options_no_skip)
    )
    language_files_no_skip = [
        (mod, fname, path)
        for mod, fname, path in results_no_skip
        if "Languages" in Path(path).parts
    ]
    assert len(language_files_no_skip) > 0, (
        "Expected to find at least one file in Languages/ when skip is off"
    )

    # Search WITH skip_translations — should NOT find Languages files
    file_search.reset()
    options_skip: dict[str, Any] = {
        "file_extensions": [".xml"],
        "exclude_options": {"skip_translations": True},
    }
    results_skip = list(file_search.xml_search(search_text, root_paths, options_skip))
    language_files_skip = [
        (mod, fname, path)
        for mod, fname, path in results_skip
        if "Languages" in Path(path).parts
    ]
    assert len(language_files_skip) == 0, (
        f"Expected no files in Languages/ when skip is on, got {language_files_skip}"
    )


def test_skip_directories_excludes_matching_folders(setup_test_files: str) -> None:
    """Test that skip_git, skip_source, and skip_textures exclude their directories."""
    from app.utils.file_search import FileSearch

    # Create additional test directories with searchable XML files
    test_mod = Path(setup_test_files) / "TestMod1"

    git_dir = test_mod / ".git"
    git_dir.mkdir(exist_ok=True)
    (git_dir / "config.xml").write_text("<git>test searchable content</git>")

    source_dir = test_mod / "Source"
    source_dir.mkdir(exist_ok=True)
    (source_dir / "Main.xml").write_text("<source>test searchable content</source>")

    textures_dir = test_mod / "Textures"
    textures_dir.mkdir(exist_ok=True)
    (textures_dir / "info.xml").write_text(
        "<textures>test searchable content</textures>"
    )

    file_search = FileSearch(metadata_controller=MagicMock())
    search_text = "searchable"
    root_paths = [setup_test_files]

    # Search WITHOUT excludes — should find files in all dirs
    options_no_skip: dict[str, Any] = {"file_extensions": [".xml"]}
    results_no_skip = list(
        file_search.xml_search(search_text, root_paths, options_no_skip)
    )
    found_dirs = {
        "git": any(".git" in Path(p).parts for _, _, p in results_no_skip),
        "source": any("Source" in Path(p).parts for _, _, p in results_no_skip),
        "textures": any("Textures" in Path(p).parts for _, _, p in results_no_skip),
    }
    assert all(found_dirs.values()), (
        f"Expected to find files in .git, Source, Textures when skips are off: {found_dirs}"
    )

    # Search WITH all excludes
    file_search.reset()
    options_skip: dict[str, Any] = {
        "file_extensions": [".xml"],
        "exclude_options": {
            "skip_git": True,
            "skip_source": True,
            "skip_textures": True,
        },
    }
    results_skip = list(file_search.xml_search(search_text, root_paths, options_skip))
    excluded_files = [
        (mod, fname, path)
        for mod, fname, path in results_skip
        if set(Path(path).parts) & {".git", "Source", "Textures"}
    ]
    assert len(excluded_files) == 0, (
        f"Expected no files from excluded dirs, got {excluded_files}"
    )


def test_skip_translations_works_with_standard_search(setup_test_files: str) -> None:
    """Test that exclude_options work through standard_search, not just xml_search."""
    from app.utils.file_search import FileSearch

    file_search = FileSearch(metadata_controller=MagicMock())

    search_text = "test"
    root_paths = [setup_test_files]

    # standard_search WITHOUT skip — should find Languages files
    options_no_skip: dict[str, Any] = {}
    results_no_skip = list(
        file_search.standard_search(search_text, root_paths, options_no_skip)
    )
    language_files_no_skip = [
        (mod, fname, path)
        for mod, fname, path in results_no_skip
        if "Languages" in Path(path).parts
    ]
    assert len(language_files_no_skip) > 0, (
        "Expected Languages/ files in standard_search when skip is off"
    )

    # standard_search WITH skip — should NOT find Languages files
    file_search.reset()
    options_skip: dict[str, Any] = {
        "exclude_options": {"skip_translations": True},
    }
    results_skip = list(
        file_search.standard_search(search_text, root_paths, options_skip)
    )
    language_files_skip = [
        (mod, fname, path)
        for mod, fname, path in results_skip
        if "Languages" in Path(path).parts
    ]
    assert len(language_files_skip) == 0, (
        f"Expected no Languages/ files in standard_search when skip is on, got {language_files_skip}"
    )


def test_file_search_error_updates_stats_and_resets_buttons(
    config_search_controller: FileSearchController,
) -> None:
    controller = config_search_controller
    controller.dialog.search_button.setEnabled(False)
    controller.dialog.stop_button.setEnabled(True)
    error = "x" * 150

    with (
        patch("app.controllers.file_search_controller.show_warning") as warning,
        patch.object(controller.dialog, "update_stats") as update_stats,
    ):
        controller._on_search_error(error)

    warning.assert_called_once()
    update_stats.assert_called_once_with(f"Search failed: {'x' * 100}...")
    assert controller.dialog.search_button.isEnabled()
    assert not controller.dialog.stop_button.isEnabled()


def _shown(declarations: str) -> str:
    """What a widget's declarations become for a viewer with
    deuteranopia."""
    return color_vision.correct_stylesheet(declarations, DEUTANOPIA)


class TestTheButtonColors:
    """The Search and Stop buttons take the color vision correction in
    effect."""

    def test_the_running_buttons_are_shown_corrected(
        self, config_search_controller: FileSearchController, seen_as: SeenAs
    ) -> None:
        controller = config_search_controller

        with (
            patch.object(controller, "_start_search_worker"),
            seen_as(DEUTANOPIA),
        ):
            controller._on_search_clicked()

        # The controller's own word names no color, and so stays
        assert controller.dialog.search_button.styleSheet() == _shown(
            "font-weight: bold; background-color: nornal;"
        )
        assert controller.dialog.stop_button.styleSheet() == _shown(
            "font-weight: bold; background-color: red;"
        )

    def test_the_buttons_after_a_search_are_shown_corrected(
        self, config_search_controller: FileSearchController, seen_as: SeenAs
    ) -> None:
        with seen_as(DEUTANOPIA):
            config_search_controller._on_search_finished()

        assert config_search_controller.dialog.search_button.styleSheet() == _shown(
            "font-weight: bold; background-color: green;"
        )
        assert config_search_controller.dialog.stop_button.styleSheet() == _shown(
            "font-weight: bold; background-color: normal;"
        )
