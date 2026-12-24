"""Naukri and Indeed collection (optional extra: pip install "job-radar[jobsites]").

The collector library makes its own HTTP requests, so the allow-list in net.py cannot wrap
them. We audited the pinned version: for these two sites it contacts only naukri.com and
indeed.com, sends no telemetry and runs no shell commands. We never pass proxies, cookies or
logins.

Privacy: result rows can contain recruiters' email addresses ('emails') and company addresses.
We never read those columns, so they are never stored or shown.
"""

from __future__ import annotations

import time

from job_radar.config import Profile
from job_radar.models import Job, SourceResult
from job_radar.normalize import (
    clean_text,
    detect_work_mode,
    norm_period,
    parse_date,
    parse_experience,
    to_number,
)

LABELS = {"naukri": "Naukri", "indeed": "Indeed"}

# The only columns we read. 'emails', 'company_addresses' etc. are deliberately not here.
_FIELDS = ("job_url", "title", "company", "location", "date_posted", "job_type", "interval",
           "min_amount", "max_amount", "currency", "is_remote", "description", "skills",
           "experience_range", "work_from_home_type")

_TYPES = {"fulltime": "fulltime", "parttime": "parttime", "contract": "contract",
          "internship": "internship", "temporary": "contract"}


def _load_scraper():
    try:
        from jobspy import scrape_jobs
    except ImportError:
        return None
    return scrape_jobs


def _rows(frame) -> tuple[list[dict], dict]:
    errors = dict(getattr(frame, "attrs", {}).get("errors") or {})
    if hasattr(frame, "to_dict"):
        rows = frame.to_dict("records")
    else:
        rows = list(frame or [])
    return [{k: r.get(k) for k in _FIELDS} for r in rows], errors


def _bool(value):
    if value is None or (isinstance(value, float) and value != value):
        return None
    return bool(value)


def row_to_job(site: str, row: dict) -> Job | None:
    url, title = clean_text(row.get("job_url")), clean_text(row.get("title"))
    if not url or not title:
        return None
    location = clean_text(row.get("location"))
    wfh = clean_text(row.get("work_from_home_type"))
    description = clean_text(row.get("description"))
    skills = clean_text(row.get("skills"))
    exp_min, exp_max = parse_experience(clean_text(row.get("experience_range")), description)
    low, high = to_number(row.get("min_amount")), to_number(row.get("max_amount"))
    first_type = clean_text(row.get("job_type")).split(",")[0].strip().lower()
    return Job(
        source=site,
        title=title,
        company=clean_text(row.get("company")),
        url=url,
        description=description,
        location=location,
        work_mode=detect_work_mode(wfh, title, location, remote_flag=_bool(row.get("is_remote"))),
        tags=[s.strip() for s in skills.split(",") if s.strip()],
        job_type=_TYPES.get(first_type, ""),
        salary_min=low,
        salary_max=high,
        salary_currency=clean_text(row.get("currency")).upper() if (low or high) else "",
        salary_period=norm_period(row.get("interval")) if (low or high) else "",
        experience_min=exp_min,
        experience_max=exp_max,
        posted_at=parse_date(row.get("date_posted")),
    )


def collect(site: str, profile: Profile, scraper=None, sleep=time.sleep) -> SourceResult:
    settings = profile.sources[site]
    result = SourceResult(source=site)
    scraper = scraper or _load_scraper()
    if scraper is None:
        result.error = "Naukri/Indeed support is not installed. Run: pip install 'job-radar[jobsites]'"
        return result

    for i, query in enumerate(profile.queries):
        params = {
            "site_name": [site],
            "search_term": query,
            "results_wanted": profile.results_per_source,
            "hours_old": profile.posted_within_days * 24,
            "description_format": "plain",
            "verbose": 0,
        }
        if settings.location:
            params["location"] = settings.location
        if site == "indeed":
            params["country_indeed"] = settings.country or "india"
        result.sent.setdefault("search terms", []).append(query)
        for key in ("location", "country_indeed"):
            if key in params:
                result.sent[key] = params[key]

        if i:
            sleep(3)
        try:
            frame = scraper(**params)
        except Exception as exc:  # noqa: BLE001  the collector raises many kinds of errors
            result.error = f"stopped: {type(exc).__name__}"
            break
        rows, errors = _rows(frame)
        country = "India" if site == "naukri" else (settings.country or "india").title()
        for row in rows:
            job = row_to_job(site, row)
            if job:
                # Naukri/Indeed locations often omit the country; add it so tiers can match.
                if country.lower() not in job.location.lower():
                    job.location = f"{job.location}, {country}" if job.location else country
                result.jobs.append(job)
        if errors:
            message = str(next(iter(errors.values())))
            result.error = "stopped: HTTP 429 (rate limited)" if "429" in message else "stopped: site error"
            break
    return result
