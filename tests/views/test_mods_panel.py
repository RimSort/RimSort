from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtCore import QModelIndex, QPoint, QPointF, QSize, Qt
from PySide6.QtGui import QAction, QColor, QContextMenuEvent, QDropEvent
from PySide6.QtWidgets import (
    QAbstractItemView,
    QListWidget,
    QListWidgetItem,
    QMenu,
)

from app.controllers import mods_panel_controller as reset_module
from app.controllers.mods_panel_controller import ModsPanelController
from app.models.metadata.metadata_structure import (
    AboutXmlMod,
    BaseRules,
    CaseInsensitiveSet,
    CaseInsensitiveStr,
    DependencyMod,
)
from app.models.settings import Settings
from app.utils.app_info import AppInfo
from app.utils.aux_db_utils import auxdb_get_ignored_issues
from app.utils.constants import CLASSIC_PROFILE, MODERN_PROFILE
from app.utils.custom_list_widget_item import CustomListWidgetItem
from app.utils.custom_list_widget_item_metadata import CustomListWidgetItemMetadata
from app.views.mods_panel import (
    ModListIcons,
    ModListItemInner,
    ModListWidget,
    TagEditDialog,
)


def _make_mod(name: str, path: str, package_id: str) -> AboutXmlMod:
    return AboutXmlMod(
        name=name,
        _mod_path=Path(path),
        package_id=CaseInsensitiveStr(package_id),
    )


def _make_active_mod_list(
    qtbot: Any,
    mods: dict[str, AboutXmlMod],
    paths: list[str],
) -> ModListWidget:
    settings = MagicMock(spec=Settings)
    settings.external_use_this_instead_metadata_source = "None"
    settings.show_save_comparison_indicators = False
    settings.mod_list_updated_indicator = False
    settings.mod_list_startup_impact = False
    settings.use_alternative_package_ids_as_satisfying_dependencies = False

    metadata_controller = MagicMock()
    metadata_controller.mods_metadata = mods
    metadata_controller.settings = settings
    metadata_controller.is_version_mismatch.return_value = False
    metadata_controller.is_soft_version_mismatch.return_value = False
    metadata_controller.steamdb_packageid_to_name = {}

    widget = ModListWidget.__new__(ModListWidget)
    QListWidget.__init__(widget)
    qtbot.addWidget(widget)
    widget.list_type = "Active"
    widget.settings = settings
    widget.metadata_controller = metadata_controller
    widget.paths = paths
    widget.ignore_warning_list = []

    for path in paths:
        item_data = object.__new__(CustomListWidgetItemMetadata)
        item_data.path = path
        item_data.warning_toggled = False
        item_data.alternative = None
        item_data.errors = ""
        item_data.warnings = ""
        item_data.errors_warnings = ""

        item = CustomListWidgetItem()
        item.setData(Qt.ItemDataRole.UserRole, item_data, avoid_emit=True)
        widget.addItem(item)

    return widget


