"""
Steamworks API processes

Everything here talks to the running Steam client through ``rimsort_native.steam``.
The Steamworks API is global to a process and has to be shut down afterwards, so
each task runs in a process of its own:

- run_subscription_action: subscribe to, unsubscribe from or resubscribe to mods
- SteamworksGameLaunch: launch RimWorld with the Steamworks API initialized
- query_app_dependencies: query mods' DLC dependencies

Reference: https://partner.steamgames.com/doc/api/ISteamUGC
"""

from __future__ import annotations

import os
from collections.abc import Callable, Generator, Sequence
from dataclasses import dataclass
from datetime import timedelta
from multiprocessing import Event, Pipe, Process
from multiprocessing.synchronize import Event as EventType
from pathlib import Path
from time import monotonic
from typing import Literal, Protocol

from loguru import logger
from rimsort_native.steam import SteamClient, SteamError, SteamInitError

from app.utils.generic import launch_game_process

SubscriptionAction = Literal["subscribe", "unsubscribe", "resubscribe"]
SUBSCRIPTION_ACTIONS: tuple[SubscriptionAction, ...] = (
    "subscribe",
    "unsubscribe",
    "resubscribe",
)

# Limits on the load that dependency queries put on the Steam client, which
# stalls (``pipes.cpp`` errors) if it gets too many requests: how many can await
# an answer, and how often to check for answers and send more
APP_DEPENDENCIES_IN_FLIGHT = 64
APP_DEPENDENCIES_POLL_INTERVAL = timedelta(seconds=0.1)
APP_DEPENDENCIES_TIMEOUT = timedelta(seconds=20)

# How many seconds a subscription process can go without checking whether to stop,
# once asked to. Steam's library can block for minutes if the Steam client crashes
UNRESPONSIVE_TIMEOUT = 5.0

# A mod, the AppIDs it depends on, and the error if the query failed
AppDependencies = tuple[int, list[int], str | None]


class AppDependenciesSender(Protocol):
    """The sending end of a pipe, whose class differs between platforms."""

    def send(self, obj: AppDependencies | timedelta, /) -> None: ...


def _connect() -> SteamClient | None:
    """Connect to the Steam client, logging the reason if that fails."""
    try:
        return SteamClient()
    except SteamInitError as e:
        logger.warning(f"Unable to initialize Steamworks API: {e}")
        logger.warning(
            "If you are a Steam user, please check that Steam is running and that you are logged in..."
        )
        return None


class SteamworksAppDependenciesQuery(Process):
    """Query mods' AppID dependencies, sending each result through a pipe.

    Use :func:`query_app_dependencies` to run it.
    """

    def __init__(
        self,
        pfids: Sequence[int],
        results: AppDependenciesSender,
        working_directory: str,
        max_in_flight: int = APP_DEPENDENCIES_IN_FLIGHT,
    ) -> None:
        """
        :param pfids: The mods to query.
        :param results: Where to send an ``AppDependencies`` for each mod, and the
            length of each pause.
        :param working_directory: Folder containing ``steam_appid.txt``.
        :param max_in_flight: How many requests can await an answer at once.
        """
        Process.__init__(self)
        self.pfids = pfids
        self.results = results
        self.working_directory = working_directory
        self.max_in_flight = max_in_flight

    def run(self) -> None:
        """Execute the query, stopping early if the receiver closes the pipe."""
        os.chdir(self.working_directory)
        client = _connect()
        if client is None:
            return
        try:
            client.app_dependencies(
                self.pfids,
                self.max_in_flight,
                APP_DEPENDENCIES_TIMEOUT,
                APP_DEPENDENCIES_POLL_INTERVAL,
                lambda pfid, app_ids, error: self.results.send((pfid, app_ids, error)),
                self.results.send,
            )
        except BrokenPipeError:
            logger.info("GetAppDependencies query cancelled")
        except SteamError as e:
            logger.error(f"GetAppDependencies query stopped: {e}")
        finally:
            client.shutdown()


