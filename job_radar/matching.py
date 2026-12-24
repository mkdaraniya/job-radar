"""Matching jobs against the profile: roles, skills and location tiers."""

from __future__ import annotations

import re

from job_radar.config import LocationTier, Profile
from job_radar.models import Job
from job_radar.normalize import contains_term

_SENIORITY = {"senior", "sr", "junior", "jr", "lead", "principal", "staff", "mid", "level",
              "i", "ii", "iii", "the", "and", "of"}
_JOINS = [(r"back[\s-]?end", "backend"), (r"front[\s-]?end", "frontend"),
          (r"full[\s-]?stack", "fullstack"), (r"dev[\s-]?ops", "devops"),
          (r"engineer\b", "developer"), (r"programmer\b", "developer")]

WORLDWIDE_WORDS = ("worldwide", "anywhere", "global", "work from anywhere")
REGIONS = {
    "india": ("asia", "apac", "south asia", "asia pacific", "emea"),
    "pakistan": ("asia", "apac", "south asia", "emea"),
    "bangladesh": ("asia", "apac", "south asia"),
    "philippines": ("asia", "apac", "southeast asia"),
    "united kingdom": ("europe", "emea", "uk"),
    "uk": ("europe", "emea", "united kingdom"),
    "germany": ("europe", "emea", "eu"),
    "usa": ("americas", "north america", "us", "united states"),
    "united states": ("americas", "north america", "us", "usa"),
    "canada": ("americas", "north america"),
}

# Common other names for cities, so "Bangalore" matches a tier listing "Bengaluru".
CITY_ALIASES = {
    "bengaluru": ("bangalore",), "bangalore": ("bengaluru",),
    "gurugram": ("gurgaon", "delhi ncr", "delhi / ncr", "ncr"), "gurgaon": ("gurugram", "ncr"),
    "noida": ("delhi ncr", "delhi / ncr", "ncr"), "delhi": ("new delhi", "ncr"),
    "mumbai": ("bombay", "navi mumbai", "thane"), "chennai": ("madras",),
    "kolkata": ("calcutta",), "ahmedabad": ("gandhinagar",), "pune": ("pimpri", "hinjewadi"),
    "hyderabad": ("secunderabad", "hitech city"),
}

# Indian states and their two-letter codes (Indeed often gives only "GJ, India").
INDIA_STATES = {
    "AP": "Andhra Pradesh", "AS": "Assam", "BR": "Bihar", "CH": "Chandigarh", "CT": "Chhattisgarh",
    "DL": "Delhi", "GA": "Goa", "GJ": "Gujarat", "HR": "Haryana", "HP": "Himachal Pradesh",
    "JH": "Jharkhand", "JK": "Jammu and Kashmir", "KA": "Karnataka", "KL": "Kerala",
    "MP": "Madhya Pradesh", "MH": "Maharashtra", "OR": "Odisha", "OD": "Odisha", "PB": "Punjab",
    "RJ": "Rajasthan", "TN": "Tamil Nadu", "TS": "Telangana", "TG": "Telangana",
    "UP": "Uttar Pradesh", "UK": "Uttarakhand", "UL": "Uttarakhand", "WB": "West Bengal",
}
_STATE_NAMES = {name.lower() for name in INDIA_STATES.values()}


def expand_state_codes(location: str) -> str:
    """'GJ, India' → 'Gujarat, India'. Only whole comma-separated parts are replaced."""
    parts = [p.strip() for p in location.split(",")]
    return ", ".join(INDIA_STATES.get(p, p) if len(p) == 2 and p.isupper() else p for p in parts)


def _city_unknown(location: str) -> bool:
    """True when a location names only a state and/or country, not a city."""
    parts = [p.strip().lower() for p in location.split(",") if p.strip()]
    return bool(parts) and all(p in _STATE_NAMES or p in ("india", "remote") for p in parts)


def _tokens(text: str) -> set[str]:
    text = text.lower()
    for pattern, repl in _JOINS:
        text = re.sub(pattern, repl, text)
    return {t for t in re.findall(r"[a-z0-9+#.]+", text) if t not in _SENIORITY}


def role_matches(title: str, role: str) -> bool:
    """'Backend Developer' matches 'Sr. Back-end Engineer (Python)'."""
    wanted = _tokens(role)
    return bool(wanted) and wanted <= _tokens(title)


def role_partial(title: str, role: str) -> bool:
    wanted = _tokens(role) - {"developer"}
    return bool(wanted & _tokens(title))


def job_text(job: Job) -> str:
    return " ".join([job.title, " ".join(job.tags), job.description])


def skills_in(job: Job, skills: list[str]) -> list[str]:
    text = job_text(job)
    return [s for s in skills if contains_term(text, s)]


# ---------------------------------------------------------------- location

def home_country(profile: Profile) -> str:
    if profile.home_country:
        return profile.home_country
    for tier in profile.tiers:
        for country in tier.countries:
            if country.lower() != "any":
                return country
    return ""


def _mentions(text: str, words) -> bool:
    return any(contains_term(text, w) for w in words if w)


def _remote_allows(location: str, home: str) -> bool:
    """Can someone living in `home` take this remote job?"""
    loc = location.lower().strip()
    if not loc or _mentions(loc, WORLDWIDE_WORDS) or loc in ("remote", "remote job"):
        return True
    if home and (contains_term(loc, home) or _mentions(loc, REGIONS.get(home.lower(), ()))):
        return True
    return False


def tier_matches(job: Job, tier: LocationTier, home: str) -> bool:
    location = job.location
    if tier.type == "remote":
        if job.work_mode != "remote":
            return False
        countries = [c for c in tier.countries if c]
        if not countries:
            return True
        for country in countries:
            if country.lower() == "any":
                if _remote_allows(location, home):
                    return True
            elif contains_term(location, country):
                return True
        return False

    if tier.type == "hybrid" and job.work_mode != "hybrid":
        return False
    if tier.type == "onsite" and job.work_mode not in ("onsite", "unknown"):
        return False
    places = list(tier.cities or tier.countries)
    for city in tier.cities:
        places += CITY_ALIASES.get(city.lower(), ())
    if _mentions(location, places):
        return True
    # Only a state is given: look for one of your cities in the job description instead.
    if tier.cities and _city_unknown(location):
        cities = [c for c in places if c.lower() not in _STATE_NAMES]
        return _mentions(job.description[:3000], cities)
    return False


def best_tier(job: Job, profile: Profile) -> int | None:
    home = home_country(profile)
    for i, tier in enumerate(profile.tiers):
        if tier_matches(job, tier, home):
            return i
    return None
