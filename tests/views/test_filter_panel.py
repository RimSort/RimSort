"""Tests for the filter panel components: TagChip, FilterPanel, FilterButton."""

from __future__ import annotations

from itertools import pairwise
from typing import Any

import pytest
from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
from PySide6.QtGui import QColor, QEnterEvent, QPalette
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from app.models.filter_state import FilterState
from app.views.filter_panel import FilterButton, FilterPanel, TagChip
from app.views.modern.modern_theme import contrast
from tests.views.conftest import BUNDLED_THEMES

# ---------------------------------------------------------------------------
# TagChip Tests
# ---------------------------------------------------------------------------


class TestTagChip:
    """Tests for the TagChip clickable tag widget."""

    @pytest.fixture
    def chip(self, qtbot: Any) -> TagChip:
        """Create a basic TagChip for testing."""
        c = TagChip("Favorites")
        qtbot.addWidget(c)
        return c

    @pytest.fixture
    def no_tags_chip(self, qtbot: Any) -> TagChip:
        """Create a 'no tags' TagChip for testing."""
        c = TagChip("No tags", is_no_tags=True)
        qtbot.addWidget(c)
        return c

    def test_initial_state_inactive(self, chip: TagChip) -> None:
        """TagChip starts inactive by default."""
        assert chip.active is False
        assert chip.tag_name == "Favorites"
        assert chip.is_no_tags is False

    def test_click_toggles_active(self, chip: TagChip) -> None:
        """Clicking a chip toggles it to active."""
        chip.mousePressEvent(None)  # type: ignore[arg-type]
        assert chip.active is True

    def test_click_again_deactivates(self, chip: TagChip) -> None:
        """Clicking an active chip deactivates it."""
        chip.mousePressEvent(None)  # type: ignore[arg-type]
        assert chip.active is True
        chip.mousePressEvent(None)  # type: ignore[arg-type]
        assert chip.active is False

    def test_set_active_programmatic(self, chip: TagChip) -> None:
        """set_active() changes state without requiring a click."""
        chip.set_active(True)
        assert chip.active is True
        chip.set_active(False)
        assert chip.active is False

    def test_no_tags_chip_is_italic(self, no_tags_chip: TagChip) -> None:
        """The 'no tags' chip uses italic text."""
        assert no_tags_chip.is_no_tags is True
        assert no_tags_chip._label.font().italic() is True

    def test_label_shows_cross_when_active(self, chip: TagChip) -> None:
        """Active chip label includes a dismiss cross mark."""
        chip.set_active(True)
        assert "✕" in chip._label.text()  # ✕

    def test_label_no_cross_when_inactive(self, chip: TagChip) -> None:
        """Inactive chip label has no cross mark."""
        chip.set_active(False)
        assert "✕" not in chip._label.text()
        assert chip._label.text() == "Favorites"

    def test_toggled_signal_emitted(self, chip: TagChip, qtbot: Any) -> None:
        """The toggled signal is emitted when the chip is clicked."""
        with qtbot.waitSignal(chip.toggled, timeout=1000):
            chip.mousePressEvent(None)  # type: ignore[arg-type]

    def test_dynamic_property_active(self, chip: TagChip) -> None:
        """The 'active' dynamic property is updated on state change."""
        assert chip.property("active") is False
        chip.set_active(True)
        assert chip.property("active") is True
        chip.set_active(False)
        assert chip.property("active") is False


# ---------------------------------------------------------------------------
# FilterPanel Tests
# ---------------------------------------------------------------------------


