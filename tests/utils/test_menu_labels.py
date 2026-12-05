"""The labels of the menus RimSort fills from tuples are marked for the
translation tool. The tool cannot see a string that only sits in a
tuple, and without the mark a translator is never shown it."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import pytest

from app.utils import mod_marks, sounds
from app.utils.color_vision import DEFICIENCIES

APP = Path(__file__).resolve().parents[2] / "app"


@pytest.mark.parametrize(
    ("module", "labels"),
    [
        ("utils/color_vision.py", DEFICIENCIES),
        ("utils/mod_marks.py", mod_marks.SORTING_METHODS),
        ("utils/sounds.py", sounds.SOUND_SETS),
    ],
    ids=["deficiencies", "sorting methods", "sound sets"],
)
def test_every_menu_label_is_marked_for_the_translation_tool(
    module: str, labels: Sequence[tuple[str, str]]
) -> None:
    source = (APP / module).read_text(encoding="utf-8")

    for label, _identifier in labels:
        assert f'QT_TRANSLATE_NOOP("SettingsDialog", "{label}")' in source
