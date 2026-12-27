"""Resubscribing to Workshop mods, so that Steam downloads them afresh."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

from loguru import logger
from rimsort_native.steam import forget_resubscribes, unfinished_resubscribes

from app.utils.app_info import AppInfo
from app.utils.steam.steamworks.wrapper import (
    SubscriptionEvent,
    WorkshopCleanup,
    run_subscription_action,
)


@dataclass(frozen=True)
class ResubscribeStatus:
    """How far a resubscribe is."""

    total: int
    #: Which mod is being worked on, counting from 1, or 0 while connecting to Steam
    number: int = 0
    current: int | None = None
    #: How many mods are done, whether or not that succeeded
    finished: int = 0
    is_downloading: bool = False
    #: Bytes of the current download. The size is 0 until Steam knows it
    downloaded: int = 0
    download_size: int = 0

    @property
    def fraction(self) -> float:
        """How much is done from 0 to 1, counting every mod equally.

        Steam only knows the size of a mod once its download starts.
        """
        current = (
            min(self.downloaded / self.download_size, 1) if self.download_size else 0
        )
        return (self.finished + current) / max(self.total, 1)

    def after(self, event: SubscriptionEvent) -> ResubscribeStatus:
        """Return the status once an event has happened."""
        match event.kind, event.operation:
            case "requested", "unsubscribe":
                return ResubscribeStatus(
                    self.total, self.number + 1, event.pfid, self.finished
                )
            case "requested", "download":
                return replace(self, is_downloading=True)
            case "progress", _:
                return replace(
                    self, downloaded=event.downloaded, download_size=event.total
                )
            case "finished", "download":
                return replace(
                    self, finished=self.finished + 1, downloaded=0, download_size=0
                )
        return self


def resubscribe(
    pfids: Sequence[int | str],
    cleanup: WorkshopCleanup | None,
    on_status: Callable[[ResubscribeStatus], object],
    is_stopped: Callable[[], bool],
) -> dict[int, str]:
    """Unsubscribe from mods, subscribe again and download them, one by one.

    :param pfids: The mods to process.
    :param cleanup: Which files of each mod to delete before subscribing to it again.
        Without it, Steam only downloads files that are missing or out of date.
    :param on_status: Called at first, and whenever there is progress.
    :param is_stopped: Whether to stop early. Mods that were not reached are left as
        they are.
    :return: The errors for mods that were not subscribed to or downloaded.
    """
    unfinished = {int(pfid) for pfid in pfids}
    failures: dict[int, str] = {}
    status = ResubscribeStatus(len(unfinished))
    on_status(status)

    def on_event(event: SubscriptionEvent) -> None:
        nonlocal status
        # Not having been subscribed to a mod is no problem. If Steam keeps the
        # subscription, the download fails as well
        if event.error is not None and event.operation != "unsubscribe":
            failures[event.pfid] = event.error
        if (event.kind, event.operation) == ("finished", "download"):
            unfinished.discard(event.pfid)
        status = status.after(event)
        on_status(status)

    run_subscription_action(
        "resubscribe",
        pfids,
        on_event,
        is_stopped,
        cleanup,
        AppInfo().resubscribe_journal_file,
    )
    for pfid in unfinished:
        failures.setdefault(pfid, "The connection to Steam ended early")
    return failures


def find_unfinished(workshop_path: Path) -> list[int]:
    """Return the mods that an earlier resubscribe left without files or subscription.

    Steam can believe that mods without files are installed, and then does not
    download them by itself. Resubscribing again repairs them.

    :param workshop_path: The folder that has a subfolder for each mod.
    """
    try:
        return unfinished_resubscribes(
            AppInfo().resubscribe_journal_file, workshop_path, "dds"
        )
    except OSError:
        logger.exception("Unable to check for unfinished resubscribes")
        return []


def forget_unfinished(pfids: Sequence[int]) -> None:
    """Do not return mods from :func:`find_unfinished` any more."""
    try:
        forget_resubscribes(AppInfo().resubscribe_journal_file, pfids)
    except OSError:
        logger.exception("Unable to forget unfinished resubscribes")
