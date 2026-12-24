"""Tests that enforce PRINCIPLES.md. If one fails, a privacy promise is broken."""

import re
import subprocess

import pytest

from conftest import ROOT
from job_radar.config import ConfigError, parse_profile
from job_radar.net import ALLOWED_HOSTS, host_allowed


def test_allow_list_matches_sources_doc():
    doc = (ROOT / "docs" / "SOURCES.md").read_text()
    block = doc.split("<!-- allow-list:start -->")[1].split("<!-- allow-list:end -->")[0]
    documented = re.findall(r"^- (\S+)$", block, re.M)
    assert sorted(documented) == sorted(ALLOWED_HOSTS)


def test_no_unlisted_hosts_in_code():
    """Every https URL written in the package must be on the allow-list (or this repo)."""
    for path in (ROOT / "job_radar").rglob("*.py"):
        for url in re.findall(r"https://[^\s\"')]+", path.read_text()):
            if "github.com/mkdaraniya/job-radar" in url:
                continue
            assert host_allowed(url), f"{path.name}: {url} is not on the allow-list"


@pytest.mark.parametrize("url,ok", [
    ("https://remotive.com/api/remote-jobs", True),
    ("https://www.arbeitnow.com/api/job-board-api", True),
    ("http://remotive.com/api", False),                  # plain HTTP
    ("https://remotive.com.evil.example/api", False),    # look-alike domain
    ("https://evilremotive.com/api", False),
    ("https://linkedin.com/jobs", False),
    ("file:///etc/passwd", False),
])
def test_host_allowed(url, ok):
    assert host_allowed(url) is ok


@pytest.mark.parametrize("key", ["email", "phone", "name", "address", "linkedin"])
def test_personal_top_level_fields_rejected(raw_profile, key):
    raw_profile[key] = "x"
    with pytest.raises(ConfigError, match="personal information"):
        parse_profile(raw_profile)


def test_personal_nested_field_rejected(raw_profile):
    raw_profile["roles"]["email"] = "x"
    with pytest.raises(ConfigError, match="personal information"):
        parse_profile(raw_profile)


def test_unknown_field_rejected(raw_profile):
    raw_profile["search"]["cookies"] = "abc"
    with pytest.raises(ConfigError, match="unknown setting"):
        parse_profile(raw_profile)


@pytest.mark.parametrize("value", ["jane@example.com python", "call +91 98765 43210"])
def test_email_or_phone_in_values_rejected(raw_profile, value):
    raw_profile["search"]["queries"] = [value]
    with pytest.raises(ConfigError, match="email address or phone"):
        parse_profile(raw_profile)


def test_example_profile_has_no_personal_fields(raw_profile):
    parse_profile(raw_profile)  # strict schema: would raise if it had any


@pytest.mark.parametrize("path", [
    "config/profile.local.yaml", "job-radar-data/reports/report.md", "my_resume.pdf",
    "cv.docx", ".env", ".env.production",
])
def test_gitignore_protects_personal_files(path):
    result = subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT, check=False)
    assert result.returncode == 0, f"{path} is not git-ignored"


def test_env_example_not_ignored():
    result = subprocess.run(["git", "check-ignore", "-q", ".env.example"], cwd=ROOT, check=False)
    assert result.returncode == 1
