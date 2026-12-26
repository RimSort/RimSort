"""Tests for the colors of the badges RimSort adds to Steam pages. They
follow the color vision deficiency in effect; the page around them is
Steam's own."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from PySide6.QtGui import QColor

from app.utils import color_vision
from app.utils.color_vision import NO_CORRECTION, correct_color
from app.utils.steam.steambrowser.browser import (
    build_web_channel_script,
    with_shown_badges,
)

SCRIPT = Path(__file__).resolve().parents[3] / "setup_web_channel_script.js"
BADGES = ("#4CAF50", "#FFA500", "#2196F3")
TRITANOPIA = "tritanopia"


@pytest.fixture(autouse=True)
def _no_correction_afterwards() -> Iterator[None]:
    yield
    color_vision.set_current(NO_CORRECTION)


def _corrected() -> list[str]:
    """The three badge colors as a viewer with tritanopia is shown them."""
    return [correct_color(QColor(stored), TRITANOPIA).name() for stored in BADGES]


class TestWithShownBadges:
    def test_without_a_correction_the_script_is_the_same_text(self) -> None:
        script = "badge.style.backgroundColor = '#4CAF50'; link.style.color = 'white';"

        assert with_shown_badges(script) == script

    def test_the_three_badge_colors_are_shown_corrected(self) -> None:
        color_vision.set_current(TRITANOPIA)
        first, second, third = _corrected()

        shown = with_shown_badges("a = '#4CAF50'; b = '#FFA500'; c = '#2196F3';")

        assert shown == f"a = '{first}'; b = '{second}'; c = '{third}';"

    def test_a_color_that_is_no_badge_s_stands_as_it_was(self) -> None:
        color_vision.set_current(TRITANOPIA)
        script = "x = '#123456'; y = 'white'; z = 'rgb(76, 175, 80)';"

        assert with_shown_badges(script) == script


class TestTheInjectedScript:
    def _built(self) -> str:
        return build_web_channel_script(
            installed_mods=["111"],
            added_mods=[],
            page_mode="browse",
            script_path=SCRIPT,
        )

    def test_without_a_correction_it_still_holds_its_badge_colors(self) -> None:
        built = self._built()

        for stored in BADGES:
            assert stored in built

    def test_the_badge_colors_follow_the_correction_and_nothing_else_moves(
        self,
    ) -> None:
        plain = self._built()

        color_vision.set_current(TRITANOPIA)
        shown = self._built()

        for stored, corrected in zip(BADGES, _corrected()):
            assert corrected in shown
            assert stored not in shown
            shown = shown.replace(corrected, stored)
        # With the three colors put back, the script is the one built
        # without a correction
        assert shown == plain
