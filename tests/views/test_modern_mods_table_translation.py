"""The Modern mods table works the same in a translated run.

Every label a user can read goes through Qt's translation, and the strings
RimSort's classic panels already translate are read through the class that
translates them there. Nothing the code matches on is a label: the search
field, the header click, the blocked menu entry and the fallback group all
keep a key of their own.

A stand-in catalog wraps each classic class's strings in guillemets and the
table's own in angle brackets, so an assertion can tell which class supplied
a label.
"""

from __future__ import annotations

import ast
from collections.abc import Callable, Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import Any, TypeGuard
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QCoreApplication, Qt, QTranslator
from PySide6.QtWidgets import QApplication, QLabel

from app.models.metadata.metadata_structure import ModType
from app.views.modern.modern_mods_table import (
    COL_NAME,
    ModernModsTable,
    _blocked_menu_actions,
)

MODERN_VIEWS = (
    Path(__file__).resolve().parent.parent.parent / "app" / "views" / "modern"
)
CLASSIC_CONTEXTS = frozenset(
    {"ModsPanel", "ModListWidget", "ModListItemInner", "ModInfoPanel"}
)
_TOOLTIPS_ROLE = Qt.ItemDataRole.UserRole + 3
_METADATA_ROLE = Qt.ItemDataRole.UserRole + 5


class _Dictionary(QTranslator):
    """Stands in for a loaded catalog and logs what was asked of it."""

    def __init__(self) -> None:
        super().__init__()
        self.lookups: list[tuple[str, str]] = []

    def isEmpty(self) -> bool:
        return False

    def translate(
        self,
        context: str | None,
        sourceText: str | None,
        disambiguation: str | None = None,
        n: int = -1,
    ) -> str:
        if not sourceText:
            return ""
        self.lookups.append((context or "", sourceText))
        if context in CLASSIC_CONTEXTS:
            return f"«{sourceText}»"
        return f"‹{sourceText}›"


@pytest.fixture
def dictionary(qapp: QApplication | QCoreApplication) -> Iterator[_Dictionary]:
    catalog = _Dictionary()
    QCoreApplication.installTranslator(catalog)
    yield catalog
    QCoreApplication.removeTranslator(catalog)


def _mod(uuid: str, **overrides: Any) -> SimpleNamespace:
    fields: dict[str, Any] = {
        "name": uuid.title(),
        "package_id": f"example.{uuid}",
        "mod_type": ModType.LOCAL,
        "mod_version": "1.0.0",
        "supported_versions": {"1.5"},
        "authors": ["Author"],
        "published_file_id": "123",
        "mod_path": Path(uuid),
        "c_sharp_mod": False,
    }
    fields.update(overrides)
    return SimpleNamespace(**fields)


def _row_data(table: ModernModsTable, uuid: str) -> Any:
    return table._uuid_rows[uuid].data(COL_NAME, _METADATA_ROLE)


class TestLabels:
    def test_every_label_comes_out_translated(
        self,
        dictionary: _Dictionary,
        modern_table_factory: Callable[..., ModernModsTable],
    ) -> None:
        table = modern_table_factory(
            {"alpha": _mod("alpha"), "beta": _mod("beta")},
            list_type="Active",
            settings={"active_columns": ["Default", "Mod/Game Version", "PackageId"]},
        )

        assert table.title_label.text() == "‹All Mods›"
        assert table.search_box.placeholderText() == "«Search by...»"
        assert table.sort_button.text() == "«Asc»"
        assert table.count_label.text() == "‹2 active of 2›"
        header = table.tree.headerItem()
        assert [header.text(column) for column in range(1, 5)] == [
            "«Name»",
            "‹Default›",
            "‹Mod/Game Version›",
            "«PackageId»",
        ]

    def test_classic_strings_are_read_through_their_own_classes(
        self,
        dictionary: _Dictionary,
        modern_table_factory: Callable[..., ModernModsTable],
    ) -> None:
        alpha = _mod("alpha")
        table = modern_table_factory({"alpha": alpha})

        lines = table._build_name_tooltip(
            "alpha", _row_data(table, "alpha"), alpha
        ).split("\n")
        assert lines[0] == "‹Mod:› Alpha"
        assert lines[1] == "«Tags:» ‹None›"
        assert lines[3] == "«PackageID:» example.alpha"
        assert lines[5] == "‹Supported Versions:› 1.5"
        assert lines[7] == "«Folder Size:» ‹Not available›"
        tooltips = table._uuid_rows["alpha"].data(COL_NAME, _TOOLTIPS_ROLE)
        assert tooltips == ["«Installed locally»"]

        assert _blocked_menu_actions() == {"«Add divider here»"}
        assert ("ModListWidget", "Add divider here") in dictionary.lookups

    def test_a_version_mismatch_is_reported_translated(
        self,
        dictionary: _Dictionary,
        modern_table_factory: Callable[..., ModernModsTable],
    ) -> None:
        table = modern_table_factory({"alpha": _mod("alpha")})
        _row_data(table, "alpha").mismatch = True

        table.refresh()

        assert table._uuid_rows["alpha"].toolTip(2) == "‹Version mismatch detected›"


