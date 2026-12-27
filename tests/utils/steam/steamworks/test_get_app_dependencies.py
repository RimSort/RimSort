"""
Standalone test for Steamworks GetAppDependencies.

Queries DLC dependency data for given PublishedFileIDs directly via Steamworks,
without running the full DB Builder pipeline.

Usage:
    python tests/utils/steam/steamworks/test_get_app_dependencies.py <pfid1> [pfid2] ...
    python tests/utils/steam/steamworks/test_get_app_dependencies.py --db <path> [--limit N] [--in-flight N]
"""

import json
import sys
import time
from collections import Counter
from datetime import timedelta
from pathlib import Path

# Ensure project root is on sys.path for imports
# Supports running as `python path/to/this_script.py` from any cwd
_script_dir = Path(__file__).resolve().parent
_project_root = _script_dir.parents[3]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from app.utils.steam.availability import check_steam_available
from app.utils.steam.steamworks.wrapper import (
    APP_DEPENDENCIES_IN_FLIGHT,
    query_app_dependencies,
)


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
    in_flight = APP_DEPENDENCIES_IN_FLIGHT

    # Parse --db, --limit, and --in-flight flags, collect remaining as positional pfids
    remaining: list[str] = []
    i = 0
    while i < len(args):
        if args[i] == "--db" and i + 1 < len(args):
            db_path = args[i + 1]
            i += 2
        elif args[i] == "--limit" and i + 1 < len(args):
            limit = int(args[i + 1])
            i += 2
        elif args[i] == "--in-flight" and i + 1 < len(args):
            in_flight = int(args[i + 1])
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
            "       python test_get_app_dependencies.py --db <path> [--limit N] [--in-flight N]"
        )
        print("Example: python test_get_app_dependencies.py 2892354813 2966480207")
        print(
            "         python test_get_app_dependencies.py --db steamDB.json --limit 100"
        )
        sys.exit(1)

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

    print(f"Querying with up to {in_flight} request(s) in flight...")
    results: dict[int, list[int]] = {}
    errors: dict[int, str] = {}
    received = 0
    pauses = 0
    for result in query_app_dependencies(pfids, str(_project_root), in_flight):
        if isinstance(result, timedelta):
            pauses += 1
            at = time.monotonic() - start
            print(f"  Refused after {received} results, {at:.1f}s: pausing {result}")
            continue
        pfid, app_ids, error = result
        received += 1
        if error is not None:
            errors[pfid] = error
        elif app_ids:
            results[pfid] = app_ids

    elapsed = time.monotonic() - start

    # Print results
    print()
    deps_found = len(results.keys())
    print(f"Total time: {elapsed:.1f}s")
    print(f"Throughput: {total / elapsed:.2f} pfids/sec")
    print(f"Received: {received}/{total}, of which {len(errors)} failed")
    print(f"Pauses: {pauses}")
    for message, count in Counter(errors.values()).items():
        print(f"  {count} x {message}")
    print(f"Non-empty deps stored: {deps_found}/{total}")
    print(
        f"Estimated full DB (55k) with {in_flight} in flight: "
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