class TestFilterPanel:
    """Tests for the FilterPanel popup widget."""

    @pytest.fixture
    def panel(self, qtbot: Any) -> FilterPanel:
        """Create a FilterPanel for testing."""
        p = FilterPanel()
        qtbot.addWidget(p)
        return p

    def test_initial_state_no_filters(self, panel: FilterPanel) -> None:
        """Panel starts with default filter state (no active filters)."""
        state = panel.filter_state
        assert state.sources == FilterState.ALL_SOURCES
        assert state.mod_type == "all"
        assert state.tags == set()
        assert state.tag_match_mode == "or"
        assert state.include_no_tags is False
        assert state.has_active_filters() is False

    def test_the_two_groups_stand_in_step(self, qtbot: Any, panel: FilterPanel) -> None:
        """Shown, the Mod Source and Mod Type groups share one heading
        line and one row rhythm, though one has more rows than the other"""
        panel.resize(420, 420)
        panel.show()
        qtbot.waitUntil(panel.isVisible)
        QApplication.processEvents()

        headers = {label.text(): label for label in panel.findChildren(QLabel)}
        sources = list(panel._source_checkboxes.values())
        types = list(panel._type_radios.values())
        gaps = [
            [later.y() - earlier.y() for earlier, later in pairwise(rows)]
            for rows in (sources, types)
        ]

        assert abs(headers["Mod Type"].y() - headers["Mod Source"].y()) <= 1
        assert abs(types[0].y() - sources[0].y()) <= 1
        for column in gaps:
            assert max(column) - min(column) <= 1
        # Neither column is spread to the other's height: the two rhythms stay within a few pixels
        assert abs(sum(gaps[0]) / len(gaps[0]) - sum(gaps[1]) / len(gaps[1])) <= 5

    def test_source_checkbox_unchecked_updates_state(self, panel: FilterPanel) -> None:
        """Unchecking a source checkbox excludes it from the filter state."""
        panel._source_checkboxes["workshop"].setChecked(False)
        state = panel.filter_state
        assert "workshop" not in state.sources
        assert state.has_active_filters() is True

    def test_type_radio_updates_state(self, panel: FilterPanel) -> None:
        """Selecting a non-default type radio updates the filter state."""
        panel._type_radios["csharp"].setChecked(True)
        state = panel.filter_state
        assert state.mod_type == "csharp"

    def test_tag_chip_updates_state(self, panel: FilterPanel) -> None:
        """Activating a tag chip adds it to the filter state tags."""
        panel.set_available_tags(["Favorites", "QoL"])
        panel._tag_chips["Favorites"].set_active(True)
        state = panel.filter_state
        assert "Favorites" in state.tags

    def test_tag_match_mode_updates_state(self, panel: FilterPanel) -> None:
        """Selecting All changes tag matching to AND mode."""
        panel._tag_match_mode_radios["and"].setChecked(True)
        state = panel.filter_state
        assert state.tag_match_mode == "and"

    def test_no_tags_chip(self, panel: FilterPanel) -> None:
        """Activating the 'no tags' chip sets include_no_tags."""
        panel._no_tags_chip.set_active(True)
        state = panel.filter_state
        assert state.include_no_tags is True

    def test_clear_resets_all(self, panel: FilterPanel) -> None:
        """clear() resets all filters to default state."""
        # Engage some filters first
        panel._source_checkboxes["local"].setChecked(False)
        panel._type_radios["xml"].setChecked(True)
        panel.set_available_tags(["QoL"])
        panel._tag_chips["QoL"].set_active(True)
        panel._no_tags_chip.set_active(True)

        # Reset
        panel.clear()

        state = panel.filter_state
        assert state.sources == FilterState.ALL_SOURCES
        assert state.mod_type == "all"
        assert state.tags == set()
        assert state.tag_match_mode == "or"
        assert state.include_no_tags is False

    def test_filters_changed_signal_emitted(
        self, panel: FilterPanel, qtbot: Any
    ) -> None:
        """filters_changed signal is emitted when a source checkbox changes."""
        with qtbot.waitSignal(panel.filters_changed, timeout=1000):
            panel._source_checkboxes["workshop"].setChecked(False)

    def test_set_available_tags_creates_chips(self, panel: FilterPanel) -> None:
        """set_available_tags creates tag chips for each provided tag."""
        panel.set_available_tags(["Favorites", "Cosmetic", "QoL"])
        assert "Favorites" in panel._tag_chips
        assert "Cosmetic" in panel._tag_chips
        assert "QoL" in panel._tag_chips
        # "no tags" chip is always present
        assert "__no_tags__" in panel._tag_chips

    def test_set_available_tags_replaces_old_chips(self, panel: FilterPanel) -> None:
        """Calling set_available_tags again replaces previous user tag chips."""
        panel.set_available_tags(["Alpha", "Beta"])
        assert "Alpha" in panel._tag_chips
        assert "Beta" in panel._tag_chips

        panel.set_available_tags(["Gamma"])
        assert "Gamma" in panel._tag_chips
        assert "Alpha" not in panel._tag_chips
        assert "Beta" not in panel._tag_chips
        # "no tags" chip survives
        assert "__no_tags__" in panel._tag_chips

    def test_select_all_tags(self, panel: FilterPanel) -> None:
        """'Select All' activates all tag chips including 'no tags'."""
        panel.set_available_tags(["Favorites", "QoL"])
        panel._on_select_all_tags(None)  # type: ignore[arg-type]

        for chip in panel._tag_chips.values():
            assert chip.active is True

    def test_select_none_tags(self, panel: FilterPanel) -> None:
        """'None' deactivates all tag chips."""
        panel.set_available_tags(["Favorites", "QoL"])
        # Activate all first
        for chip in panel._tag_chips.values():
            chip.set_active(True)

        panel._on_select_none_tags(None)  # type: ignore[arg-type]

        for chip in panel._tag_chips.values():
            assert chip.active is False

    def test_clear_emits_filters_changed(self, panel: FilterPanel, qtbot: Any) -> None:
        """clear() emits the filters_changed signal."""
        with qtbot.waitSignal(panel.filters_changed, timeout=1000):
            panel.clear()

    def test_type_radio_mutual_exclusion(self, panel: FilterPanel) -> None:
        """Only one type radio can be selected at a time."""
        panel._type_radios["csharp"].setChecked(True)
        assert panel._type_radios["all"].isChecked() is False
        assert panel._type_radios["xml"].isChecked() is False

        panel._type_radios["xml"].setChecked(True)
        assert panel._type_radios["csharp"].isChecked() is False


