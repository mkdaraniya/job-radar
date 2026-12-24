"""Write the shortlist as Markdown and CSV inside the data folder."""

from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

from job_radar.config import Profile
from job_radar.models import Job, SourceResult
from job_radar.sources import LABELS, SITE_URLS


def _salary(job: Job) -> str:
    if not (job.salary_min or job.salary_max):
        return ""
    low, high = job.salary_min, job.salary_max
    amount = f"{low:,.0f}–{high:,.0f}" if low and high and low != high else f"{(high or low):,.0f}"
    return f"{job.salary_currency} {amount}/{job.salary_period or '?'}".strip()


def _cell(text: str) -> str:
    return (text or "").replace("|", "/").replace("\n", " ").strip()


def _safe_url(url: str) -> str:
    return url if url.startswith(("https://", "http://")) else ""


def _csv_safe(value) -> str:
    """Stop spreadsheet apps from running a cell as a formula (CSV injection)."""
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def _source(job: Job) -> str:
    names = [LABELS.get(job.source, job.source)] + [LABELS.get(s, s) for s in job.also_on]
    return ", ".join(names)


def _table(jobs: list[Job]) -> list[str]:
    lines = ["| Score | Job | Company | Location | Salary | Why | Warnings | Source |",
             "| ---: | --- | --- | --- | --- | --- | --- | --- |"]
    for job in jobs:
        new = "🆕 " if job.is_new else ""
        warn = "⚠️ " + "; ".join(job.flags) if job.flags else ""
        lines.append(
            f"| **{job.score}** | {new}[{_cell(job.title)}]({_safe_url(job.url)}) | "
            f"{_cell(job.company)} | {_cell(job.location)} ({job.work_mode}) | {_salary(job)} | "
            f"{_cell('; '.join(job.reasons))} | {_cell(warn)} | {_source(job)} |"
        )
    return lines


_HINTS = {
    "not related to your roles or skills":
        "Add more titles under `roles` or more skills under `skills.core`, or try other `search.queries`.",
    "location matches none of your tiers":
        "Add another location tier (another city, hybrid, or remote worldwide).",
    "older than": "Raise `search.posted_within_days` (for example to 7 or 14).",
    "experience required is outside your range": "Widen `experience.accept_range`.",
    "missing all of your must-have skills": "Shorten the `skills.required` list.",
    "mentions your deal-breaker": "Check your `dealbreakers` list isn't too broad.",
    "needs a work permit": "Add countries you can legally work in to `location.work_permits`.",
    "main stack is": "Check `skills.exclude_if_primary` isn't too broad.",
    "job type is": "Add more `job_types` (for example contract).",
}


def hints(kept: list[Job], dropped: Counter, results: list[SourceResult], profile: Profile) -> list[str]:
    """Suggestions when a run finds fewer than `report.min_results` jobs."""
    if len(kept) >= profile.min_results:
        return []
    out = []
    for reason, _count in dropped.most_common():
        for key, text in _HINTS.items():
            if reason.startswith(key) and text not in out:
                out.append(f"{text} ({dropped[reason]} jobs: {reason})")
        if len(out) >= 3:
            break
    if len(profile.enabled_sources()) < 4:
        out.append("Turn on more sources under `sources` (see docs/SOURCES.md).")
    if any(r.error for r in results):
        out.append("Some sources had errors; try again later.")
    return out


