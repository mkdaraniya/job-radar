"""The profile check: compares a saved job-site profile with the facts file, locally."""

import pytest

from job_radar import cli, profilecheck

FACTS = """Senior PHP Developer. Codemink, March 2024 - present. Scrumwheel, April 2016 - February 2024.
PHP, Laravel, MySQL, Redis, Docker, AWS (EC2, S3, RDS). B.C.A. 2011 - 2014."""

PAGE = """<html><head><style>.x{color:red}</style><script>var mca = "MCA";</script></head>
<body><h2>Employment</h2><p>Senior PHP Developer &amp; Laravel</p>
<p>Codemink, Mar 2024 to Nov 2025</p><p>Skills: PHP, Laravel, MySQL, Java</p>
<p>Education: MCA, L.J. Institute</p><p>Mobile: 9876543210</p></body></html>"""


def test_html_to_text_drops_scripts_and_styles():
    text = profilecheck.html_to_text(PAGE)
    assert "Senior PHP Developer & Laravel" in text
    assert "color:red" not in text and "var mca" not in text


def test_check_finds_wrong_date_unknown_skill_missing_skills_and_avoid_words():
    text = profilecheck.html_to_text(PAGE)
    result = profilecheck.check(text, FACTS, avoid=["MCA", "Technical Lead"])
    unsupported = {(i.kind, i.value) for i in result.unsupported}
    assert ("number", "2025") in unsupported          # the wrong end date
    assert ("skill", "Java") in unsupported
    assert {"Redis", "Docker", "AWS"} <= set(result.missing)
    assert "PHP" not in result.missing
    assert [p for p, _ in result.avoid_found] == ["MCA"]
    assert not result.ok


def test_phone_numbers_and_emails_are_never_echoed():
    text = profilecheck.html_to_text(PAGE) + " Email: someone@example.com Java"
    out = profilecheck.render(profilecheck.check(text, FACTS, avoid=["MCA"]))
    assert "9876543210" not in out
    assert "someone@example.com" not in out


def test_priority_skills_come_first_in_missing():
    result = profilecheck.check("PHP and Laravel", FACTS, priority=["Docker"])
    assert result.missing[0] == "Docker"


def test_clean_profile_is_ok():
    page = "Senior PHP Developer. PHP, Laravel, MySQL, Redis, Docker, AWS (EC2, S3, RDS). March 2024. B.C.A."
    result = profilecheck.check(page, FACTS)
    assert result.ok
    assert profilecheck.render(result).startswith("OK")


def test_load_avoid_skips_comments(tmp_path):
    f = tmp_path / "avoid.md"
    f.write_text("# words I never want\n> note\n- MCA\n\nTechnical Lead\n", encoding="utf-8")
    assert profilecheck.load_avoid(f) == ["MCA", "Technical Lead"]
    assert profilecheck.load_avoid(tmp_path / "missing.md") == []


def test_pdf_is_refused_with_a_clear_message(tmp_path):
    f = tmp_path / "profile.pdf"
    f.write_bytes(b"%PDF-1.4")
    with pytest.raises(profilecheck.ProfileTextError, match="text or HTML"):
        profilecheck.load_text(f)


def test_cli_check_profile(tmp_path, capsys):
    page = tmp_path / "naukri.html"
    page.write_text(PAGE, encoding="utf-8")
    facts = tmp_path / "facts.md"
    facts.write_text(FACTS, encoding="utf-8")
    avoid = tmp_path / "avoid.md"
    avoid.write_text("MCA\n", encoding="utf-8")
    code = cli.main(["check-profile", str(page), "--facts", str(facts), "--avoid", str(avoid),
                     "--profile", str(tmp_path / "none.yaml")])
    out = capsys.readouterr().out
    assert code == 1
    assert "Remove (1)" in out and "MCA" in out
    assert "2025" in out and "Java" in out
    assert "9876543210" not in out


def test_agent_rules_keep_profile_reading_read_only():
    from conftest import ROOT
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    command = (ROOT / ".claude/commands/radar-profile.md").read_text(encoding="utf-8")
    assert "Never ask for, type or store a password" in agents
    assert "logs in themselves" in agents and "Go step by step" in agents
    assert "Check the site's limits before you suggest" in agents and "site-notes" in command
    assert "never change" in command.lower() and "Never click" in command
    for name in ("radar-profile", "radar-search", "radar-tailor"):
        assert (ROOT / f".claude/commands/{name}.md").exists()
        assert f"/{name}" in agents