class TestKeysOutliveLabels:
    def test_the_search_field_is_chosen_by_key(
        self,
        dictionary: _Dictionary,
        modern_table_factory: Callable[..., ModernModsTable],
    ) -> None:
        alpha = _mod(
            "alpha", authors=["Ann", "Bob"], mod_version="2.3.4", published_file_id="42"
        )
        table = modern_table_factory({"alpha": alpha}, tags={"alpha": ["ui", "xml"]})
        actions = {
            str(action.data()): action
            for action in table.search_options_button.menu().actions()
        }
        assert set(actions) == {
            "name",
            "tags",
            "package_id",
            "authors",
            "published_file_id",
            "mod_version",
        }

        def pick(key: str) -> str:
            actions[key].trigger()
            return table._search_text_for("alpha", table._uuid_rows["alpha"])

        assert pick("package_id") == "example.alpha"
        assert table.search_options_button.text() == "«PackageId»"
        assert pick("tags") == "ui xml"
        assert pick("authors") == "Ann Bob"
        assert pick("published_file_id") == "42"
        assert pick("mod_version") == "2.3.4"
        assert pick("name") == "Alpha"

    def test_a_header_click_is_judged_by_the_slot_it_holds(
        self,
        dictionary: _Dictionary,
        modern_table_factory: Callable[..., ModernModsTable],
    ) -> None:
        table = modern_table_factory(
            {"alpha": _mod("alpha")},
            settings={"active_columns": ["Default", "Category", "Version"]},
        )
        clicked = table.tree.header().sectionClicked
        assert table.tree.headerItem().text(3) == "‹Category›"

        clicked.emit(2)
        clicked.emit(3)
        assert table._sort_column == COL_NAME

        clicked.emit(4)
        assert table._sort_column == 4
        assert table._sort_descending is False

        clicked.emit(4)
        assert table._sort_descending is True
        assert table.sort_button.text() == "«Desc»"

    def test_the_fallback_group_keeps_its_key_while_its_name_is_translated(
        self,
        dictionary: _Dictionary,
        modern_table_factory: Callable[..., ModernModsTable],
    ) -> None:
        table = modern_table_factory(
            {"alpha": _mod("alpha")},
            settings={"active_columns": ["Default", "Category"]},
        )

        group = table.tree.topLevelItem(0)
        assert group is not None
        assert group.text(1) == "‹Uncategorized›    1"
        assert group.data(COL_NAME, Qt.ItemDataRole.UserRole + 1) == "Uncategorized"
        row = table._uuid_rows["alpha"]
        assert row.text(3) == "‹Uncategorized›"
        assert row.toolTip(3) == "‹Category: ‹Uncategorized››"


