"""The search terms of the Modern UI's mods table and active list.

A word finds a mod whose name holds it; a word with a prefix before its
colon searches that field instead. Every term has to hold, quotes keep a
phrase together, and a term forgives a typo or letters skipped in order.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass
from typing import Any

from rapidfuzz import fuzz

# What a prefix before a term's colon names, by the field it searches
PREFIXES: dict[str, str] = {
    "name": "name",
    "packageid": "packageid",
    "tags": "tags",
    "author": "authors",
    "authors": "authors",
    "id": "publishedfileid",
    "publishedfileid": "publishedfileid",
    "version": "version",
    "gameversion": "gameversion",
    "notes": "notes",
}

# The metadata attribute each of a mod's own fields is read from
_FIELDS: tuple[tuple[str, str], ...] = (
    ("name", "name"),
    ("packageid", "package_id"),
    ("authors", "authors"),
    ("publishedfileid", "published_file_id"),
    ("version", "mod_version"),
    ("gameversion", "supported_versions"),
)

# The least letters a term needs before its letters are read in order
_LETTERS_IN_ORDER_FROM = 3


@dataclass(frozen=True)
class SearchTerm:
    """One term of a search: the field it searches and the text it looks
    for, as it was typed."""

    field: str
    text: str


class NotesLookup:
    """A seat's search of the notes, asked once for each text of a pass;
    a seat with no search of the notes finds none."""

    def __init__(self, search: Callable[[str], set[str]] | None) -> None:
        self._search = search
        self._hits: dict[str, set[str]] = {}

    def holds(self, text: str, path: str) -> bool:
        """Whether a note of the mod at `path` holds the text."""
        if self._search is None:
            return False
        hits = self._hits.get(text)
        if hits is None:
            hits = self._search(text)
            self._hits[text] = hits
        return path in hits


def _text(value: Any) -> str:
    """A field's value as one line: a list is joined in its order, a set
    in alphabetical order."""
    if isinstance(value, (set, frozenset)):
        return " ".join(sorted(str(item) for item in value))
    if isinstance(value, (list, tuple)):
        return " ".join(str(item) for item in value)
    return str(value or "")


def texts_of(mod: Any, tags: Iterable[str]) -> dict[str, str]:
    """A mod's texts for the search, each folded to lowercase: its name,
    package id, authors, Workshop id, both versions and its tags. The
    notes are a seat's own search, so their field stands empty here. A
    mod that is None has every field empty."""
    texts = {field: "" for field, _ in _FIELDS}
    if mod is not None:
        for field, attribute in _FIELDS:
            texts[field] = _text(getattr(mod, attribute, None))
    texts["tags"] = " ".join(str(tag) for tag in tags)
    texts["notes"] = ""
    return {field: text.casefold() for field, text in texts.items()}


def _tokens(pattern: str) -> Iterator[str]:
    """The words of a pattern, a quoted phrase kept whole without its
    quotes."""
    token: list[str] = []
    quoted = False
    for char in pattern:
        if char == '"':
            quoted = not quoted
        elif char.isspace() and not quoted:
            if token:
                yield "".join(token)
                token = []
        else:
            token.append(char)
    if token:
        yield "".join(token)


def parse_search(pattern: str) -> list[SearchTerm]:
    """The terms of a pattern: a word with a known prefix before its colon
    searches that field, and any other word searches the name."""
    terms: list[SearchTerm] = []
    for token in _tokens(pattern):
        prefix, colon, text = token.partition(":")
        field = PREFIXES.get(prefix.casefold()) if colon else None
        if field is None:
            terms.append(SearchTerm("name", token))
        else:
            terms.append(SearchTerm(field, text))
    return terms


def _letters_in_order(needle: str, line: str) -> bool:
    """Whether every letter of the term stands in `line`, in order."""
    position = 0
    for letter in needle:
        position = line.find(letter, position)
        if position < 0:
            return False
        position += 1
    return True


def _found_by_letters(needle: str, haystack: str) -> bool:
    """Whether the term is the initials of the field's words in order, or
    the letters of one of its words with some skipped."""
    words = [word for word in haystack.split() if word]
    initials = "".join(word[0] for word in words)
    return _letters_in_order(needle, initials) or any(
        _letters_in_order(needle, word) for word in words
    )


def _close_to_a_word(needle: str, words: Sequence[str]) -> bool:
    """Whether a term of letters alone differs from one word of the field
    by a typo. RimSort's own thresholds of its search of the notes."""
    threshold = 80 if len(needle) > 5 else 70
    return any(fuzz.ratio(needle, word) >= threshold for word in words)


def term_matches(term: SearchTerm, texts: dict[str, str]) -> bool:
    """Whether a term holds for a mod whose texts these are: its text is
    part of its field, its letters stand in order there, or it is one typo
    away from a word of the field. A term with a digit or a dot in it, a
    version or an id, is found as typed, and a term with no text holds
    for every mod."""
    needle = term.text.casefold().strip()
    if not needle:
        return True
    haystack = texts.get(term.field, "")
    if needle in haystack:
        return True
    words = [word for word in haystack.split() if word]
    if len(needle) >= _LETTERS_IN_ORDER_FROM and (
        _letters_in_order(needle, "".join(word[0] for word in words))
        or any(_letters_in_order(needle, word) for word in words)
    ):
        return True
    return needle.isalpha() and _close_to_a_word(needle, words)


def terms_match(
    terms: Sequence[SearchTerm],
    texts: dict[str, str],
    notes_hold: Callable[[str], bool] | None = None,
    names_take_notes: bool = False,
) -> bool:
    """Whether every term holds for a mod whose texts these are.

    A notes term is answered by `notes_hold`, the seat's own search of the
    notes; a name term asks the notes too where `names_take_notes` says so.
    """
    for term in terms:
        if not term.text.strip():
            continue
        if term.field == "notes":
            if notes_hold is None or not notes_hold(term.text):
                return False
        elif term_matches(term, texts):
            continue
        elif not (
            term.field == "name"
            and names_take_notes
            and notes_hold is not None
            and notes_hold(term.text)
        ):
            return False
    return True
