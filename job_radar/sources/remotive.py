"""Remotive public API: https://remotive.com/api/remote-jobs (official, free).

Their terms: link back to the job on Remotive and credit Remotive as the source; don't call the
API more than about 4 times a day. We make one request and cache it for 6 hours.
"""

from __future__ import annotations

import json

from job_radar.models import Job
from job_radar.normalize import clean_text, parse_date

NAME = "remotive"
LABEL = "Remotive"
URL = "https://remotive.com/api/remote-jobs"

_TYPES = {"full_time": "fulltime", "part_time": "parttime", "contract": "contract",
          "freelance": "contract", "internship": "internship"}


def parse(data: bytes) -> list[Job]:
    payload = json.loads(data)
    jobs = []
    for item in payload.get("jobs", []):
        if not isinstance(item, dict) or not item.get("url") or not item.get("title"):
            continue
        jobs.append(Job(
            source=NAME,
            title=clean_text(item.get("title")),
            company=clean_text(item.get("company_name")),
            url=str(item["url"]),
            description=clean_text(item.get("description")),
            location=clean_text(item.get("candidate_required_location")) or "Worldwide",
            work_mode="remote",
            tags=[clean_text(t) for t in item.get("tags") or [] if t],
            job_type=_TYPES.get(str(item.get("job_type") or "").lower(), ""),
            posted_at=parse_date(item.get("publication_date")),
            # Remotive salary is free text ("$80k - $100k"); shown as-is in the description.
        ))
        if item.get("salary"):
            jobs[-1].description = f"Salary: {clean_text(item['salary'])}. " + jobs[-1].description
    return jobs
