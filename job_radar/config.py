"""Load and check the user's profile.

The schema is strict on purpose (PRINCIPLES.md 2): any key that is not part of the schema is
rejected, so personal fields like name, email or phone can never sneak in. Values that look like
an email address or phone number are rejected too, because search values are sent to job sites.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

WORK_MODES = ("remote", "hybrid", "onsite")
JOB_TYPES = ("fulltime", "parttime", "contract", "internship")
PERIODS = ("year", "month", "hour")
SOURCE_NAMES = ("naukri", "indeed", "remotive", "remoteok", "arbeitnow", "weworkremotely")
WEIGHT_NAMES = ("role", "skills", "location", "salary", "experience", "freshness", "company")
DEFAULT_WEIGHTS = {"role": 30, "skills": 30, "location": 15, "salary": 10, "experience": 5,
                   "freshness": 5, "company": 5}

PERSONAL_KEYS = {
    "name", "full_name", "first_name", "last_name", "email", "mail", "phone", "mobile",
    "contact", "address", "dob", "date_of_birth", "birthday", "age", "gender", "linkedin",
    "github", "password", "username", "aadhaar", "pan", "ssn", "passport", "resume_text",
}

_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_PHONE_RE = re.compile(r"(?:\+?\d[\s-]?){10,}")


class ConfigError(Exception):
    """A problem with the profile file. The message tells the user how to fix it."""


@dataclass
class LocationTier:
    name: str
    type: str
    countries: list[str] = field(default_factory=list)
    cities: list[str] = field(default_factory=list)


@dataclass
class SourceSettings:
    enabled: bool = False
    country: str = ""   # Indeed only, e.g. "india", "usa", "uk"
    location: str = ""  # Naukri / Indeed only, e.g. "Ahmedabad" (optional)
    full_text: bool = False  # Naukri only: fetch each job's full description (one extra request per job)


@dataclass
class Profile:
    primary_roles: list[str]
    secondary_roles: list[str]
    rank_lower_roles: list[str]
    exclude_roles: list[str]
    core_skills: list[str]
    required_skills: list[str]
    bonus_skills: list[str]
    exclude_stacks: list[str]
    years: float | None
    accept_range: tuple[float, float] | None
    home_country: str
    work_permits: list[str]
    tiers: list[LocationTier]
    salary_currency: str
    salary_period: str
    salary_minimum: float | None
    salary_target: float | None
    job_types: list[str]
    company_prefer: str
    company_avoid: list[str]
    dealbreakers: list[str]
    queries: list[str]
    posted_within_days: int
    results_per_source: int
    sources: dict[str, SourceSettings]
    top_n: int
    group_by_tier: bool
    min_results: int
    weights: dict[str, float]
    storage_folder: str
    retention_days: int

    def enabled_sources(self) -> list[str]:
        return [n for n in SOURCE_NAMES if self.sources[n].enabled]


# Allowed keys per section. A nested dict means "this key holds a mapping with these keys".
_SCHEMA = {
    "roles": {"primary", "secondary", "rank_lower", "exclude"},
    "skills": {"core", "required", "bonus", "exclude_if_primary"},
    "experience": {"years", "accept_range"},
    "location": {"home_country", "work_permits", "tiers"},
    "salary": {"currency", "period", "minimum", "target"},
    "job_types": None,
    "dealbreakers": None,
    "scoring": {"weights"},
    "company": {"prefer", "avoid"},
    "search": {"queries", "posted_within_days", "results_per_source"},
    "sources": set(SOURCE_NAMES),
    "report": {"top_n", "group_by_tier", "min_results"},
    "storage": {"folder", "retention_days"},
}
_TIER_KEYS = {"name", "type", "countries", "cities"}
_SOURCE_KEYS = {"enabled", "country", "location", "full_text"}


def _unknown_key(path: str, key: str) -> ConfigError:
    if str(key).lower() in PERSONAL_KEYS:
        return ConfigError(
            f"'{path}{key}' looks like personal information. Job Radar never needs your name, "
            "email, phone or other personal details. Please remove it."
        )
    return ConfigError(f"unknown setting '{path}{key}'. See config/profile.example.yaml.")


def _check_keys(data: dict, allowed: set, path: str) -> None:
    for key in data:
        if key not in allowed:
            raise _unknown_key(path, key)


def _scan_values(value, path: str = "") -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            _scan_values(v, f"{path}{k}.")
    elif isinstance(value, list):
        for item in value:
            _scan_values(item, path)
    elif isinstance(value, str):
        if _EMAIL_RE.search(value) or _PHONE_RE.search(value):
            raise ConfigError(
                f"'{path.rstrip('.')}' contains what looks like an email address or phone "
                "number. Please remove it: search values are sent to job sites."
            )


def _str_list(value, path: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(v, (str, int, float)) for v in value):
        raise ConfigError(f"'{path}' must be a list of words, e.g. [\"Python\", \"Django\"]")
    return [str(v).strip() for v in value if str(v).strip()]


def _number(value, path: str, minimum: float = 0) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < minimum:
        raise ConfigError(f"'{path}' must be a number of at least {minimum}")
    return float(value)


def _section(raw: dict, name: str) -> dict:
    value = raw.get(name) or {}
    if not isinstance(value, dict):
        raise ConfigError(f"'{name}' must be a section with settings under it")
    _check_keys(value, _SCHEMA[name], f"{name}.")
    return value


def parse_profile(raw) -> Profile:
    if not isinstance(raw, dict):
        raise ConfigError("the profile file is empty or not a YAML mapping")
    _check_keys(raw, set(_SCHEMA), "")
    _scan_values(raw)

    roles = _section(raw, "roles")
    skills = _section(raw, "skills")
    exp = _section(raw, "experience")
    loc = _section(raw, "location")
    sal = _section(raw, "salary")
    comp = _section(raw, "company")
    search = _section(raw, "search")
    src = _section(raw, "sources")
    rep = _section(raw, "report")
    scoring = _section(raw, "scoring")
    sto = _section(raw, "storage")

    primary = _str_list(roles.get("primary"), "roles.primary")
    core = _str_list(skills.get("core"), "skills.core")
    if not primary and not core:
        raise ConfigError("add at least one role under 'roles.primary' or one skill under 'skills.core'")

    accept = exp.get("accept_range")
    accept_range = None
    if accept is not None:
        if (not isinstance(accept, list) or len(accept) != 2
                or not all(isinstance(v, (int, float)) for v in accept) or accept[0] > accept[1]):
            raise ConfigError("'experience.accept_range' must look like [3, 10]")
        accept_range = (float(accept[0]), float(accept[1]))

    tiers: list[LocationTier] = []
    raw_tiers = loc.get("tiers") or []
    if not isinstance(raw_tiers, list):
        raise ConfigError("'location.tiers' must be a list")
    for i, t in enumerate(raw_tiers):
        if not isinstance(t, dict):
            raise ConfigError(f"'location.tiers[{i}]' must be a mapping")
        _check_keys(t, _TIER_KEYS, f"location.tiers[{i}].")
        mode = str(t.get("type", "")).lower()
        if mode not in WORK_MODES:
            raise ConfigError(f"'location.tiers[{i}].type' must be one of {', '.join(WORK_MODES)}")
        tier = LocationTier(
            name=str(t.get("name") or f"{mode.title()} {i + 1}"),
            type=mode,
            countries=_str_list(t.get("countries"), f"location.tiers[{i}].countries"),
            cities=_str_list(t.get("cities"), f"location.tiers[{i}].cities"),
        )
        if mode != "remote" and not tier.cities and not tier.countries:
            raise ConfigError(f"'location.tiers[{i}]' ({mode}) needs 'cities' or 'countries'")
        tiers.append(tier)
    if not tiers:
        raise ConfigError("add at least one entry under 'location.tiers'")

    period = str(sal.get("period") or "year").lower()
    if period not in PERIODS:
        raise ConfigError(f"'salary.period' must be one of {', '.join(PERIODS)}")

    job_types = [j.lower() for j in _str_list(raw.get("job_types"), "job_types")]
    for j in job_types:
        if j not in JOB_TYPES:
            raise ConfigError(f"'job_types' values must be from {', '.join(JOB_TYPES)}")

    prefer = str(comp.get("prefer") or "any").lower()
    if prefer not in ("product", "service", "any"):
        raise ConfigError("'company.prefer' must be product, service or any")

    queries = _str_list(search.get("queries"), "search.queries")
    if not queries:
        queries = (primary or core)[:2]
    if len(queries) > 5:
        raise ConfigError("use at most 5 'search.queries' (to stay polite to job sites)")

    sources: dict[str, SourceSettings] = {}
    for name in SOURCE_NAMES:
        s = src.get(name) or {}
        if not isinstance(s, dict):
            raise ConfigError(f"'sources.{name}' must look like {{ enabled: true }}")
        _check_keys(s, _SOURCE_KEYS, f"sources.{name}.")
        sources[name] = SourceSettings(
            enabled=bool(s.get("enabled", False)),
            country=str(s.get("country") or ""),
            location=str(s.get("location") or ""),
            full_text=bool(s.get("full_text", False)),
        )

    weights = dict(DEFAULT_WEIGHTS)
    raw_weights = scoring.get("weights") or {}
    if not isinstance(raw_weights, dict):
        raise ConfigError("'scoring.weights' must look like { salary: 20, skills: 30 }")
    _check_keys(raw_weights, set(WEIGHT_NAMES), "scoring.weights.")
    for key, value in raw_weights.items():
        weights[key] = _number(value, f"scoring.weights.{key}") or 0.0
    if not any(weights.values()):
        raise ConfigError("'scoring.weights' cannot all be 0")

    results = int(_number(search.get("results_per_source"), "search.results_per_source", 1) or 25)
    if results > 100:
        raise ConfigError("'search.results_per_source' can be at most 100")

    return Profile(
        primary_roles=primary,
        secondary_roles=_str_list(roles.get("secondary"), "roles.secondary"),
        rank_lower_roles=_str_list(roles.get("rank_lower"), "roles.rank_lower"),
        exclude_roles=_str_list(roles.get("exclude"), "roles.exclude"),
        core_skills=core,
        required_skills=_str_list(skills.get("required"), "skills.required"),
        bonus_skills=_str_list(skills.get("bonus"), "skills.bonus"),
        exclude_stacks=_str_list(skills.get("exclude_if_primary"), "skills.exclude_if_primary"),
        years=_number(exp.get("years"), "experience.years"),
        accept_range=accept_range,
        home_country=str(loc.get("home_country") or ""),
        work_permits=_str_list(loc.get("work_permits"), "location.work_permits"),
        tiers=tiers,
        salary_currency=str(sal.get("currency") or "").upper(),
        salary_period=period,
        salary_minimum=_number(sal.get("minimum"), "salary.minimum"),
        salary_target=_number(sal.get("target"), "salary.target"),
        job_types=job_types,
        company_prefer=prefer,
        company_avoid=_str_list(comp.get("avoid"), "company.avoid"),
        dealbreakers=_str_list(raw.get("dealbreakers"), "dealbreakers"),
        queries=queries,
        posted_within_days=int(
            _number(search.get("posted_within_days"), "search.posted_within_days", 1) or 7
        ),
        results_per_source=results,
        sources=sources,
        top_n=int(_number(rep.get("top_n"), "report.top_n", 1) or 15),
        group_by_tier=bool(rep.get("group_by_tier", True)),
        min_results=5 if rep.get("min_results") is None
        else int(_number(rep.get("min_results"), "report.min_results", 0)),
        weights=weights,
        storage_folder=str(sto.get("folder") or "./job-radar-data"),
        retention_days=int(_number(sto.get("retention_days"), "storage.retention_days", 1) or 30),
    )


def load_profile(path: str | Path) -> Profile:
    path = Path(path)
    if not path.is_file():
        raise ConfigError(
            f"profile not found: {path}\n"
            "Create one with:  cp config/profile.example.yaml config/profile.local.yaml"
        )
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(f"could not read {path}: {exc}") from None
    return parse_profile(raw)
