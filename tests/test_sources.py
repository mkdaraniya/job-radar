import pytest

from conftest import fixture_bytes
from job_radar.sources import arbeitnow, jobsites, remoteok, remotive, weworkremotely


def test_remotive():
    jobs = remotive.parse(fixture_bytes("remotive.json"))
    assert len(jobs) == 3
    job = jobs[0]
    assert job.title == "Senior Backend Engineer (Python)"
    assert job.company == "Acme Cloud"
    assert job.work_mode == "remote" and job.job_type == "fulltime"
    assert "<" not in job.description and job.description.startswith("Salary: $60k")
    assert job.posted_at.year == 2026


def test_remoteok_skips_legal_notice():
    jobs = remoteok.parse(fixture_bytes("remoteok.json"))
    assert [j.company for j in jobs] == ["Acme Cloud", "Delta Apps"]
    assert jobs[0].salary_max == 90000 and jobs[0].salary_currency == "USD"
    assert jobs[1].salary_max is None  # 0 means "not given"


def test_arbeitnow():
    jobs = arbeitnow.parse(fixture_bytes("arbeitnow.json"))
    assert [j.work_mode for j in jobs] == ["onsite", "remote"]
    assert jobs[1].job_type == "fulltime"


def test_weworkremotely():
    jobs = weworkremotely.parse(fixture_bytes("weworkremotely.rss"))
    assert jobs[0].company == "Eta Labs"
    assert jobs[0].title == "Senior Backend Developer"
    assert jobs[0].location == "Anywhere in the World"
    assert "Python" in jobs[0].description


def test_weworkremotely_refuses_entities():
    evil = b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY e SYSTEM "file:///etc/passwd">]><rss/>'
    with pytest.raises(ValueError):
        weworkremotely.parse(evil)


def _row(**extra):
    row = {"job_url": "https://www.naukri.com/job-listings-1", "title": "Python Developer",
           "company": "Kappa Tech", "location": "Ahmedabad", "date_posted": "2026-12-19",
           "job_type": "fulltime", "is_remote": False, "description": "Django REST API",
           "skills": "Python,Django", "experience_range": "3-6 Yrs",
           "emails": ["recruiter@example.com"], "company_addresses": "1 Main Road",
           "work_from_home_type": "Hybrid", "min_amount": 1500000, "max_amount": 2000000,
           "currency": "INR", "interval": "yearly"}
    row.update(extra)
    return row


def test_jobsites_row_never_keeps_emails_or_addresses():
    job = jobsites.row_to_job("naukri", _row())
    dumped = repr(job.__dict__)
    assert "recruiter@example.com" not in dumped and "1 Main Road" not in dumped
    assert job.work_mode == "hybrid"
    assert (job.experience_min, job.experience_max) == (3, 6)
    assert job.tags == ["Python", "Django"]
    assert job.salary_period == "year" and job.salary_currency == "INR"


def test_jobsites_collect_sends_only_search_settings(profile):
    calls = []

    def fake_scraper(**params):
        calls.append(params)
        return [_row()]

    result = jobsites.collect("naukri", profile, scraper=fake_scraper, sleep=lambda s: None)
    assert len(calls) == len(profile.queries)
    allowed = {"site_name", "search_term", "results_wanted", "hours_old", "description_format",
               "verbose", "location", "country_indeed", "fetch_description"}
    assert set(calls[0]) <= allowed  # never proxies, cookies or user data
    assert result.jobs[0].location == "Ahmedabad, India"
    assert result.error == ""


def test_jobsites_stops_on_rate_limit(profile):
    class Frame(list):
        attrs = {"errors": {"naukri": "HTTP 429 Too Many Requests"}}

    calls = []

    def fake_scraper(**params):
        calls.append(params)
        return Frame()

    result = jobsites.collect("naukri", profile, scraper=fake_scraper, sleep=lambda s: None)
    assert len(calls) == 1
    assert "429" in result.error


def test_jobsites_missing_is_reported(profile, monkeypatch):
    monkeypatch.setattr(jobsites, "_load_scraper", lambda: None)
    result = jobsites.collect("indeed", profile)
    assert "pip install" in result.error