def query_app_dependencies(
    pfids: Sequence[int],
    working_directory: str,
    max_in_flight: int = APP_DEPENDENCIES_IN_FLIGHT,
) -> Generator[AppDependencies | timedelta]:
    """
    Query mods' AppID dependencies in a separate process.

    Yields results as they arrive, in any order. If Steam refuses requests, such as
    for exceeding a rate limit, yields how long the query pauses before it tries those
    mods again. If Steam is not available, stops answering or keeps refusing, or the
    process dies, there are fewer results than mods.

    :param pfids: The mods to query.
    :param working_directory: Folder containing ``steam_appid.txt``.
    :param max_in_flight: How many requests can await an answer at once.
    """
    receiver, sender = Pipe(duplex=False)
    process = SteamworksAppDependenciesQuery(
        pfids, sender, working_directory, max_in_flight
    )
    process.start()
    # Only the process may hold the sending end, or its exit would go unnoticed
    sender.close()
    try:
        while True:
            try:
                yield receiver.recv()
            except EOFError:
                return
    finally:
        receiver.close()
        process.join()


class SteamworksGameLaunch(Process):
    """Launch the game with the Steamworks API initialized."""

    def __init__(self, game_install_path: str, run_args: str = "") -> None:
        """
        :param game_install_path: is a string path to the game folder
        :param run_args: is a string representing the args to pass to the generated executable path
        """
        Process.__init__(self)
        self.game_install_path = game_install_path
        self.run_args = run_args

    def run(self) -> None:
        """Launch the game, whether or not Steam is available."""
        logger.info("Initializing Steamworks API and launching game executable")
        client = _connect()
        try:
            launch_game_process(
                game_install_path=Path(self.game_install_path), run_args=self.run_args
            )
        finally:
            if client is not None:
                client.shutdown()


@dataclass(frozen=True)
class SubscriptionEvent:
    """Something that happened to one mod during a subscription action.

    ``downloaded`` and ``total`` are in bytes, and only set for ``"progress"``.
    """

    kind: str
    operation: str
    pfid: int
    error: str | None = None
    downloaded: int = 0
    total: int = 0


class SubscriptionEventSender(Protocol):
    """The sending end of a pipe, whose class differs between platforms."""

    def send(self, obj: SubscriptionEvent, /) -> None: ...


@dataclass(frozen=True)
class WorkshopCleanup:
    """Which files of mods to delete, so that Steam downloads them afresh."""

    #: The folder that has a subfolder for each mod
    workshop_path: Path
    keep_dds: bool


def run_subscription_action(
    action: SubscriptionAction,
    pfids: Sequence[int | str],
    on_event: Callable[[SubscriptionEvent], object] = lambda _: None,
    is_stopped: Callable[[], bool] = lambda: False,
    cleanup: WorkshopCleanup | None = None,
    journal: Path | None = None,
) -> None:
    """Run a subscription action in a separate process and wait for it to end.

    :param action: Operation to perform.
    :param pfids: The mods to process.
    :param on_event: Called with everything that happens to a mod.
    :param is_stopped: Whether to stop early. Mods that were not reached are left as
        they are. If the process is stuck, it is killed.
    :param cleanup: Which files of each mod to delete when resubscribing.
    :param journal: Where to record the mods that are being resubscribed to.
    """
    receiver, sender = Pipe(duplex=False)
    stop = Event()
    responding = Event()
    process = SteamworksSubscriptionHandler(
        action, pfids, sender, stop, responding, cleanup, journal
    )
    process.start()
    # Only the process may hold the sending end, or its exit would go unnoticed
    sender.close()
    last_response = monotonic()
    is_deleting = False
    try:
        while True:
            if is_stopped():
                stop.set()
            try:
                event = receiver.recv() if receiver.poll(0.2) else None
            except EOFError, BrokenPipeError:
                break
            if event is not None:
                is_deleting = (event.kind, event.operation) == ("requested", "delete")
                on_event(event)
            # Deleting many files can take long, and should not be cut short
            if (
                event is not None
                or is_deleting
                or responding.is_set()
                or not stop.is_set()
            ):
                responding.clear()
                last_response = monotonic()
            elif monotonic() - last_response > UNRESPONSIVE_TIMEOUT:
                logger.warning(f"Steam does not respond. Aborting {action}.")
                process.kill()
                break
    finally:
        receiver.close()
        process.join()


