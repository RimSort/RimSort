"""The search field's terms: plain text finds a name, a prefix names
another field, terms stand in AND, a quoted phrase keeps its spaces, and
matching forgives case, typos and skipped letters."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from app.utils.mod_search import (
    PREFIXES,
    NotesLookup,
    SearchTerm,
    parse_search,
    term_matches,
    terms_match,
    texts_of,
)


def _texts(**fields: str) -> dict[str, str]:
    return {field: text.casefold() for field, text in fields.items()}


class TestParsing:
    def test_plain_words_are_names(self) -> None:
        assert parse_search("red  army") == [
            SearchTerm("name", "red"),
            SearchTerm("name", "army"),
        ]

    @pytest.mark.parametrize(
        ("prefix", "field"),
        [
            ("name", "name"),
            ("packageid", "packageid"),
            ("tags", "tags"),
            ("author", "authors"),
            ("authors", "authors"),
            ("id", "publishedfileid"),
            ("publishedfileid", "publishedfileid"),
            ("version", "version"),
            ("gameversion", "gameversion"),
        ],
    )
    def test_every_prefix_names_its_field(self, prefix: str, field: str) -> None:
        assert parse_search(f"{prefix}:x") == [SearchTerm(field, "x")]

    def test_the_prefixes_cover_every_field_a_mod_is_searched_by(self) -> None:
        mod = SimpleNamespace()
        assert set(PREFIXES.values()) == set(texts_of(mod, []))

    def test_a_prefix_ignores_case_and_its_text_keeps_its_own(self) -> None:
        assert parse_search("PackageID:Ludeon.Rimworld") == [
            SearchTerm("packageid", "Ludeon.Rimworld")
        ]

    def test_an_unknown_prefix_is_part_of_the_name(self) -> None:
        assert parse_search("foo:bar") == [SearchTerm("name", "foo:bar")]

    def test_a_prefix_with_nothing_after_it_is_a_term_that_holds(self) -> None:
        assert parse_search("author:") == [SearchTerm("authors", "")]

    def test_a_quoted_phrase_keeps_its_spaces_and_loses_its_quotes(self) -> None:
        assert parse_search('name:"Red Army" "army"') == [
            SearchTerm("name", "Red Army"),
            SearchTerm("name", "army"),
        ]
        assert parse_search('author:"Ann Bob"') == [SearchTerm("authors", "Ann Bob")]

    def test_a_pattern_of_spaces_has_no_terms(self) -> None:
        assert parse_search("   ") == []


class TestMatching:
    def test_a_name_is_found_by_its_part_ignoring_case(self) -> None:
        texts = _texts(name="Vanilla Frames Expanded")
        assert term_matches(SearchTerm("name", "FRAMES"), texts)
        assert not term_matches(SearchTerm("name", "harmony"), texts)

    def test_a_prefix_searches_its_field_alone(self) -> None:
        texts = _texts(name="Ann's Pack", authors="Bob")
        assert not term_matches(SearchTerm("authors", "ann"), texts)
        assert term_matches(SearchTerm("authors", "bob"), texts)
        assert term_matches(SearchTerm("name", "ann"), texts)

    def test_a_mod_with_nothing_in_the_field_is_not_found(self) -> None:
        assert not term_matches(SearchTerm("authors", "ann"), texts_of(None, []))

    def test_the_letters_in_order_find_a_name(self) -> None:
        texts = _texts(name="Vanilla Frames Expanded")
        assert term_matches(SearchTerm("name", "vfe"), texts)
        assert not term_matches(SearchTerm("name", "efv"), texts)

    def test_two_letters_in_order_find_nothing_by_themselves(self) -> None:
        texts = _texts(name="A Boring Mod")
        assert not term_matches(SearchTerm("name", "ab"), texts)
        assert term_matches(SearchTerm("name", "boring"), texts)

    def test_a_typo_is_forgiven(self) -> None:
        texts = _texts(name="Vanilla Framework Expanded")
        # A wrong letter in place, which letters in order would not find
        assert term_matches(SearchTerm("name", "expanned"), texts)
        assert term_matches(SearchTerm("name", "harmeny"), _texts(name="Harmony"))
        # A letter left out
        assert term_matches(SearchTerm("name", "vanila"), texts)
        assert term_matches(SearchTerm("name", "framwork"), texts)
        assert not term_matches(SearchTerm("name", "vanilla expanded"), texts)

    def test_a_version_or_an_id_is_found_as_typed(self) -> None:
        """A digit or a dot makes a term a code: a version one digit off
        and a sibling package id are left out."""
        versions = _texts(gameversion="1.5 1.6", version="1.5.4100")
        assert term_matches(SearchTerm("gameversion", "1.5"), versions)
        assert not term_matches(SearchTerm("gameversion", "1.7"), versions)
        assert term_matches(SearchTerm("version", "1.5.410"), versions)
        ids = _texts(packageid="example.two")
        assert not term_matches(SearchTerm("packageid", "example.one"), ids)

    def test_an_empty_term_holds_for_every_mod(self) -> None:
        assert term_matches(SearchTerm("authors", ""), texts_of(None, []))

    def test_every_term_has_to_hold(self) -> None:
        texts = _texts(name="Red Army", authors="Ann", tags="map armor")
        assert terms_match(parse_search("red author:ann"), texts)
        assert not terms_match(parse_search("red tags:weapon"), texts)
        assert terms_match(parse_search("  "), texts)

    def test_a_notes_term_is_answered_by_the_seat_s_own_search(self) -> None:
        asked: list[str] = []

        def notes_hold(text: str) -> bool:
            asked.append(text)
            return "greet" in text

        assert terms_match(parse_search("notes:greeting"), {}, notes_hold)
        assert asked == ["greeting"]
        assert not terms_match(parse_search("notes:greeting"), {})
        assert not terms_match(parse_search("notes:greeting"), {}, None)

    def test_a_name_asks_the_notes_only_where_the_setting_says_so(self) -> None:
        assert not terms_match(parse_search("greet"), {}, lambda text: True)
        assert terms_match(parse_search("greet"), {}, lambda text: True, True)


class TestTheNotesLookup:
    def test_the_search_is_asked_once_for_each_text_and_tells_the_path(self) -> None:
        asked: list[str] = []

        def search(text: str) -> set[str]:
            asked.append(text)
            return {"/mods/a"}

        notes = NotesLookup(search)
        assert notes.holds("greeting", "/mods/a")
        assert notes.holds("greeting", "/mods/b") is False
        assert notes.holds("farewell", "/mods/a")

        assert asked == ["greeting", "farewell"]

    def test_a_seat_with_no_search_of_the_notes_finds_none(self) -> None:
        assert not NotesLookup(None).holds("greeting", "/mods/a")


class TestTheModSTexts:
    def test_each_field_is_joined_and_lowered(self) -> None:
        mod = SimpleNamespace(
            name="A Mod",
            package_id="Example.A",
            authors=["Ann", "Bob"],
            published_file_id="42",
            mod_version="1.2.3",
            supported_versions={"1.6", "1.5"},
        )

        texts = texts_of(mod, ["Map", "ui"])

        assert texts == {
            "name": "a mod",
            "packageid": "example.a",
            "authors": "ann bob",
            "publishedfileid": "42",
            "version": "1.2.3",
            "gameversion": "1.5 1.6",
            "tags": "map ui",
            "notes": "",
        }

    def test_a_mod_with_nothing_yields_empty_fields(self) -> None:
        assert set(texts_of(None, []).values()) == {""}
