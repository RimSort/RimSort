"""Tests for the categories file loading fallbacks.

load_categories runs during main window construction: a missing,
unreadable, or uncreatable file must fall back to the default
categories instead of raising. A damaged file is moved aside so that
the next save cannot write over the user's own.
"""

from __future__ import annotations

import locale
from collections.abc import Iterator
from pathlib import Path

import pytest

from app.utils import categories_utils as module
from app.utils.categories_utils import (
    DEFAULT_CATEGORIES,
    load_categories,
    save_categories,
)

VALID = '{"categories": [{"name": "Café", "color": "#3b82f6", "mods": ["RimWorld"]}]}'


@pytest.fixture(autouse=True)
def _nothing_refused() -> Iterator[None]:
    module._UNSAVABLE.clear()
    yield
    module._UNSAVABLE.clear()


class TestLoadCategories:
    def test_missing_file_is_created_with_defaults(self, tmp_path: Path) -> None:
        target = tmp_path / "sub" / "categories.json"
        loaded = load_categories(str(target))
        assert loaded == DEFAULT_CATEGORIES
        assert target.exists()

    def test_uncreatable_location_falls_back_to_defaults(self, tmp_path: Path) -> None:
        # A configured path whose parent is a regular file must not raise during startup
        blocker = tmp_path / "blocker"
        blocker.write_text("not a directory", encoding="utf-8")
        loaded = load_categories(str(blocker / "categories.json"))
        assert loaded == DEFAULT_CATEGORIES

    def test_invalid_structure_falls_back_to_defaults(self, tmp_path: Path) -> None:
        target = tmp_path / "categories.json"
        target.write_text("[]", encoding="utf-8")
        assert load_categories(str(target)) == DEFAULT_CATEGORIES

    def test_valid_file_loads(self, tmp_path: Path) -> None:
        target = tmp_path / "categories.json"
        target.write_text(VALID, encoding="utf-8")
        loaded = load_categories(str(target))
        assert loaded["categories"][0]["name"] == "Café"

    @pytest.mark.parametrize("encoding", ["utf-8-sig", "utf-16", "system"])
    def test_a_file_saved_in_another_encoding_loads(
        self, tmp_path: Path, encoding: str
    ) -> None:
        chosen = (
            locale.getpreferredencoding(False) if encoding == "system" else encoding
        )
        target = tmp_path / encoding / "categories.json"
        target.parent.mkdir()
        target.write_bytes(VALID.encode(chosen))
        assert load_categories(str(target))["categories"][0]["name"] == "Café"


class TestDamagedFiles:
    @pytest.mark.parametrize(
        "content",
        [
            '{"categories": [{"name": "Core", "color": "#3b82f6",}],}',
            "[]",
            b"\x81\x81 not text in any encoding",
        ],
        ids=["trailing comma", "wrong shape", "undecodable"],
    )
    def test_a_damaged_file_is_moved_aside_and_never_saved_over(
        self, tmp_path: Path, content: str | bytes
    ) -> None:
        target = tmp_path / "categories.json"
        if isinstance(content, bytes):
            target.write_bytes(content)
        else:
            target.write_text(content, encoding="utf-8")

        loaded = load_categories(str(target))

        assert loaded == DEFAULT_CATEGORIES
        assert not target.exists()
        backup, *rest = tmp_path.iterdir()
        assert rest == []
        assert backup.name.startswith("categories.corrupt-")
        assert backup.suffix == ".json"
        if isinstance(content, bytes):
            assert backup.read_bytes() == content
        else:
            assert backup.read_text(encoding="utf-8") == content
        assert save_categories(str(target), loaded)
        assert load_categories(str(target)) == DEFAULT_CATEGORIES

    def test_an_unreadable_file_is_left_as_it_is_and_never_saved_over(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        target = tmp_path / "categories.json"
        target.write_text(VALID, encoding="utf-8")
        read_bytes = Path.read_bytes
        replace = Path.replace

        def refuse_read(path: Path) -> bytes:
            if path == target:
                raise PermissionError("the file is open in another program")
            return read_bytes(path)

        def refuse_move(path: Path, destination: Path) -> Path:
            if path == target:
                raise PermissionError("the file is open in another program")
            return replace(path, destination)

        monkeypatch.setattr(Path, "read_bytes", refuse_read)
        monkeypatch.setattr(Path, "replace", refuse_move)
        assert load_categories(str(target)) == DEFAULT_CATEGORIES
        assert target.read_text(encoding="utf-8") == VALID
        assert list(tmp_path.iterdir()) == [target]
        assert not save_categories(str(target), DEFAULT_CATEGORIES)
        assert target.read_text(encoding="utf-8") == VALID

        monkeypatch.undo()
        assert load_categories(str(target))["categories"][0]["name"] == "Café"
        assert save_categories(str(target), DEFAULT_CATEGORIES)
        assert load_categories(str(target)) == DEFAULT_CATEGORIES


class TestTheDefaults:
    def test_the_defaults_handed_out_are_each_their_own_copy(
        self, tmp_path: Path
    ) -> None:
        target = tmp_path / "categories.json"
        target.write_text("[]", encoding="utf-8")
        first = load_categories(str(target))
        target.write_text("[]", encoding="utf-8")
        second = load_categories(str(target))

        first["categories"].clear()
        first["categories"].append("changed")

        assert second == DEFAULT_CATEGORIES
        core = second["categories"][0]
        assert core["name"] == "Core"
        assert core["mods"][0] == "RimWorld"
        assert "ludeon.rimworld.biotech" in core["mods"]
