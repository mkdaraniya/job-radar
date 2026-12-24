# Roadmap

Job Radar is built in small, tested phases. Each phase must keep every rule in
[PRINCIPLES.md](PRINCIPLES.md).

Status: ✅ done · 🚧 in progress · 🔲 planned

---

## Phase 0: Foundation ✅
- MIT license, principles, security policy, source list, contribution guide
- Example profile config (no personal-identifier fields by design)

## Phase 1: Find and rank 🚧
The core loop: collect → clean → filter → score → report.

- **Sources:** Naukri, Indeed (India + other countries), Remotive, RemoteOK, Arbeitnow,
  We Work Remotely
- **Polite fetching:** small result counts, delays, stop a source on HTTP 429/403, cache per run
- **Clean:** one schema for every source; normalise titles, locations, salary and dates;
  remove duplicates (the same job on two sites becomes one row)
- **Filter:** wrong main stack, outside your experience range, location matching none of your
  tiers, too old, excluded titles or companies. The report shows a count per reason
- **Score 0–100 with reasons**, from:
  - role/title match (primary > secondary > rank-lower)
  - skill overlap (core and bonus)
  - location tier (your priority order, e.g. remote in my country first)
  - salary vs. your minimum and target (unknown = neutral)
  - experience fit
  - company type preference (product / service signals)
  - freshness
- **Report:** a Markdown + CSV report on your machine, top N grouped by location tier, every
  job with its score, reason, source attribution and apply link
- **CLI:** `job-radar run`, `job-radar sources`, `job-radar clean`
- **Tests:** saved sample responses for every source; no network in CI

## Phase 2: Set up in two minutes 🔲
- `job-radar init`: an interactive wizard that asks only what it needs (roles, skills,
  locations in priority order, salary, experience, job type, sources)
- `job-radar init --from-resume resume.pdf`: reads the resume **locally**, suggests roles,
  skills and years of experience, and **asks you to confirm** each before saving. The resume
  file and its text are never stored
- Ready-made profile templates for common roles (software, data, design, finance, sales, …)
- Config validation with clear error messages

## Phase 3: Track and improve 🔲
- **Tracker:** mark jobs as `saved`, `applied`, `interview`, `offer`, `rejected`, with your own
  notes; already-seen jobs are never shown as new
- **Market and skills-gap report:** which skills, tools and titles appear most in the jobs
  that match you, which of them are missing from your profile, and typical salary ranges.
  Suggestions only. You decide what is true for you and what to add to your resume
- **Resume keyword check (optional):** compare your resume against one job's description,
  locally, and list missing keywords. It never rewrites your resume and never adds a skill
  you didn't confirm
- **Ghost-job and scam warnings:** flag listings that ask for payment, have no company name,
  use free email domains for "HR", or have been reposted for months

## Phase 4: More good sources 🔲
- Company career boards on **Greenhouse, Lever and Ashby** (official public APIs): you list
  target companies, Job Radar watches them
- More regional sources, only if they meet the rules in [docs/SOURCES.md](docs/SOURCES.md)

## Phase 5: Optional AI 🔲
- Off by default. Bring your own key (Gemini, OpenAI or a local model)
- Re-ranks only the top results using public job text and an anonymised skills summary
- Shows exactly what will be sent before sending

## Phase 6: Comfort 🔲
- HTML report you can open in a browser
- Optional daily schedule (cron / Task Scheduler) and a desktop notification when there are
  strong new matches
- Install with `pipx install job-radar`

---

## Never on the roadmap

Auto-apply, form filling, logging in to job sites, LinkedIn scraping, CAPTCHA solving, proxy
rotation, telemetry, or any hosted service that holds your data. See
[PRINCIPLES.md](PRINCIPLES.md).
