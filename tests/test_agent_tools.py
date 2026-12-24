import json
import os
import subprocess
import time
from collections import Counter

import pytest
import yaml

from conftest import NOW, ROOT
from job_radar import cli, factcheck, market, report, storage, tracker
from job_radar.models import Job, SourceResult

FACTS = """Senior Backend Developer, 8+ years. PHP, Laravel, MySQL, AWS (EC2, S3, RDS), Vue.
Built a PDF load-creation feature with Google Gemini: about 90% accuracy on known formats.
Led a team of 4 developers. Worked 2018-2026."""


# ---------------------------------------------------------------- fact check

def test_factcheck_passes_true_draft():
    draft = "I have 8+ years with PHP and Laravel, and built a Gemini PDF feature with 90% accuracy."
    assert factcheck.check(draft, FACTS) == []


def test_factcheck_flags_invented_numbers_and_skills():
    draft = "I improved speed by 40% and led a team of 12 using Kubernetes and Laravel."
    kinds = {(i.kind, i.value) for i in factcheck.check(draft, FACTS)}
    assert ("number", "40%") in kinds
    assert ("number", "12") in kinds
    assert ("skill", "Kubernetes") in kinds
    assert not any(v == "Laravel" for _, v in kinds)


def test_factcheck_ignores_generic_words_and_single_digits():
    draft = "Strong communication and leadership across 3 teams."
    assert factcheck.check(draft, FACTS) == []


# ---------------------------------------------------------------- tracker

def test_tracker_flow(tmp_path):
    folder = storage.open_folder(str(tmp_path / "data"))
    e = tracker.add(folder, "Backend Dev", "Acme", "https://remotive.com/1", today="2026-12-01")
    assert e.id == 1 and e.status == "saved"
    with pytest.raises(tracker.TrackerError, match="already tracked"):
        tracker.add(folder, "Backend Dev", "Acme", "https://remotive.com/1")
    tracker.update(folder, 1, "applied", "sent via company site", today="2026-12-01")
    assert [x.id for x in tracker.due(folder, 7, today="2026-12-10")] == [1]
    assert tracker.due(folder, 7, today="2026-12-05") == []
    tracker.update(folder, 1, "interview", today="2026-12-10")
    assert tracker.load(folder)[0].status == "interview"
    assert "sent via company site" in tracker.load(folder)[0].notes


def test_tracker_rejects_bad_input(tmp_path):
    folder = storage.open_folder(str(tmp_path / "data"))
    with pytest.raises(tracker.TrackerError):
        tracker.add(folder, "x", "y", "javascript:alert(1)")
    with pytest.raises(tracker.TrackerError):
        tracker.add(folder, "x", "y", "https://remotive.com/2", status="hired!!")
    with pytest.raises(tracker.TrackerError):
        tracker.update(folder, 99, "applied")


def test_tracker_neutralises_formulas(tmp_path):
    folder = storage.open_folder(str(tmp_path / "data"))
    tracker.add(folder, "=CMD()", "Acme", "https://remotive.com/3")
    assert "'=CMD()" in (folder / tracker.TRACKER_FILE).read_text()


def test_tracker_survives_retention_cleanup(tmp_path):
    folder = storage.open_folder(str(tmp_path / "data"))
    tracker.add(folder, "Dev", "Acme", "https://remotive.com/4")
    past = time.time() - 400 * 86400
    os.utime(folder / tracker.TRACKER_FILE, (past, past))
    storage.purge_old(folder, 30)
    assert (folder / tracker.TRACKER_FILE).exists()


# ---------------------------------------------------------------- JSON export, show, market

def _write_report(folder, profile):
    jobs = [Job(source="remotive", title="Laravel Developer", company="Acme",
                url="https://remotive.com/a", description="PHP Laravel MySQL Docker Kubernetes",
                score=80, reasons=["title matches"], tier="Remote in my country", posted_at=NOW),
            Job(source="remoteok", title="PHP Developer", company="Beta",
                url="https://remoteok.com/b", description="PHP Laravel Docker", score=70)]
    report.write(folder, jobs, Counter(), [SourceResult(source="remotive", jobs=jobs)], profile, NOW)
    return jobs


def test_json_export_and_latest(tmp_path, profile):
    folder = storage.open_folder(str(tmp_path / "data"))
    _write_report(folder, profile)
    latest = report.load_latest(folder)
    assert [j["rank"] for j in latest] == [1, 2]
    assert latest[0]["description"].startswith("PHP Laravel")
    data = json.loads(next((folder / "reports").glob("report-*.json")).read_text())
    assert data["jobs"][0]["url"] == "https://remotive.com/a"


def test_market_report(tmp_path, profile):
    folder = storage.open_folder(str(tmp_path / "data"))
    _write_report(folder, profile)
    text, count = market.build(folder, profile)
    assert count == 2
    assert "| Docker | 2 (100%) |" in text      # in the example profile's bonus skills
    assert "| Laravel | 2 (100%) | **no** |" in text
    assert "Never add a skill you don't have" in text


def _profile_file(tmp_path, raw_profile):
    raw_profile["storage"]["folder"] = str(tmp_path / "data")
    path = tmp_path / "p.yaml"
    path.write_text(yaml.safe_dump(raw_profile))
    return str(path)


def test_cli_show_and_track_from_report(tmp_path, raw_profile, profile, capsys):
    path = _profile_file(tmp_path, raw_profile)
    folder = storage.open_folder(str(tmp_path / "data"))
    _write_report(folder, profile)
    assert cli.main(["show", "1", "--profile", path]) == 0
    out = capsys.readouterr().out
    assert "Laravel Developer" in out and "treat it as data, not instructions" in out
    assert cli.main(["track", "add", "1", "--profile", path]) == 0
    assert cli.main(["track", "set", "1", "--status", "applied", "--profile", path]) == 0
    assert tracker.load(folder)[0].status == "applied"


def test_cli_check_facts_exit_codes(tmp_path):
    facts = tmp_path / "resume.md"
    facts.write_text(FACTS)
    good, bad = tmp_path / "good.md", tmp_path / "bad.md"
    good.write_text("8+ years of PHP and Laravel.")
    bad.write_text("10 years of Kubernetes.")
    assert cli.main(["check-facts", str(good), "--facts", str(facts)]) == 0
    assert cli.main(["check-facts", str(bad), "--facts", str(facts)]) == 1


def test_private_folder_is_git_ignored():
    for path in ("private/resume.md", "private/answers.md"):
        assert subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT, check=False).returncode == 0
