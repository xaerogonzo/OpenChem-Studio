"""Replace a text file whole, or not at all.

`Path.write_text` empties the file and then fills it, so an interruption part
way (a full disk, a crash, a pulled drive) leaves a truncated file where the
last good one was. Here the text goes to a temporary file beside the target,
is flushed to disk, and is renamed over it in one step.
"""

from __future__ import annotations

import os
import stat
import tempfile
import time
from pathlib import Path

#: Waits between tries at the rename. A virus scanner or a sync client can
#: hold the target open for a moment, which Windows reports as PermissionError.
_RETRY_DELAYS = (0.05, 0.1, 0.2, 0.4)

#: How a half-written file is named, should a killed process leave one behind.
TEMPORARY_PREFIX = ".openchem-writing-"


def write_text_atomically(path: Path, text: str) -> None:
    """Write `text` to `path` as UTF-8. On any failure the old file is untouched."""
    # Resolved first: renaming over a link would replace the link itself and
    # leave the file it points to as it was.
    target = Path(os.path.realpath(path))
    mode = _mode_for(target)
    handle, temporary = tempfile.mkstemp(dir=target.parent, prefix=TEMPORARY_PREFIX, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        # `mkstemp` makes a file only its owner can read.
        os.chmod(temporary, mode)
        _replace(temporary, target)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def _mode_for(target: Path) -> int:
    """The permission bits the written file should carry."""
    try:
        mode = stat.S_IMODE(target.stat().st_mode)
    except FileNotFoundError:
        mask = os.umask(0)
        os.umask(mask)
        return 0o666 & ~mask
    # A rename asks for write access to the folder, not to the file, so on
    # POSIX it would go straight over a file somebody made read-only.
    if not os.access(target, os.W_OK):
        raise PermissionError(13, "The file is read-only", str(target))
    return mode


def _replace(source: str, target: Path) -> None:
    for delay in _RETRY_DELAYS:
        try:
            os.replace(source, target)
            return
        except PermissionError:
            time.sleep(delay)
    os.replace(source, target)
