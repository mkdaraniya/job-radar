import csv
import os
import time
from collections import Counter

import pytest
import yaml

from conftest import NOW, ROOT
from job_radar import cli, report, storage
from job_radar.models import Job, SourceResult


def test_open_folder_refuses_foreign_folder(tmp_path):
    foreign = tmp_path / "photos"
    foreign.mkdir()
    (foreign / "holiday.jpg").write_text("x")
    with pytest.raises(storage.StorageError):
        storage.open_folder(str(foreign))


def test_clean_only_deletes_marked_folder(tmp_path):
    foreign = tmp_path / "other"
    foreign.mkdir()
    with pytest.raises(storage.StorageError):
        storage.clean(str(foreign))
    assert foreign.exists()

    ours = storage.open_folder(str(tmp_path / "data"))
    (ours / "reports").mkdir()
    assert storage.clean(str(ours)) == ours
    assert not ours.exists()


def test_refuses_home_and_cwd():
    with pytest.raises(storage.StorageError):
        storage.open_folder(os.path.expanduser("~"))
    with pytest.raises(storage.StorageError):
        storage.open_folder(".")


def test_purge_old(tmp_path):
    folder = storage.open_folder(str(tmp_path / "data"))
    old, new = folder / "old.md", folder / "new.md"
    old.write_text("x")
    new.write_text("y")
    past = time.time() - 40 * 86400
    os.utime(old, (past, past))
    assert storage.purge_old(folder, 30) == 1
    assert new.exists() and not old.exists() and (folder / storage.MARKER).exists()


def test_report_files_and_csv_injection(tmp_path, profile):
    job = Job(source="remoteok", title="=HYPERLINK(\"x\") Dev", company="Acme",
              url="javascript:alert(1)", score=80, reasons=["skills: Python"], tier="Remote worldwide")
    results = [SourceResult(source="remoteok", jobs=[job], sent={"search terms": "none"})]
    md, csv_path = report.write(tmp_path, [job], Counter({"main stack is Java": 2}), results, profile, NOW)
    text = md.read_text()
    assert "javascript:" not in text
    assert "main stack is Java" in text and "Remote OK" in text
    row = next(csv.DictReader(csv_path.open()))
    assert row["title"].startswith("'=")
    assert row["url"] == ""


def test_cli_run_end_to_end(tmp_path, monkeypatch, raw_profile):
    raw_profile["sources"]["remotive"]["enabled"] = True
    raw_profile["storage"]["folder"] = str(tmp_path / "data")
    path = tmp_path / "profile.local.yaml"
    path.write_text(yaml.safe_dump(raw_profile))

    job = Job(source="remotive", title="Senior Backend Developer", company="Acme",
              url="https://remotive.com/1", description="Python Django PostgreSQL REST API",
              location="India", work_mode="remote")
    monkeypatch.setattr(cli, "collect", lambda name, *a, **k: SourceResult(source=name, jobs=[job]))

    assert cli.main(["run", "--profile", str(path)]) == 0
    reports = list((tmp_path / "data" / "reports").glob("*.md"))
    assert len(reports) == 1 and "Senior Backend Developer" in reports[0].read_text()


def test_cli_run_without_sources(tmp_path, raw_profile):
    path = tmp_path / "p.yaml"
    path.write_text(yaml.safe_dump(raw_profile))  # example has every source off
    assert cli.main(["run", "--profile", str(path)]) == 2


def test_cli_validate_example():
    assert cli.main(["validate", "--profile", str(ROOT / "config" / "profile.example.yaml")]) == 0
