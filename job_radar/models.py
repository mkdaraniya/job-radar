"""The one job format every source is converted into."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Job:
    source: str                     # e.g. "remotive"
    title: str
    company: str
    url: str
    description: str = ""
    location: str = ""              # free text as given by the source
    work_mode: str = "unknown"      # remote | hybrid | onsite | unknown
    tags: list[str] = field(default_factory=list)
    job_type: str = ""              # fulltime | parttime | contract | internship | ""
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str = ""
    salary_period: str = ""         # year | month | hour | ""
    experience_min: float | None = None
    experience_max: float | None = None
    posted_at: datetime | None = None
    also_on: list[str] = field(default_factory=list)  # other sources with the same job

    # Filled in by scoring.
    score: int = 0
    reasons: list[str] = field(default_factory=list)
    tier: str = ""
    flags: list[str] = field(default_factory=list)   # warning signs, shown next to the job
    is_new: bool = True                               # not seen in an earlier run


@dataclass
class SourceResult:
    source: str
    jobs: list[Job] = field(default_factory=list)
    error: str = ""                 # human-readable, e.g. "stopped: HTTP 429 (rate limited)"
    sent: dict = field(default_factory=dict)  # exactly what was sent, shown to the user
