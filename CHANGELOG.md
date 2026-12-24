# Changelog

All notable changes to Job Radar are listed here. Versions follow
[Semantic Versioning](https://semver.org/). Before 1.0, a minor version may change the
profile format; the release notes will say how to update yours.

## [0.1.0] - 2026-12-24

First public release.

### Find and rank
- Six sources: Naukri and Indeed (optional `[jobsites]` extra), Remotive, Remote OK,
  Arbeitnow and We Work Remotely
- One clean format for every job, with duplicates removed across sites
- Filters for main stack, experience range, location tiers, age, excluded titles and
  companies, must-have skills and deal-breakers, with a count per reason
- Score 0–100 with plain reasons (role, skills, location tier, salary, experience,
  freshness, company type), with weights you can change
- Reports on your machine: Markdown, CSV and JSON, plus a CSV of every filtered-out job
- 🆕 marks for jobs you haven't seen before, and hints when a search finds too little

### Safety
- Warning signs: hidden company name, recruitment agency, very short description, asks for
  a fee or deposit, asks to apply on WhatsApp or Telegram, free email address, work permit
  that doesn't fit you
- HTTPS only, to an allow-list of job sources, with delays and a stop on HTTP 429/403
- Results cached for 6 hours so re-runs don't ask the sites again
- The profile can't hold names, emails or phone numbers; reports are CSV-safe

### Optional AI agent
- A ready-made agent file for Claude Code that reads the shortlist like a recruiter,
  scores fit 1–5 and drafts tailored applications from your own facts only
- It never logs in, fills in forms, sends messages or applies
- Local tools usable without AI: `show`, `track`, `check-facts`, `market`, `clean`

[0.1.0]: https://github.com/mkdaraniya/job-radar/releases/tag/v0.1.0