# ---------------------------------------------------------------------------
# FilterButton Tests
# ---------------------------------------------------------------------------


class TestFilterButton:
    """Tests for the FilterButton toolbar button with badge."""

    @pytest.fixture
    def button(self, qtbot: Any) -> FilterButton:
        """Create a FilterButton for testing."""
        btn = FilterButton()
        qtbot.addWidget(btn)
        return btn

    def test_initial_badge_hidden(self, button: FilterButton) -> None:
        """Badge is hidden when no filters are active."""
        assert button._badge_label.isHidden() is True

    def test_badge_shows_count(self, button: FilterButton) -> None:
        """Badge shows the number of active filter categories."""
        # Uncheck a source to activate the sources category
        button.filter_panel._source_checkboxes["workshop"].setChecked(False)
        assert button._badge_label.isHidden() is False
        assert button._badge_label.text() == "1"

    def test_badge_hides_when_cleared(self, button: FilterButton) -> None:
        """Badge hides when all filters are cleared."""
        button.filter_panel._source_checkboxes["workshop"].setChecked(False)
        assert button._badge_label.isHidden() is False

        button.filter_panel.clear()
        assert button._badge_label.isHidden() is True

    def test_badge_counts_categories_not_items(self, button: FilterButton) -> None:
        """Badge counts active categories, not individual filter items."""
        # Activate two sources category changes
        button.filter_panel._source_checkboxes["workshop"].setChecked(False)
        button.filter_panel._source_checkboxes["local"].setChecked(False)
        # Both are source changes, so still only 1 category
        assert button._badge_label.text() == "1"

        # Now also change the type — adds a second category
        button.filter_panel._type_radios["csharp"].setChecked(True)
        assert button._badge_label.text() == "2"

    def test_clicking_shows_panel(self, button: FilterButton, qtbot: Any) -> None:
        """Clicking the button shows the filter panel."""
        button.show()
        button.resize(32, 32)
        qtbot.addWidget(button.filter_panel)

        # Use _show_panel directly to avoid popup grab issues in tests
        button._show_panel()
        assert button.filter_panel.isVisible() is True
        button.filter_panel.hide()

    def test_filter_panel_attribute(self, button: FilterButton) -> None:
        """FilterButton exposes its filter panel as an attribute."""
        assert isinstance(button.filter_panel, FilterPanel)


class TestLinkLabels:
    """The Select All, None and Clear All labels act as links, and say so
    under the mouse."""

    @pytest.fixture
    def panel(self, qtbot: Any) -> FilterPanel:
        popup = FilterPanel()
        qtbot.addWidget(popup)
        return popup

    def test_a_link_is_underlined_while_the_mouse_rests_on_it(
        self, panel: FilterPanel
    ) -> None:
        label = panel._select_all_label
        assert "underline" not in label.styleSheet()
        assert label.cursor().shape() == Qt.CursorShape.PointingHandCursor

        point = QPointF(2, 2)
        QApplication.sendEvent(
            label, QEnterEvent(point, point, QPointF(label.mapToGlobal(QPoint(2, 2))))
        )
        assert "underline" in label.styleSheet()

        QApplication.sendEvent(label, QEvent(QEvent.Type.Leave))
        assert "underline" not in label.styleSheet()

    def test_a_press_on_a_link_still_runs_it(self, panel: FilterPanel) -> None:
        panel.set_available_tags(["Favorites"])
        assert not panel._tag_chips["Favorites"].active

        QTest.mouseClick(panel._select_all_label, Qt.MouseButton.LeftButton)
        assert panel._tag_chips["Favorites"].active

        QTest.mouseClick(panel._select_none_label, Qt.MouseButton.LeftButton)
        assert not panel._tag_chips["Favorites"].active