class TestTagEditDialog:
    """Test suite for the TagEditDialog dialog."""

    @pytest.fixture
    def dialog(self, qtbot: Any) -> TagEditDialog:
        """
        Create a TagEditDialog instance for testing.

        :param qtbot: Pytest-Qt bot for widget testing.
        :return: A mock TagEditDialog instance for testing.
        """
        with patch(
            "app.views.mods_panel.auxdb_get_all_tags",
            return_value={"a", "aa", "b", "bb", "c", "cc"},
        ):
            dialog = TagEditDialog(
                title="Test Dialog",
                settings=MagicMock(spec=Settings),
                existing_selected_tags={"a", "aa", "b", "bb"},
            )
            qtbot.addWidget(dialog)
            assert dialog.tags_list.count() == 6
            assert len(dialog.tags_list.selectedItems()) == 4
            return dialog

    @staticmethod
    def _get_tags(widget: QListWidget) -> list[QListWidgetItem]:
        """
        Get tags from the widget as a list to iterate over.

        :return: A list of tag items.
        """
        return [widget.item(i) for i in range(widget.count())]

    def test_insert_new_tag(self, dialog: TagEditDialog) -> None:
        """
        Test inserting a new tag.

        :param dialog: The TagEditDialog instance to test.
        """
        dialog.tags_text_input.setText("dd,")

        # jscpd:ignore-start
        found_items = dialog.tags_list.findItems("dd", Qt.MatchFlag.MatchExactly)
        assert len(found_items) == 1
        item = found_items[0]
        assert item.text() == "dd"
        assert item.isSelected() is True
        assert item.isHidden() is False

        found_items = dialog.tags_list.findItems("a", Qt.MatchFlag.MatchExactly)
        assert len(found_items) == 1
        item = found_items[0]
        assert item.text() == "a"
        assert item.isSelected() is True
        assert item.isHidden() is False

        found_items = dialog.tags_list.findItems("c", Qt.MatchFlag.MatchExactly)
        assert len(found_items) == 1
        item = found_items[0]
        assert item.text() == "c"
        assert item.isSelected() is False
        assert item.isHidden() is False
        # jscpd:ignore-end

    def test_update_existing_tag_already_selected(self, dialog: TagEditDialog) -> None:
        """
        Test updating an existing tag that is already selected.

        :param dialog: The TagEditDialog instance to test.
        """
        dialog.tags_text_input.setText("a,")

        # jscpd:ignore-start
        found_items = dialog.tags_list.findItems("a", Qt.MatchFlag.MatchExactly)
        assert len(found_items) == 1
        item = found_items[0]
        assert item.text() == "a"
        assert item.isSelected() is False
        assert item.isHidden() is False

        found_items = dialog.tags_list.findItems("aa", Qt.MatchFlag.MatchExactly)
        assert len(found_items) == 1
        item = found_items[0]
        assert item.text() == "aa"
        assert item.isSelected() is True
        assert item.isHidden() is False

        found_items = dialog.tags_list.findItems("c", Qt.MatchFlag.MatchExactly)
        assert len(found_items) == 1
        item = found_items[0]
        assert item.text() == "c"
        assert item.isSelected() is False
        assert item.isHidden() is False
        # jscpd:ignore-end

    def test_update_existing_tag_not_already_selected(
        self, dialog: TagEditDialog
    ) -> None:
        """
        Test updating an existing tag that is not already selected.

        :param dialog: The TagEditDialog instance to test.
        """
        dialog.tags_text_input.setText("cc,")

        # jscpd:ignore-start
        found_items = dialog.tags_list.findItems("cc", Qt.MatchFlag.MatchExactly)
        assert len(found_items) == 1
        item = found_items[0]
        assert item.text() == "cc"
        assert item.isSelected() is True
        assert item.isHidden() is False

        found_items = dialog.tags_list.findItems("a", Qt.MatchFlag.MatchExactly)
        assert len(found_items) == 1
        item = found_items[0]
        assert item.text() == "a"
        assert item.isSelected() is True
        assert item.isHidden() is False
        # jscpd:ignore-end

    def test_select_all_and_none(self, dialog: TagEditDialog) -> None:
        """
        Test selecting all tags and selecting none of the tags.

        :param dialog: The TagEditDialog instance to test.
        """
        dialog.select_all()
        assert all(tag.isSelected() is True for tag in self._get_tags(dialog.tags_list))

        dialog.select_none()
        assert all(
            tag.isSelected() is False for tag in self._get_tags(dialog.tags_list)
        )

    def test_filter_tags(self, dialog: TagEditDialog) -> None:
        """
        Test filtering tags based on user input.

        :param dialog: The TagEditDialog instance to test.
        """
        dialog.tags_text_input.setText("a")
        assert all(
            tag.isHidden() is ("a" not in tag.text())
            for tag in self._get_tags(dialog.tags_list)
        )

        dialog.tags_text_input.setText("aa")
        assert all(
            tag.isHidden() is ("aa" not in tag.text())
            for tag in self._get_tags(dialog.tags_list)
        )

        dialog.tags_text_input.clear()
        assert all(tag.isHidden() is False for tag in self._get_tags(dialog.tags_list))

        dialog.tags_text_input.setText("d")
        assert all(tag.isHidden() is True for tag in self._get_tags(dialog.tags_list))


@pytest.mark.parametrize(
    ("rule_name", "paths", "expected_header", "unexpected_header"),
    [
        (
            "load_before",
            ["/mods/b", "/mods/a"],
            "Should be Loaded Before:",
            "Should be Loaded After:",
        ),
        (
            "load_after",
            ["/mods/a", "/mods/b"],
            "Should be Loaded After:",
            "Should be Loaded Before:",
        ),
    ],
)
def test_load_order_warning_header_matches_rule_direction(
    qtbot: Any,
    rule_name: str,
    paths: list[str],
    expected_header: str,
    unexpected_header: str,
) -> None:
    mod_a = _make_mod("Alpha", "/mods/a", "mod.a")
    mod_b = _make_mod("Beta", "/mods/b", "mod.b")
    setattr(mod_a.about_rules, rule_name, CaseInsensitiveSet(["mod.b"]))
    widget = _make_active_mod_list(
        qtbot,
        {"/mods/a": mod_a, "/mods/b": mod_b},
        paths,
    )

    widget.recalculate_internal_errors_warnings()

    item = widget.item(paths.index("/mods/a"))
    assert item is not None
    warning = item.data(Qt.ItemDataRole.UserRole).warnings
    assert expected_header in warning
    assert "* Beta" in warning
    assert unexpected_header not in warning


