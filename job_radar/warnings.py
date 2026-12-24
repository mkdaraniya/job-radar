"""Warning signs in a listing. Pure text checks on the public job text; nothing is fetched.

Flags never hide a job by themselves (except the work-permit check, which is a filter). They
are shown next to the job so you can decide.
"""

from __future__ import annotations

import re

from job_radar.models import Job

HIDDEN_COMPANY = (
    "confidential", "leading client", "our client", "reputed company", "reputed mnc",
    "leading mnc", "top mnc", "a leading", "hiring for", "client of", "undisclosed",
    "stealth", "private company", "company name withheld",
)

AGENCY_WORDS = ("recruitment", "recruiters", "staffing", "placement", "manpower", "consultancy",
                "consultants", "hr services", "hr solutions", "talent acquisition", "hiring partner")

_FEE = re.compile(
    r"\b(registration|joining|training|processing|security)\s+(fee|deposit|charges?)\b"
    r"|\bpay\s+(a\s+)?(fee|deposit)\b|\brefundable\s+deposit\b", re.I)
_CHAT = re.compile(r"\b(whatsapp|telegram)\b", re.I)
_FREE_MAIL = re.compile(r"[\w.+-]+@(gmail|yahoo|hotmail|outlook|rediffmail)\.com", re.I)

_COUNTRY_WORDS = {
    "us": ("us", "u.s.", "usa", "united states", "america"),
    "uk": ("uk", "u.k.", "united kingdom", "britain"),
    "canada": ("canada",), "eu": ("eu", "european union", "europe"),
    "germany": ("germany",), "australia": ("australia",), "india": ("india",),
}
_ALIASES = {w: key for key, words in _COUNTRY_WORDS.items() for w in words}
_COUNTRY_RE = "|".join(sorted((re.escape(w) for w in _ALIASES), key=len, reverse=True))
_PERMIT = re.compile(
    r"(?:authori[sz]ed|eligible|legally (?:able|allowed)|right|permit(?:ted)?)\s+to\s+work\s+"
    r"(?:in|for)\s+(?:the\s+)?(" + _COUNTRY_RE + r")\b"
    r"|\b(" + _COUNTRY_RE + r")\s+citizens?(?:\s+or\s+(?:green card|permanent resident)s?)?\s+only\b"
    r"|\b(" + _COUNTRY_RE + r")[- ]based\s+(?:candidates?|applicants?)\s+only\b",
    re.I,
)
_NO_SPONSOR = re.compile(r"\b(no|not|unable to|cannot|can't|won't|will not)\s+(provide\s+|offer\s+)?"
                         r"(visa\s+)?sponsor", re.I)


def company_hidden(job: Job) -> bool:
    name = job.company.strip().lower()
    return not name or any(word in name for word in HIDDEN_COMPANY)


def warning_flags(job: Job) -> list[str]:
    text = f"{job.title} {job.description}"
    flags = []
    if company_hidden(job):
        flags.append("company name hidden")
    elif any(word in job.company.lower() for word in AGENCY_WORDS):
        flags.append("posted by a recruitment agency (real employer not named)")
    if len(job.description.strip()) < 300:
        flags.append("very short description: ask for the full job details first")
    if _FEE.search(text):
        flags.append("asks for a fee or deposit (possible scam)")
    if _CHAT.search(text):
        flags.append("asks to apply on WhatsApp/Telegram")
    if _FREE_MAIL.search(text):
        flags.append("recruiter uses a free email address")
    return flags


def _norm_country(name: str) -> str:
    return _ALIASES.get(name.strip().lower(), name.strip().lower())


def permit_needed(job: Job, home: str, permits: list[str]) -> str | None:
    """Return the country a job requires work rights in, if you don't have them."""
    allowed = {_norm_country(c) for c in [home, *permits] if c}
    location = job.location.lower()
    if any(w in location for c in allowed for w in _COUNTRY_WORDS.get(c, (c,))):
        return None  # the job is in a country you can work in
    match = _PERMIT.search(job.description)
    if match:
        country = _norm_country(next(g for g in match.groups() if g))
        if country not in allowed:
            return country.upper() if len(country) <= 2 else country.title()
    # "No sponsorship" only matters when you'd have to move there (not for remote work).
    if job.work_mode != "remote" and _NO_SPONSOR.search(job.description):
        return "the job's country (no visa sponsorship)"
    return None
