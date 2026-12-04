"""Tests for the Modern UI profile's colors.

The Modern UI takes its colors from the theme the rest of RimSort is
showing, so it has to follow every bundled theme and a light or dark
system palette alike. These tests read each theme's own colors from its
stylesheet and check the profile against them, then check what is
actually rendered.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtCore import QCoreApplication, QPoint, QRect, Qt
from PySide6.QtGui import QColor, QImage, QPalette
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QLabel,
    QLineEdit,
    QListWidget,
    QScrollArea,
    QSplitter,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)
from pytestqt.qtbot import QtBot

from app.views.modern import modern_theme
from app.views.modern.modern_main_content import ModernMainContent, ModernShell
from app.views.modern.modern_mod_info_panel import _separator_style
from app.views.modern.modern_mods_table import (
    _CHECK_WIDTH,
    COL_CHECK,
    COL_NAME,
    CenteredIconDelegate,
    CheckDelegate,
    ModernModsTree,
    ModernNameDelegate,
    muted_category_color,
)
from app.views.modern.modern_theme import (
    FALLBACK,
    ModernPalette,
    contrast,
    current_palette,
    forget_palette,
    mix,
    probe_palette,
    readable_on,
)
from tests.views.conftest import BUNDLED_THEMES, ring_of, theme_qss

REPO = Path(__file__).resolve().parents[2]
MODERN_SOURCES = sorted((REPO / "app" / "views" / "modern").glob("*.*"))

# The two inks cross at a contrast of 4:1, so the clearer one always has at least that
MIN_INK_CONTRAST = 4.0

# Colors that belong to category data rather than to the chrome
CATEGORY_COLORS = {"#5e6f88", "#93a4bd"}


def _luminance(color: QColor) -> float:
    return modern_theme._luminance(color)


def _theme_color(qss: str, selector: str, property_name: str) -> QColor:
    """A color the theme's stylesheet sets on a selector."""
    rule = re.search(r"(?m)^" + re.escape(selector) + r"\s*\{([^}]*)\}", qss)
    assert rule is not None, f"no rule for {selector}"
    value = re.search(property_name + r"\s*:\s*([^;]+);", rule.group(1))
    assert value is not None, f"{selector} sets no {property_name}"
    return QColor(value.group(1).strip())


def _dark_system_palette() -> QPalette:
    palette = QPalette()
    window = QColor("#1b1d21")
    text = QColor("#e4e5e8")
    for role, color in (
        (QPalette.ColorRole.Window, window),
        (QPalette.ColorRole.Button, window),
        (QPalette.ColorRole.WindowText, text),
        (QPalette.ColorRole.ButtonText, text),
        (QPalette.ColorRole.Base, QColor("#26282e")),
        (QPalette.ColorRole.Text, text),
        (QPalette.ColorRole.Highlight, QColor("#3d6fd1")),
        (QPalette.ColorRole.Mid, QColor("#55585f")),
    ):
        palette.setColor(role, color)
    return palette


def _light_system_palette() -> QPalette:
    palette = QPalette()
    text = QColor("#000000")
    for role, color in (
        (QPalette.ColorRole.Window, QColor("#f0f0f0")),
        (QPalette.ColorRole.Button, QColor("#f0f0f0")),
        (QPalette.ColorRole.WindowText, text),
        (QPalette.ColorRole.ButtonText, text),
        (QPalette.ColorRole.Base, QColor("#ffffff")),
        (QPalette.ColorRole.Text, text),
        (QPalette.ColorRole.Highlight, QColor("#2c4053")),
        (QPalette.ColorRole.Mid, QColor("#a0a0a0")),
    ):
        palette.setColor(role, color)
    return palette


def test_the_bundled_themes_were_found() -> None:
    assert "RimPy" in BUNDLED_THEMES
    assert len(BUNDLED_THEMES) >= 5


@pytest.mark.parametrize("theme", BUNDLED_THEMES)
def test_palette_takes_the_theme_s_own_colors(use_theme: Any, theme: str) -> None:
    use_theme(theme)
    qss = theme_qss(theme)

    palette = probe_palette()

    assert palette.window == _theme_color(qss, "QMainWindow", "background-color")
    assert palette.surface == _theme_color(qss, "QListWidget", "background-color")
    assert palette.surface_text == _theme_color(qss, "QLineEdit", "color")
    assert palette.text == _theme_color(qss, "QLabel", "color")
    assert palette.border == _theme_color(qss, "QLineEdit", "border-color")
    assert palette.selection == _theme_color(
        qss, "QListWidget::item:selected:!active", "background"
    )
    assert palette.selection_active == _theme_color(
        qss, "QListWidget::item:selected:active", "background"
    )


