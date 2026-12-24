"""Clean → dedupe → filter → score. Pure functions, no network, no files."""

from __future__ import annotations

from collections import Counter
from datetime import datetime

from job_radar.config import Profile
from job_radar.matching import best_tier, role_matches, role_partial, skills_in
from job_radar.models import Job
from job_radar.normalize import age_days, contains_term, convert_salary, norm_key

# ---------------------------------------------------------------- dedupe


def _richness(job: Job) -> int:
    return (2 if job.salary_min or job.salary_max else 0) + min(len(job.description), 2000) // 500


def dedupe(jobs: list[Job]) -> list[Job]:
    """The same job on several sites becomes one entry; the others are listed in `also_on`."""
    best: dict[str, Job] = {}
    seen_urls: set[str] = set()
    for job in jobs:
        if job.url in seen_urls:
            continue
        seen_urls.add(job.url)
        key = f"{norm_key(job.title)}|{norm_key(job.company)}" if job.company else job.url
        current = best.get(key)
        if current is None:
            best[key] = job
            continue
        keep, other = (job, current) if _richness(job) > _richness(current) else (current, job)
        keep.also_on = sorted(set(keep.also_on + other.also_on + [other.source]) - {keep.source})
        best[key] = keep
    return list(best.values())


# ---------------------------------------------------------------- filter

def is_relevant(job: Job, profile: Profile) -> bool:
    if any(role_matches(job.title, r) for r in profile.primary_roles + profile.secondary_roles):
        return True
    if any(contains_term(job.title, r) for r in profile.rank_lower_roles):
        return True
    title_and_tags = job.title + " " + " ".join(job.tags)
    if any(contains_term(title_and_tags, s) for s in profile.core_skills):
        return True
    return len(skills_in(job, profile.core_skills)) >= 2


def filter_reason(job: Job, profile: Profile, now: datetime) -> str | None:
    """Return why a job is dropped, or None to keep it."""
    title = job.title
    for role in profile.exclude_roles:
        if contains_term(title, role):
            return f"title contains '{role}'"
    for company in profile.company_avoid:
        if company and company.lower() in job.company.lower():
            return "company on your avoid list"
    for stack in profile.exclude_stacks:
        if contains_term(title, stack) and not any(contains_term(title, s) for s in profile.core_skills):
            return f"main stack is {stack}"
    if not is_relevant(job, profile):
        return "not related to your roles or skills"
    if profile.job_types and job.job_type and job.job_type not in profile.job_types:
        return f"job type is {job.job_type}"
    if profile.accept_range and (job.experience_min is not None):
        low, high = profile.accept_range
        if job.experience_min > high or (job.experience_max is not None and job.experience_max < low):
            return "experience required is outside your range"
    age = age_days(job.posted_at, now)
    if age is not None and age > profile.posted_within_days:
        return f"older than {profile.posted_within_days} days"
    if best_tier(job, profile) is None:
        return "location matches none of your tiers"
    return None


# ---------------------------------------------------------------- score

_PRODUCT = ("our product", "our platform", "saas", "product company", "our app", "our customers")
_SERVICE = ("our clients", "client projects", "outsourcing", "staffing", "for our client",
            "consulting firm", "it services")


def _role_points(job: Job, profile: Profile) -> tuple[int, str]:
    for role in profile.rank_lower_roles:
        if contains_term(job.title, role):
            return 10, f"title is '{role}' (you rank this lower)"
    for i, role in enumerate(profile.primary_roles):
        if role_matches(job.title, role):
            return max(24, 30 - 2 * i), f"title matches '{role}'"
    for role in profile.secondary_roles:
        if role_matches(job.title, role):
            return 20, f"title matches '{role}' (secondary)"
    for role in profile.primary_roles + profile.secondary_roles:
        if role_partial(job.title, role):
            return 10, f"title partly matches '{role}'"
    return 5, "title matches by skills only"


def _salary_points(job: Job, profile: Profile) -> tuple[int, str]:
    top = job.salary_max or job.salary_min
    if not top:
        return 5, "salary not listed"
    if not profile.salary_currency or job.salary_currency != profile.salary_currency:
        return 5, f"salary in {job.salary_currency or 'unknown currency'}, not compared"
    value = convert_salary(top, job.salary_period, profile.salary_period)
    shown = f"{profile.salary_currency} {value:,.0f}/{profile.salary_period}"
    if profile.salary_target and value >= profile.salary_target:
        return 10, f"salary up to {shown} meets your target"
    if profile.salary_minimum is None or value >= profile.salary_minimum:
        return 7, f"salary up to {shown}"
    return 0, f"salary up to {shown} is below your minimum"


def score(job: Job, profile: Profile, now: datetime) -> Job:
    reasons: list[str] = []
    total = 0

    points, why = _role_points(job, profile)
    total += points
    reasons.append(why)

    core = skills_in(job, profile.core_skills)
    bonus = skills_in(job, profile.bonus_skills)
    if profile.core_skills:
        total += round(25 * len(core) / len(profile.core_skills))
    total += min(5, 2 * len(bonus))
    if core:
        reasons.append(f"skills: {', '.join(core)}" + (f" + {', '.join(bonus)}" if bonus else ""))
    elif bonus:
        reasons.append(f"bonus skills: {', '.join(bonus)}")

    tier = best_tier(job, profile)
    if tier is not None:
        n = len(profile.tiers)
        total += round(15 * (n - tier) / n)
        job.tier = profile.tiers[tier].name
        reasons.append(job.tier)

    points, why = _salary_points(job, profile)
    total += points
    if why != "salary not listed":
        reasons.append(why)

    if job.experience_min is not None and profile.years is not None:
        high = job.experience_max if job.experience_max is not None else job.experience_min + 5
        if job.experience_min <= profile.years <= high:
            total += 5
            reasons.append(f"experience fits ({job.experience_min:g}+ yrs asked)")
        else:
            total += 2
    else:
        total += 3

    age = age_days(job.posted_at, now)
    if age is None:
        total += 2
    else:
        total += 5 if age <= 1 else 4 if age <= 3 else 2 if age <= 7 else 0
        reasons.append("posted today" if age < 1 else f"posted {int(age)}d ago")

    text = job.description.lower()
    kind = ("product" if any(w in text for w in _PRODUCT)
            else "service" if any(w in text for w in _SERVICE) else "")
    if profile.company_prefer == "any":
        total += 5
    elif kind == profile.company_prefer:
        total += 5
        reasons.append(f"{kind} company signals")
    elif kind:
        total += 1
        reasons.append(f"looks like a {kind} company")
    else:
        total += 3

    job.score = max(0, min(100, total))
    job.reasons = reasons
    return job


# ---------------------------------------------------------------- all together

def process(jobs: list[Job], profile: Profile, now: datetime) -> tuple[list[Job], Counter]:
    unique = dedupe(jobs)
    kept: list[Job] = []
    dropped: Counter = Counter()
    duplicates = len(jobs) - len(unique)
    if duplicates:
        dropped["duplicate of another listing"] = duplicates
    for job in unique:
        reason = filter_reason(job, profile, now)
        if reason:
            dropped[reason] += 1
        else:
            kept.append(score(job, profile, now))
    kept.sort(key=lambda j: (-j.score, -(j.posted_at.timestamp() if j.posted_at else 0)))
    return kept, dropped
