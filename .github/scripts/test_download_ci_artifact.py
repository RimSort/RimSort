"""Tests for the CI artifact downloader, without network access outside loopback."""

import hashlib
import re
import socket
import tempfile
import threading
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import download_ci_artifact as artifact


class ArtifactTests(unittest.TestCase):
    def test_resumes_from_last_byte_after_disconnection(self) -> None:
        payload = bytes(range(256)) * 1024
        offsets: list[int] = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                requested = re.fullmatch(r"bytes=(\d+)-(\d+)", self.headers["Range"])
                assert requested is not None
                assert self.headers.get("Authorization") is None
                start, end = map(int, requested.groups())
                offsets.append(start)
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {start}-{end}/{len(payload)}")
                self.send_header("Content-Length", str(end - start + 1))
                self.end_headers()
                if len(offsets) == 1:
                    self.wfile.write(payload[start : start + 12_345])
                    self.wfile.flush()
                    self.connection.shutdown(socket.SHUT_RDWR)
                    return
                self.wfile.write(payload[start : end + 1])

            def log_message(self, _format: str, *_args: object) -> None:
                pass

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                address = f"http://127.0.0.1:{server.server_port}/artifact"
                with (
                    tempfile.TemporaryDirectory() as tmp,
                    patch.object(artifact, "CHUNK_SIZE", 65_536),
                    patch.object(artifact.time, "sleep"),
                ):
                    result = Path(tmp) / "archive.zip"
                    artifact.download(lambda: address, result, len(payload))
                    self.assertEqual(result.read_bytes(), payload)
            finally:
                server.shutdown()
                thread.join()
        self.assertEqual(offsets[:2], [0, 12_345])
        self.assertGreater(len(offsets), 2)

    def test_only_extracts_a_verified_top_level_tar(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "payload.zip"
            with zipfile.ZipFile(archive, "w") as out:
                out.writestr("Darwin_arm64.tar", b"packaged payload")
            digest = "sha256:" + hashlib.sha256(archive.read_bytes()).hexdigest()
            with self.assertRaisesRegex(RuntimeError, "SHA-256"):
                artifact.extract_archive(archive, root / "wrong", "sha256:" + "0" * 64)
            self.assertFalse((root / "wrong").exists())
            artifact.extract_archive(archive, root / "good", digest)
            self.assertEqual(
                (root / "good/Darwin_arm64.tar").read_bytes(), b"packaged payload"
            )

    def test_rejects_an_archive_with_an_unsafe_member(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "payload.zip"
            with zipfile.ZipFile(archive, "w") as out:
                out.writestr("../Darwin_arm64.tar", b"packaged payload")
            digest = "sha256:" + hashlib.sha256(archive.read_bytes()).hexdigest()
            with self.assertRaisesRegex(RuntimeError, "top-level tar"):
                artifact.extract_archive(archive, root / "output", digest)
            self.assertFalse((root / "Darwin_arm64.tar").exists())


if __name__ == "__main__":
    unittest.main()
