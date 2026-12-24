"""The only place Job Radar writes files (PRINCIPLES.md 4).

Everything goes into one folder (default ./job-radar-data). A marker file proves the folder was
created by Job Radar, so `job-radar clean` can never delete an unrelated folder.
"""

from __future__ import annotations

import shutil
import time
from pathlib import Path

MARKER = ".job-radar-folder"


class StorageError(Exception):
    pass


def _resolve(folder: str) -> Path:
    path = Path(folder).expanduser().resolve()
    forbidden = {Path.home().resolve(), Path.cwd().resolve(), Path(path.anchor)}
    if path in forbidden:
        raise StorageError(f"refusing to use {path} as the data folder; choose a sub-folder")
    return path


def open_folder(folder: str) -> Path:
    path = _resolve(folder)
    if path.exists() and any(path.iterdir()) and not (path / MARKER).exists():
        raise StorageError(f"{path} already exists and was not created by Job Radar; choose another folder")
    path.mkdir(parents=True, exist_ok=True)
    (path / MARKER).write_text("Created by Job Radar. Safe to delete.\n", encoding="utf-8")
    return path


def purge_old(path: Path, retention_days: int) -> int:
    """Delete files older than the retention period. Returns how many were removed."""
    cutoff = time.time() - retention_days * 86400
    removed = 0
    for file in path.rglob("*"):
        if file.is_file() and file.name != MARKER and file.stat().st_mtime < cutoff:
            file.unlink()
            removed += 1
    return removed


def clean(folder: str) -> Path | None:
    """Delete the whole data folder. Returns the deleted path, or None if there was nothing."""
    path = _resolve(folder)
    if not path.exists():
        return None
    if not (path / MARKER).exists():
        raise StorageError(f"{path} was not created by Job Radar; not deleting it")
    shutil.rmtree(path)
    return path
