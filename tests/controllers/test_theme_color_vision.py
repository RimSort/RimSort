"""Tests for the theme as the color vision correction shows it.

Every theme passes through one gate, and the application palette covers
what a theme's stylesheet leaves unstyled; both are tested here against
the real bundled themes.
"""

from __future__ import annotations

import gc
import weakref
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication, QProxyStyle, QStyleFactory, QWidget

from app.controllers.theme_controller import ThemeController
from app.utils import color_vision
from app.utils.app_info import AppInfo
from app.utils.color_vision import (
    NO_CORRECTION,
    correct_palette,
    correct_stylesheet,
)

RESOURCES = Path(__file__).resolve().parents[2]
DEUTANOPIA = "deuteranopia"
RIMPY = RESOURCES / "themes" / "RimPy" / "style.qss"


@pytest.fixture(autouse=True)
def _themes_beside_the_source_and_the_app_as_it_was(
    qapp: QApplication, monkeypatch: pytest.MonkeyPatch
) -> Iterator[None]:
    monkeypatch.setattr(AppInfo(), "_theme_data_folder", RESOURCES / "themes")
    color_vision.set_current(NO_CORRECTION)
    stylesheet = qapp.styleSheet()
    style = qapp.style().objectName()
    palette = QPalette(qapp.palette())
    yield
    color_vision.set_current(NO_CORRECTION)
    qapp.setStyleSheet(stylesheet)
    qapp.setStyle(style)
    qapp.setPalette(palette)


@pytest.fixture()
def controller(qapp: QApplication) -> ThemeController:
    return ThemeController()


def _colors(palette: QPalette) -> list[QColor]:
    return [
        palette.color(group, role)
        for group in color_vision._COLOR_GROUPS
        for role in color_vision._COLOR_ROLES
    ]


def _written(controller: ThemeController, theme: str) -> str:
    """The theme's stylesheet as its file writes it, with no correction."""
    stylesheet = controller.load_theme(theme)
    assert stylesheet is not None
    return stylesheet


def _applied_palette(qapp: QApplication, window: QColor) -> QPalette:
    """The palette in force with its window set to a color of its own,
    applied as the application palette."""
    palette = QPalette(qapp.palette())
    palette.setColor(QPalette.ColorRole.Window, window)
    qapp.setPalette(palette)
    return palette


def _apply_with(controller: ThemeController, deficiency: str) -> None:
    """Apply the RimPy theme with `deficiency` in effect."""
    color_vision.set_current(deficiency)
    controller.apply_selected_theme(True, "RimPy")


class StyleFillingInFromThePaletteInForce(QProxyStyle):
    """A style whose standard palette is an empty one, which Qt fills from
    the palette in force; the macOS style builds its palette this way."""

    def standardPalette(self) -> QPalette:
        return QPalette()


class TestTheThemeGate:
    def test_without_a_deficiency_the_theme_is_shown_as_written(
        self, controller: ThemeController, qapp: QApplication
    ) -> None:
        stylesheet = _written(controller, "RimPy")

        controller.apply_selected_theme(True, "RimPy")

        assert stylesheet.endswith(RIMPY.read_text(encoding="utf-8"))
        assert qapp.styleSheet() == stylesheet

    def test_with_a_deficiency_the_theme_is_shown_with_its_colors_corrected(
        self, controller: ThemeController, qapp: QApplication
    ) -> None:
        written = _written(controller, "RimPy")
        color_vision.set_current(DEUTANOPIA)

        controller.apply_selected_theme(True, "RimPy")

        assert qapp.styleSheet() == correct_stylesheet(written, DEUTANOPIA)
        assert qapp.styleSheet() != written

    @pytest.mark.parametrize("theme", ["Modern", "Nature", "RimPy", "SunSet", "Wood"])
    def test_every_bundled_theme_corrects_and_still_applies(
        self, controller: ThemeController, qapp: QApplication, theme: str
    ) -> None:
        written = _written(controller, theme)
        color_vision.set_current("tritanopia")

        controller.apply_selected_theme(True, theme)

        assert qapp.styleSheet() == correct_stylesheet(written, "tritanopia")


