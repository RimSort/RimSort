"""Tests for the Modern info panel.

The Incompatibilities card reports what the rules analysis actually finds
for the selected mod; the first tests pin the split between self-declared
and reverse-only conflicts against the active set.

The panel's cards stand folded until a mod fills them, keep the order
they are built in until a user drags one by its header (an order that is
kept), and nothing is held as a placeholder; Core and the official
expansions leave out the rows they have nothing for, and the link row is
named for what it opens. A refresh stands RimSort's turning loading symbol
at the top of the panel while the metadata loads under it, and a card a
user folds stays folded for every mod and across restarts, Notes standing
folded while a mod has none.
"""

from __future__ import annotations

import gc
import weakref
from collections.abc import Generator
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QEvent, QPoint, QPointF, QRect, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QLayout,
    QScrollArea,
    QWidget,
)

from app.models.animations import LoadingAnimation
from app.models.metadata.metadata_structure import AboutXmlMod, ModType
from app.models.settings import Settings
from app.views.main_content_panel import MainContent
from app.views.modern.modern_mod_info_panel import (
    ModernModInfoPanel,
    _active_incompatibilities,
)


class _Rules:
    def __init__(self, package_ids: set[str]) -> None:
        self.incompatible_with = package_ids


class _FakeMod:
    def __init__(self, overall: set[str], about: set[str]) -> None:
        self.overall_rules = _Rules(overall)
        self.about_rules = _Rules(about)


ACTIVE_PIDS = {"core", "hat.mod", "gun.mod"}


class TestActiveIncompatibilities:
    def test_declared_conflict_with_active_mod(self) -> None:
        mod = _FakeMod(overall={"hat.mod"}, about={"hat.mod"})
        declared, reverse_only = _active_incompatibilities(mod, ACTIVE_PIDS)
        assert declared == {"hat.mod"}
        assert reverse_only == set()

    def test_reverse_only_conflict_via_community_rules(self) -> None:
        mod = _FakeMod(overall={"gun.mod"}, about=set())
        declared, reverse_only = _active_incompatibilities(mod, ACTIVE_PIDS)
        assert declared == set()
        assert reverse_only == {"gun.mod"}

    def test_inactive_targets_are_ignored(self) -> None:
        mod = _FakeMod(overall={"other.mod"}, about={"other.mod"})
        declared, reverse_only = _active_incompatibilities(mod, ACTIVE_PIDS)
        assert declared == set()
        assert reverse_only == set()

    def test_clean_mod_reports_nothing(self) -> None:
        mod = _FakeMod(overall=set(), about=set())
        declared, reverse_only = _active_incompatibilities(mod, ACTIVE_PIDS)
        assert declared == set()
        assert reverse_only == set()


def _mod(**fields: Any) -> AboutXmlMod:
    """An About.xml mod in the test's own folder, of whatever type and
    links the test names."""
    base: dict[str, Any] = {
        "name": "Hat",
        "package_id": "example.hat",
        "_mod_type": ModType.LOCAL,
        "mod_version": "1.2.3",
    }
    base.update(fields)
    return AboutXmlMod(**base)


@pytest.fixture
def modern_panel(
    qtbot: Any, mock_metadata_controller: MagicMock
) -> Generator[tuple[ModernModInfoPanel, MagicMock]]:
    """A Modern info panel over the mocked metadata controller, shown in
    a window of its own so its scroll area has a size."""
    controller = mock_metadata_controller
    controller.get_metadata_with_path.return_value = (None, None)
    panel = ModernModInfoPanel(
        settings=Settings(),
        metadata_controller=controller,
        active_uuids_provider=list,
    )
    holder = QWidget()
    holder.setLayout(panel.panel)
    holder.resize(380, 1000)
    qtbot.addWidget(holder)
    holder.show()
    yield panel, controller
    panel.shutdown_folder_size_worker()


