"""
Standalone test for Steamworks GetAppDependencies.

Queries DLC dependency data for given PublishedFileIDs directly via Steamworks,
without running the full DB Builder pipeline.

Usage:
    python tests/utils/steam/steamworks/test_get_app_dependencies.py <pfid1> [pfid2] ...
    python tests/utils/steam/steamworks/test_get_app_dependencies.py --db <path> [--limit N] [--workers N]
"""

import json
import os
import sys
import time
from multiprocessing import Lock, Pool
from pathlib import Path

# Ensure project root is on sys.path for imports
# Supports running as `python path/to/this_script.py` from any cwd
_script_dir = Path(__file__).resolve().parent
_project_root = _script_dir.parents[3]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from app.utils.generic import chunks
from app.utils.steam.availability import check_steam_available
from app.utils.steam.steamworks.wrapper import (
    SteamworksAppDependenciesQuery,
    _pool_init_worker,
)

# Seconds between checks for each result
POLL_INTERVAL = 0.1


def _parse_pfids(raw: list[str]) -> list[int]:
    """Parse PublishedFileIDs from CLI args."""
    pfids: list[int] = []
    for arg in raw:
        arg = arg.strip()
        if not arg.isdigit():
            print(f"  [skip] Skipping invalid pfid: {arg}")
            continue
        pfids.append(int(arg))
    return pfids


def print_result(pfid: int, deps: list[int]) -> None:
    """Print a single query result in a readable format."""
    resolved = [str(a) for a in deps if str(a) in RIMWORLD_DLC_METADATA]
    unresolved = [str(a) for a in deps if str(a) not in RIMWORLD_DLC_METADATA]
    print(f"  [{pfid}] AppID dependencies ({len(deps)} total):")
    if resolved:
        print(f"         RimWorld DLCs: {', '.join(resolved)}")
    if unresolved:
        print(f"         Other AppIDs:  {', '.join(unresolved)}")
    if not deps:
        print("         (none)")


# Inline minimal DLC metadata for display — mirrors RIMWORLD_DLC_METADATA
RIMWORLD_DLC_METADATA: dict[str, dict[str, str]] = {
    "871780": {"name": "RimWorld - Royalty"},
    "1149640": {"name": "RimWorld - Ideology"},
    "1826140": {"name": "RimWorld - Biotech"},
    "2384480": {"name": "RimWorld - Anomaly"},
}


def main() -> None:
    args = sys.argv[1:]
    db_path: str | None = None
    limit = 0
    workers = 1

    # Parse --db, --limit, and --workers flags, collect remaining as positional pfids
    remaining: list[str] = []
    i = 0
    while i < len(args):
        if args[i] == "--db" and i + 1 < len(args):
            db_path = args[i + 1]
            i += 2
        elif args[i] == "--limit" and i + 1 < len(args):
            limit = int(args[i + 1])
            i += 2
        elif args[i] == "--workers" and i + 1 < len(args):
            workers = int(args[i + 1])
            i += 2
        else:
            remaining.append(args[i])
            i += 1

    pfids: list[int] = []

    # Load from database if --db provided
    if db_path:
        with open(db_path) as f:
            db = json.load(f)
        all_pfids = [int(k) for k in db.get("database", {}) if len(k) > 8]
        all_pfids.sort()
        if limit > 0:
            all_pfids = all_pfids[:limit]
        pfids.extend(all_pfids)
        print(f"Loaded {len(all_pfids)} PfIDs from {db_path}")

    # Append positional pfids
    pfids.extend(_parse_pfids(remaining))

    pfids = list(dict.fromkeys(pfids))  # deduplicate preserving order
    if not pfids:
        print("Usage: python test_get_app_dependencies.py <pfid1> [pfid2] ...")
        print(
            "       python test_get_app_dependencies.py --db <path> [--limit N] [--workers N]"
        )
        print("Example: python test_get_app_dependencies.py 2892354813 2966480207")
        print(
            "         python test_get_app_dependencies.py --db steamDB.json --limit 100"
        )
        sys.exit(1)

    print(f"PublishedFileIDs to query: {pfids}")
    print()

    # Check Steam availability
    print("Checking Steam availability...")
    if not check_steam_available(status_callback=lambda m: print(f"  {m}")):
        print("[FAIL] Steam is not available. Aborting.")
        sys.exit(1)
    print("OK Steam available")
    print()

    total = len(pfids)
    print(f"PublishedFileIDs to query: {total}")
    print()

    start = time.monotonic()

    if workers > 1:
        # --- Parallel Pool path (mirrors webapi/wrapper.py) ---
        print(f"Using {workers} worker(s) with multiprocessing Pool")
        CHUNK_SIZE = max(
            1, total // (workers * 2)
        )  # 2 chunks per worker for load balancing
        pfid_chunks = list(chunks(pfids, limit=CHUNK_SIZE))
        queries = [
            SteamworksAppDependenciesQuery(
                pfid_or_pfids=[int(pfid) for pfid in chunk],
                interval=POLL_INTERVAL,
            )
            for chunk in pfid_chunks
        ]
        print(f"Split into {len(queries)} chunks (size={CHUNK_SIZE})")

        pfids_appid_deps: dict[int, list[int]] = {}
        init_lock = Lock()
        with Pool(
            processes=workers,
            initializer=_pool_init_worker,
            initargs=(str(_project_root), init_lock),
        ) as pool:
            for i, chunk_result in enumerate(
                pool.imap_unordered(SteamworksAppDependenciesQuery.run, queries)
            ):
                if chunk_result is not None:
                    pfids_appid_deps.update(chunk_result)
                print(
                    f"  Chunk {i + 1}/{len(queries)} completed ({len(chunk_result or [])} results)"
                )

        results = pfids_appid_deps
    else:
        # --- Sequential single-process path ---
        print(f"Querying {total} pfid(s)...")
        os.chdir(_project_root)  # for steam_appid.txt
        result = SteamworksAppDependenciesQuery(pfids, interval=POLL_INTERVAL).run()
        if result is None:
            print("[FAIL] Steamworks initialization failed. Aborting.")
            sys.exit(1)
        results = result

    elapsed = time.monotonic() - start

    # Print results
    print()
    deps_found = len(results.keys())
    print(f"Total time: {elapsed:.1f}s")
    print(f"Throughput: {total / elapsed:.2f} pfids/sec")
    print(f"Non-empty deps stored: {deps_found}/{total}")
    print(
        f"Estimated full DB (55k) with {workers} worker(s): "
        f"{(55000 * elapsed / total) / 60:.1f} min"
    )
    if total > 20:
        all_dlc_deps = sum(
            1
            for d in results.values()
            if any(str(a) in RIMWORLD_DLC_METADATA for a in d)
        )
        print(f"  Mods with known DLC deps: {all_dlc_deps}")
        print(
            f"  Mods with unknown AppID deps: {sum(1 for d in results.values() if any(str(a) not in RIMWORLD_DLC_METADATA for a in d))}"
        )
        print()
        if results:
            print("  Sample results (first 20):")
            for pfid in list(results.keys())[:20]:
                deps = results.get(pfid, [])
                print_result(pfid, deps)
    else:
        print()
        for pfid in pfids:
            deps = results.get(pfid, [])
            print_result(pfid, deps)

    print("Done.")


if __name__ == "__main__":
    main()