class SteamworksSubscriptionHandler(Process):
    """
    Handles Steam Workshop mod subscription operations.

    Resubscribing unsubscribes from a mod, subscribes again and downloads it before
    going on to the next (see GitHub issue #1460). The sequence and its timing are in the
    ``rimsort-core`` crate.

    Use :func:`run_subscription_action` to run it.
    """

    def __init__(
        self,
        action: SubscriptionAction,
        pfid_or_pfids: int | str | Sequence[int | str],
        events: SubscriptionEventSender | None = None,
        stop: EventType | None = None,
        responding: EventType | None = None,
        cleanup: WorkshopCleanup | None = None,
        journal: Path | None = None,
    ) -> None:
        """
        :param action: Operation to perform.
        :param pfid_or_pfids: The mod or mods to process.
        :param events: Where to send what happens to each mod.
        :param stop: Set to not resubscribe to any more mods.
        :param responding: Set whenever the process checks ``stop``.
        :param cleanup: Which files of each mod to delete when resubscribing.
        :param journal: Where to record the mods that are being resubscribed to.
        :raises ValueError: If action is not one of the valid types.
        """
        Process.__init__(self)
        if action not in SUBSCRIPTION_ACTIONS:
            raise ValueError(
                f"Invalid action '{action}'. Must be one of {SUBSCRIPTION_ACTIONS}"
            )
        self.action: SubscriptionAction = action
        self.pfid_or_pfids: list[int | str] = (
            [pfid_or_pfids]
            if isinstance(pfid_or_pfids, int | str)
            else list(pfid_or_pfids)
        )
        self.events = events
        self.stop = stop
        self.responding = responding
        self.cleanup = cleanup
        self.journal = journal

    def run(self) -> None:
        """Perform the operation and wait for Steam to confirm it."""
        total = len(self.pfid_or_pfids)
        logger.info(f"Starting {self.action} for {total} mod(s)")
        client = _connect()
        if client is None:
            logger.error(f"Steam is not available. Aborting {self.action}.")
            return
        try:
            outcomes = client.run_subscriptions(
                self.action,
                [int(pfid) for pfid in self.pfid_or_pfids],
                self._on_event,
                self._on_progress,
                self._should_stop,
                delete_from=self.cleanup.workshop_path if self.cleanup else None,
                keep_extension="dds"
                if self.cleanup and self.cleanup.keep_dds
                else None,
                journal=self.journal,
            )
        except Exception:
            logger.exception(f"Error during subscription action {self.action}")
        else:
            failed = sum(error is not None for _, _, error in outcomes)
            log = logger.warning if failed else logger.info
            log(
                f"Finished {self.action}: {len(outcomes)} operation(s), {failed} failed"
            )
        finally:
            client.shutdown()

    def _should_stop(self) -> bool:
        if self.responding is not None:
            self.responding.set()
        return self.stop is not None and self.stop.is_set()

    def _on_event(
        self, event: str, operation: str, pfid: int, error: str | None
    ) -> None:
        """Log and send the progress of one operation on one mod."""
        if error is not None:
            logger.warning(f"{operation.capitalize()} failed for {pfid}: {error}")
        else:
            logger.info(f"{operation.capitalize()} {event} for {pfid}")
        self._send(SubscriptionEvent(event, operation, pfid, error))

    def _on_progress(self, pfid: int, downloaded: int, total: int) -> None:
        """Send how far a download is."""
        self._send(
            SubscriptionEvent(
                "progress", "download", pfid, downloaded=downloaded, total=total
            )
        )

    def _send(self, event: SubscriptionEvent) -> None:
        if self.events is not None:
            self.events.send(event)