def _display(
    qtbot: Any,
    modern_panel: tuple[ModernModInfoPanel, MagicMock],
    tmp_path: Path,
    mod: AboutXmlMod,
) -> str:
    """Show `mod`, kept in `tmp_path`, on the panel."""
    panel, controller = modern_panel
    uuid = str(tmp_path)
    mod._mod_path = tmp_path
    controller.get_mod.return_value = mod
    controller.mods_metadata = {uuid: mod}
    panel.display_mod_info(uuid)
    return uuid


class TestTheCards:
    def test_the_cards_stand_folded_until_a_mod_fills_them(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        tmp_path: Path,
    ) -> None:
        """Nothing is selected when the panel first shows: every card is
        its header alone, and all open on the first mod but Notes, which
        stands folded while a mod has none."""
        panel, _controller = modern_panel
        assert [header.text() for header, _content in panel._cards] == [
            "Mod Information",
            "Notes",
            "Description",
            "Incompatibilities",
        ]
        assert not any(header.isChecked() for header, _content in panel._cards)
        notes = _header(panel, "Notes")

        _display(qtbot, modern_panel, tmp_path, _mod())

        assert all(
            header.isChecked()
            for header, _content in panel._cards
            if header is not notes
        )
        assert not notes.isChecked()

    def test_nothing_is_held_as_a_placeholder(self, modern_panel: Any) -> None:
        panel: ModernModInfoPanel = modern_panel[0]
        assert not hasattr(panel, "quick_actions_placeholder")


def _header(panel: ModernModInfoPanel, title: str) -> Any:
    return next(header for header, _content in panel._cards if header.text() == title)


def _titles(panel: ModernModInfoPanel) -> list[str]:
    return [header.text() for header, _content in panel._cards]


def _widgets_in(layout: QLayout) -> list[QWidget]:
    """The widgets a layout holds, in its order"""
    found: list[QWidget] = []
    for index in range(layout.count()):
        item = layout.itemAt(index)
        widget = item.widget() if item is not None else None
        if widget is not None:
            found.append(widget)
    return found


def _mouse(widget: QWidget, kind: QEvent.Type, pos: QPoint) -> None:
    """A mouse event of the left button sent straight to the widget, as Qt
    keeps delivering them to the widget that took the press"""
    pressed = kind != QEvent.Type.MouseButtonRelease
    QApplication.sendEvent(
        widget,
        QMouseEvent(
            kind,
            QPointF(pos),
            QPointF(widget.mapToGlobal(pos)),
            Qt.MouseButton.LeftButton if pressed else Qt.MouseButton.NoButton,
            Qt.MouseButton.LeftButton if pressed else Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
        ),
    )


