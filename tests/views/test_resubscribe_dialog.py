"""Tests for the text on the progress bar of the resubscribe dialog."""

import pytest
from pytestqt.qtbot import QtBot

from app.utils.steam.steamworks.resubscribe import ResubscribeStatus
from app.views.resubscribe_dialog import ResubscribeDialog


@pytest.mark.parametrize(
    ("name", "shown"),
    [
        ("100%more 50%power %v", "100%more 50%power %v"),
        ("Two\n lines", "Two lines"),
        ("食物 Еда 🍖", "食物 Еда 🍖"),
        ("<b>Bold</b> & Co", "<b>Bold</b> & Co"),
    ],
)
def test_names_are_shown_as_they_are(qtbot: QtBot, name: str, shown: str) -> None:
    dialog = ResubscribeDialog()
    qtbot.addWidget(dialog)
    dialog.update_status(ResubscribeStatus(5, 2, 1), name)
    assert dialog.progress_bar.text() == f"Resubscribing 2 of 5: {shown}"


def test_long_names_are_cut_off(qtbot: QtBot) -> None:
    dialog = ResubscribeDialog()
    qtbot.addWidget(dialog)
    dialog.show()
    dialog.update_status(ResubscribeStatus(5, 2, 1), "Long name " * 50)
    text = dialog.progress_bar.text()
    assert text.startswith("Resubscribing 2 of 5: Long name")
    assert text.endswith("…")
    assert dialog.width() == dialog.minimumWidth()