@pytest.mark.parametrize("theme", BUNDLED_THEMES)
def test_every_bundled_theme_reads_as_dark(use_theme: Any, theme: str) -> None:
    use_theme(theme)

    assert probe_palette().is_dark


def test_palette_follows_a_light_system_palette(use_theme: Any) -> None:
    light = _light_system_palette()
    use_theme(None, light)

    palette = probe_palette()

    assert not palette.is_dark
    assert palette.window == light.color(QPalette.ColorRole.Window)
    assert palette.surface == light.color(QPalette.ColorRole.Base)
    assert palette.surface_text == light.color(QPalette.ColorRole.Text)
    assert palette.text == light.color(QPalette.ColorRole.WindowText)
    assert palette.border == light.color(QPalette.ColorRole.Mid)
    assert palette.selection == light.color(QPalette.ColorRole.Highlight)
    assert palette.selection_active == light.color(QPalette.ColorRole.Highlight)


def test_palette_follows_whatever_palette_the_system_sets(use_theme: Any) -> None:
    """The palette is read, not assumed: a mid-gray system palette with a
    warm highlight comes through as itself."""
    system = QPalette()
    text = QColor("#f2e9de")
    for role, color in (
        (QPalette.ColorRole.Window, QColor("#595959")),
        (QPalette.ColorRole.Button, QColor("#595959")),
        (QPalette.ColorRole.WindowText, text),
        (QPalette.ColorRole.ButtonText, text),
        (QPalette.ColorRole.Base, QColor("#4a4a4a")),
        (QPalette.ColorRole.Text, text),
        (QPalette.ColorRole.Highlight, QColor("#c96a3b")),
        (QPalette.ColorRole.Mid, QColor("#8a8a8a")),
    ):
        system.setColor(role, color)
    use_theme(None, system)

    palette = probe_palette()

    assert palette.window == QColor("#595959")
    assert palette.surface == QColor("#4a4a4a")
    assert palette.text == text
    assert palette.selection == QColor("#c96a3b")
    assert palette.selection_active == QColor("#c96a3b")
    # Mid gray is dark by luminance, so cards step toward the light
    assert palette.is_dark
    assert palette.panel == mix(QColor("#595959"), text, 0.06)


def test_palette_follows_a_dark_system_palette(use_theme: Any) -> None:
    dark = _dark_system_palette()
    use_theme(None, dark)

    palette = probe_palette()

    assert palette.is_dark
    assert palette.window == dark.color(QPalette.ColorRole.Window)
    assert palette.surface == dark.color(QPalette.ColorRole.Base)
    assert palette.text == dark.color(QPalette.ColorRole.WindowText)
    assert palette.border == dark.color(QPalette.ColorRole.Mid)
    assert palette.selection == dark.color(QPalette.ColorRole.Highlight)
    assert palette.selection_active == dark.color(QPalette.ColorRole.Highlight)


def test_light_palette_steps_the_other_way_from_a_dark_one(use_theme: Any) -> None:
    use_theme(None, _light_system_palette())
    light = probe_palette()
    use_theme(None, _dark_system_palette())
    dark = probe_palette()

    # A card stands off its panel toward the light on a dark theme
    assert _luminance(dark.card) > _luminance(dark.panel) > _luminance(dark.window)
    # A card stands off its panel toward the surface on a light one
    assert _luminance(light.panel) > _luminance(light.window)
    assert light.card == light.surface
    # Stripes step off the surface, and hover stays visible, in both themes
    assert _luminance(dark.stripe) > _luminance(dark.surface)
    assert _luminance(light.stripe) < _luminance(light.surface)
    assert contrast(dark.hover, dark.surface) > 1.2
    assert contrast(light.hover, light.surface) > 1.2


@pytest.mark.parametrize("theme", BUNDLED_THEMES)
def test_text_stays_readable_in_every_theme(use_theme: Any, theme: str) -> None:
    use_theme(theme)
    palette = probe_palette()

    assert contrast(palette.surface_text, palette.surface) >= 4.5
    assert contrast(palette.text, palette.window) >= 4.5
    assert contrast(palette.text, palette.panel) >= 4.5
    assert contrast(palette.text, palette.card) >= 4.5
    assert contrast(palette.muted, palette.surface) >= 3.0
    assert contrast(palette.muted, palette.panel) >= 3.0
    assert contrast(palette.on_selection, palette.selection) >= MIN_INK_CONTRAST
    assert (
        contrast(palette.on_selection_active, palette.selection_active)
        >= MIN_INK_CONTRAST
    )
    assert contrast(palette.border, palette.panel) >= 1.2
    assert contrast(palette.border, palette.surface) >= 1.2


