import json
import os
import re
import stat
import sys
import tempfile
import time
from typing import Any

import msgspec
from loguru import logger

_REPLACE_ATTEMPTS = 5
_REPLACE_RETRY_DELAY = 0.05


def _clear_read_only_flag(destination: str) -> bool:
    """Clear the read-only attribute of a destination file on Windows.

    Windows refuses to replace a read-only file with ``PermissionError``
    (``[WinError 5] Access is denied``), no matter whether RimSort runs
    elevated. Clearing the attribute is best effort, so a destination that is
    locked instead of read-only keeps failing and surfaces the original error.
    The cleared attribute is logged so the change stays visible.

    :param destination: Path of the file that is about to be replaced
    :return: True if the read-only attribute was cleared, False otherwise
    """
    if sys.platform != "win32":
        return False

    try:
        mode = os.stat(destination).st_mode
        if mode & stat.S_IWRITE:
            return False
        os.chmod(destination, mode | stat.S_IWRITE)
    except OSError:
        return False

    logger.warning(
        f"Cleared the read-only attribute of {destination} so it can be written"
    )
    return True


def _replace_with_retry(
    source: str, destination: str, *, clear_read_only: bool = True
) -> None:
    """Replace a file, tolerating short-lived Windows file locks."""
    attempt = 0
    cleared_read_only = False
    while True:
        try:
            os.replace(source, destination)
            return
        except PermissionError:
            # A read-only destination can never be replaced, so clearing the
            # attribute is not a retry: it is tried again right away, which
            # leaves the lock backoff budget untouched.
            if (
                clear_read_only
                and not cleared_read_only
                and _clear_read_only_flag(destination)
            ):
                cleared_read_only = True
                continue
            if attempt == _REPLACE_ATTEMPTS - 1:
                raise
            time.sleep(_REPLACE_RETRY_DELAY * 2**attempt)
            attempt += 1


def _encode_str_subclass(value: Any) -> str:
    """Encode the string subclasses that msgspec does not support itself."""
    if isinstance(value, str):
        return str(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


def _escape_non_ascii(match: re.Match[str]) -> str:
    return json.dumps(match.group())[1:-1]


def encode_json(data: Any, *, indent: int = 0, ensure_ascii: bool = False) -> bytes:
    """Encode data as UTF-8 JSON.

    Uses msgspec, and the much slower ``json`` module for the few values only that
    one can encode, such as ``None`` as a key or unpaired surrogates in file names.
    NaN and infinity are not supported: msgspec encodes them as ``null``.

    :param data: The data to encode, which may contain msgspec structs
    :param indent: Spaces per indentation level, or 0 for a single line
    :param ensure_ascii: Escape all non-ASCII characters
    :return: The encoded JSON
    """
    try:
        encoded = msgspec.json.encode(data, enc_hook=_encode_str_subclass)
    except TypeError, UnicodeEncodeError:
        return json.dumps(data, indent=indent or None).encode("ascii")
    encoded = msgspec.json.format(encoded, indent=indent)
    if ensure_ascii and not encoded.isascii():
        # Non-ASCII characters only occur inside strings, where escapes are valid
        text = re.sub(r"[^\x00-\x7f]+", _escape_non_ascii, encoded.decode("utf-8"))
        encoded = text.encode("ascii")
    return encoded


def atomic_json_dump(
    data: Any, path: str, *, indent: int = 0, ensure_ascii: bool = False
) -> None:
    """Write data to a JSON file, replacing the file only once it is complete.

    Files are UTF-8, so read them with an explicit encoding. See ``encode_json``
    for the parameters.
    """
    encoded = encode_json(data, indent=indent, ensure_ascii=ensure_ascii)
    dirpath = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(suffix=".json", dir=dirpath)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(encoded)
            f.flush()
            os.fsync(fd)
        _replace_with_retry(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise
