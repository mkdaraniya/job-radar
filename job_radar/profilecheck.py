"""Compare one of your job-site profiles with your real facts, locally.

You give it the text of your own profile page (saved as text or HTML, or copied and pasted
into a file). It lists three things:

- things on the profile that are not in your facts file (a wrong date, a skill you don't have)
- skills in your facts file that the profile is missing
- words you never want on a profile (from an optional "avoid" file), found on the profile

Nothing is sent anywhere, and the profile text is not stored by this tool.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

from job_radar import factcheck
from job_radar.normalize import contains_term
from job_radar.skills_vocab import GENERIC, SKILLS

TEXT_SUFFIXES = {".txt", ".md", ".text", ".html", ".htm"}
_LONG_NUMBER = 8  # 8+ digits looks like a phone or ID number: never echo it back
_PERSONAL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\+?\d[\d\s-]{7,}\d")


def _mask(text: str) -> str:
    """Hide emails and phone-like numbers in the context we print."""
    return _PERSONAL.sub("[hidden]", text)


class ProfileTextError(Exception):
    pass


class _TextOnly(HTMLParser):
    """Keep the visible text of an HTML page; drop scripts, styles and tags."""

    _SKIP = {"script", "style", "noscript", "template", "svg"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self._SKIP:
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in self._SKIP and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip and data.strip():
            self.parts.append(data.strip())


def html_to_text(page: str) -> str:
    parser = _TextOnly()
    parser.feed(page)
    return html.unescape("\n".join(parser.parts))


def load_text(path: str | Path) -> str:
    """Read a saved profile page. Text and HTML only (no extra libraries needed)."""
    p = Path(path)
    if p.suffix.lower() not in TEXT_SUFFIXES:
        raise ProfileTextError(
            f"{p.name}: save the profile as text or HTML (.txt, .md, .html), or copy the page "
            "text into a .txt file. PDF files can't be read by Job Radar itself.")
    text = p.read_text(encoding="utf-8", errors="replace")
    if p.suffix.lower() in {".html", ".htm"}:
        text = html_to_text(text)
    return text


def load_avoid(path: str | Path) -> list[str]:
    """One word or phrase per line. Blank lines and lines starting with '#' are skipped."""
    p = Path(path)
    if not p.exists():
        return []
    words = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip().lstrip("-*").strip()
        if line and not line.startswith(("#", ">")):
            words.append(line)
    return words


@dataclass
class ProfileReport:
    unsupported: list[factcheck.Issue] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    avoid_found: list[tuple[str, str]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not (self.unsupported or self.missing or self.avoid_found)


def check(profile_text: str, facts: str, avoid: list[str] | None = None,
          priority: list[str] | None = None) -> ProfileReport:
    """Compare a profile's text with the facts file."""
    result = ProfileReport()
    for issue in factcheck.check(profile_text, facts, extra_skills=priority):
        if issue.kind == "number" and len(re.sub(r"\D", "", issue.value)) >= _LONG_NUMBER:
            continue  # phone or ID numbers are personal; don't repeat them in the output
        result.unsupported.append(factcheck.Issue(issue.kind, issue.value, _mask(issue.context)))

    candidates = list(priority or []) + [s for s in SKILLS if s not in GENERIC]
    for skill in dict.fromkeys(candidates):
        if contains_term(facts, skill) and not contains_term(profile_text, skill):
            result.missing.append(skill)

    for phrase in dict.fromkeys(avoid or []):
        if contains_term(profile_text, phrase):
            m = re.search(re.escape(phrase), profile_text, re.I)
            ctx = factcheck._context(profile_text, m.start(), m.end()) if m else phrase
            result.avoid_found.append((phrase, _mask(ctx)))
    return result


def render(result: ProfileReport) -> str:
    if result.ok:
        return "OK: the profile matches your facts file. Nothing to fix."
    lines = []
    if result.avoid_found:
        lines.append(f"Remove ({len(result.avoid_found)}): words you never want on a profile")
        lines += [f"  - {phrase}  …{ctx}…" for phrase, ctx in result.avoid_found]
    if result.unsupported:
        lines.append(f"Check ({len(result.unsupported)}): on the profile but not in your facts file "
                     "(a wrong date or number, or a skill you don't list)")
        lines += [f"  - [{i.kind}] {i.value}  …{i.context}…" for i in result.unsupported]
    if result.missing:
        lines.append(f"Add ({len(result.missing)}): skills in your facts file the profile doesn't show")
        lines.append("  - " + ", ".join(result.missing))
    return "\n".join(lines)