@pytest.mark.parametrize("palette", ["light", "dark"])
def test_text_stays_readable_on_a_system_palette(use_theme: Any, palette: str) -> None:
    if palette == "dark":
        use_theme(None, _dark_system_palette())
    else:
        use_theme(None, _light_system_palette())
    probed = probe_palette()

    assert contrast(probed.surface_text, probed.surface) >= 4.5
    assert contrast(probed.text, probed.panel) >= 4.5
    assert contrast(probed.muted, probed.surface) >= 3.0
    assert contrast(probed.on_selection, probed.selection) >= MIN_INK_CONTRAST
    assert contrast(probed.border, probed.panel) >= 1.2


def test_stylesheet_is_filled_from_the_palette(use_theme: Any) -> None:
    use_theme(None)
    palette = probe_palette()

    stylesheet = palette.stylesheet()

    assert "$" not in stylesheet
    for value in palette.tokens().values():
        assert value in stylesheet


@pytest.mark.parametrize("theme", BUNDLED_THEMES)
def test_stylesheet_carries_the_theme_s_colors(use_theme: Any, theme: str) -> None:
    use_theme(theme)
    palette = probe_palette()

    stylesheet = palette.stylesheet()

    window = _theme_color(theme_qss(theme), "QMainWindow", "background-color")
    assert window.name() in stylesheet
    assert palette.selection.name() in stylesheet
    assert palette.selection_active.name() in stylesheet


def test_stylesheet_template_is_shipped_beside_the_module() -> None:
    template = modern_theme._TEMPLATE_PATH.read_text(encoding="utf-8")

    # Every token the template names is one the palette fills in
    named = set(re.findall(r"\$([a-z_]+)", template))
    assert named == set(FALLBACK.tokens())
    assert "$" not in FALLBACK.stylesheet()


def test_no_chrome_color_is_hardcoded_outside_the_theme_module() -> None:
    """Only modern_theme.py may hold fixed chrome colors (its navy
    fallback and its two inks); everywhere else the only literal colors
    left belong to category data."""
    allowed_in_module = {
        color.name()
        for color in (
            FALLBACK.window,
            FALLBACK.surface,
            FALLBACK.surface_text,
            FALLBACK.text,
            FALLBACK.border,
            FALLBACK.selection,
            FALLBACK.selection_active,
            modern_theme._INK_LIGHT,
            modern_theme._INK_DARK,
        )
    }
    for path in MODERN_SOURCES:
        if path.suffix not in {".py", ".qss"}:
            continue
        literals = {
            color.lower()
            for color in re.findall(
                r"#[0-9a-fA-F]{6}\b", path.read_text(encoding="utf-8")
            )
        }
        allowed = (
            allowed_in_module if path.name == "modern_theme.py" else CATEGORY_COLORS
        )
        assert literals <= allowed, f"{path.name}: {sorted(literals - allowed)}"


