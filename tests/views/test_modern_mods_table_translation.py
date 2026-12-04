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
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any, TypeGuard
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

from app.models.metadata.metadata_structure import ModType
from app.views.modern.modern_main_content import ModernMainContent
from app.views.modern.modern_mods_table import COL_NAME, ModernModsTable
from tests.views.translated_run import Dictionary

MODERN_VIEWS = (
    Path(__file__).resolve().parent.parent.parent / "app" / "views" / "modern"
)
_TOOLTIPS_ROLE = Qt.ItemDataRole.UserRole + 3
_METADATA_ROLE = Qt.ItemDataRole.UserRole + 5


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
        dictionary: Dictionary,
        modern_table_factory: Callable[..., ModernModsTable],
    ) -> None:
        table = modern_table_factory(
            {"alpha": _mod("alpha"), "beta": _mod("beta")},
            list_type="Active",
            settings={"active_columns": ["Default", "Mod Version", "PackageId"]},
        )

        assert table.title_label.text() == "‹All Mods›"
        assert table.search_box.placeholderText() == "«Search by...»"
        assert table.search_guide_button.toolTip() == "‹How to search›"
        assert table.count_label.text() == "‹2 active of 2›"
        header = table.tree.headerItem()
        assert [header.text(column) for column in range(1, 5)] == [
            "«Name»",
            "‹Alerts›",
            "‹Mod Version›",
            "‹PackageId›",
        ]

    def test_classic_strings_are_read_through_their_own_classes(
        self,
        dictionary: Dictionary,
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

    def test_no_label_of_the_classic_menu_is_read_in_the_modern_views(self) -> None:
        """The center takes the classic menu's divider entry out by the id
        the list gives it, so none of its sources reads that entry's label."""
        for path in sorted(MODERN_VIEWS.glob("*.py")):
            assert "Add divider here" not in path.read_text(encoding="utf-8"), path

    def test_a_version_mismatch_is_reported_translated(
        self,
        dictionary: Dictionary,
        modern_table_factory: Callable[..., ModernModsTable],
    ) -> None:
        table = modern_table_factory({"alpha": _mod("alpha")})
        _row_data(table, "alpha").mismatch = True

        table.refresh()

        assert table._uuid_rows["alpha"].toolTip(2) == "‹Version mismatch detected›"


class TestKeysOutliveLabels:
    def test_the_search_reaches_each_field_whatever_the_language(
        self,
        dictionary: Dictionary,
        modern_table_factory: Callable[..., ModernModsTable],
    ) -> None:
        """A prefix is a key, never a label: it names its field the same
        in a translated run, and no label of a field is matched on."""
        alpha = _mod(
            "alpha", authors=["Ann", "Bob"], mod_version="2.3.4", published_file_id="42"
        )
        table = modern_table_factory({"alpha": alpha}, tags={"alpha": ["ui", "xml"]})
        row = table._uuid_rows["alpha"]

        def finds(text: str) -> bool:
            table.search_box.setText(text)
            return not row.isHidden()

        assert finds("packageid:example.alpha")
        assert finds("PackageID:example.alpha")
        assert finds("tags:ui")
        assert finds("authors:ann")
        assert finds('authors:"ann bob"')
        assert finds("id:42")
        assert finds("version:2.3.4")
        assert finds("name:alpha")
        assert not finds("authors:nobody")

    def test_a_header_click_is_judged_by_the_slot_it_holds(
        self,
        dictionary: Dictionary,
        modern_table_factory: Callable[..., ModernModsTable],
    ) -> None:
        table = modern_table_factory(
            {"alpha": _mod("alpha")},
            settings={"active_columns": ["Default", "Category", "Version"]},
        )
        clicked = table.tree.header().sectionClicked
        sort_arrow = table.tree.header()
        assert table.tree.headerItem().text(3) == "‹Category›"

        clicked.emit(2)
        clicked.emit(3)
        assert table._sort_column == COL_NAME
        # The arrow stays on the column the rows are sorted by
        assert sort_arrow.sortIndicatorSection() == COL_NAME

        clicked.emit(4)
        assert table._sort_column == 4
        assert table._sort_descending is False
        assert sort_arrow.sortIndicatorSection() == 4
        assert sort_arrow.sortIndicatorOrder() == Qt.SortOrder.AscendingOrder

        clicked.emit(4)
        assert table._sort_descending is True
        assert sort_arrow.sortIndicatorOrder() == Qt.SortOrder.DescendingOrder

    def test_the_fallback_group_keeps_its_key_while_its_name_is_translated(
        self,
        dictionary: Dictionary,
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
        dictionary: Dictionary,
        modern_content_factory: Callable[..., ModernMainContent],
    ) -> None:
        content = modern_content_factory()
        # The main window mounts the shell separately from the content
        shell = content.main_layout_frame
        headers = [
            label.text() for label in shell.findChildren(QLabel, "ModernPanelHeader")
        ]
        assert "«Active»" in headers
        assert (
            content.mods_panel.active_mods_search.placeholderText() == "«Search by...»"
        )
        assert content.active_search_guide_button.toolTip() == "‹How to search›"


class TestSettingsStrings:
    def test_the_restart_question_is_asked_in_the_dialog_s_own_class(
        self,
        dictionary: Dictionary,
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

        assert asked["title"] == "‹Restart Needed›"
        assert ("SettingsDialog", "Restart Needed") in dictionary.lookups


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
