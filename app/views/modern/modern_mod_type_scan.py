"""Background read of each mod's C# flag for the Modern mods table."""

from __future__ import annotations

import threading

from PySide6.QtCore import QObject, Signal, Slot


class ModTypeScanWorker(QObject):
    """Reads ``c_sharp_mod`` for a batch of mods off the GUI thread.

    The first read of that property lists the mod folder, which costs
    seconds on a large install when a rebuild reads it once per row.
    ``requested`` carries ``(request_id, {uuid: mod})`` and ``result``
    carries ``(request_id, {uuid: is_csharp})``.
    """

    requested = Signal(int, dict)
    result = Signal(int, dict)

    def __init__(self) -> None:
        super().__init__()
        self._stop_requested = threading.Event()
        self.requested.connect(self._scan)

    def stop(self) -> None:
        """End a running pass before its next mod, so a close does not
        wait for the whole batch."""
        self._stop_requested.set()

    @Slot(int, dict)
    def _scan(self, request_id: int, mods: dict[str, object]) -> None:
        flags: dict[str, bool] = {}
        for uuid, mod in mods.items():
            if self._stop_requested.is_set():
                return
            # Two threads may compute this cached property at once; both
            # store the same value, so the race is harmless.
            flags[uuid] = bool(getattr(mod, "c_sharp_mod", False))
        self.result.emit(request_id, flags)


__all__ = ["ModTypeScanWorker"]
