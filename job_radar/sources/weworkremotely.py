"""We Work Remotely public RSS feed: https://weworkremotely.com/remote-jobs.rss

Item titles look like "Company: Job title". One request per run, cached for 6 hours.
The XML parser does not resolve external entities, so a feed cannot make us read local files.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET  # noqa: S405 (only parses an allow-listed public feed)

from job_radar.models import Job
from job_radar.normalize import clean_text, parse_date

NAME = "weworkremotely"
LABEL = "We Work Remotely"
URL = "https://weworkremotely.com/remote-jobs.rss"


def parse(data: bytes) -> list[Job]:
    if b"<!ENTITY" in data:  # refuse entity tricks outright
        raise ValueError("feed contains XML entity declarations")
    root = ET.fromstring(data)  # noqa: S314
    jobs = []
    for item in root.iter("item"):
        raw_title = clean_text(item.findtext("title"))
        link = (item.findtext("link") or "").strip()
        if not raw_title or not link:
            continue
        company, _, title = raw_title.partition(":")
        if not title:
            company, title = "", raw_title
        region = clean_text(item.findtext("region"))
        jobs.append(Job(
            source=NAME,
            title=title.strip(),
            company=company.strip(),
            url=link,
            description=clean_text(item.findtext("description")),
            location=region or "Worldwide",
            work_mode="remote",
            tags=[clean_text(item.findtext("category"))] if item.findtext("category") else [],
            job_type="fulltime" if "full" in (item.findtext("type") or "").lower() else "",
            posted_at=parse_date(item.findtext("pubDate")),
        ))
    return jobs
