"""Write the shortlist as Markdown and CSV inside the data folder."""

from __future__ import annotations

import csv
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
    lines = ["| Score | Job | Company | Location | Salary | Why | Source |",
             "| ---: | --- | --- | --- | --- | --- | --- |"]
    for job in jobs:
        lines.append(
            f"| **{job.score}** | [{_cell(job.title)}]({_safe_url(job.url)}) | {_cell(job.company)} | "
            f"{_cell(job.location)} ({job.work_mode}) | {_salary(job)} | "
            f"{_cell('; '.join(job.reasons))} | {_source(job)} |"
        )
    return lines


def markdown(kept: list[Job], dropped: Counter, results: list[SourceResult],
             profile: Profile, now: datetime) -> str:
    top = kept[: profile.top_n]
    out = [f"# Job Radar report: {now:%d %b %Y, %H:%M}", ""]
    total = sum(len(r.jobs) for r in results)
    out.append(f"Found **{total}** listings, kept **{len(kept)}**, showing the top **{len(top)}**.")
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
        out += ["## Filtered out", "", "| Reason | Jobs |", "| --- | ---: |"]
        out += [f"| {reason} | {count} |" for reason, count in dropped.most_common()]
        out.append("")

    out += ["---", "Job data belongs to the listed sources and employers. Always apply through the "
            "original listing. Generated locally by [Job Radar](https://github.com/mkdaraniya/job-radar); "
            "nothing about you was sent anywhere.", ""]
    return "\n".join(out)


CSV_FIELDS = ["score", "title", "company", "location", "work_mode", "salary", "tier", "posted",
              "source", "url", "why"]


def write(folder: Path, kept: list[Job], dropped: Counter, results: list[SourceResult],
          profile: Profile, now: datetime) -> tuple[Path, Path]:
    reports = folder / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    stem = f"report-{now:%Y%m%d-%H%M}"
    md_path, csv_path = reports / f"{stem}.md", reports / f"{stem}.csv"
    md_path.write_text(markdown(kept, dropped, results, profile, now), encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for job in kept:
            writer.writerow({k: _csv_safe(v) for k, v in {
                "score": job.score, "title": job.title, "company": job.company,
                "location": job.location, "work_mode": job.work_mode, "salary": _salary(job),
                "tier": job.tier, "posted": job.posted_at.date().isoformat() if job.posted_at else "",
                "source": _source(job), "url": _safe_url(job.url), "why": "; ".join(job.reasons),
            }.items()})
    return md_path, csv_path
