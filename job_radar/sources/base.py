"""Shared pieces for sources."""

from __future__ import annotations

import hashlib
import time
from pathlib import Path

from job_radar.net import HttpClient


class ResponseCache:
    """Keeps public feed responses for a few hours so we don't ask sites again on every run.

    Only public job-listing responses are cached, inside the Job Radar data folder, and they are
    removed by the normal retention clean-up and by `job-radar clean`.
    """

    def __init__(self, folder: Path | None, ttl_hours: float = 6):
        self.folder = folder
        self.ttl = ttl_hours * 3600

    def _path(self, url: str) -> Path | None:
        if self.folder is None:
            return None
        digest = hashlib.sha256(url.encode()).hexdigest()[:24]
        return self.folder / f"{digest}.cache"

    def get(self, url: str) -> bytes | None:
        path = self._path(url)
        if path and path.is_file() and time.time() - path.stat().st_mtime < self.ttl:
            return path.read_bytes()
        return None

    def put(self, url: str, data: bytes) -> None:
        path = self._path(url)
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)


def fetch_cached(client: HttpClient, cache: ResponseCache, url: str) -> bytes:
    data = cache.get(url)
    if data is None:
        data = client.get(url)
        cache.put(url, data)
    return data
