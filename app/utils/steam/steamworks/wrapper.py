"""
Steamworks API processes

Everything here talks to the running Steam client through ``rimsort_native.steam``.
The Steamworks API is global to a process and has to be shut down afterwards, so
each task runs in a process of its own:

- SteamworksSubscriptionHandler: subscribe to, unsubscribe from or resubscribe to mods
- SteamworksGameLaunch: launch RimWorld with the Steamworks API initialized
- SteamworksAppDependenciesQuery: query mods' DLC dependencies, in a worker pool

Reference: https://partner.steamgames.com/doc/api/ISteamUGC
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from datetime import timedelta
from multiprocessing import Process
from multiprocessing.synchronize import Lock as MpLock
from pathlib import Path
from typing import Literal

from loguru import logger
from rimsort_native.steam import SteamClient, SteamError, SteamInitError

from app.utils.generic import launch_game_process

SubscriptionAction = Literal["subscribe", "unsubscribe", "resubscribe"]
SUBSCRIPTION_ACTIONS: tuple[SubscriptionAction, ...] = (
    "subscribe",
    "unsubscribe",
    "resubscribe",
)

# How many times to check for an app dependencies result before giving up
APP_DEPENDENCIES_ATTEMPTS = 100
PROGRESS_LOG_INTERVAL = 100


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


# This worker process's connection, shared by all the queries it runs
_worker_client: SteamClient | None = None


def _pool_init_worker(project_root: str, init_lock: MpLock) -> None:
    """Initialize a pool worker: connect to Steam from the project root.

    Steam reads ``steam_appid.txt`` from the working directory. *init_lock* makes
    workers connect one at a time, so that the Steam client is not overwhelmed by
    concurrent pipe registrations (``pipes.cpp`` stall).
    """
    global _worker_client
    os.chdir(project_root)
    with init_lock:
        _worker_client = _connect()


class SteamworksAppDependenciesQuery:
    """Query PublishedFileIDs for AppID dependency data using Steamworks API."""

    def __init__(self, pfid_or_pfids: int | list[int], interval: float = 1) -> None:
        """
        :param pfid_or_pfids: The mod or mods to query.
        :param interval: Seconds between checks for each result. As mods are queried
            one after another, this also limits the load on the Steam client.
        """
        self.interval = interval
        self.pfid_or_pfids = (
            pfid_or_pfids if isinstance(pfid_or_pfids, list) else [pfid_or_pfids]
        )

    def run(self) -> None | dict[int, list[int]]:
        """
        Execute the query, using this process's connection to Steam.

        :return: The AppIDs that each mod depends on, leaving out mods that have
            none or could not be queried, or None if Steam is not available.
        """
        global _worker_client
        if _worker_client is None:
            _worker_client = _connect()
            if _worker_client is None:
                return None

        total = len(self.pfid_or_pfids)
        logger.info(f"GetAppDependencies handling {total} pfid(s)")
        poll_interval = timedelta(seconds=self.interval)
        results: dict[int, list[int]] = {}
        failed = 0
        for idx, pfid in enumerate(self.pfid_or_pfids, 1):
            try:
                app_ids = _worker_client.app_dependencies(
                    pfid, poll_interval * APP_DEPENDENCIES_ATTEMPTS, poll_interval
                )
            except SteamError as e:
                failed += 1
                logger.warning(f"GetAppDependencies failed for {pfid}: {e}")
            else:
                if app_ids:
                    results[pfid] = app_ids
            if idx % PROGRESS_LOG_INTERVAL == 0:
                logger.info(f"GetAppDependencies progress: {idx}/{total}")
        logger.info(
            f"GetAppDependencies complete: {total} queried, "
            f"{len(results)} with dependencies, {failed} failed"
        )
        return results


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


class SteamworksSubscriptionHandler(Process):
    """
    Handles Steam Workshop mod subscription operations.

    Resubscribing makes Steam download the mods again: it unsubscribes from all of
    them, subscribes again and requests the downloads, with pauses in between (see
    GitHub issue #1460). The sequence and its timing are in the ``rimsort-steam`` crate.
    """

    def __init__(
        self,
        action: SubscriptionAction,
        pfid_or_pfids: int | str | Sequence[int | str],
    ) -> None:
        """
        :param action: Operation to perform.
        :param pfid_or_pfids: The mod or mods to process.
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
                self._log_event,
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

    @staticmethod
    def _log_event(event: str, operation: str, pfid: int, error: str | None) -> None:
        """Log the progress of one operation on one mod."""
        if error is not None:
            logger.warning(f"{operation.capitalize()} failed for {pfid}: {error}")
        else:
            logger.info(f"{operation.capitalize()} {event} for {pfid}")
