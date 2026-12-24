from datetime import timedelta

import pytest

from conftest import NOW
from job_radar.matching import expand_state_codes
from job_radar.models import Job
from job_radar.pipeline import filter_reason, score
from job_radar.sources import jobsites
from job_radar.sources.base import ResponseCache


@pytest.mark.parametrize("raw,expected", [
    ("GJ, India", "Gujarat, India"),
    ("Surat, GJ, India", "Surat, Gujarat, India"),
    ("Mumbai (All Areas), India", "Mumbai (All Areas), India"),
    ("Remote", "Remote"),
])
def test_expand_state_codes(raw, expected):
    assert expand_state_codes(raw) == expected


def make(**kw):
    base = dict(source="indeed", title="PHP Developer", company="Acme",
                url="https://in.indeed.com/viewjob?jk=1", description="Django Python PostgreSQL",
                work_mode="onsite", posted_at=NOW - timedelta(days=1))
    base.update(kw)
    return Job(**base)


def test_state_only_location_uses_description_city(profile):
    # The example profile's on-site tier is Ahmedabad.
    job = make(location="Gujarat, India", description="Python Django role in our Ahmedabad office.")
    assert score(job, profile, NOW).tier == "On-site in my city"


def test_state_only_location_without_city_is_filtered(profile):
    job = make(location="Gujarat, India", description="Python Django role in our Surat office.")
    assert filter_reason(job, profile, NOW) == "location matches none of your tiers"


def test_city_in_location_still_wins(profile):
    job = make(location="Mumbai, India", description="Python Django; visits to Ahmedabad")
    assert filter_reason(job, profile, NOW) == "location matches none of your tiers"


def test_jobsites_results_cached(profile, tmp_path):
    calls = []

    def fake_scraper(**params):
        calls.append(params)
        return [{"job_url": "https://in.indeed.com/viewjob?jk=9", "title": "PHP Developer",
                 "company": "Acme", "location": "GJ, India", "emails": ["x@example.com"]}]

    cache = ResponseCache(tmp_path / "cache")
    first = jobsites.collect("indeed", profile, scraper=fake_scraper, sleep=lambda s: None, cache=cache)
    second = jobsites.collect("indeed", profile, scraper=fake_scraper, sleep=lambda s: None, cache=cache)
    assert len(calls) == len(profile.queries)          # second run used the cache
    assert first.jobs[0].location == second.jobs[0].location == "Gujarat, India"
    stored = b"".join(f.read_bytes() for f in (tmp_path / "cache").iterdir())
    assert b"x@example.com" not in stored              # recruiter emails never cached
