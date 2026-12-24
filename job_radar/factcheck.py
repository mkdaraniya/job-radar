"""Check an AI-written draft (resume, cover letter, answers) against your real resume.

It finds numbers and skills in the draft that do not appear in your own resume or facts file,
so nothing invented reaches an employer. Runs locally; nothing is sent anywhere.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from job_radar.normalize import contains_term
from job_radar.skills_vocab import GENERIC, SKILLS

_NUMBER = re.compile(r"(?<![\w.])(?:[₹$€£]\s?)?\d[\d,]*(?:\.\d+)?\s?(?:%|\+|k\b|x\b|lakh|lpa|cr)?",
                     re.I)


@dataclass
class Issue:
    kind: str       # "number" | "skill"
    value: str
    context: str


def _digits(text: str) -> str:
    return re.sub(r"[^\d.]", "", text)


def _context(text: str, start: int, end: int) -> str:
    return re.sub(r"\s+", " ", text[max(0, start - 40): end + 40]).strip()


def check(draft: str, facts: str, extra_skills: list[str] | None = None) -> list[Issue]:
    """Return everything in `draft` that `facts` does not support."""
    issues: list[Issue] = []
    fact_numbers = {_digits(m.group()) for m in _NUMBER.finditer(facts)}
    seen: set[str] = set()
    for m in _NUMBER.finditer(draft):
        value = m.group().strip()
        digits = _digits(value)
        if not digits or digits in seen:
            continue
        seen.add(digits)
        if len(digits) == 1 and not value.endswith(("%", "+")):
            continue  # "1 project", "2 teams": too common to judge
        if digits not in fact_numbers:
            issues.append(Issue("number", value, _context(draft, m.start(), m.end())))

    candidates = [s for s in SKILLS if s not in GENERIC] + (extra_skills or [])
    for skill in dict.fromkeys(candidates):
        if contains_term(draft, skill) and not contains_term(facts, skill):
            m = re.search(re.escape(skill), draft, re.I)
            ctx = _context(draft, m.start(), m.end()) if m else skill
            issues.append(Issue("skill", skill, ctx))
    return issues
