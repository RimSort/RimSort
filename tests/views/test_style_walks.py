"""A style, stylesheet, palette or font change makes Qt walk a copy of
every widget, and Python still runs inside that walk (a changeEvent, an
event filter). A widget the cycle collector takes there is a dangling
entry in Qt's copy, and the walk dies on it with an access violation, so
the suite's walks settle the collector before they start and keep it off
until they end."""

from __future__ import annotations

import gc
import weakref
from typing import Any, ClassVar

import pytest
from PySide6.QtCore import QEvent
from PySide6.QtWidgets import QApplication, QWidget
from pytestqt.qtbot import QtBot


class _Ring:
    """An object that only the cycle collector takes away"""

    myself: _Ring


class _WalkProbe(QWidget):
    """A widget that writes down, at each style change it is sent, whether
    the cycle collector was running"""

    collector_running: ClassVar[list[bool]] = []

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.StyleChange:
            self.collector_running.append(gc.isenabled())


def _old_ring_left_to_the_collector() -> weakref.ReferenceType[_Ring]:
    """A ring nobody holds from outside, grown old, so that only a full
    collection takes it"""
    ring = _Ring()
    ring.myself = ring
    gc.collect()
    gone = weakref.ref(ring)
    del ring
    assert gone() is not None
    return gone


@pytest.mark.parametrize("road", ["setStyle", "setStyleSheet", "setPalette", "setFont"])
def test_a_change_takes_the_collector_s_rings_before_qt_walks(
    qapp: QApplication, road: str
) -> None:
    """What only the collector can take is taken before the walk, never
    inside it"""
    enabled = gc.isenabled()
    gc.enable()
    try:
        gone = _old_ring_left_to_the_collector()
        argument: Any = {
            "setStyle": "Fusion",
            "setStyleSheet": qapp.styleSheet(),
            "setPalette": qapp.palette(),
            "setFont": qapp.font(),
        }[road]

        getattr(qapp, road)(argument)

        assert gone() is None
    finally:
        if not enabled:
            gc.disable()


def test_the_walk_runs_with_the_collector_off(qapp: QApplication, qtbot: QtBot) -> None:
    """No collection can land inside the walk, whatever it would take"""
    enabled = gc.isenabled()
    gc.enable()
    probe = _WalkProbe()
    qtbot.addWidget(probe)
    probe.collector_running.clear()
    try:
        qapp.setStyle("Fusion")
    finally:
        if not enabled:
            gc.disable()

    assert probe.collector_running
    assert not any(probe.collector_running)
