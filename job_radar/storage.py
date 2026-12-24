"""The only place Job Radar writes files (PRINCIPLES.md 4).

Everything goes into one folder (default ./job-radar-data). A marker file proves the folder was
created by Job Radar, so `job-radar clean` can never delete an unrelated folder.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import time
from datetime import date
from pathlib import Path

MARKER = ".job-radar-folder"
KEEP = {MARKER, "tracker.csv"}  # never removed by the retention clean-up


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
        if file.is_file() and file.name not in KEEP and file.stat().st_mtime < cutoff:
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


# ---------------------------------------------------------------- seen jobs

SEEN_FILE = "seen.json"


def _job_key(url: str) -> str:
    # Only a short hash of the public job link is kept, never the job text or anything about you.
    return hashlib.sha256(url.encode()).hexdigest()[:20]


def load_seen(path: Path, retention_days: int, today: str) -> dict[str, str]:
    """{job hash: first-seen date}. Entries older than the retention period are dropped."""
    file = path / SEEN_FILE
    if not file.is_file():
        return {}
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {}
    cutoff = date.fromisoformat(today).toordinal() - retention_days
    out = {}
    for key, day in data.items() if isinstance(data, dict) else []:
        try:
            if date.fromisoformat(day).toordinal() >= cutoff:
                out[str(key)] = day
        except (TypeError, ValueError):
            continue
    return out


def mark_seen(path: Path, jobs, seen: dict[str, str], today: str) -> int:
    """Set job.is_new, remember the jobs, save. Returns how many were new."""
    new = 0
    for job in jobs:
        key = _job_key(job.url)
        job.is_new = key not in seen
        if job.is_new:
            seen[key] = today
            new += 1
    (path / SEEN_FILE).write_text(json.dumps(seen, sort_keys=True), encoding="utf-8")
    return new