class TestTheShell:
    def test_the_shell_takes_the_right_panels_words_from_the_classic_panel(
        self,
        dictionary: _Dictionary,
        mock_settings_controller: MagicMock,
        mock_metadata_controller: MagicMock,
        mock_steamcmd_interface: MagicMock,
        fresh_event_bus: None,
        qapp: QApplication | QCoreApplication,
    ) -> None:
        from app.views.main_content_panel import MainContent
        from app.views.modern.modern_main_content import ModernMainContent

        content = ModernMainContent(
            mock_settings_controller.settings, mock_metadata_controller
        )
        assert isinstance(content, ModernMainContent)
        try:
            # The main window mounts the shell separately from the content
            shell = content.main_layout_frame
            headers = [
                label.text()
                for label in shell.findChildren(QLabel, "ModernPanelHeader")
            ]
            assert "«Active»" in headers
            fields = content.mods_panel.active_mods_search_filter
            names = [fields.itemText(index) for index in range(fields.count())]
            assert "«Notes»" not in names
            assert "«Name»" in names
        finally:
            content.mods_table._stop_csharp_scan_thread()
            content.mods_table._stop_folder_size_thread()
            content.deleteLater()
            qapp.processEvents()
            MainContent._instance = None


class TestSettingsStrings:
    def test_the_restart_question_is_asked_in_the_dialog_s_own_class(
        self,
        dictionary: _Dictionary,
        qtbot: Any,
        monkeypatch: pytest.MonkeyPatch,
        fresh_event_bus: None,
    ) -> None:
        from app.controllers.settings_controller import SettingsController
        from app.controllers.settings_tabs import appearance_tab_controller as module
        from app.controllers.theme_controller import ThemeController
        from app.models.settings import Settings
        from app.views.settings_dialog import SettingsDialog

        asked: dict[str, object] = {}

        def answer_yes(**kwargs: object) -> bool:
            asked.update(kwargs)
            return True

        monkeypatch.setattr(module, "restart_application", lambda: None)
        monkeypatch.setattr(module, "show_dialogue_conditional", answer_yes)
        monkeypatch.setattr(ThemeController, "apply_selected_theme", MagicMock())
        monkeypatch.setattr(ThemeController, "set_font", MagicMock())
        dialog = SettingsDialog()
        qtbot.addWidget(dialog)
        controller = SettingsController(Settings(), dialog)
        appearance = controller._tab_controllers["appearance"]
        assert isinstance(appearance, module.AppearanceTabController)

        appearance.offer_restart()

        assert asked["title"] == "‹Profile Settings Changed›"
        assert ("SettingsDialog", "Profile Settings Changed") in dictionary.lookups


TRANSLATED_FILES = sorted(MODERN_VIEWS.glob("*.py")) + [
    MODERN_VIEWS.parent.parent
    / "controllers"
    / "settings_tabs"
    / "appearance_tab_controller.py"
]


def _is_translation_call(node: object) -> TypeGuard[ast.Call]:
    if not isinstance(node, ast.Call):
        return False
    func = node.func
    name = getattr(func, "attr", None) or getattr(func, "id", None)
    return name in ("tr", "translate")


def _source_files() -> list[tuple[Path, ast.AST]]:
    return [
        (path, ast.parse(path.read_text(encoding="utf-8"))) for path in TRANSLATED_FILES
    ]


def test_translation_text_is_a_plain_literal() -> None:
    """The extractor only files a string for translators when the call's
    text is a plain literal. A text built as it runs, or a call hidden
    inside another string, never reaches the locale files."""
    offenders: list[str] = []
    for path, tree in _source_files():
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                for part in node.values:
                    if _is_translation_call(getattr(part, "value", None)):
                        offenders.append(f"{path.name}:{node.lineno} in a built string")
            if not _is_translation_call(node) or not node.args:
                continue
            if isinstance(node.args[-1], ast.JoinedStr):
                offenders.append(f"{path.name}:{node.lineno} built text")
    assert offenders == []


def test_translation_is_asked_by_the_object_s_own_class() -> None:
    """``self.tr(...)`` is filed under the class that asks and looked up
    in that same class at run time. Asked through another object, such as
    ``self.dialog.tr(...)``, it is filed under the object's name instead
    and never found."""
    offenders: list[str] = []
    for path, tree in _source_files():
        for node in ast.walk(tree):
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "tr"
            ):
                continue
            receiver = node.func.value
            if not (isinstance(receiver, ast.Name) and receiver.id == "self"):
                offenders.append(f"{path.name}:{node.lineno}")
    assert offenders == []
