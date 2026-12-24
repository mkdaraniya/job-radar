"""Market report: which skills appear most in the jobs that match you, and which you lack.

Reads only the reports already saved on your computer. Suggestions only: add a skill to your
resume only if you really have it.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from job_radar.config import Profile
from job_radar.normalize import contains_term
from job_radar.skills_vocab import GENERIC, SKILLS


def load_jobs(folder: Path, last: int = 10) -> list[dict]:
    """Kept jobs from the last `last` saved reports, without duplicates."""
    files = sorted((folder / "reports").glob("report-*.json"))[-last:]
    jobs: dict[str, dict] = {}
    for file in files:
        try:
            for job in json.loads(file.read_text(encoding="utf-8")).get("jobs", []):
                jobs.setdefault(job.get("url") or job.get("title", ""), job)
        except (ValueError, OSError):
            continue
    return list(jobs.values())


def skill_counts(jobs: list[dict]) -> Counter:
    counts: Counter = Counter()
    for job in jobs:
        text = " ".join([job.get("title", ""), " ".join(job.get("tags", [])), job.get("description", "")])
        found = {s for s in SKILLS if s not in GENERIC and contains_term(text, s)}
        counts.update(found)
    return counts


def build(folder: Path, profile: Profile, last: int = 10, top: int = 25) -> tuple[str, int]:
    jobs = load_jobs(folder, last)
    counts = skill_counts(jobs)
    mine = [s.lower() for s in profile.core_skills + profile.bonus_skills + profile.required_skills]
    lines = ["# Job Radar market report", ""]
    if not jobs:
        lines.append("No saved reports yet. Run `job-radar run` first.")
        return "\n".join(lines) + "\n", 0
    lines += [f"Based on **{len(jobs)}** matching jobs from your last {last} reports.", "",
              "| Skill | Jobs asking for it | In your profile? |", "| --- | ---: | --- |"]
    missing = []
    for skill, n in counts.most_common(top):
        have = skill.lower() in mine
        if not have:
            missing.append(skill)
        lines.append(f"| {skill} | {n} ({round(100 * n / len(jobs))}%) | {'yes' if have else '**no**'} |")
    lines += ["", "## Worth a look", ""]
    if missing:
        lines.append("These skills come up often in jobs that match you but are not in your profile:")
        lines.append("")
        lines += [f"- {s}" for s in missing[:8]]
        lines += ["", "If you already have one of these skills, add it to your profile and resume. "
                  "If not, it may be worth learning. Never add a skill you don't have."]
    else:
        lines.append("Your profile already covers the most requested skills.")
    salaries = [j["salary"] for j in jobs if j.get("salary")]
    if salaries:
        lines += ["", f"## Salaries listed ({len(salaries)} of {len(jobs)} jobs)", ""]
        lines += [f"- {s}" for s in salaries[:15]]
    return "\n".join(lines) + "\n", len(jobs)