class TestTheCardOrder:
    """The cards keep the order they are built in until a user drags one
    by its header, and the order a drag makes is kept"""

    def test_the_cards_keep_the_order_they_are_built_in(
        self, modern_panel: tuple[ModernModInfoPanel, MagicMock]
    ) -> None:
        panel, _controller = modern_panel
        assert _titles(panel) == [
            "Mod Information",
            "Notes",
            "Description",
            "Incompatibilities",
        ]

    def test_a_saved_order_is_laid_out_when_the_panel_is_built(
        self, mock_metadata_controller: MagicMock
    ) -> None:
        """The saved keys lead, each once; a key that names no card is left
        out and a card the saved order leaves out follows in its built place"""
        settings = Settings()
        settings.modern_ui_info_panel_order = ["notes", "no_such_card", "description"]
        panel = ModernModInfoPanel(
            settings=settings,
            metadata_controller=mock_metadata_controller,
            active_uuids_provider=list,
        )

        assert _titles(panel) == [
            "Notes",
            "Description",
            "Mod Information",
            "Incompatibilities",
        ]
        panel.shutdown_folder_size_worker()

    def test_a_card_moved_to_another_place_takes_the_layout_and_saves_the_order(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        panel, _controller = modern_panel
        # Spied on the class: an attribute set on the instance would be saved with the settings
        saved: list[Settings] = []
        real_save = Settings.save

        def spy(settings: Settings) -> None:
            saved.append(settings)
            real_save(settings)

        monkeypatch.setattr(Settings, "save", spy)

        panel._move_card(_header(panel, "Notes"), 3)

        assert _titles(panel) == [
            "Mod Information",
            "Description",
            "Incompatibilities",
            "Notes",
        ]
        cards = set(panel._card_frames.values())
        laid_out = [
            widget for widget in _widgets_in(panel.info_layout) if widget in cards
        ]
        assert laid_out == [
            panel._card_frames[header] for header, _content in panel._cards
        ]
        assert panel.settings.modern_ui_info_panel_order == [
            "mod_information",
            "description",
            "incompatibilities",
            "notes",
        ]
        assert saved == [panel.settings]

    def test_a_header_dragged_by_the_mouse_moves_its_card_and_folds_nothing(
        self, qtbot: Any, modern_panel: tuple[ModernModInfoPanel, MagicMock]
    ) -> None:
        panel, _controller = modern_panel
        notes = _header(panel, "Notes")
        last = panel._card_frames[_header(panel, "Incompatibilities")]
        qtbot.waitUntil(lambda: last.geometry().height() > 0)
        start = notes.rect().center()
        # A point in the lower half of the last card, said in the header's own coordinates
        landing = last.geometry().bottomLeft() + QPoint(4, -2)
        far = notes.mapFromGlobal(panel.info_panel_frame.mapToGlobal(landing))

        _mouse(notes, QEvent.Type.MouseButtonPress, start)
        _mouse(notes, QEvent.Type.MouseMove, start + QPoint(0, 4))
        assert _titles(panel)[1] == "Notes"
        _mouse(notes, QEvent.Type.MouseMove, far)
        assert panel._drop_line.isVisible()

        _mouse(notes, QEvent.Type.MouseButtonRelease, far)

        assert _titles(panel) == [
            "Mod Information",
            "Description",
            "Incompatibilities",
            "Notes",
        ]
        assert not notes.isChecked()
        assert not panel._drop_line.isVisible()
        assert panel.settings.modern_ui_info_panel_order[-1] == "notes"

    def test_a_header_pressed_without_dragging_still_folds_its_card(
        self, qtbot: Any, modern_panel: tuple[ModernModInfoPanel, MagicMock]
    ) -> None:
        panel, _controller = modern_panel
        header = _header(panel, "Notes")
        qtbot.waitUntil(lambda: header.isVisible())
        qtbot.mouseClick(header, Qt.MouseButton.LeftButton)

        assert header.isChecked()
        assert _titles(panel)[1] == "Notes"

    def test_a_panel_nobody_holds_is_gone_at_once(
        self, qapp: QApplication, mock_metadata_controller: MagicMock
    ) -> None:
        """The panel is freed when it is dropped, widgets and all; a widget
        left for the cycle collector is freed at a moment of the collector's own"""
        panel = ModernModInfoPanel(
            settings=Settings(),
            metadata_controller=mock_metadata_controller,
            active_uuids_provider=list,
        )
        panel.shutdown_folder_size_worker()
        gone: list[str] = []
        frame = panel.info_panel_frame
        frame.destroyed.connect(lambda _object: gone.append("frame"))
        automatic = gc.isenabled()
        gc.disable()
        try:
            del panel

            # No collection can have run, so the drop itself freed the panel's widgets
            assert gone == ["frame"]
        finally:
            if automatic:
                gc.enable()


class TestTheCardText:
    def test_the_incompatibilities_text_stands_in_from_the_card_s_edge(
        self, qtbot: Any, modern_panel: tuple[ModernModInfoPanel, MagicMock]
    ) -> None:
        """A card's text starts in from the card's edge, as its header's
        title does, instead of standing against it"""
        panel, _controller = modern_panel
        panel._set_cards_expanded(True)
        label = panel.incompatibilities_label
        qtbot.waitUntil(lambda: label.isVisible() and label.width() > 0)

        assert label.x() >= 8


class TestTheScrollArea:
    def test_the_cards_fill_the_panel_and_no_bar_shows_while_they_fit(
        self, qtbot: Any, modern_panel: tuple[ModernModInfoPanel, MagicMock]
    ) -> None:
        """The cards spread down the panel, as it was designed, and with
        room to spare the panel shows no scrollbar."""
        panel, _controller = modern_panel
        first = panel.panel.itemAt(0)
        assert first is not None
        scroll = first.widget()
        assert isinstance(scroll, QScrollArea)
        assert scroll.alignment() == Qt.AlignmentFlag(0)
        assert (
            scroll.horizontalScrollBarPolicy() == Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        qtbot.waitUntil(lambda: scroll.viewport().height() > 600)

        inner = scroll.widget()
        assert inner is not None
        assert inner.height() == scroll.viewport().height()
        assert scroll.verticalScrollBar().maximum() == 0


def _click(widget: QWidget, qtbot: Any) -> None:
    """A click by hand on the middle of the widget"""
    qtbot.waitUntil(widget.isVisible)
    qtbot.mouseClick(widget, Qt.MouseButton.LeftButton)


def _notes(panel: ModernModInfoPanel, text: str) -> None:
    """A mod's notes, handed to the panel as the main content hands them,
    just after the mod's information"""
    item = MagicMock()
    item.data.return_value = {"user_notes": text, "path": ""}
    panel.show_user_mod_notes(item)


class TestTheKeptFolds:
    """A card a user folds stays folded for every mod and across
    restarts; Notes stands folded while a mod has none, until a hand
    opens it"""

    def test_a_card_folded_by_hand_stays_folded_for_the_next_mod(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        tmp_path: Path,
    ) -> None:
        panel, _controller = modern_panel
        _display(qtbot, modern_panel, tmp_path, _mod())
        _click(_header(panel, "Description"), qtbot)
        assert not _header(panel, "Description").isChecked()

        _display(qtbot, modern_panel, tmp_path, _mod(name="Gun"))

        assert not _header(panel, "Description").isChecked()
        assert _header(panel, "Mod Information").isChecked()

    def test_the_fold_is_kept_in_the_settings_and_read_back_after_a_restart(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        tmp_path: Path,
    ) -> None:
        panel, controller = modern_panel
        _display(qtbot, modern_panel, tmp_path, _mod())
        _click(_header(panel, "Description"), qtbot)
        assert panel.settings.modern_ui_card_states == {"description": False}

        # A restart: the settings are read from their file again, into a panel built anew
        after = Settings()
        after.load()
        rebuilt = ModernModInfoPanel(
            settings=after,
            metadata_controller=controller,
            active_uuids_provider=list,
        )
        holder = QWidget()
        holder.setLayout(rebuilt.panel)
        qtbot.addWidget(holder)
        holder.show()
        try:
            rebuilt.display_mod_info(str(tmp_path))

            assert not _header(rebuilt, "Description").isChecked()
            assert _header(rebuilt, "Mod Information").isChecked()
        finally:
            rebuilt.shutdown_folder_size_worker()
        # The settings a fresh start makes carry the field, empty
        assert Settings().modern_ui_card_states == {}

    def test_notes_stands_folded_while_a_mod_has_none(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        tmp_path: Path,
    ) -> None:
        panel, _controller = modern_panel
        _display(qtbot, modern_panel, tmp_path, _mod())
        _notes(panel, "")

        assert not _header(panel, "Notes").isChecked()
        assert all(
            header.isChecked()
            for header, _content in panel._cards
            if header is not _header(panel, "Notes")
        )

    def test_notes_opens_for_a_mod_with_notes(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        tmp_path: Path,
    ) -> None:
        panel, _controller = modern_panel
        _display(qtbot, modern_panel, tmp_path, _mod())
        _notes(panel, "Keep this one last")

        assert _header(panel, "Notes").isChecked()

    def test_notes_opened_by_hand_stays_open_while_a_mod_has_none(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        tmp_path: Path,
    ) -> None:
        panel, _controller = modern_panel
        _display(qtbot, modern_panel, tmp_path, _mod())
        _notes(panel, "")
        _click(_header(panel, "Notes"), qtbot)
        assert _header(panel, "Notes").isChecked()

        _display(qtbot, modern_panel, tmp_path, _mod(name="Gun"))
        _notes(panel, "")

        assert _header(panel, "Notes").isChecked()
        assert panel.settings.modern_ui_card_states == {"notes": True}

    def test_notes_folded_by_hand_stays_folded_for_a_mod_with_notes(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        tmp_path: Path,
    ) -> None:
        panel, _controller = modern_panel
        _display(qtbot, modern_panel, tmp_path, _mod())
        _notes(panel, "Keep this one last")
        _click(_header(panel, "Notes"), qtbot)
        assert not _header(panel, "Notes").isChecked()

        _display(qtbot, modern_panel, tmp_path, _mod(name="Gun"))
        _notes(panel, "Another")

        assert not _header(panel, "Notes").isChecked()


class TestTheLoadingView:
    """A refresh stands RimSort's turning loading symbol at the top of the
    panel, a square of the panel's width with its text under it, and the
    cards take the panel back when it ends"""

    def _loading(
        self, panel: ModernModInfoPanel, text: str
    ) -> tuple[LoadingAnimation, QLabel]:
        """The main content's own sequence: the cards hidden, then the
        loading animation and its text"""
        gif = Path(__file__).resolve().parents[2] / "themes" / "default-icons"
        panel.info_panel_frame.hide()
        animation = LoadingAnimation(gif_path=str(gif / "rimsort.gif"), target=list)
        label = QLabel(text)
        label.setWordWrap(True)
        panel.show_loading(animation)
        panel.show_loading(label)
        return animation, label

    def _ended(
        self,
        panel: ModernModInfoPanel,
        animation: LoadingAnimation,
        label: QLabel,
    ) -> None:
        panel.hide_loading(label)
        panel.hide_loading(animation)
        animation.movie.stop()
        animation._thread.wait()
        animation.deleteLater()

    @staticmethod
    def _page_of(animation: LoadingAnimation) -> QWidget:
        """The page the panel stood the loading view on"""
        page = animation.parentWidget()
        assert page is not None
        return page

    def test_the_turning_symbol_sits_at_the_top_of_the_panel(
        self, qtbot: Any, modern_panel: tuple[ModernModInfoPanel, MagicMock]
    ) -> None:
        panel, _controller = modern_panel
        first = panel.panel.itemAt(0)
        assert first is not None
        scroll = first.widget()
        assert isinstance(scroll, QScrollArea)
        qtbot.waitUntil(lambda: scroll.height() > 100)
        animation, label = self._loading(panel, "Loading...")
        try:
            qtbot.waitUntil(lambda: not animation.label.pixmap().isNull())

            # The page takes the scroll area's room, the symbol its top as a square
            page = self._page_of(animation)
            assert scroll.isHidden()
            qtbot.waitUntil(lambda: page.geometry() == scroll.geometry())
            qtbot.waitUntil(lambda: animation.width() == page.width())
            assert animation.geometry() == QRect(0, 0, page.width(), page.width())
            # Its text stands under it
            assert label.y() >= animation.height()
        finally:
            self._ended(panel, animation, label)

        assert not scroll.isHidden()
        assert _widgets_in(panel.panel) == [scroll]

    def test_on_a_short_panel_the_symbol_leaves_room_for_its_text(
        self, qtbot: Any, modern_panel: tuple[ModernModInfoPanel, MagicMock]
    ) -> None:
        panel, _controller = modern_panel
        holder = panel.panel.parentWidget()
        assert holder is not None
        holder.resize(380, 300)
        animation, label = self._loading(panel, "Loading...")
        try:
            qtbot.waitUntil(lambda: not animation.label.pixmap().isNull())
            page = self._page_of(animation)
            qtbot.waitUntil(lambda: 0 < animation.height() < page.height())
            assert animation.height() == animation.width()
            # The text stays inside the panel, under the symbol
            assert label.y() >= animation.height()
            assert label.geometry().bottom() < page.height()
        finally:
            self._ended(panel, animation, label)

    def test_the_classic_content_hands_its_loading_through_the_panel(
        self, qtbot: Any
    ) -> None:
        """Every refresh shows its loading through the panel's two roads,
        so the profile in force decides where the symbol stands"""
        saved = MainContent._instance
        try:
            content: Any = MainContent.__new__(MainContent)
            content.mod_info_panel = MagicMock()
            content.disable_enable_widgets_signal = MagicMock()
            gif = Path(__file__).resolve().parents[2] / "themes" / "default-icons"

            data = content.do_threaded_loading_animation(
                str(gif / "rimsort.gif"), list, "Loading..."
            )

            assert data == []
            panel = content.mod_info_panel
            shown = [call.args[0] for call in panel.show_loading.call_args_list]
            assert [type(widget) for widget in shown] == [LoadingAnimation, QLabel]
            assert [
                call.args[0] for call in panel.hide_loading.call_args_list
            ] == shown[::-1]
            panel.panel.addWidget.assert_not_called()
            panel.panel.removeWidget.assert_not_called()
            panel.info_panel_frame.hide.assert_called_once()
            panel.info_panel_frame.show.assert_called_once()
            # The stand-in keeps every widget it was handed, so they go free here
            label_gone = weakref.ref(shown[-1])
            panel.reset_mock()
            shown.clear()
            gc.collect()
            assert label_gone() is None
        finally:
            MainContent._instance = saved


class TestCoreAndTheExpansions:
    ROWS = (
        "mod_info_mod_version_label",
        "mod_info_supported_versions_label",
        "mod_info_tags_label",
        "mod_info_steam_url_label",
    )

    def test_the_official_content_leaves_out_what_it_has_nothing_for(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        tmp_path: Path,
    ) -> None:
        panel, _controller = modern_panel
        _display(
            qtbot,
            modern_panel,
            tmp_path,
            _mod(name="Biotech", _mod_type=ModType.LUDEON),
        )

        assert all(getattr(panel, name).isHidden() for name in self.ROWS)
        # Name, authors, folder size and the path stay
        assert panel.mod_info_name_value.text() != ""
        assert panel.mod_info_path_value.text() != ""

    def test_an_ordinary_mod_shows_every_row_again(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        tmp_path: Path,
    ) -> None:
        panel, _controller = modern_panel
        _display(
            qtbot, modern_panel, tmp_path, _mod(name="Core", _mod_type=ModType.LUDEON)
        )
        _display(qtbot, modern_panel, tmp_path, _mod())

        assert not any(getattr(panel, name).isHidden() for name in self.ROWS)


class TestTheLinkRow:
    def test_a_workshop_page_is_called_one(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        tmp_path: Path,
    ) -> None:
        panel, _controller = modern_panel
        # RimSort reads a mod's published file id from its About folder
        about = tmp_path / "About"
        about.mkdir()
        (about / "PublishedFileId.txt").write_text("123", encoding="utf-8")
        _display(
            qtbot,
            modern_panel,
            tmp_path,
            _mod(_mod_type=ModType.STEAM_WORKSHOP, url="https://example.com/hat"),
        )

        assert panel.mod_info_steam_url_label.text() == "Steam URL:"
        assert panel.mod_info_steam_url_value.path == (
            "https://steamcommunity.com/sharedfiles/filedetails/?id=123"
        )

    def test_a_mod_s_own_address_is_not_called_a_steam_url(
        self,
        qtbot: Any,
        modern_panel: tuple[ModernModInfoPanel, MagicMock],
        tmp_path: Path,
    ) -> None:
        """A local or git mod's link leads to a website or a repository,
        and the row says so."""
        panel, _controller = modern_panel
        _display(
            qtbot,
            modern_panel,
            tmp_path,
            _mod(url="https://github.com/example/hat", _mod_type=ModType.GIT),
        )

        assert panel.mod_info_steam_url_value.path == "https://github.com/example/hat"
        assert panel.mod_info_steam_url_label.text() == "URL:"
        assert panel.mod_info_steam_url_value.toolTip() == (
            "Click to open: https://github.com/example/hat"
        )
