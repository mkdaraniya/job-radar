"""Arbeitnow public API: https://www.arbeitnow.com/api/job-board-api (official, free).

Mostly Europe (Germany) plus remote jobs. One page per run, cached for 6 hours.
"""

from __future__ import annotations

import json

from job_radar.models import Job
from job_radar.normalize import clean_text, detect_work_mode, parse_date

NAME = "arbeitnow"
LABEL = "Arbeitnow"
URL = "https://www.arbeitnow.com/api/job-board-api"

_TYPES = {"full time": "fulltime", "full-time": "fulltime", "part time": "parttime",
          "part-time": "parttime", "contract": "contract", "freelance": "contract",
          "internship": "internship"}


def parse(data: bytes) -> list[Job]:
    payload = json.loads(data)
    jobs = []
    for item in payload.get("data", []) if isinstance(payload, dict) else []:
        if not isinstance(item, dict) or not item.get("url") or not item.get("title"):
            continue
        types = [_TYPES.get(str(t).lower(), "") for t in item.get("job_types") or []]
        location = clean_text(item.get("location"))
        title = clean_text(item.get("title"))
        jobs.append(Job(
            source=NAME,
            title=title,
            company=clean_text(item.get("company_name")),
            url=str(item["url"]),
            description=clean_text(item.get("description")),
            location=location,
            work_mode=detect_work_mode(title, location, remote_flag=bool(item.get("remote"))),
            tags=[clean_text(t) for t in item.get("tags") or [] if t],
            job_type=next((t for t in types if t), ""),
            posted_at=parse_date(item.get("created_at")),
        ))
    return jobs
