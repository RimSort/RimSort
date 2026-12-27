"""The compiled ``rimsort-native`` crate.

Keep in sync with its exports; ``tests/native/test_stubs.py`` runs stubtest
against the built module.
"""

from collections.abc import Callable, Sequence
from datetime import timedelta
from os import PathLike
from typing import Literal, final

__all__ = [
    "CircularDependencyError",
    "SteamClient",
    "SteamError",
    "SteamInitError",
    "dir_size",
    "find_cycles",
    "forget_resubscribes",
    "topo_levels",
    "unfinished_resubscribes",
]

class CircularDependencyError(ValueError):
    """The dependency graph has a cycle, so it cannot be sorted."""

class SteamError(RuntimeError):
    """A request to the Steam client failed."""

class SteamInitError(SteamError):
    """The Steamworks API could not be initialised."""

@final
class SteamClient:
    """A connection to the running Steam client.

    A process can have one at a time: the Steamworks API is global to it. Every
    method releases the GIL, and raises :class:`SteamError` if the client was
    shut down or is in use by another call.
    """

    def __new__(cls) -> SteamClient:
        """Connect to Steam, as the app in ``steam_appid.txt`` in the working directory.

        :raises SteamInitError: If Steam is not running or refuses.
        """

    def run_subscriptions(
        self,
        action: Literal["subscribe", "unsubscribe", "resubscribe"],
        ids: Sequence[int],
        on_event: Callable[[str, str, int, str | None], object],
        on_progress: Callable[[int, int, int], object],
        should_stop: Callable[[], bool],
        *,
        delete_from: str | PathLike[str] | None = None,
        keep_extension: str | None = None,
        journal: str | PathLike[str] | None = None,
    ) -> list[tuple[str, int, str | None]]:
        """Run ``action`` on the Workshop items ``ids`` and wait for the results.

        Unsubscribing takes a few seconds longer than Steam needs to answer, as it
        is repeated for items that Steam subscribes to again by itself.

        Resubscribing unsubscribes from each item, subscribes to it again and
        downloads it before going on to the next. Steam only downloads files that are
        missing or outdated. To download all of them, pass the folder that has a
        subfolder for each item as ``delete_from``. The files of an item are deleted
        while it is unsubscribed from, except those with ``keep_extension``, such as
        ``"dds"``. If that fails, the item is still downloaded. If Steam does not
        answer, or a download does not progress for 15 minutes, or once
        ``should_stop`` returns true, the remaining items are left as they are.
        ``should_stop`` is called often, but only has an effect between items and
        during downloads.

        Resubscribing records each item in the file ``journal`` before touching it, for
        :func:`unfinished_resubscribes`. If that fails, the item is left as it is.

        ``on_event`` is called with ``"requested"``, just before the request, or
        ``"finished"``, the operation (``"subscribe"``, ``"unsubscribe"``, ``"delete"``
        or ``"download"``), the item, and the error message if it failed.
        ``on_progress`` is called as downloads get further, with the item, the bytes
        downloaded and the total, which is 0 until Steam knows it. If any of them
        raises, no more items are processed, and the exception is passed on at the
        end.

        :return: The operation, item and error message, if any, of every
            request. A download without an error means that the item is installed.
        :raises ValueError: If ``action`` is not valid.
        """

    def app_dependencies(
        self,
        ids: Sequence[int],
        max_in_flight: int,
        timeout: timedelta,
        poll_interval: timedelta,
        on_result: Callable[[int, list[int], str | None], object],
        on_pause: Callable[[timedelta], object],
    ) -> None:
        """Look up the IDs of the apps, such as DLC, that Workshop items require.

        Sends up to ``max_in_flight`` requests at once, and checks for answers
        every ``poll_interval``. ``on_result`` is called for each item as its
        answer arrives, in any order, with the item, its app IDs (Steam reports
        at most 32) and the error message if it failed or passed ``timeout``.

        If Steam refuses requests, such as for exceeding a rate limit, the query
        pauses and then tries those items again. ``on_pause`` is called with the
        length of each pause. If a callback raises, the query stops and the
        exception is passed on.

        :raises ValueError: If ``max_in_flight`` is 0.
        :raises SteamError: If Steam stops answering or keeps refusing requests,
            leaving items for which ``on_result`` was not called.
        """

    def shutdown(self) -> None:
        """Disconnect from Steam. Does nothing if already disconnected."""

def dir_size(path: str | PathLike[str]) -> int:
    """Return the total size in bytes of all files under ``path``.

    Links and junctions are neither followed nor counted, and unreadable
    entries are skipped, so a missing ``path`` measures 0. Releases the GIL.
    """

def topo_levels(graph: dict[str, set[str]]) -> list[list[str]]:
    """Group the items of a dependency graph into topological levels.

    ``graph`` maps each item to the items it depends on. The first level holds
    the items with no dependencies; each later level holds the items whose
    dependencies are all in earlier levels. Items that appear only as
    dependencies are included, self-dependencies are ignored, and each level is
    in ascending order. Releases the GIL.

    :raises CircularDependencyError: If the graph has a dependency cycle.
    """

def find_cycles(graph: dict[str, set[str]]) -> list[list[str]]:
    """Return one dependency cycle per group of items that depend on each other.

    Each cycle lists items in dependency order, starting at the group's first
    item in ascending order, without repeating it; the last item depends on the
    first. Breaking every cycle reported may still leave others in the same
    group. Releases the GIL.
    """

def unfinished_resubscribes(
    journal: str | PathLike[str],
    workshop_folder: str | PathLike[str],
    keep_extension: str | None = None,
) -> list[int]:
    """Return the Workshop items to resubscribe to again, and forget the others.

    Those are the items in ``journal`` that Steam did not confirm subscribing to
    again, and those with no files in ``workshop_folder``, not counting files with
    ``keep_extension``. Steam can believe that the latter are installed.

    :raises OSError: If the journal cannot be read or written.
    """

def forget_resubscribes(journal: str | PathLike[str], ids: Sequence[int]) -> None:
    """Forget that resubscribing to the Workshop items ``ids`` did not finish.

    :raises OSError: If the journal cannot be read or written.
    """
