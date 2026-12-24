"""Remote OK public API: https://remoteok.com/api (official, free).

Their terms: link back to the job on Remote OK and mention Remote OK as the source.
The first item in the response is their legal notice, not a job.
"""

from __future__ import annotations

import json

from job_radar.models import Job
from job_radar.normalize import clean_text, parse_date, to_number

NAME = "remoteok"
LABEL = "Remote OK"
URL = "https://remoteok.com/api"


def parse(data: bytes) -> list[Job]:
    payload = json.loads(data)
    jobs = []
    for item in payload if isinstance(payload, list) else []:
        if not isinstance(item, dict) or "position" not in item or not item.get("url"):
            continue  # skips the legal notice
        low, high = to_number(item.get("salary_min")), to_number(item.get("salary_max"))
        jobs.append(Job(
            source=NAME,
            title=clean_text(item.get("position")),
            company=clean_text(item.get("company")),
            url=str(item["url"]),
            description=clean_text(item.get("description")),
            location=clean_text(item.get("location")) or "Worldwide",
            work_mode="remote",
            tags=[clean_text(t) for t in item.get("tags") or [] if t],
            salary_min=low,
            salary_max=high,
            salary_currency="USD" if (low or high) else "",
            salary_period="year" if (low or high) else "",
            posted_at=parse_date(item.get("date") or item.get("epoch")),
        ))
    return jobs