class TestThePalette:
    def test_without_a_deficiency_the_palette_is_left_alone(
        self, controller: ThemeController, qapp: QApplication
    ) -> None:
        before = _colors(qapp.palette())

        controller.apply_selected_theme(True, "RimPy")

        assert _colors(qapp.palette()) == before

    def test_the_palette_is_always_corrected_from_the_one_before_any_correction(
        self, controller: ThemeController, qapp: QApplication
    ) -> None:
        base = _applied_palette(qapp, QColor(255, 0, 0))

        _apply_with(controller, DEUTANOPIA)
        assert _colors(qapp.palette()) == _colors(correct_palette(base, DEUTANOPIA))

        _apply_with(controller, "protanopia")
        assert _colors(qapp.palette()) == _colors(correct_palette(base, "protanopia"))

        _apply_with(controller, NO_CORRECTION)

        assert _colors(qapp.palette()) == _colors(base)

    def test_a_correction_started_again_works_from_the_palette_in_force_then(
        self, controller: ThemeController, qapp: QApplication
    ) -> None:
        _apply_with(controller, DEUTANOPIA)
        _apply_with(controller, NO_CORRECTION)
        later = _applied_palette(qapp, QColor(0, 0, 255))

        _apply_with(controller, "tritanopia")

        assert _colors(qapp.palette()) == _colors(correct_palette(later, "tritanopia"))

    def test_a_correction_shown_with_no_palette_kept_takes_the_one_in_force_as_its_base(
        self, controller: ThemeController, qapp: QApplication
    ) -> None:
        """The deficiency can be switched on between the palette being
        kept and the corrected one being shown, in the two steps of a
        theme apply. The palette in force is the base then."""
        in_force = _applied_palette(qapp, QColor(255, 0, 0))
        color_vision.set_current(DEUTANOPIA)

        controller._show_palette()

        assert _colors(qapp.palette()) == _colors(correct_palette(in_force, DEUTANOPIA))

    def test_a_style_filling_in_from_the_palette_in_force_shows_no_corrected_color_afterwards(
        self, controller: ThemeController, qapp: QApplication
    ) -> None:
        """The system theme leaves colors for the style to fill from the
        palette in force, and that palette is the corrected one when the
        correction is switched off. None of it may stay, and the palette
        follows the system afterwards where it did before."""
        style = qapp.style().objectName()
        qapp.setStyle(StyleFillingInFromThePaletteInForce("Fusion"))
        try:
            base = _applied_palette(qapp, QColor(255, 0, 0))

            _apply_with(controller, DEUTANOPIA)
            _apply_with(controller, "protanopia")
            _apply_with(controller, NO_CORRECTION)

            assert _colors(qapp.palette()) == _colors(base)
            assert qapp.palette().resolveMask() == base.resolveMask()
        finally:
            qapp.setStyle(style)

    def test_switching_a_correction_off_leaves_the_palette_as_if_none_was_shown(
        self, controller: ThemeController, qapp: QApplication
    ) -> None:
        """Qt fits a palette to the style in effect, so the palette after
        themes are switched off differs from the one before on some
        systems. The palette shown then is the one the application would
        hold had no correction ever been shown."""
        base = QPalette(qapp.palette())
        base.setColor(QPalette.ColorRole.Window, QColor(255, 0, 0))
        theme = _written(controller, "RimPy")

        def start_from(style: str) -> None:
            qapp.setStyleSheet("")
            qapp.setStyle(style)
            qapp.setPalette(base)

        styles = QStyleFactory.keys()
        for style in styles:
            start_from(style)
            qapp.setStyleSheet(theme)
            qapp.setStyleSheet("")
            qapp.setStyle("Fusion")
            never = _colors(qapp.palette())

            start_from(style)
            color_vision.set_current(DEUTANOPIA)
            controller.apply_selected_theme(True, "RimPy")
            color_vision.set_current(NO_CORRECTION)
            controller.apply_selected_theme(False, "RimPy")

            assert _colors(qapp.palette()) == never, style
            assert qapp.styleSheet() == "", style


class TestTheSwitch:
    def test_a_widget_left_to_the_collector_is_taken_before_qt_walks(
        self,
        controller: ThemeController,
        qapp: QApplication,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Qt walks a copy of every widget when the style changes, and
        Python still runs inside that walk; a widget left to the cycle
        collector is taken before the walk starts, never inside it."""
        # A plain widget carrying an attribute, so that it sits in a reference cycle
        orphan = cast(Any, QWidget())
        orphan.back = SimpleNamespace(widget=orphan)
        orphan_ref = weakref.ref(orphan)
        del orphan
        automatic = gc.isenabled()
        gc.disable()
        taken_before_the_switch: list[bool] = []
        set_style = qapp.setStyle

        def counting_set_style(*args: Any, **kwargs: Any) -> None:
            taken_before_the_switch.append(orphan_ref() is None)
            set_style(*args, **kwargs)

        try:
            monkeypatch.setattr(qapp, "setStyle", counting_set_style)

            controller.apply_selected_theme(False, "")

            assert taken_before_the_switch == [True]
            assert orphan_ref() is None
        finally:
            if automatic:
                gc.enable()
