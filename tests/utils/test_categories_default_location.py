"""Where the categories file lives unless one is configured.

The default sits beside RimSort's other databases, in the databases
folder. A file from the earlier default, the storage's root, is carried
over the first time the default is looked for.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.utils.app_info import AppInfo
from app.utils.categories_utils import (
    default_categories_path,
    get_categories_path,
    load_categories,
)

MEMBERS: dict[str, Any] = {
    "categories": [
        {"name": "Core", "color": "#3b82f6", "mods": ["RimWorld", "example.hugs"]}
    ]
}
EMPTY: dict[str, Any] = {"categories": []}


def _write(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def _read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


class TestTheDefaultLocation:
    def test_it_is_beside_the_other_databases(self) -> None:
        expected = AppInfo().databases_folder / "categories.json"

        assert default_categories_path() == expected
        assert get_categories_path("") == expected
        assert expected.parent.is_dir()

    def test_a_configured_path_wins(self, tmp_path: Path) -> None:
        chosen = tmp_path / "shared" / "categories.json"

        assert get_categories_path(str(chosen)) == chosen

    def test_loading_creates_the_default_there(self) -> None:
        target = default_categories_path()
        assert not target.exists()

        loaded = load_categories("")

        assert _read(target) == loaded


class TestCarryingOverTheEarlierDefault:
    def test_a_file_in_the_storage_root_moves_once(self) -> None:
        former = AppInfo().app_storage_folder / "categories.json"
        _write(former, MEMBERS)
        target = default_categories_path()
        assert not target.exists()

        assert get_categories_path("") == target

        assert _read(target) == MEMBERS
        assert not former.exists()
        # A later look finds it in place and changes nothing
        assert get_categories_path("") == target
        assert _read(target) == MEMBERS

    def test_a_file_already_beside_the_databases_is_left_alone(self) -> None:
        former = AppInfo().app_storage_folder / "categories.json"
        _write(former, MEMBERS)
        target = default_categories_path()
        _write(target, EMPTY)

        assert get_categories_path("") == target

        assert _read(target) == EMPTY
        assert former.exists()

    def test_a_configured_path_moves_nothing(self, tmp_path: Path) -> None:
        former = AppInfo().app_storage_folder / "categories.json"
        _write(former, MEMBERS)
        chosen = tmp_path / "shared" / "categories.json"
        _write(chosen, EMPTY)

        assert get_categories_path(str(chosen)) == chosen

        assert former.exists()
        assert not default_categories_path().exists()