def test_palette_is_probed_once_per_theme(
    use_theme: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    use_theme(None)
    calls: list[int] = []
    real_probe = modern_theme.probe_palette

    def counting_probe() -> ModernPalette:
        calls.append(1)
        return real_probe()

    monkeypatch.setattr(modern_theme, "probe_palette", counting_probe)
    forget_palette()

    assert current_palette() is current_palette()
    assert len(calls) == 1
    forget_palette()
    current_palette()
    assert len(calls) == 2


def test_fallback_without_an_application(
    monkeypatch: pytest.MonkeyPatch, qapp: QApplication | QCoreApplication
) -> None:
    monkeypatch.setattr(QApplication, "instance", staticmethod(lambda: None))

    assert probe_palette() is FALLBACK
    assert FALLBACK.is_dark
    assert "$" not in FALLBACK.stylesheet()


def test_border_falls_back_when_nothing_is_rendered(qtbot: QtBot) -> None:
    line_edit = QLineEdit()
    qtbot.addWidget(line_edit)
    line_edit.setStyleSheet("background: transparent; border: none;")

    assert modern_theme._border_color(line_edit) is None


def test_fallbacks_when_nothing_is_rendered(
    use_theme: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A theme that paints neither a frame nor a selected row still
    yields a usable palette."""
    use_theme("RimPy")
    instance = QApplication.instance()
    assert isinstance(instance, QApplication)
    monkeypatch.setattr(modern_theme, "_border_color", lambda _edit: None)
    monkeypatch.setattr(modern_theme, "_selection_color", lambda _list, active: None)

    palette = probe_palette()

    assert contrast(palette.border, palette.surface) >= 1.2
    highlight = instance.palette().color(QPalette.ColorRole.Highlight)
    assert palette.selection == highlight
    assert palette.selection_active == highlight


def test_an_unfocused_selection_that_disappears_takes_the_focused_color(
    use_theme: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Some native styles fade a selected row in an unfocused window
    until it is barely a step off the surface."""
    use_theme(None)
    surface = probe_palette().surface
    faded = mix(surface, QColor("#ffffff"), 0.02)
    focused = QColor("#2c4053")

    def style_reading(_list: QListWidget, active: bool) -> QColor:
        return focused if active else faded

    monkeypatch.setattr(modern_theme, "_selection_color", style_reading)

    palette = probe_palette()

    assert palette.selection == focused
    assert palette.selection_active == focused


def test_an_unfocused_selection_that_stays_visible_is_kept(
    use_theme: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    use_theme("RimPy")
    surface = probe_palette().surface
    faded = mix(surface, QColor("#ffffff"), 0.20)
    focused = QColor("#2c4053")

    def style_reading(_list: QListWidget, active: bool) -> QColor:
        return focused if active else faded

    monkeypatch.setattr(modern_theme, "_selection_color", style_reading)

    palette = probe_palette()

    assert palette.selection == faded
    assert palette.selection_active == focused


class TestInkAndMixing:
    @pytest.mark.parametrize(
        ("background", "light_ink"),
        [
            ("#000000", True),
            ("#19232d", True),
            ("#1d4ed8", True),
            ("#3b82f6", False),
            ("#22c55e", False),
            ("#f59e0b", False),
            ("#ffffff", False),
            ("#efefef", False),
        ],
    )
    def test_ink_is_the_clearer_of_the_two(
        self, background: str, light_ink: bool
    ) -> None:
        ink = readable_on(QColor(background))

        assert (ink == modern_theme._INK_LIGHT) is light_ink
        assert contrast(ink, QColor(background)) >= MIN_INK_CONTRAST

    @pytest.mark.parametrize(
        "category", ["#3b82f6", "#22c55e", "#f59e0b", "#e11d48", "#facc15", "#000000"]
    )
    def test_muted_category_blocks_get_readable_ink(self, category: str) -> None:
        block = muted_category_color(QColor(category))

        assert contrast(readable_on(block), block) >= MIN_INK_CONTRAST

    def test_mix(self) -> None:
        assert mix(QColor("#000000"), QColor("#ffffff"), 0.0) == QColor("#000000")
        assert mix(QColor("#000000"), QColor("#ffffff"), 1.0) == QColor("#ffffff")
        assert mix(QColor("#000000"), QColor("#ffffff"), 0.5) == QColor("#808080")
        assert mix(QColor("#102030"), QColor("#102030"), 0.25) == QColor("#102030")

    def test_contrast(self) -> None:
        assert contrast(QColor("#000000"), QColor("#ffffff")) == pytest.approx(
            21, abs=0.1
        )
        assert contrast(QColor("#123456"), QColor("#123456")) == 1.0


def _build_shell(
    settings: Any,
) -> tuple[ModernShell, QTreeWidget, QTreeWidgetItem, QFrame]:
    """A Modern shell holding the real tree with its delegates and one
    selected row."""
    shell = ModernShell()
    layout = QVBoxLayout(shell)
    splitter = QSplitter(Qt.Orientation.Horizontal)
    left = QFrame()
    left.setObjectName("ModernLeftPanel")
    left.setLayout(QVBoxLayout())
    center = QFrame()
    center.setObjectName("ModernCenterPanel")
    center_layout = QVBoxLayout(center)
    center_layout.setContentsMargins(12, 12, 12, 12)
    tree = ModernModsTree(settings)
    tree.setColumnCount(3)
    tree.setHeaderLabels(["", "Name", "Default"])
    # The tree's delegates as the table sets them: the checkbox column's among them
    tree.setItemDelegateForColumn(COL_CHECK, CheckDelegate(tree))
    tree.setItemDelegateForColumn(COL_NAME, ModernNameDelegate(tree, settings=settings))
    tree.setItemDelegateForColumn(2, CenteredIconDelegate(tree))
    group = QTreeWidgetItem()
    group.setFlags(Qt.ItemFlag.ItemIsEnabled)
    group.setText(COL_NAME, "Harmony")
    group.setData(COL_NAME, Qt.ItemDataRole.UserRole, "group")
    group.setData(COL_NAME, Qt.ItemDataRole.UserRole + 1, "Harmony")
    group.setData(COL_NAME, Qt.ItemDataRole.UserRole + 4, QColor("#3b82f6"))
    tree.addTopLevelItem(group)
    for name in ("Music Engine", "RocketMan"):
        row = QTreeWidgetItem(group)
        row.setFlags(
            Qt.ItemFlag.ItemIsEnabled
            | Qt.ItemFlag.ItemIsUserCheckable
            | Qt.ItemFlag.ItemIsSelectable
        )
        row.setCheckState(COL_CHECK, Qt.CheckState.Checked)
        row.setText(COL_NAME, name)
    tree.expandAll()
    tree.clearSelection()
    top = tree.topLevelItem(0)
    assert top is not None
    selected = top.child(1)
    assert selected is not None
    selected.setSelected(True)
    center_layout.addWidget(tree)
    active_list = QListWidget()
    active_list.addItem("Music Engine")
    right = QFrame()
    right.setObjectName("ModernRightPanel")
    right_layout = QVBoxLayout()
    right.setLayout(right_layout)
    right_layout.addWidget(active_list)
    splitter.addWidget(left)
    splitter.addWidget(center)
    splitter.addWidget(right)
    layout.addWidget(splitter)
    return shell, tree, selected, center


def _solid_style() -> Any:
    return type("Settings", (), {"modern_ui_category_style": "solid"})()


def _settle(qtbot: QtBot) -> None:
    for _ in range(4):
        qtbot.wait(10)


def _grabbed(widget: QWidget) -> QImage:
    return widget.grab().toImage()


def _pixel(image: QImage, x: int, y: int) -> QColor:
    """A color at a widget's own (logical) point of a grabbed image.

    A grabbed image has one pixel per device pixel, so it is larger
    than the widget on a scaled screen.
    """
    ratio = image.devicePixelRatio() or 1.0
    return image.pixelColor(round(x * ratio), round(y * ratio))


def _pixels_in(
    image: QImage, left: int, top: int, right: int, bottom: int
) -> list[QColor]:
    """Every device pixel inside a widget's own (logical) rectangle of a
    grabbed image.

    Thin strokes can be a single device pixel tall, so a region is read
    pixel by pixel rather than at whole logical points.
    """
    ratio = image.devicePixelRatio() or 1.0
    return [
        image.pixelColor(x, y)
        for x in range(round(left * ratio), round(right * ratio))
        for y in range(round(top * ratio), round(bottom * ratio))
    ]


# The looks the painted shell is read under: every bundled theme, and a system palette either way
_LOOKS: list[tuple[str | None, str | None]] = [
    *((theme, None) for theme in BUNDLED_THEMES),
    (None, "light"),
    (None, "dark"),
]


class TestRenderedShell:
    @pytest.mark.parametrize(
        "theme, system",
        _LOOKS,
        ids=[theme or f"system-{system}" for theme, system in _LOOKS],
    )
    def test_the_shell_paints_with_the_palette(
        self,
        use_theme: Any,
        qtbot: QtBot,
        theme: str | None,
        system: str | None,
    ) -> None:
        """The Modern UI takes its colors from the theme in force: the
        shell paints with the palette the theme reads as, under every
        bundled theme and under a system palette either way."""
        # No theme is a system palette of the test's own, not whatever the machine is set to
        systems = {"light": _light_system_palette(), "dark": _dark_system_palette()}
        use_theme(theme, None if theme is not None else systems[str(system)])
        shell, tree, selected, center = _build_shell(_solid_style())
        qtbot.addWidget(shell)
        shell.resize(1000, 480)
        shell.show()
        shell.apply_theme()
        _settle(qtbot)
        palette = current_palette()

        # The shell's own ground, in its margin clear of the splitter
        shell_image = _grabbed(shell)
        assert _pixel(shell_image, 2, 2) == palette.window
        # The panel's own surface, inside its border and clear of the tree
        panel_image = _grabbed(center)
        assert _pixel(panel_image, 3, center.height() // 2) == palette.panel
        # The tree's background where no row is drawn
        tree_image = _grabbed(tree.viewport())
        assert _pixel(tree_image, 2, tree.viewport().height() - 3) == palette.surface
        # The selected row, sampled at the end of the Name column where no text is drawn
        row_rect = tree.visualItemRect(selected)
        clear_of_text = (
            tree.columnViewportPosition(COL_NAME) + tree.columnWidth(COL_NAME) - 10
        )
        selected_pixel = _pixel(tree_image, clear_of_text, row_rect.center().y())
        assert selected_pixel in (palette.selection, palette.selection_active)
        shell.close()

    def test_a_dark_system_palette_paints_dark(
        self, use_theme: Any, qtbot: QtBot
    ) -> None:
        use_theme(None, _dark_system_palette())
        shell, _tree, _selected, center = _build_shell(_solid_style())
        qtbot.addWidget(shell)
        shell.resize(1000, 480)
        shell.show()
        shell.apply_theme()
        _settle(qtbot)
        palette = current_palette()

        panel_image = _grabbed(center)
        assert _pixel(panel_image, 3, center.height() // 2) == palette.panel
        assert _luminance(palette.panel) < 0.2
        shell.close()

    def test_a_light_palette_paints_light(self, use_theme: Any, qtbot: QtBot) -> None:
        use_theme(None, _light_system_palette())
        shell, tree, _selected, center = _build_shell(_solid_style())
        qtbot.addWidget(shell)
        shell.resize(1000, 480)
        shell.show()
        shell.apply_theme()
        _settle(qtbot)

        panel_image = _grabbed(center)
        panel = _pixel(panel_image, 3, center.height() // 2)
        tree_image = _grabbed(tree.viewport())
        surface = _pixel(tree_image, 2, tree.viewport().height() - 3)
        assert _luminance(panel) > 0.8
        assert _luminance(surface) > 0.8
        shell.close()

    def test_switching_the_theme_restyles_the_live_shell(
        self, use_theme: Any, qtbot: QtBot
    ) -> None:
        use_theme(None)
        shell, _tree, _selected, _center = _build_shell(_solid_style())
        qtbot.addWidget(shell)
        shell.show()
        shell.apply_theme()
        light_stylesheet = shell.styleSheet()
        assert current_palette().window.name() in light_stylesheet
        changed: list[int] = []
        shell.theme_changed.connect(lambda: changed.append(1))

        use_theme("RimPy")
        _settle(qtbot)

        # No rebuild and no restart: the style change alone refilled it
        assert shell.styleSheet() != light_stylesheet
        rimpy_window = _theme_color(
            theme_qss("RimPy"), "QMainWindow", "background-color"
        ).name()
        assert rimpy_window in shell.styleSheet()
        assert changed, "the panels were not told about the new theme"
        # Adopting the new stylesheet settles instead of looping
        before = len(changed)
        shell.apply_theme()
        assert rimpy_window in shell.styleSheet()
        assert len(changed) == before + 1
        shell.close()

    def test_info_panel_separators_follow_the_theme(self, use_theme: Any) -> None:
        use_theme("RimPy")
        rimpy_border = _theme_color(
            theme_qss("RimPy"), "QLineEdit", "border-color"
        ).name()
        assert rimpy_border in _separator_style()

        use_theme(None)
        instance = QApplication.instance()
        assert isinstance(instance, QApplication)
        system_mid = instance.palette().color(QPalette.ColorRole.Mid).name()
        assert system_mid in _separator_style()

    def test_placeholder_dashes_take_the_theme_s_muted_color(
        self, use_theme: Any, qtbot: QtBot
    ) -> None:
        use_theme(None, _dark_system_palette())
        tree = QTreeWidget()
        tree.setHeaderHidden(True)
        tree.setColumnCount(1)
        tree.setItemDelegate(CenteredIconDelegate(tree))
        item = QTreeWidgetItem()
        item.setFlags(Qt.ItemFlag.ItemIsEnabled)
        tree.addTopLevelItem(item)
        qtbot.addWidget(tree)
        tree.resize(200, 80)
        tree.show()
        _settle(qtbot)
        palette = current_palette()

        image = _grabbed(tree.viewport())
        rect = tree.visualItemRect(item)
        corner = _pixel(image, rect.left() + 1, rect.top() + 1).name()
        row_pixels = _pixels_in(
            image, rect.left(), rect.top(), rect.right(), rect.bottom()
        )
        background = QColor(corner)
        muted = palette.muted
        span = _distance(background, muted)
        # The dashes are muted ink on the row's background; a thin stroke is antialiased part-way
        assert min(_distance(pixel, muted) for pixel in row_pixels) < span * 0.35
        assert any(_distance(pixel, background) > span * 0.65 for pixel in row_pixels)

    def test_divider_ink_reads_on_its_block(self, use_theme: Any, qtbot: QtBot) -> None:
        use_theme(None, _light_system_palette())
        shell, tree, _selected, _center = _build_shell(_solid_style())
        qtbot.addWidget(shell)
        shell.resize(800, 300)
        shell.show()
        shell.apply_theme()
        _settle(qtbot)

        group = tree.topLevelItem(0)
        assert group is not None
        color = group.data(COL_NAME, Qt.ItemDataRole.UserRole + 4)
        assert isinstance(color, QColor)
        block = muted_category_color(color)
        ink = readable_on(block)
        rect = tree.visualItemRect(group)
        image = _grabbed(tree.viewport())
        found = _pixels_in(
            image, 2, rect.top() + 1, tree.viewport().width() - 2, rect.bottom()
        )
        # The overlay paints the block, and the ink on it
        assert any(_close(pixel, block) for pixel in found)
        assert min(_distance(pixel, ink) for pixel in found) < (
            _distance(block, ink) * 0.35
        )
        shell.close()


def _distance(first: QColor, second: QColor) -> float:
    """Euclidean distance between two colors in RGB."""
    return (
        (first.red() - second.red()) ** 2
        + (first.green() - second.green()) ** 2
        + (first.blue() - second.blue()) ** 2
    ) ** 0.5


def _close(first: QColor, second: QColor, tolerance: int = 3) -> bool:
    return all(
        abs(getattr(first, channel)() - getattr(second, channel)()) <= tolerance
        for channel in ("red", "green", "blue")
    )


def test_header_labels_keep_their_styles_in_a_light_theme(
    use_theme: Any, qtbot: QtBot
) -> None:
    use_theme(None)
    header = QLabel("All Mods")
    header.setObjectName("ModernPanelHeader")
    chip = QLabel("3 active of 9")
    chip.setObjectName("ModernPanelSublabel")
    shell = ModernShell()
    qtbot.addWidget(shell)
    layout = QVBoxLayout(shell)
    for widget in (header, chip):
        layout.addWidget(widget)
    shell.show()
    shell.apply_theme()
    _settle(qtbot)
    palette = current_palette()

    assert header.palette().color(QPalette.ColorRole.WindowText) == palette.text
    assert chip.palette().color(QPalette.ColorRole.WindowText) == palette.muted
    shell.close()


def _ink_bounds_in(image: QImage, background: QColor) -> tuple[int, int, int, int]:
    """The left, top, right and bottom of the pixels of `image` that
    differ from `background`, in the image's own device pixels. The
    field's border and its right half, where a clear button stands, are
    left out."""
    ratio = image.devicePixelRatio() or 1.0
    edge = 2 * round(ratio)
    points = [
        (x, y)
        for x in range(edge, image.width() // 2)
        for y in range(edge, image.height() - edge)
        if _distance(image.pixelColor(x, y), background) > 40
    ]
    assert points, "nothing was drawn"
    return (
        round(min(x for x, _ in points) / ratio),
        round(min(y for _, y in points) / ratio),
        round(max(x for x, _ in points) / ratio),
        round(max(y for _, y in points) / ratio),
    )


class TestTheTreeControls:
    @pytest.mark.parametrize(
        ("theme", "system"),
        [
            (None, _light_system_palette),
            (None, _dark_system_palette),
            ("RimPy", None),
        ],
        ids=["light-system", "dark-system", "theme"],
    )
    def test_the_tree_s_checkboxes_wear_a_clear_outline(
        self,
        use_theme: Any,
        qtbot: QtBot,
        theme: str | None,
        system: Callable[[], QPalette] | None,
    ) -> None:
        """A row's checkbox keeps the box and the mark the theme and the
        platform give it, and an outline is drawn round it in the clearest
        ink the surface allows. On a dark theme the platform's own outline
        is the row's color, and the box all but vanished."""
        use_theme(theme, system() if system is not None else None)
        shell, tree, _selected, _center = _build_shell(_solid_style())
        qtbot.addWidget(shell)
        shell.resize(800, 300)
        shell.show()
        shell.apply_theme()
        _settle(qtbot)

        # Every selector the Modern stylesheet holds, comments left out
        stylesheet = shell.styleSheet()
        selectors = [
            block.split("{", 1)[0].strip()
            for block in stylesheet.split("}")
            if "{" in block
        ]
        # A stylesheet rule for the indicator takes the platform's mark away with its border
        assert not [selector for selector in selectors if "::indicator" in selector]
        surface = current_palette().surface
        ink = readable_on(surface)
        group = tree.topLevelItem(0)
        assert group is not None
        for index in (0, 1):
            row = group.child(index)
            assert row is not None
            tree.viewport().grab()
            rect = tree.visualItemRect(row)
            image = tree.viewport().grab().toImage()
            ratio = image.devicePixelRatio() or 1.0
            area = QRect(
                round(rect.left() * ratio),
                round(rect.top() * ratio),
                round(_CHECK_WIDTH * ratio),
                round(rect.height() * ratio),
            )
            ring = ring_of(image, area, ink)
            assert ring is not None, f"row {index} draws no outline in {ink.name()}"
            assert ring.width() == ring.height()
            if index == 0:
                # The platform's mark stays inside the outline of a checked row
                inside = [
                    image.pixelColor(x, y)
                    for y in range(ring.top() + 1, ring.bottom())
                    for x in range(ring.left() + 1, ring.right())
                ]
                assert any(color != surface and color != ink for color in inside)
        shell.close()

    def test_the_search_box_text_starts_in_from_its_border_and_stands_in_its_middle(
        self, use_theme: Any, qtbot: QtBot
    ) -> None:
        """A theme's line edit gives its text the platform's margin, a few
        pixels in and set by the border: the Modern search box pads its
        text and centers it in the field."""
        use_theme("RimPy")
        shell = ModernShell()
        qtbot.addWidget(shell)
        layout = QVBoxLayout(shell)
        search = QLineEdit("Mm")
        search.setObjectName("ModernSearchBox")
        search.setClearButtonEnabled(True)
        search.setFixedHeight(28)
        layout.addWidget(search)
        shell.resize(320, 60)
        shell.show()
        shell.apply_theme()
        _settle(qtbot)

        image = _grabbed(search)
        background = _pixel(image, search.width() // 2, 3)
        left, top, _right, bottom = _ink_bounds_in(image, background)

        assert left >= 7
        assert abs((top + bottom) / 2 - search.height() / 2) <= 2
        shell.close()

    def test_the_active_list_s_search_text_starts_in_and_stands_in_its_field(
        self,
        use_theme: Any,
        qtbot: QtBot,
        modern_content_factory: Callable[..., ModernMainContent],
    ) -> None:
        """The active list keeps the classic panel's search box, which a
        theme leaves only as tall as one line of text, its text against
        the left border and its descenders on the bottom one: in the
        Modern shell it takes the table's search box measures."""
        use_theme("RimPy")
        content = modern_content_factory()
        # The main window mounts the shell separately from the content
        shell = content.main_layout_frame
        qtbot.addWidget(shell)
        shell.resize(1400, 800)
        shell.show()
        _settle(qtbot)
        search = content.mods_panel.active_mods_search
        search.setText("Search by")
        _settle(qtbot)

        image = _grabbed(search)
        background = _pixel(image, search.width() // 2, 2)
        left, _top, _right, bottom = _ink_bounds_in(image, background)

        assert search.height() == content.mods_table.search_box.height()
        assert left >= 7
        # The descenders keep clear of the bottom border
        assert search.height() - 1 - bottom >= 4


class TestTheScrollbars:
    """RimSort's themes give a horizontal scrollbar no height, its lists
    never scrolling sideways, and leave a vertical bar ten pixels wide
    with forty pixels of its length given to arrow lines. The Modern
    panels scroll both ways, so the Modern stylesheet gives their
    scrollbars their room and a handle that shows"""

    @pytest.mark.parametrize("theme", BUNDLED_THEMES)
    def test_a_horizontal_scrollbar_has_its_room_in_the_modern_panels(
        self, qtbot: QtBot, use_theme: Any, theme: str
    ) -> None:
        use_theme(theme)
        shell = ModernShell()
        qtbot.addWidget(shell)
        tree = QTreeWidget()
        tree.setColumnCount(3)
        tree.setHeaderLabels(["a", "b", "c"])
        tree.header().setStretchLastSection(False)
        for column in range(3):
            tree.header().resizeSection(column, 240)
        QVBoxLayout(shell).addWidget(tree)
        shell.apply_theme()
        shell.resize(420, 240)
        shell.show()

        bar = tree.horizontalScrollBar()
        qtbot.waitUntil(lambda: bar.isVisible())
        assert bar.height() >= 10

    @pytest.mark.parametrize("theme", BUNDLED_THEMES)
    def test_a_vertical_scrollbar_has_its_room_and_its_whole_length_in_the_modern_panels(
        self, qtbot: QtBot, use_theme: Any, theme: str
    ) -> None:
        use_theme(theme)
        shell = ModernShell()
        qtbot.addWidget(shell)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content.setMinimumHeight(1200)
        scroll.setWidget(content)
        QVBoxLayout(shell).addWidget(scroll)
        shell.apply_theme()
        shell.ensurePolished()
        shell.resize(240, 300)
        shell.show()

        bar = scroll.verticalScrollBar()
        qtbot.waitUntil(lambda: bar.isVisible() and bar.maximum() > 0)
        # The bar takes its styled extent in the pass after its first layout
        qtbot.waitUntil(lambda: bar.width() >= 12)
        assert bar.width() == 12
        image = _grabbed(shell)
        corner = bar.mapTo(shell, QPoint(0, 0))
        middle = corner.x() + bar.width() // 2
        muted = current_palette().muted
        # A quarter of the way down the content, the handle begins at the bar's top edge
        assert _pixel(image, middle, corner.y() + 2) == muted
        assert _pixel(image, middle, corner.y() + bar.height() - 3) != muted


class TestTheOrderPill:
    """A mod's place in the active order stands at its row's end in a pill,
    the count chip's own shape: the card for its ground, a border, and
    round corners."""

    def test_the_place_is_drawn_in_a_pill(self, qtbot: QtBot, use_theme: Any) -> None:
        use_theme("Modern")
        shell = ModernShell()
        qtbot.addWidget(shell)
        label = QLabel("12")
        label.setObjectName("listItemOrder")
        QVBoxLayout(shell).addWidget(label)
        shell.apply_theme()
        shell.resize(160, 60)
        shell.show()
        _settle(qtbot)
        palette = current_palette()

        image = _grabbed(shell)
        corner = label.mapTo(shell, QPoint(0, 0))
        middle = corner.y() + label.height() // 2
        # The pill's edge at its left, and the shell's ground outside its rounded corner
        assert _pixel(image, corner.x(), middle) == palette.border
        assert _pixel(image, corner.x(), corner.y()) == palette.window
