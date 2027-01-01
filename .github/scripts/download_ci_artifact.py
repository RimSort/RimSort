"""Download a single packaged CI artifact, resuming after a broken connection."""

import argparse
import hashlib
import http.client
import json
import os
import re
import shutil
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from collections.abc import Callable
from pathlib import Path

CHUNK_SIZE = 16 * 1024 * 1024
BUFFER_SIZE = 256 * 1024
TIMEOUT = 45
TRANSFER_LIMIT = 900
RETRY_LIMIT = 10


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Do not forward the job token to a redirected URL."""

    def redirect_request(self, *args: object, **kwargs: object) -> None:
        return None


def safe_opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(NoRedirect())


def download(url: Callable[[], str], path: Path, size: int) -> None:
    """Stream byte ranges into one temporary archive, retaining partial chunks."""
    deadline = time.monotonic() + TRANSFER_LIMIT
    opener = safe_opener()
    signed = ""
    failures = 0
    with path.open("xb") as target:
        while (start := target.tell()) < size:
            if time.monotonic() >= deadline:
                raise RuntimeError("Artifact download exceeded its time limit")
            end = min(start + CHUNK_SIZE, size) - 1
            try:
                if not signed:
                    signed = url()
                request = urllib.request.Request(
                    signed, headers={"Range": f"bytes={start}-{end}"}
                )
                with opener.open(request, timeout=TIMEOUT) as response:
                    if response.status == 206:
                        expected_range = f"bytes {start}-{end}/{size}"
                        if response.headers.get("Content-Range") != expected_range:
                            raise RuntimeError("Unexpected artifact byte range")
                    elif response.status == 200 and start == 0:
                        end = size - 1
                    else:
                        raise RuntimeError("Artifact server did not honor resumption")
                    while (remaining := end + 1 - target.tell()) > 0:
                        if time.monotonic() >= deadline:
                            raise RuntimeError(
                                "Artifact download exceeded its time limit"
                            )
                        block = response.read1(min(remaining, BUFFER_SIZE))
                        if not block:
                            raise EOFError("Artifact connection ended mid-transfer")
                        target.write(block)
                failures = 0
            except urllib.error.HTTPError as error:
                error.close()
                if error.code not in {401, 403, 408, 429, 500, 502, 503, 504}:
                    raise RuntimeError(f"Artifact HTTP error {error.code}") from None
                failures = retry(failures, target.tell(), size, f"HTTP {error.code}")
                signed = ""
            except (http.client.HTTPException, EOFError, OSError) as error:
                failures = retry(failures, target.tell(), size, type(error).__name__)
                signed = ""


def retry(failures: int, offset: int, size: int, reason: str) -> int:
    failures += 1
    if failures >= RETRY_LIMIT:
        raise RuntimeError(f"Artifact download exhausted retries at {offset} bytes")
    print(
        f"Transfer interrupted ({reason}); resuming at {offset}/{size} bytes",
        flush=True,
    )
    time.sleep(min(failures, 5))
    return failures


def extract_archive(archive: Path, output_dir: Path, digest: str) -> None:
    """Verify the GitHub digest and extract only the single expected tar file."""
    sha = hashlib.sha256()
    with archive.open("rb") as source:
        for block in iter(lambda: source.read(BUFFER_SIZE), b""):
            sha.update(block)
    if f"sha256:{sha.hexdigest()}" != digest:
        raise RuntimeError("Artifact SHA-256 does not match GitHub's metadata")
    with zipfile.ZipFile(archive) as package:
        items = [item for item in package.infolist() if not item.is_dir()]
        if len(items) != 1 or not re.fullmatch(
            r"[A-Za-z0-9_.-]+\.tar", items[0].filename
        ):
            raise RuntimeError("Expected exactly one top-level tar in the artifact")
        output_dir.mkdir(parents=True, exist_ok=True)
        output = output_dir / items[0].filename
        with package.open(items[0]) as source, output.open("xb") as target:
            shutil.copyfileobj(source, target)


def fetch(repo: str, run_id: int, name: str, output_dir: Path) -> None:
    """Resolve a current-run artifact and use fresh short-lived download URLs."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) or run_id <= 0:
        raise RuntimeError("Invalid GitHub repository or run ID")
    api_base = f"https://api.github.com/repos/{repo}/actions"
    opener = safe_opener()
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
    }
    query = urllib.parse.urlencode({"name": name, "per_page": 100})
    request = urllib.request.Request(
        f"{api_base}/runs/{run_id}/artifacts?{query}", headers=headers
    )
    try:
        with opener.open(request, timeout=TIMEOUT) as response:
            listing = json.load(response)
    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"Cannot list the run's artifacts: HTTP {error.code}"
        ) from None
    if len(listing["artifacts"]) != listing["total_count"]:
        raise RuntimeError("Artifact listing was incomplete")
    matches = [
        item
        for item in listing["artifacts"]
        if item["name"] == name and not item["expired"]
    ]
    if not matches:
        raise RuntimeError(f"No unexpired {name} artifact in run {run_id}")
    # Reruns may create another artifact with the same name.
    artifact = max(matches, key=lambda item: item["id"])
    artifact_id = int(artifact["id"])
    size = int(artifact["size_in_bytes"])
    digest = artifact.get("digest", "")
    if size <= 0 or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest or ""):
        raise RuntimeError("Artifact metadata is missing a valid size or SHA-256")

    def signed_url() -> str:
        request = urllib.request.Request(
            f"{api_base}/artifacts/{artifact_id}/zip", headers=headers
        )
        try:
            with opener.open(request, timeout=TIMEOUT):
                raise RuntimeError("GitHub did not redirect to artifact storage")
        except urllib.error.HTTPError as error:
            location = error.headers.get("Location", "")
            error.close()
            parsed = urllib.parse.urlsplit(location)
            if (
                error.code != 302
                or parsed.scheme != "https"
                or not parsed.hostname
                or parsed.username is not None
            ):
                raise RuntimeError(
                    f"Invalid GitHub artifact redirect: HTTP {error.code}"
                ) from None
            return location

    print(f"Downloading {name} ({size} bytes) from artifact {artifact_id}", flush=True)
    with tempfile.TemporaryDirectory(prefix="rimsort-artifact-") as tmp:
        archive = Path(tmp) / "payload.zip"
        download(signed_url, archive, size)
        extract_archive(archive, output_dir, digest)
    print("Artifact download and SHA-256 verification succeeded", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo",
        default=os.environ.get("GITHUB_REPOSITORY"),
        required="GITHUB_REPOSITORY" not in os.environ,
    )
    parser.add_argument("--run-id", type=int, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        fetch(args.repo, args.run_id, args.name, args.output)
    except (RuntimeError, OSError, ValueError, zipfile.BadZipFile) as error:
        # HTTP clients can include an artifact's signed URL in exception text.
        message = re.sub(r"https?://\S+", "[URL omitted]", str(error))
        parser.exit(1, f"Artifact download failed: {message}\n")


if __name__ == "__main__":
    main()
