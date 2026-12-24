import csv
from collections import Counter
from datetime import timedelta

import pytest

from conftest import NOW
from job_radar import report, storage
from job_radar.config import ConfigError, parse_profile
from job_radar.models import Job, SourceResult
from job_radar.pipeline import filter_reason, process, score
from job_radar.warnings import permit_needed, warning_flags


def make(**kw):
    base = dict(source="remotive", title="Backend Developer", company="Acme",
                url="https://remotive.com/x", description="Python Django PostgreSQL REST API",
                location="Worldwide", work_mode="remote", posted_at=NOW - timedelta(days=1))
    base.update(kw)
    return Job(**base)


# ---------------------------------------------------------------- must-haves and deal-breakers

def test_required_skills(raw_profile):
    raw_profile["skills"]["required"] = ["Django"]
    p = parse_profile(raw_profile)
    assert filter_reason(make(), p, NOW) is None
    assert filter_reason(make(description="Python Flask PostgreSQL"), p, NOW) == \
        "missing all of your must-have skills"


def test_dealbreakers(profile):
    job = make(description="Python Django. Night shift (US hours).")
    assert filter_reason(job, profile, NOW) == "mentions your deal-breaker 'night shift'"


# ---------------------------------------------------------------- work permit

@pytest.mark.parametrize("text,country", [
    ("Applicants must be authorized to work in the United States.", "US"),
    ("UK citizens only.", "UK"),
    ("Open to Canada-based candidates only.", "Canada"),
])
def test_permit_needed(text, country):
    assert permit_needed(make(description=text), "India", []) == country


def test_permit_ok_when_listed_or_local():
    job = make(description="Must be authorized to work in the US.")
    assert permit_needed(job, "India", ["USA"]) is None
    assert permit_needed(make(description="Must be eligible to work in India.",
                              location="India"), "India", []) is None


def test_no_sponsorship_ignored_for_remote():
    assert permit_needed(make(description="We cannot sponsor visas."), "India", []) is None
    onsite = make(description="We cannot sponsor visas.", work_mode="onsite", location="Berlin")
    assert permit_needed(onsite, "India", []) is not None


def test_permit_filter_reason(profile):
    job = make(description="Python Django. Must be authorized to work in the US.")
    assert filter_reason(job, profile, NOW) == "needs a work permit for US"


# ---------------------------------------------------------------- warnings

@pytest.mark.parametrize("kw,flag", [
    ({"company": "Leading Client"}, "company name hidden"),
    ({"company": ""}, "company name hidden"),
    ({"description": "Pay a registration fee of Rs 2000"}, "asks for a fee or deposit (possible scam)"),
    ({"description": "Send CV on WhatsApp"}, "asks to apply on WhatsApp/Telegram"),
    ({"description": "Mail hr.jobs@gmail.com"}, "recruiter uses a free email address"),
    ({"company": "Seacross Recruitment Services"},
     "posted by a recruitment agency (real employer not named)"),
    ({"description": "PHP. Work from home."}, "very short description: ask for the full job details first"),
])
def test_warning_flags(kw, flag):
    assert flag in warning_flags(make(**kw))


LONG = "Python Django PostgreSQL REST API. " * 20


def test_clean_job_has_no_flags():
    assert warning_flags(make(description=LONG)) == []


def test_flags_attached_by_score(profile):
    job = score(make(company="Confidential", description=LONG), profile, NOW)
    assert job.flags == ["company name hidden"]


# ---------------------------------------------------------------- weights

def test_weights_change_ranking(raw_profile):
    cheap = make(salary_max=500000, salary_currency="INR", salary_period="year",
                 title="Senior Backend Developer")
    rich = make(salary_max=3000000, salary_currency="INR", salary_period="year",
                title="Backend Developer", url="https://remotive.com/y")
    raw_profile["scoring"] = {"weights": {"salary": 200}}
    p = parse_profile(raw_profile)
    assert score(rich, p, NOW).score > score(cheap, p, NOW).score


def test_default_weights_score_in_range(profile):
    job = score(make(title="Senior Backend Developer"), profile, NOW)
    assert 0 <= job.score <= 100


@pytest.mark.parametrize("weights", [{"luck": 5}, {"role": 0, "skills": 0, "location": 0,
                                                    "salary": 0, "experience": 0,
                                                    "freshness": 0, "company": 0}])
def test_bad_weights_rejected(raw_profile, weights):
    raw_profile["scoring"] = {"weights": weights}
    with pytest.raises(ConfigError):
        parse_profile(raw_profile)


# ---------------------------------------------------------------- seen jobs

def test_seen_jobs_marked_new_once(tmp_path):
    folder = storage.open_folder(str(tmp_path / "data"))
    jobs = [make(), make(url="https://remotive.com/y")]
    seen = storage.load_seen(folder, 30, "2026-12-20")
    assert storage.mark_seen(folder, jobs, seen, "2026-12-20") == 2
    again = [make(), make(url="https://remotive.com/z")]
    seen = storage.load_seen(folder, 30, "2026-12-21")
    assert storage.mark_seen(folder, again, seen, "2026-12-21") == 1
    assert [j.is_new for j in again] == [False, True]
    stored = (folder / storage.SEEN_FILE).read_text()
    assert "remotive.com" not in stored  # only hashes are kept


def test_seen_jobs_expire(tmp_path):
    folder = storage.open_folder(str(tmp_path / "data"))
    storage.mark_seen(folder, [make()], {}, "2026-10-01")
    assert storage.load_seen(folder, 30, "2026-12-20") == {}


# ---------------------------------------------------------------- report: filtered CSV and hints

def test_filtered_csv_and_hints(tmp_path, profile):
    jobs = [make(title="Chartered Accountant", description="Audit"),
            make(title="Java Developer", description="Java", url="https://remotive.com/j")]
    rejected: list = []
    kept, dropped = process(jobs, profile, NOW, rejected)
    assert kept == [] and len(rejected) == 2
    results = [SourceResult(source="remotive", jobs=jobs)]
    md, csv_path = report.write(tmp_path, kept, dropped, results, profile, NOW, rejected)
    filtered = list(csv.DictReader((csv_path.parent / (csv_path.stem + "-filtered.csv")).open()))
    assert {r["reason"] for r in filtered} == {"not related to your roles or skills", "main stack is Java"}
    text = md.read_text()
    assert "Ideas to widen the search" in text and "roles" in text


def test_no_hints_when_enough_results(profile):
    kept = [make(url=f"https://remotive.com/{i}") for i in range(profile.min_results)]
    assert report.hints(kept, Counter({"older than 3 days": 9}), [], profile) == []
