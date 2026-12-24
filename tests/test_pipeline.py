from datetime import timedelta

import pytest

from conftest import NOW, fixture_bytes
from job_radar.models import Job
from job_radar.normalize import contains_term, parse_experience
from job_radar.pipeline import dedupe, filter_reason, process, score
from job_radar.sources import remoteok, remotive, weworkremotely


def make(**kw):
    base = dict(source="remotive", title="Backend Developer", company="Acme",
                url="https://remotive.com/x", description="Python Django PostgreSQL REST API",
                location="India", work_mode="remote", posted_at=NOW - timedelta(days=1))
    base.update(kw)
    return Job(**base)


def test_whole_words_only():
    assert contains_term("Java Developer", "Java")
    assert not contains_term("JavaScript Developer", "Java")
    assert contains_term("Senior .NET engineer", ".NET")
    assert contains_term("C++ dev", "C++")


@pytest.mark.parametrize("text,expected", [
    ("3-6 Yrs", (3, 6)), ("5+ years of experience", (5, None)),
    ("2 to 4 years", (2, 4)), ("no requirement", (None, None)),
])
def test_parse_experience(text, expected):
    assert parse_experience(text) == expected


def test_dedupe_across_sources():
    a = make(source="remotive", url="https://remotive.com/1")
    b = make(source="remoteok", url="https://remoteok.com/1", salary_max=90000,
             salary_currency="USD", salary_period="year")
    unique = dedupe([a, b])
    assert len(unique) == 1
    assert unique[0].source == "remoteok" and unique[0].also_on == ["remotive"]


@pytest.mark.parametrize("job,reason", [
    (make(title="Python Intern"), "title contains 'Intern'"),
    (make(title="Java Developer", description="Java Spring"), "main stack is Java"),
    (make(title="Chartered Accountant", description="Audit and tax"),
     "not related to your roles or skills"),
    (make(job_type="internship"), "job type is internship"),
    (make(experience_min=12, experience_max=15), "experience required is outside your range"),
    (make(posted_at=NOW - timedelta(days=30)), "older than 3 days"),
    (make(location="USA Only"), "location matches none of your tiers"),
    (make(work_mode="onsite", location="Mumbai"), "location matches none of your tiers"),
])
def test_filter_reasons(profile, job, reason):
    assert filter_reason(job, profile, NOW) == reason


def test_java_python_title_kept(profile):
    assert filter_reason(make(title="Java / Python Developer"), profile, NOW) is None


def test_tier_priority_india_first(profile):
    india = score(make(location="India"), profile, NOW)
    world = score(make(location="Worldwide", url="https://remotive.com/y"), profile, NOW)
    assert india.tier == "Remote in my country"
    assert world.tier == "Remote worldwide"
    assert india.score > world.score


def test_hybrid_and_onsite_tiers(profile):
    assert score(make(work_mode="hybrid", location="Pune, India"), profile, NOW).tier == "Hybrid near me"
    onsite = score(make(work_mode="onsite", location="Ahmedabad, India"), profile, NOW)
    assert onsite.tier == "On-site in my city"


def test_score_has_reasons_and_range(profile):
    job = score(make(title="Senior Backend Developer", salary_max=2000000, salary_currency="INR",
                     salary_period="year"), profile, NOW)
    assert 0 <= job.score <= 100
    assert job.reasons and all(job.reasons)
    assert any("meets your target" in r for r in job.reasons)


def test_salary_below_minimum_scores_lower(profile):
    low = score(make(salary_max=500000, salary_currency="INR", salary_period="year"), profile, NOW)
    high = score(make(salary_max=2500000, salary_currency="INR", salary_period="year"), profile, NOW)
    assert high.score > low.score
    assert any("below your minimum" in r for r in low.reasons)


def test_rank_lower_titles(profile):
    lead = score(make(title="Backend Team Lead"), profile, NOW)
    dev = score(make(title="Senior Backend Developer"), profile, NOW)
    assert lead.score < dev.score
    assert any("rank this lower" in r for r in lead.reasons)


def test_full_pipeline_on_fixtures(profile):
    jobs = (remotive.parse(fixture_bytes("remotive.json"))
            + remoteok.parse(fixture_bytes("remoteok.json"))
            + weworkremotely.parse(fixture_bytes("weworkremotely.rss")))
    kept, dropped = process(jobs, profile, NOW)
    titles = [j.title for j in kept]
    assert "Senior Backend Engineer (Python)" in titles      # merged duplicate kept once
    assert titles.count("Senior Backend Engineer (Python)") == 1
    assert dropped["duplicate of another listing"] == 1
    assert dropped["main stack is Java"] == 1
    assert dropped["location matches none of your tiers"] == 1  # "USA Only"
    assert all(kept[i].score >= kept[i + 1].score for i in range(len(kept) - 1))


@pytest.mark.parametrize("location", ["Gurgaon, India", "Delhi / NCR, India"])
def test_city_aliases(profile, location):
    assert score(make(work_mode="hybrid", location=location), profile, NOW).tier == "Hybrid near me"
