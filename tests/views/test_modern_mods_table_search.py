"""The Modern table's search: the search-by box is gone, a round question
beside the field opens the guide, and the field's own terms choose what is
found, a prefix naming its own field and a plain word the name."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, ClassVar

import pytest
from PySide6.QtCore import QPoint
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication, QLabel

from app.views.modern.modern_mods_table import ModernModsTable
from app.views.modern.modern_theme import contrast
from app.views.search_guide import SearchGuide
from tests.views.conftest import BUNDLED_THEMES
from tests.views.test_modern_mods_table_columns import _mod, _shown

TableFactory = Callable[..., ModernModsTable]


def _visible(table: ModernModsTable) -> set[str]:
    return {uuid for uuid, row in table._uuid_rows.items() if not row.isHidden()}


def _search(table: ModernModsTable, text: str) -> set[str]:
    table.search_box.setText(text)
    return _visible(table)


class TestTheSearchRow:
    def test_the_search_by_box_is_gone_and_a_round_question_beside_the_field(
        self, modern_table_factory: TableFactory, qtbot: Any
    ) -> None:
        table = _shown(modern_table_factory, qtbot, {"alpha": _mod("alpha")})

        assert not hasattr(table, "search_options_button")
        button = table.search_guide_button
        assert button.text() == "?"
        assert button.width() == button.height() >= 18
        # Left to right: the field, the question, the filter button
        assert table.search_box.geometry().right() < button.geometry().left()
        assert button.geometry().right() < table.filter_button.geometry().left()
        field_middle = table.search_box.geometry().center().y()
        assert abs(button.geometry().center().y() - field_middle) <= 1

    def test_the_question_opens_one_guide_that_names_every_prefix(
        self, modern_table_factory: TableFactory, qtbot: Any
    ) -> None:
        table = _shown(modern_table_factory, qtbot, {"alpha": _mod("alpha")})

        def guides() -> list[SearchGuide]:
            return [
                widget
                for widget in QApplication.topLevelWidgets()
                if isinstance(widget, SearchGuide) and widget.isVisible()
            ]

        table.search_guide_button.click()
        opened = guides()
        assert len(opened) == 1
        words = " ".join(label.text() for label in opened[0].findChildren(QLabel))
        for prefix in (
            "name:",
            "packageid:",
            "tags:",
            "author:",
            "id:",
            "version:",
            "gameversion:",
            "notes:",
        ):
            assert prefix in words
        # A second press brings the guide that is open forward
        table.search_guide_button.click()
        assert guides() == opened


class TestTheTerms:
    MODS: ClassVar[dict[str, object]] = {
        "anns": _mod("anns", name="Harmony", authors=["Ann"]),
        "bobs": _mod("bobs", name="Annex", authors=["Bob"]),
        "vfe": _mod("vfe", name="Vanilla Framework Expanded", authors=["Oskar"]),
    }

    def test_a_prefix_searches_its_field_alone(
        self, modern_table_factory: TableFactory, qtbot: Any
    ) -> None:
        table = _shown(modern_table_factory, qtbot, self.MODS)

        assert _search(table, "author:ann") == {"anns"}
        assert _search(table, "author:bob") == {"bobs"}
        assert _search(table, "name:ann") == {"bobs"}

    def test_plain_words_find_a_name(
        self, modern_table_factory: TableFactory, qtbot: Any
    ) -> None:
        table = _shown(modern_table_factory, qtbot, self.MODS)

        assert _search(table, "harmony") == {"anns"}
        assert _search(table, "HaRmOnY") == {"anns"}
        assert _search(table, "nowhere") == set()
        assert _search(table, "  ") == set(self.MODS)

    def test_a_typo_and_letters_skipped_in_order_still_find(
        self, modern_table_factory: TableFactory, qtbot: Any
    ) -> None:
        table = _shown(modern_table_factory, qtbot, self.MODS)

        assert _search(table, "framewerk") == {"vfe"}
        assert _search(table, "vanila") == {"vfe"}
        assert _search(table, "vfe") == {"vfe"}

    def test_every_term_has_to_hold(
        self, modern_table_factory: TableFactory, qtbot: Any
    ) -> None:
        table = _shown(
            modern_table_factory,
            qtbot,
            self.MODS,
            tags={"anns": ["map"], "bobs": ["map"]},
        )

        assert _search(table, "tags:map") == {"anns", "bobs"}
        assert _search(table, "author:ann tags:map") == {"anns"}
        assert _search(table, "tags:armor") == set()

    def test_a_quoted_phrase_finds_its_words_together(
        self, modern_table_factory: TableFactory, qtbot: Any
    ) -> None:
        mods = {
            "a": _mod("a", name="Red Army Dice"),
            "b": _mod("b", name="Red Dice Army"),
        }
        table = _shown(modern_table_factory, qtbot, mods)

        assert _search(table, 'name:"red army"') == {"a"}
        assert _search(table, '"red army"') == {"a"}

    def test_a_prefix_with_nothing_after_it_hides_nothing(
        self, modern_table_factory: TableFactory, qtbot: Any
    ) -> None:
        table = _shown(modern_table_factory, qtbot, self.MODS)

        assert _search(table, "author:") == set(self.MODS)

    def test_each_field_is_reached_by_its_prefix(
        self, modern_table_factory: TableFactory, qtbot: Any
    ) -> None:
        mods = {
            "one": _mod(
                "one",
                package_id="Example.One",
                published_file_id="42",
                mod_version="1.2.3",
                supported_versions={"1.6"},
            ),
            "two": _mod("two", supported_versions={"1.5"}),
        }
        table = _shown(modern_table_factory, qtbot, mods, tags={"two": ["ui"]})

        assert _search(table, "packageid:example.one") == {"one"}
        assert _search(table, "id:42") == {"one"}
        assert _search(table, "version:1.2") == {"one"}
        assert _search(table, "gameversion:1.6") == {"one"}
        assert _search(table, "tags:ui") == {"two"}

    def test_a_group_with_nothing_shown_hides_with_its_mods(
        self, modern_table_factory: TableFactory, qtbot: Any
    ) -> None:
        categories = {
            "categories": [{"name": "Core", "color": "#3b82f6", "mods": ["anns"]}]
        }
        table = _shown(modern_table_factory, qtbot, self.MODS, categories=categories)
        group = table.tree.topLevelItem(0)
        assert group is not None
        assert not group.isHidden()

        assert _search(table, "author:bob") == {"bobs"}
        assert group.isHidden()
        assert _search(table, "") == set(self.MODS)
        assert not group.isHidden()

    def test_the_search_holds_over_a_refresh(
        self, modern_table_factory: TableFactory, qtbot: Any
    ) -> None:
        table = _shown(modern_table_factory, qtbot, self.MODS)
        assert _search(table, "author:ann") == {"anns"}

        table.refresh()

        assert _visible(table) == {"anns"}


class TestTheGuideReads:
    @pytest.mark.parametrize("theme", BUNDLED_THEMES)
    def test_its_ink_reads_on_its_ground_under_every_theme(
        self, use_theme: Callable[..., None], qapp: Any, theme: str
    ) -> None:
        """RimSort's themes paint a window by its name. The guide wears the
        settings window's name, which every bundled theme paints with its
        main ground under its labels; the message windows' own name is
        painted light under Wood, white ink on tan."""
        use_theme(theme)
        guide = SearchGuide()
        guide.show()
        qapp.processEvents()
        image = guide.grab().toImage()
        line = next(
            label
            for label in guide.findChildren(QLabel)
            if "<b>name:</b>" in label.text()
        )
        corner = line.mapTo(guide, QPoint(0, 0))
        ground = QColor(image.pixelColor(corner.x(), corner.y()))
        best = max(
            contrast(
                ground,
                QColor(image.pixelColor(x, y)),
            )
            for x in range(corner.x(), corner.x() + line.width())
            for y in range(corner.y(), corner.y() + line.height())
        )
        guide.close()

        assert best >= 4.5
