"""Controller for resubscribing to Workshop mods."""

from collections.abc import Callable, Sequence
from html import escape
from threading import Event
from typing import Literal

from loguru import logger
from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtWidgets import QWidget

from app.controllers.metadata_controller import MetadataController
from app.utils.mod_utils import find_mod_name_from_pfid
from app.utils.steam.steamworks.resubscribe import ResubscribeStatus, resubscribe
from app.utils.steam.steamworks.wrapper import WorkshopCleanup
from app.views import dialogue
from app.views.resubscribe_dialog import ResubscribeDialog

MAX_FAILURES_SHOWN = 10


class ResubscribeController(QObject):
    """Resubscribes to mods, showing the progress in a dialog.

    For each resubscribe, call :meth:`prepare`, then :meth:`run` in a worker thread
    while a loading animation is shown, then :meth:`finish`. Everything but
    :meth:`run` belongs to the GUI thread.
    """

    _progressed = Signal(ResubscribeStatus)

    def __init__(
        self, metadata_controller: MetadataController, window: Callable[[], QWidget]
    ) -> None:
        """
        :param metadata_controller: Told which mods are incomplete for now.
        :param window: Returns the window to show dialogs on.
        """
        super().__init__()
        self.metadata_controller = metadata_controller
        self._window = window
        self._active = False
        self._stopped = Event()
        self._names: dict[int, str] = {}
        self._failures: dict[int, str] = {}
        self._dialog: ResubscribeDialog | None = None
        self._progressed.connect(self._on_progressed)

    def prepare(self, pfids: Sequence[int | str]) -> None:
        """Get ready to resubscribe to mods."""
        self._active = True
        self._stopped.clear()
        self._failures = {}
        # Mods that fail are no longer in the metadata after a refresh
        self._names = {
            int(pfid): find_mod_name_from_pfid(pfid) or str(pfid) for pfid in pfids
        }

    def run(
        self,
        pfids: Sequence[int | str],
        delete: Literal["none", "all_but_dds", "all"] = "none",
    ) -> None:
        """Resubscribe to mods and wait until that is done or stopped.

        :param pfids: The mods to process.
        :param delete: Which files of the mods to delete, so that Steam downloads
            them again.
        """
        workshop_path = self.metadata_controller.metadata_mediator.workshop_mods_path
        cleanup = None
        incomplete: frozenset[str] = frozenset()
        if workshop_path is not None:
            incomplete = frozenset(str(workshop_path / str(pfid)) for pfid in pfids)
            if delete != "none":
                cleanup = WorkshopCleanup(
                    workshop_path, keep_dds=delete == "all_but_dds"
                )
        self.metadata_controller.mods_being_resubscribed = incomplete
        try:
            self._failures = resubscribe(
                pfids, cleanup, self._progressed.emit, self._stopped.is_set
            )
        except Exception as e:
            logger.exception("Error while resubscribing")
            self._failures = {int(pfid): str(e) for pfid in pfids}
        finally:
            self.metadata_controller.mods_being_resubscribed = frozenset()

    def finish(self) -> None:
        """Close the dialog, once :meth:`run` has returned or was not called."""
        self._active = False
        if self._dialog is not None:
            self._dialog.hide()
            self._dialog.deleteLater()
            self._dialog = None

    @Slot()
    def stop(self) -> None:
        """Cut a resubscribe short.

        Mods that were not reached yet are left as they are, and Steam is left to
        finish the current download.
        """
        self._stopped.set()

    def show_failures(self) -> None:
        """Tell the user which mods Steam did not subscribe to or download, if any."""
        if not self._failures:
            return
        lines = [escape(self._names[pfid]) for pfid in self._failures]
        if len(lines) > MAX_FAILURES_SHOWN:
            more = self.tr("...and {count} more").format(
                count=len(lines) - MAX_FAILURES_SHOWN
            )
            lines = [*lines[:MAX_FAILURES_SHOWN], more]
        dialogue.show_warning(
            title=self.tr("Resubscribe incomplete"),
            text=self.tr(
                "Steam did not finish resubscribing to {count} mod(s)."
            ).format(count=len(self._failures)),
            information=self.tr(
                "Mods that were not reached are unchanged. For the others, check the "
                "downloads in Steam, then refresh."
            )
            + "<br><br>"
            + "<br>".join(lines),
            details="\n".join(
                f"{self._names[pfid]} ({pfid}): {error}"
                for pfid, error in self._failures.items()
            ),
        )

    @Slot(ResubscribeStatus)
    def _on_progressed(self, status: ResubscribeStatus) -> None:
        # Can still arrive after the window was closed
        if not self._active:
            return
        if self._dialog is None:
            # Created only now, as starting the animation disables every widget
            self._dialog = ResubscribeDialog(self._window())
            self._dialog.stop_requested.connect(self.stop)
            self._dialog.show()
        name = None if status.current is None else self._names.get(status.current)
        self._dialog.update_status(status, name)