def markdown(kept: list[Job], dropped: Counter, results: list[SourceResult],
             profile: Profile, now: datetime) -> str:
    top = kept[: profile.top_n]
    out = [f"# Job Radar report: {now:%d %b %Y, %H:%M}", ""]
    total = sum(len(r.jobs) for r in results)
    new = sum(1 for j in kept if j.is_new)
    out.append(f"Found **{total}** listings, kept **{len(kept)}** (🆕 **{new}** new since your last "
               f"run), showing the top **{len(top)}**.")
    out.append("")
    tips = hints(kept, dropped, results, profile)
    if tips:
        out += ["> **Few matches this time. Ideas to widen the search:**", ">"]
        out += [f"> - {t}" for t in tips]
        out.append("")

    if profile.group_by_tier:
        for tier in profile.tiers:
            group = [j for j in top if j.tier == tier.name]
            if group:
                out += [f"## {tier.name}", "", *_table(group), ""]
    else:
        out += ["## Top matches", "", *_table(top), ""]
    if not top:
        out += ["No jobs matched this time. Try more search queries, more sources, or a wider "
                "location tier.", ""]

    out += ["## Sources", "", "| Source | Listings | Status | What was sent |",
            "| --- | ---: | --- | --- |"]
    for r in results:
        sent = "; ".join(f"{k}: {', '.join(v) if isinstance(v, list) else v}" for k, v in r.sent.items())
        out.append(f"| [{LABELS.get(r.source, r.source)}]({SITE_URLS.get(r.source, '')}) | "
                   f"{len(r.jobs)} | {r.error or 'ok'} | {_cell(sent)} |")
    out.append("")

    if dropped:
        out += ["## Filtered out", "", "Every dropped job, with its reason, is in the "
                "`-filtered.csv` file next to this report.", "",
                "| Reason | Jobs |", "| --- | ---: |"]
        out += [f"| {reason} | {count} |" for reason, count in dropped.most_common()]
        out.append("")

    out += ["---", "Job data belongs to the listed sources and employers. Always apply through the "
            "original listing. Generated locally by [Job Radar](https://github.com/mkdaraniya/job-radar); "
            "nothing about you was sent anywhere.", ""]
    return "\n".join(out)


CSV_FIELDS = ["score", "new", "title", "company", "location", "work_mode", "salary", "tier",
              "posted", "source", "url", "why", "warnings"]


def job_record(rank: int, job: Job) -> dict:
    """One job as plain data for the AI agent and other tools."""
    return {
        "rank": rank, "score": job.score, "new": job.is_new, "title": job.title,
        "company": job.company, "location": job.location, "work_mode": job.work_mode,
        "tier": job.tier, "salary": _salary(job), "job_type": job.job_type,
        "posted": job.posted_at.date().isoformat() if job.posted_at else "",
        "source": _source(job), "url": _safe_url(job.url), "why": job.reasons,
        "warnings": job.flags, "tags": job.tags, "description": job.description[:8000],
    }


def write_json(reports: Path, stem: str, kept: list[Job], now: datetime) -> Path:
    data = {"generated": now.isoformat(timespec="seconds"),
            "note": "Public job listings, saved on your computer by Job Radar.",
            "jobs": [job_record(i, j) for i, j in enumerate(kept, 1)]}
    text = json.dumps(data, ensure_ascii=False, indent=1)
    path = reports / f"{stem}.json"
    path.write_text(text, encoding="utf-8")
    (reports / "latest.json").write_text(text, encoding="utf-8")
    return path


def load_latest(folder: Path) -> list[dict]:
    path = folder / "reports" / "latest.json"
    if not path.is_file():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("jobs", [])
    except (ValueError, OSError):
        return []


FILTERED_FIELDS = ["reason", "title", "company", "location", "work_mode", "posted", "source", "url"]


def write(folder: Path, kept: list[Job], dropped: Counter, results: list[SourceResult],
          profile: Profile, now: datetime,
          rejected: list[tuple[Job, str]] | None = None) -> tuple[Path, Path]:
    reports = folder / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    stem = f"report-{now:%Y%m%d-%H%M%S}"
    md_path, csv_path = reports / f"{stem}.md", reports / f"{stem}.csv"
    md_path.write_text(markdown(kept, dropped, results, profile, now), encoding="utf-8")
    write_json(reports, stem, kept, now)
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for job in kept:
            writer.writerow({k: _csv_safe(v) for k, v in {
                "score": job.score, "title": job.title, "company": job.company,
                "location": job.location, "work_mode": job.work_mode, "salary": _salary(job),
                "tier": job.tier, "posted": job.posted_at.date().isoformat() if job.posted_at else "",
                "source": _source(job), "url": _safe_url(job.url), "why": "; ".join(job.reasons),
                "new": "yes" if job.is_new else "", "warnings": "; ".join(job.flags),
            }.items()})
    if rejected is not None:
        with (reports / f"{stem}-filtered.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FILTERED_FIELDS)
            writer.writeheader()
            for job, reason in sorted(rejected, key=lambda r: r[1]):
                writer.writerow({k: _csv_safe(v) for k, v in {
                    "reason": reason, "title": job.title, "company": job.company,
                    "location": job.location, "work_mode": job.work_mode,
                    "posted": job.posted_at.date().isoformat() if job.posted_at else "",
                    "source": _source(job), "url": _safe_url(job.url),
                }.items()})
    return md_path, csv_path
