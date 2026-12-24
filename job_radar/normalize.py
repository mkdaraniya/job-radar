"""Helpers that turn messy source data into clean, comparable values."""

from __future__ import annotations

import html
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

_TAG_RE = re.compile(r"<[^>]+>")
_SPACE_RE = re.compile(r"\s+")


def clean_text(value) -> str:
    """Strip HTML tags and entities, collapse whitespace."""
    if value is None:
        return ""
    if isinstance(value, float) and value != value:  # NaN from pandas
        return ""
    text = html.unescape(_TAG_RE.sub(" ", str(value)))
    return _SPACE_RE.sub(" ", text).strip()


def term_pattern(term: str) -> re.Pattern:
    """Match a term as a whole word: 'Java' does not match 'JavaScript', '.NET' works."""
    return re.compile(r"(?<![\w.+#])" + re.escape(term.lower()) + r"(?![\w+#])")


def contains_term(text: str, term: str) -> bool:
    return bool(term) and bool(term_pattern(term).search(text.lower()))


def norm_key(text: str) -> str:
    """Lower-case, letters and digits only. Used for duplicate detection."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


# ---------------------------------------------------------------- work mode

def detect_work_mode(*texts: str, remote_flag: bool | None = None) -> str:
    joined = " ".join(t for t in texts if t).lower()
    if "hybrid" in joined:
        return "hybrid"
    if remote_flag:
        return "remote"
    if re.search(r"\b(remote|work from home|wfh|anywhere)\b", joined):
        return "remote"
    if remote_flag is False:
        return "onsite"
    return "unknown"


# ---------------------------------------------------------------- dates

def parse_date(value) -> datetime | None:
    """Accept ISO strings, RFC-822 (RSS) strings, epoch numbers and date objects."""
    if value is None or value == "":
        return None
    if isinstance(value, float) and value != value:
        return None
    if isinstance(value, datetime):
        dt = value
    elif hasattr(value, "year") and hasattr(value, "month"):  # date
        dt = datetime(value.year, value.month, value.day)
    elif isinstance(value, (int, float)):
        dt = datetime.fromtimestamp(float(value), tz=timezone.utc)
    else:
        text = str(value).strip()
        try:
            dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            try:
                dt = parsedate_to_datetime(text)
            except (TypeError, ValueError):
                return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def age_days(dt: datetime | None, now: datetime) -> float | None:
    if dt is None:
        return None
    return max(0.0, (now - dt).total_seconds() / 86400)


# ---------------------------------------------------------------- salary

PERIOD_FACTORS = {"year": 1.0, "month": 12.0, "week": 52.0, "day": 260.0, "hour": 2080.0}
_PERIOD_ALIASES = {
    "yearly": "year", "annual": "year", "annually": "year", "year": "year",
    "monthly": "month", "month": "month",
    "weekly": "week", "week": "week",
    "daily": "day", "day": "day",
    "hourly": "hour", "hour": "hour",
}


def norm_period(value) -> str:
    return _PERIOD_ALIASES.get(clean_text(value).lower(), "")


def to_number(value) -> float | None:
    if value is None or value == "":
        return None
    try:
        number = float(str(value).replace(",", ""))
    except ValueError:
        return None
    if number != number or number <= 0:
        return None
    return number


def convert_salary(amount: float, from_period: str, to_period: str) -> float:
    yearly = amount * PERIOD_FACTORS.get(from_period or "year", 1.0)
    return yearly / PERIOD_FACTORS.get(to_period or "year", 1.0)


# ---------------------------------------------------------------- experience

_EXP_RANGE = re.compile(
    r"(\d{1,2}(?:\.\d)?)\s*(?:-|–|to)\s*(\d{1,2}(?:\.\d)?)\s*\+?\s*(?:years?|yrs?)", re.I
)
_EXP_MIN = re.compile(
    r"(?:minimum|min\.?|at least)?\s*(\d{1,2}(?:\.\d)?)\s*\+?\s*(?:years?|yrs?)(?:\s+of)?\s+"
    r"(?:experience|exp\b|hands)",
    re.I,
)


def parse_experience(*texts: str) -> tuple[float | None, float | None]:
    """Find '3-5 years', '5+ years of experience', 'Naukri: 3-6 Yrs' style requirements."""
    for text in texts:
        if not text:
            continue
        m = _EXP_RANGE.search(text)
        if m:
            low, high = float(m.group(1)), float(m.group(2))
            if low <= high <= 40:
                return low, high
        m = _EXP_MIN.search(text)
        if m:
            low = float(m.group(1))
            if low <= 40:
                return low, None
    return None, None