def test_rows_inserted_converts_plain_dropped_item(qtbot: Any) -> None:
    """A plain QListWidgetItem inserted into the list must be replaced by a
    CustomListWidgetItem carrying the same data and flags."""
    widget = _make_active_mod_list(qtbot, {}, [])
    data = object.__new__(CustomListWidgetItemMetadata)
    data.path = "/mods/dropped"
    data.list_type = "Inactive"
    flags = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsDragEnabled
    plain = QListWidgetItem("Dropped")
    plain.setData(Qt.ItemDataRole.UserRole, data)
    plain.setFlags(flags)
    widget.addItem(plain)

    widget.handle_rows_inserted(QModelIndex(), 0, 0)

    item = widget.item(0)
    assert isinstance(item, CustomListWidgetItem)
    assert item.data(Qt.ItemDataRole.UserRole) is data
    assert item.text() == "Dropped"
    assert item.flags() == flags
    assert data.list_type == "Active"
    assert widget.paths == ["/mods/dropped"]


@pytest.mark.parametrize("action", [Qt.DropAction.MoveAction, Qt.DropAction.CopyAction])
def test_cross_list_drop_keeps_item_data(qtbot: Any, action: Qt.DropAction) -> None:
    """Mods dropped onto the other list must keep their metadata and order
    and be tracked there; a copy must not share metadata with the source."""
    paths = ["/mods/a", "/mods/b"]
    source = _make_active_mod_list(qtbot, {}, list(paths))
    source.list_type = "Inactive"
    source_data = [source.item(row).data(Qt.ItemDataRole.UserRole) for row in range(2)]
    for data in source_data:
        data.list_type = "Inactive"
    target = _make_active_mod_list(qtbot, {}, [])
    target.model().rowsInserted.connect(
        target.handle_rows_inserted, Qt.ConnectionType.QueuedConnection
    )
    target.resize(200, 200)
    target.show()

    mime = source.model().mimeData([source.model().index(row, 0) for row in range(2)])
    event = QDropEvent(
        QPointF(10, 10),
        action,
        mime,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    target.dropEvent(event)
    qtbot.waitUntil(lambda: target.paths == paths)

    for row, data in enumerate(source_data):
        item = target.item(row)
        assert isinstance(item, CustomListWidgetItem)
        dropped = item.data(Qt.ItemDataRole.UserRole)
        assert dropped.path == paths[row]
        assert dropped.list_type == "Active"
        if action == Qt.DropAction.MoveAction:
            assert dropped is data
        else:
            assert dropped is not data
            assert data.list_type == "Inactive"


class TestStartupImpactLabel:
    """The startup impact label on mod list items, driven via repolish."""

    @pytest.fixture
    def widget(self, qtbot: Any) -> ModListItemInner:
        settings = MagicMock(spec=Settings)
        settings.mod_type_filter = False
        settings.show_save_comparison_indicators = False
        settings.mod_list_updated_indicator = False
        settings.mod_list_startup_impact = True
        metadata_controller = MagicMock()
        metadata_controller.get_mod.return_value = None
        with patch("app.views.mods_panel.auxdb_get_mod_tags", return_value=[]):
            widget = ModListItemInner(
                errors_warnings="",
                errors="",
                warnings="",
                filtered=False,
                invalid=False,
                mismatch=False,
                alternative=False,
                settings=settings,
                path="/mods/test",
                mod_color=None,  # type: ignore[arg-type]
                metadata_controller=metadata_controller,
            )
        qtbot.addWidget(widget)
        return widget

    @staticmethod
    def _item(
        startup_impact_s: float | None, tooltip: str = ""
    ) -> CustomListWidgetItem:
        """Build an item whose metadata carries only what repolish reads."""
        data = object.__new__(CustomListWidgetItemMetadata)
        data.errors = ""
        data.warnings = ""
        data.mod_tags = []
        data.mod_color = None
        data.filtered = False
        data.list_type = "Active"
        data.startup_impact_s = startup_impact_s
        data.startup_impact_tooltip = tooltip
        item = CustomListWidgetItem()
        item.setData(Qt.ItemDataRole.UserRole, data)
        return item

    def test_label_shown_with_impact(self, widget: ModListItemInner) -> None:
        widget.repolish(self._item(0.42, "Startup impact: 420ms"))

        assert not widget.startup_impact_label.isHidden()
        assert widget.startup_impact_label.text() == "420ms"
        assert widget.startup_impact_label.toolTip() == "Startup impact: 420ms"
        # below the warn threshold: green
        assert "#5cb85c" in widget.startup_impact_label.styleSheet()

    def test_label_placed_after_warning_and_error_icons(
        self, widget: ModListItemInner
    ) -> None:
        layout = widget.main_item_layout
        indices = {
            item.widget(): i
            for i in range(layout.count())
            if (item := layout.itemAt(i)) is not None and item.widget() is not None
        }
        # the updated icon (when enabled) is added before these two, so being
        # after warning/error also puts the label after the updated icon
        impact_index = indices[widget.startup_impact_label]
        assert impact_index > indices[widget.warning_icon_label]
        assert impact_index > indices[widget.error_icon_label]

    def test_label_color_thresholds(self, widget: ModListItemInner) -> None:
        widget.repolish(self._item(1.5))
        assert "#f0ad4e" in widget.startup_impact_label.styleSheet()

        widget.repolish(self._item(7.2))
        assert "#d9534f" in widget.startup_impact_label.styleSheet()

    def test_label_hidden_without_impact(self, widget: ModListItemInner) -> None:
        widget.repolish(self._item(2.34))
        widget.repolish(self._item(None))

        assert widget.startup_impact_label.isHidden()
        assert widget.startup_impact_label.text() == ""

    def test_label_hidden_when_setting_disabled(self, widget: ModListItemInner) -> None:
        widget.settings.mod_list_startup_impact = False
        widget.repolish(self._item(2.34))

        assert widget.startup_impact_label.isHidden()


@pytest.mark.parametrize("soft", [True, False])
def test_version_mismatch_soft_flag_and_stub_line(qtbot: Any, soft: bool) -> None:
    mod_a = _make_mod("Alpha", "/mods/a", "mod.a")
    widget = _make_active_mod_list(qtbot, {"/mods/a": mod_a}, ["/mods/a"])
    controller: Any = widget.metadata_controller
    controller.is_version_mismatch.return_value = True
    controller.is_soft_version_mismatch.return_value = soft

    widget.recalculate_internal_errors_warnings()

    item = widget.item(0)
    assert item is not None
    data = item.data(Qt.ItemDataRole.UserRole)
    assert data.__dict__["soft_warning"] is soft
    assert "Mod and Game Version Mismatch" in data.warnings
    stub_line = "Waylith provides compatibility stubs for 1.6"
    assert (stub_line in data.warnings) is soft


def test_warning_icon_selects_grayscale_variant_for_soft_warning(qtbot: Any) -> None:
    assert ModListItemInner._warning_icon_for(True) is ModListIcons.soft_warning_icon()
    assert ModListItemInner._warning_icon_for(False) is ModListIcons.warning_icon()


@pytest.fixture
def real_warning_icons(monkeypatch: pytest.MonkeyPatch) -> None:
    """Point ModListIcons at the real warning.png and reset its cache.

    The icon path is computed from AppInfo at import time, which the test
    fixtures redirect elsewhere, so pixmaps would otherwise load as null.
    """
    theme_icon = Path(__file__).resolve().parents[2] / "themes" / "default-icons"
    monkeypatch.setattr(
        ModListIcons, "_warning_icon_path", str(theme_icon / "warning.png")
    )
    monkeypatch.setattr(ModListIcons, "_warning_icon", None)
    monkeypatch.setattr(ModListIcons, "_soft_warning_icon", None)


@pytest.mark.usefixtures("real_warning_icons")
def test_soft_warning_icon_is_grayscale_and_keeps_transparency(qtbot: Any) -> None:
    source = ModListIcons.warning_icon().pixmap(QSize(20, 20)).toImage()
    soft = ModListIcons.soft_warning_icon().pixmap(QSize(20, 20)).toImage()
    assert not source.isNull()
    assert soft.size() == source.size()
    brightest = 0
    for y in range(soft.height()):
        for x in range(soft.width()):
            soft_color = QColor.fromRgba(soft.pixel(x, y))
            source_color = QColor.fromRgba(source.pixel(x, y))
            assert soft_color.red() == soft_color.green() == soft_color.blue()
            assert soft_color.alpha() == source_color.alpha()
            brightest = max(brightest, soft_color.red())
    # The yellow fill (luma ~227) must be dimmed, not left at full brightness
    assert brightest > 0
    assert brightest <= 140


@pytest.mark.usefixtures("real_warning_icons")
def test_repolish_soft_warning_uses_dimmed_icon_and_soft_label(qtbot: Any) -> None:
    widget = _make_item_inner(qtbot, soft_warning=False)
    item = _make_item_for_repolish(
        {"errors": "", "warnings": "Mod and Game Version Mismatch", "soft": True}
    )

    widget.repolish(item)

    assert widget.main_label.objectName() == "ListItemLabelSoftWarning"
    assert (
        widget.warning_icon_label.pixmap().toImage()
        == ModListIcons.soft_warning_icon().pixmap(QSize(20, 20)).toImage()
    )
    assert (
        widget.warning_icon_label.pixmap().toImage()
        != ModListIcons.warning_icon().pixmap(QSize(20, 20)).toImage()
    )


@pytest.mark.usefixtures("real_warning_icons")
def test_repolish_soft_warning_with_errors_stays_invalid(qtbot: Any) -> None:
    widget = _make_item_inner(qtbot, soft_warning=False)
    item = _make_item_for_repolish(
        {"errors": "Missing Dependencies", "warnings": "x", "soft": True}
    )

    widget.repolish(item)

    # The name stays red because of the hard error; the warning icon is still
    # the soft one since the mismatch is the only warning on this mod.
    assert widget.main_label.objectName() == "ListItemLabelInvalid"
    assert (
        widget.warning_icon_label.pixmap().toImage()
        == ModListIcons.soft_warning_icon().pixmap(QSize(20, 20)).toImage()
    )


def _make_item_for_repolish(spec: dict[str, Any]) -> CustomListWidgetItem:
    data = object.__new__(CustomListWidgetItemMetadata)
    data.errors = spec["errors"]
    data.warnings = spec["warnings"]
    data.errors_warnings = spec["errors"] or spec["warnings"]
    data.mod_tags = []
    data.mod_color = None
    data.filtered = False
    data.path = "/mods/a"
    data.__dict__["soft_warning"] = spec["soft"]
    item = CustomListWidgetItem()
    item.setData(Qt.ItemDataRole.UserRole, data, avoid_emit=True)
    return item


def _make_item_inner(
    qtbot: Any, soft_warning: bool, errors: str = "", show_tags: bool = False
) -> ModListItemInner:
    controller: Any = MagicMock()
    controller.get_mod.return_value = None
    controller.steamdb_packageid_to_name = {}
    settings = MagicMock(spec=Settings)
    settings.mod_type_filter = False
    settings.mod_list_startup_impact = False
    settings.show_save_comparison_indicators = False
    settings.mod_list_updated_indicator = False
    settings.mod_list_updated_threshold_days = 0
    settings.external_use_this_instead_metadata_source = "None"
    settings.aux_db_path = str(AppInfo().databases_folder / "aux_metadata.db")
    # Item data carries mod_color=None when no custom color is set
    kwargs: dict[str, Any] = {
        "errors_warnings": "x",
        "errors": errors,
        "warnings": "x",
        "filtered": False,
        "invalid": False,
        "mismatch": True,
        "alternative": False,
        "settings": settings,
        "path": "/mods/a",
        "mod_color": None,
        "metadata_controller": controller,
        "soft_warning": soft_warning,
        "show_tags": show_tags,
    }
    widget = ModListItemInner(**kwargs)
    qtbot.addWidget(widget)
    return widget


PICKED = "#c0392b"
CATEGORY = "#3b82f6"


def _settings_of_a_row(**fields: Any) -> MagicMock:
    """A row's settings with the marks left as the dialog saves them:
    text colored, Both marks, the profile and the switch as given."""
    settings = MagicMock(spec=Settings)
    settings.color_background_instead_of_text_toggle = False
    settings.sorting_method = "both"
    settings.colored_symbols = False
    settings.modern_ui_classic_color_visibility = False
    settings.mod_type_filter = False
    settings.mod_list_startup_impact = False
    settings.show_save_comparison_indicators = False
    settings.mod_list_updated_indicator = False
    settings.mod_list_updated_threshold_days = 0
    settings.external_use_this_instead_metadata_source = "None"
    settings.aux_db_path = str(AppInfo().databases_folder / "aux_metadata.db")
    for name, value in fields.items():
        setattr(settings, name, value)
    return settings


def _item_with_a_picked_color() -> CustomListWidgetItem:
    """A mod whose color the user picked, after the Modern UI painted its
    row in its category's color and kept that beside the picked one."""
    item = _make_item_for_repolish({"errors": "", "warnings": "", "soft": False})
    data = item.data(Qt.ItemDataRole.UserRole)
    data.mod_color = QColor(PICKED)
    data.mod_color_hand_picked = True
    data.mod_color_plain = QColor(CATEGORY)
    data.mod_color_row = QColor(CATEGORY)
    return item


class TestTheColorOfARow:
    def test_the_classic_profile_paints_a_picked_color_whatever_the_switch_says(
        self, qtbot: Any
    ) -> None:
        """The classic lists always drew a color the user picked; the
        switch that hides it belongs to the Modern UI alone."""
        row = _make_item_inner(qtbot, soft_warning=False)
        row.settings = _settings_of_a_row(profile_format=CLASSIC_PROFILE)
        item = _item_with_a_picked_color()

        row.repolish(item)

        assert row.styleSheet() == f"color: {PICKED};"
        assert row.main_label.objectName() == "ListItemLabelCustomColor"

    def test_a_settings_object_that_names_no_profile_is_read_as_the_classic_one(
        self, qtbot: Any
    ) -> None:
        row = _make_item_inner(qtbot, soft_warning=False)
        row.settings = _settings_of_a_row()

        row.repolish(_item_with_a_picked_color())

        assert row.styleSheet() == f"color: {PICKED};"

    def test_the_modern_ui_keeps_a_picked_color_hidden_through_its_own_repolish(
        self, qtbot: Any
    ) -> None:
        """A note saved or a warning toggled repaints a row by RimSort's
        own code: the color the user picked stays hidden there too, and
        the row wears the color the Modern UI gave it."""
        row = _make_item_inner(qtbot, soft_warning=False)
        row.settings = _settings_of_a_row(profile_format=MODERN_PROFILE)
        item = _item_with_a_picked_color()

        row.repolish(item)

        assert row.styleSheet() == f"color: {CATEGORY};"
        assert PICKED not in row.styleSheet()

    def test_the_modern_ui_paints_a_picked_color_once_the_switch_is_on(
        self, qtbot: Any
    ) -> None:
        row = _make_item_inner(qtbot, soft_warning=False)
        row.settings = _settings_of_a_row(
            profile_format=MODERN_PROFILE, modern_ui_classic_color_visibility=True
        )
        item = _item_with_a_picked_color()

        row.repolish(item)
        assert row.styleSheet() == f"color: {PICKED};"

        row.handle_mod_color_change(item)

        assert row.styleSheet() == f"color: {PICKED};"

    def test_a_hidden_color_leaves_the_row_plain_before_the_modern_ui_painted_it(
        self, qtbot: Any
    ) -> None:
        """A mod in the inactive list wears no row color from the Modern
        UI: with its picked color hidden there is nothing to paint."""
        row = _make_item_inner(qtbot, soft_warning=False)
        row.settings = _settings_of_a_row(profile_format=MODERN_PROFILE)
        item = _item_with_a_picked_color()
        data = item.data(Qt.ItemDataRole.UserRole)
        data.mod_color_plain = None
        data.mod_color_row = None

        row.repolish(item)

        assert row.main_label.objectName() == "ListItemLabel"
        assert row.styleSheet() == ""

    def test_a_hidden_color_leaves_the_symbol_its_row_s_plain_color(
        self, qtbot: Any
    ) -> None:
        """Under Colored Symbols a symbol takes the mod's color; a hidden
        one leaves it the plain color of the row's gradient."""
        row = _make_item_inner(qtbot, soft_warning=False)
        row.settings = _settings_of_a_row(
            profile_format=MODERN_PROFILE, colored_symbols=True
        )
        item = _item_with_a_picked_color()
        data = item.data(Qt.ItemDataRole.UserRole)
        data.mod_symbol = "glyph:star"
        data.mod_color_row = QColor(255, 255, 255, 0)

        row.handle_mod_color_change(item)

        assert row.styleSheet() == ""
        assert row.mod_color == QColor(CATEGORY)

    def test_the_list_says_when_it_makes_a_row_s_widget(self, qtbot: Any) -> None:
        """A list makes a row's widget when the row comes into view; it
        says so, with the item, so a profile that paints rows its own way
        can paint that one."""
        path = "/mods/a"
        widget = _make_active_mod_list(
            qtbot, {path: _make_mod("Alpha", path, "mod.a")}, [path]
        )
        widget.show_tags = False
        widget.show_translation_status = False
        widget.settings = _settings_of_a_row()
        item = widget.item(0)
        assert item is not None
        data = item.data(Qt.ItemDataRole.UserRole)
        data.filtered = False
        data.invalid = False
        data.mismatch = False
        data.mod_color = None
        data.mod_tags = []
        data.mod_symbol = None
        data.list_type = "Active"
        said: list[CustomListWidgetItem] = []
        widget.widget_made.connect(said.append)

        widget.create_widget_for_item(item)

        assert said == [item]
        assert isinstance(widget.itemWidget(item), ModListItemInner)


def test_soft_warning_not_applied_when_load_order_warning_present(qtbot: Any) -> None:
    mod_a = _make_mod("Alpha", "/mods/a", "mod.a")
    mod_b = _make_mod("Beta", "/mods/b", "mod.b")
    mod_a.about_rules.load_before = CaseInsensitiveSet(["mod.b"])
    widget = _make_active_mod_list(
        qtbot, {"/mods/a": mod_a, "/mods/b": mod_b}, ["/mods/b", "/mods/a"]
    )
    controller: Any = widget.metadata_controller
    controller.is_version_mismatch.return_value = True
    controller.is_soft_version_mismatch.return_value = True

    widget.recalculate_internal_errors_warnings()

    item = widget.item(1)
    assert item is not None
    data = item.data(Qt.ItemDataRole.UserRole)
    assert "Should be Loaded Before:" in data.warnings
    assert data.__dict__["soft_warning"] is False


def test_soft_warning_label_uses_soft_object_name(qtbot: Any) -> None:
    soft = _make_item_inner(qtbot, soft_warning=True)
    assert soft.main_label.objectName() == "ListItemLabelSoftWarning"

    hard = _make_item_inner(qtbot, soft_warning=False)
    assert hard.main_label.objectName() == "ListItemLabelInvalid"

    with_errors = _make_item_inner(qtbot, soft_warning=True, errors="missing dep")
    assert with_errors.main_label.objectName() == "ListItemLabelInvalid"


def test_tags_label_not_separate_window(
    qtbot: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Regression test for #2651: the tags label should not be visible as its own window."""
    monkeypatch.setattr(
        "app.views.mods_panel.auxdb_get_mod_tags", lambda *_args, **_kwargs: ["qol"]
    )
    floated_after_update: list[bool] = []
    real_update_tags_label = ModListItemInner.update_tags_label

    def update_then_check_label(
        self: ModListItemInner, tags: list[str] | None = None
    ) -> None:
        real_update_tags_label(self, tags)
        label = self.mod_tags_label
        floated_after_update.append(label.isWindow() and not label.isHidden())

    monkeypatch.setattr(ModListItemInner, "update_tags_label", update_then_check_label)

    widget = _make_item_inner(qtbot, soft_warning=False, show_tags=True)

    assert floated_after_update, "update_tags_label() never ran during construction"
    assert not any(floated_after_update)
    assert not widget.mod_tags_label.isHidden()


def _make_duplicate_mod_list(qtbot: Any, tmp_path: Path) -> ModListWidget:
    """Two copies of one mod, wired up the way ModsPanel does it."""
    paths = ["/mods/a", "/mods/b"]
    mods = {path: _make_mod("Alpha", path, "mod.a") for path in paths}
    widget = _make_active_mod_list(qtbot, mods, paths)
    controller: Any = widget.metadata_controller
    controller.is_version_mismatch.return_value = True
    controller.get_mod.side_effect = mods.get
    settings: Any = widget.settings
    settings.aux_db_path = tmp_path / "aux_metadata.db"
    widget.recalculate_warnings_signal.connect(
        widget.recalculate_internal_errors_warnings
    )
    widget.recalculate_internal_errors_warnings()
    return widget


def _paths_without_warnings(widget: ModListWidget) -> set[str]:
    rows = (widget.item(row) for row in range(widget.count()))
    data = (item.data(Qt.ItemDataRole.UserRole) for item in rows)
    return {entry.path for entry in data if not entry.warnings}


@pytest.mark.parametrize("toggles", ["aa", "abba", "baab", "baba"])
def test_toggle_warning_on_duplicates_changes_only_that_copy(
    qtbot: Any, tmp_path: Path, toggles: str
) -> None:
    widget = _make_duplicate_mod_list(qtbot, tmp_path)
    hidden: set[str] = set()

    for copy in toggles:
        widget.toggle_warning("mod.a", f"/mods/{copy}")
        hidden ^= {f"/mods/{copy}"}
        assert _paths_without_warnings(widget) == hidden


def test_toggle_warning_menu_follows_the_selected_duplicates(
    qtbot: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    widget = _make_duplicate_mod_list(qtbot, tmp_path)
    widget.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
    deletion_menu = QMenu()
    deletion_menu.delete_actions = []  # type: ignore[attr-defined]
    widget.deletion_sub_menu = deletion_menu  # type: ignore[assignment]
    widget.settings.text_editor_location = ""
    widget.settings.current_instance = "Default"
    widget.settings.instances = {"Default": MagicMock(local_folder="")}
    checked: list[bool] = []

    # Qt's menu call cannot be stood in for on the class, so the list uses a silent stand-in
    class _PickToggle(QMenu):
        def exec(self, *args: Any, **kwargs: Any) -> QAction:
            action = next(
                a for a in self.actions() if a.text().startswith("Toggle warning")
            )
            checked.append(action.isChecked())
            return action

    monkeypatch.setattr("app.views.mods_panel.QMenu", _PickToggle)

    def right_click(*rows: int) -> bool:
        widget.clearSelection()
        for row in rows:
            widget.item(row).setSelected(True)
        monkeypatch.setattr(widget, "itemAt", lambda *_: widget.item(rows[0]))
        event = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, QPoint(), QPoint())
        widget.eventFilter(widget, event)
        return checked[-1]

    widget.toggle_warning("mod.a", "/mods/a")
    assert right_click(0) is True
    assert _paths_without_warnings(widget) == set()

    widget.toggle_warning("mod.a", "/mods/b")
    assert right_click(0, 1) is False
    assert _paths_without_warnings(widget) == {"/mods/a", "/mods/b"}
    assert right_click(0, 1) is True
    assert _paths_without_warnings(widget) == set()


def _data_of(widget: ModListWidget, row: int) -> CustomListWidgetItemMetadata:
    item = widget.item(row)
    assert item is not None
    return item.data(Qt.ItemDataRole.UserRole)


def test_ignoring_one_issue_hides_that_issue_alone(qtbot: Any, tmp_path: Path) -> None:
    """A mod's version mismatch may be ignored on its own: its warning
    goes, the toggle of all its issues stays off, the other copy is left
    as it was, and the choice is kept in the aux database."""
    widget = _make_duplicate_mod_list(qtbot, tmp_path)
    assert _paths_without_warnings(widget) == set()
    assert _data_of(widget, 0).issues == {"version"}

    widget.ignore_issue("/mods/a", "version", True)

    first, second = _data_of(widget, 0), _data_of(widget, 1)
    assert _paths_without_warnings(widget) == {"/mods/a"}
    # The issue is still the mod's, only ignored, so it can be taken back
    assert first.issues == {"version"}
    assert first.ignored_issues == {"version"}
    assert first.warning_toggled is False
    assert "mod.a" not in widget.ignore_warning_list
    assert not getattr(second, "ignored_issues", None)
    assert auxdb_get_ignored_issues(widget.settings, "/mods/a") == {"version"}

    widget.ignore_issue("/mods/a", "version", False)

    assert _paths_without_warnings(widget) == set()
    assert auxdb_get_ignored_issues(widget.settings, "/mods/a") == set()


def test_each_issue_of_a_mod_is_ignored_on_its_own(qtbot: Any, tmp_path: Path) -> None:
    paths = ["/mods/first", "/mods/second"]
    mods = {
        paths[0]: AboutXmlMod(
            name="First",
            _mod_path=Path(paths[0]),
            package_id=CaseInsensitiveStr("mod.first"),
            about_rules=BaseRules(
                dependencies={CaseInsensitiveStr("mod.missing"): DependencyMod()},
                load_after=CaseInsensitiveSet(["mod.second"]),
            ),
        ),
        paths[1]: _make_mod("Second", paths[1], "mod.second"),
    }
    widget = _make_active_mod_list(qtbot, mods, paths)
    controller: Any = widget.metadata_controller
    controller.get_mod.side_effect = mods.get
    settings: Any = widget.settings
    settings.aux_db_path = tmp_path / "aux_metadata.db"
    widget.recalculate_warnings_signal.connect(
        widget.recalculate_internal_errors_warnings
    )
    widget.recalculate_internal_errors_warnings()
    first = _data_of(widget, 0)

    assert first.issues == {"dependencies", "load_order"}
    assert first.errors and first.warnings

    widget.ignore_issue(paths[0], "dependencies", True)

    assert first.issues == {"dependencies", "load_order"}
    assert first.errors == ""
    assert first.warnings

    widget.ignore_issue(paths[0], "load_order", True)

    assert first.issues == {"dependencies", "load_order"}
    assert first.errors == ""
    assert first.warnings == ""
    assert first.errors_warnings == ""
    assert first.warning_toggled is False
    assert _data_of(widget, 1).errors_warnings == ""


def test_resetting_every_toggle_forgets_the_issues_ignored_one_by_one(
    qtbot: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The menu bar's reset of all warning toggles takes the issues
    ignored one by one with them, on the row and in the database."""
    widget = _make_duplicate_mod_list(qtbot, tmp_path)
    widget.ignore_issue("/mods/a", "version", True)
    controller = cast(Any, ModsPanelController.__new__(ModsPanelController))
    controller.mods_panel = SimpleNamespace(
        active_mods_list=widget,
        inactive_mods_list=_make_active_mod_list(qtbot, {}, []),
    )
    controller.settings = widget.settings
    answer = MagicMock()
    answer.return_value.exec_is_positive.return_value = True
    monkeypatch.setattr(reset_module, "BinaryChoiceDialog", answer)
    monkeypatch.setattr(
        reset_module.MetadataController,
        "instance",
        staticmethod(lambda: widget.metadata_controller),
    )

    controller._on_menu_bar_reset_warnings_triggered()

    assert not getattr(_data_of(widget, 0), "ignored_issues", None)
    assert auxdb_get_ignored_issues(widget.settings, "/mods/a") == set()