class TestTheLinksRead:
    """The Select All, None and Clear All links stand out from the popup in
    every theme: the palette's link color where it reads on the popup's
    background, and the theme's own label color where the link color would
    sink into it. Every bundled theme paints the popup dark, and pure blue
    on dark navy is blue on blue."""

    @pytest.mark.parametrize("theme", [*BUNDLED_THEMES, None])
    def test_each_link_stands_out_from_the_popup(
        self, qtbot: Any, use_theme: Any, theme: str | None
    ) -> None:
        use_theme(theme)
        popup = FilterPanel()
        qtbot.addWidget(popup)
        popup.show()
        popup.ensurePolished()

        background = popup.palette().color(QPalette.ColorRole.Window)
        link = popup.palette().color(QPalette.ColorRole.Link)
        plain = QLabel("x", popup)
        plain.ensurePolished()
        theme_ink = plain.palette().color(QPalette.ColorRole.WindowText)
        expected = link if contrast(link, background) >= 4.5 else theme_ink
        assert contrast(expected, background) >= 4.5

        links = (popup._select_all_label, popup._select_none_label, popup._clear_label)
        for label in links:
            ink = label.palette().color(QPalette.ColorRole.WindowText)
            assert ink == expected, (theme, label.text(), ink.name())

    def test_a_link_follows_the_theme_changed_under_an_open_popup(
        self, qtbot: Any, use_theme: Any
    ) -> None:
        # No theme is a system palette of the test's own, with a link that reads on its ground
        system = QPalette()
        for role, color in (
            (QPalette.ColorRole.Window, QColor("#f0f0f0")),
            (QPalette.ColorRole.WindowText, QColor("#000000")),
            (QPalette.ColorRole.Link, QColor("#0000ee")),
        ):
            system.setColor(role, color)
        use_theme(None, system)
        popup = FilterPanel()
        qtbot.addWidget(popup)
        popup.show()
        label = popup._select_all_label
        link = popup.palette().color(QPalette.ColorRole.Link)
        assert label.palette().color(QPalette.ColorRole.WindowText) == link

        use_theme("Modern")
        background = popup.palette().color(QPalette.ColorRole.Window)
        plain = QLabel("x", popup)
        plain.ensurePolished()
        theme_ink = plain.palette().color(QPalette.ColorRole.WindowText)
        assert contrast(link, background) < 4.5
        assert label.palette().color(QPalette.ColorRole.WindowText) == theme_ink

        use_theme(None, system)
        assert label.palette().color(QPalette.ColorRole.WindowText) == link

    def test_a_link_restyles_one_turn_after_a_style_change(
        self, qtbot: Any, use_theme: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Qt walks every widget to deliver a style change, and a
        stylesheet set under that walk breaks a later walk once enough
        widgets stand: the link waits for its own event and restyles on
        the next turn"""
        use_theme(None)
        popup = FilterPanel()
        qtbot.addWidget(popup)
        popup.show()
        label = popup._select_all_label
        turns: list[str] = []
        restyle = label._restyle

        def recorded() -> None:
            turns.append("restyled")
            restyle()

        monkeypatch.setattr(label, "_restyle", recorded)
        app = QApplication.instance()
        assert isinstance(app, QApplication)

        app.setStyleSheet("QLabel { color: #333333; }")

        assert turns == []
        app.processEvents()
        assert turns


class TestThePopupStaysInsideItsWindow:
    @pytest.mark.parametrize("height", [420, 260], ids=["room-to-rise", "short-window"])
    def test_from_the_window_s_bottom_corner_the_panel_stays_inside(
        self, qtbot: Any, height: int
    ) -> None:
        """The popup is kept inside the window its button sits in: opened
        from the bottom corner it comes in from the right edge and rises
        above the button; in a window shorter than itself it takes the
        window's height rather than spilling past its edge."""
        window = QWidget()
        layout = QVBoxLayout(window)
        layout.addStretch()
        row = QHBoxLayout()
        row.addStretch()
        button = FilterButton()
        row.addWidget(button)
        layout.addLayout(row)
        qtbot.addWidget(window)
        window.resize(600, height)
        window.show()
        button.resize(32, 32)
        panel = button.filter_panel
        # Taller than the short window, no taller than the roomy one: each case has work to do
        assert 260 < panel.sizeHint().height() <= 420

        button._show_panel()
        qtbot.waitUntil(lambda: panel.isVisible())

        # Frames are compared with frames: the popup's own frame offset belongs to the platform
        assert window.frameGeometry().contains(panel.frameGeometry())
        assert panel.height() == min(height, panel.sizeHint().height())
        # Started above the button wherever the window has the room for that
        if height >= panel.sizeHint().height():
            assert panel.frameGeometry().top() < button.mapToGlobal(QPoint(0, 0)).y()
        panel.hide()
