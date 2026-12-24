"""Your application tracker: a small CSV inside the Job Radar data folder.

It holds public job details plus the status and notes you give it. It is never sent anywhere,
and it is kept when old reports are cleaned up (only `job-radar clean` deletes it).
"""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass, fields
from datetime import date
from pathlib import Path

TRACKER_FILE = "tracker.csv"
STATUSES = ("saved", "applied", "interview", "offer", "rejected", "withdrawn")
ACTIVE = ("applied", "interview")


class TrackerError(Exception):
    pass


@dataclass
class Entry:
    id: int
    status: str
    title: str
    company: str
    url: str
    added: str
    updated: str
    notes: str = ""


def _path(folder: Path) -> Path:
    return folder / TRACKER_FILE


def load(folder: Path) -> list[Entry]:
    path = _path(folder)
    if not path.is_file():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    out = []
    for row in rows:
        try:
            out.append(Entry(**{f.name: row.get(f.name, "") for f in fields(Entry) if f.name != "id"},
                             id=int(row["id"])))
        except (KeyError, ValueError, TypeError):
            continue
    return out


def _clean(value: str) -> str:
    """Notes are yours, but stop spreadsheet apps from running them as formulas."""
    text = str(value).replace("\n", " ").strip()
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def save(folder: Path, entries: list[Entry]) -> None:
    with _path(folder).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=[f.name for f in fields(Entry)])
        writer.writeheader()
        for entry in entries:
            writer.writerow({k: _clean(v) if isinstance(v, str) else v for k, v in asdict(entry).items()})


def add(folder: Path, title: str, company: str, url: str, status: str = "saved",
        notes: str = "", today: str | None = None) -> Entry:
    if status not in STATUSES:
        raise TrackerError(f"status must be one of: {', '.join(STATUSES)}")
    if not url.startswith(("https://", "http://")):
        raise TrackerError("the job link must start with https://")
    entries = load(folder)
    for entry in entries:
        if entry.url == url:
            raise TrackerError(f"already tracked as #{entry.id} ({entry.status})")
    today = today or date.today().isoformat()
    entry = Entry(id=max((e.id for e in entries), default=0) + 1, status=status, title=title,
                  company=company, url=url, added=today, updated=today, notes=notes)
    entries.append(entry)
    save(folder, entries)
    return entry


def update(folder: Path, entry_id: int, status: str | None = None, note: str = "",
           today: str | None = None) -> Entry:
    if status is not None and status not in STATUSES:
        raise TrackerError(f"status must be one of: {', '.join(STATUSES)}")
    entries = load(folder)
    for entry in entries:
        if entry.id == entry_id:
            if status:
                entry.status = status
            if note:
                entry.notes = f"{entry.notes} | {note}" if entry.notes else note
            entry.updated = today or date.today().isoformat()
            save(folder, entries)
            return entry
    raise TrackerError(f"no tracked job #{entry_id}")


def due(folder: Path, days: int = 7, today: str | None = None) -> list[Entry]:
    """Applications with no update for `days` days: time to follow up."""
    now = date.fromisoformat(today) if today else date.today()
    out = []
    for entry in load(folder):
        if entry.status in ACTIVE:
            try:
                age = (now - date.fromisoformat(entry.updated)).days
            except ValueError:
                continue
            if age >= days:
                out.append(entry)
    return out
