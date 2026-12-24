# Roadmap

Job Radar is built in small, tested phases. Each phase must keep every rule in
[PRINCIPLES.md](PRINCIPLES.md).

Status: ✅ done · 🚧 in progress · 🔲 planned

---

## Phase 0: Foundation ✅
- MIT license, principles, security policy, source list, contribution guide
- Example profile config (no personal-identifier fields by design)

## Phase 1: Find and rank ✅
The core loop: collect → clean → filter → score → report.

- **Sources:** Naukri, Indeed (India + other countries), Remotive, RemoteOK, Arbeitnow,
  We Work Remotely
- **Polite fetching:** small result counts, delays, stop a source on HTTP 429/403, results
  cached for 6 hours so a re-run doesn't ask the sites again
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
- **CLI:** `job-radar run`, `job-radar validate`, `job-radar sources`, `job-radar clean`
- **Tests:** saved sample responses for every source; no network in CI

## Phase 1.1: Sharper results ✅
Ideas found by reviewing other job-search projects (ideas only, no code copied):
- **New vs. seen:** remember which jobs you've already seen (only a hash of the job link and
  the date, stored locally) and mark new ones as 🆕 in the report
- **Filtered-out list:** a second CSV with every dropped job and its reason, so you can check
  nothing good was thrown away
- **Must-have skills and deal-breakers:** `skills.required` (a job must mention at least one) and
  `dealbreakers` (words like "night shift", "service bond", "unpaid" that drop a job)
- **Warning signs:** hidden company name, asks for a fee or deposit, asks to apply on
  WhatsApp/Telegram, recruiter uses a free email address (shown, never hidden silently)
- **Work-permit check:** drop remote jobs that say "must be authorised to work in the US",
  "citizens only" or "no visa sponsorship" when that doesn't fit you
- **Hidden-company flag:** mark listings where the company is "Leading client",
  "Confidential", "Reputed MNC" and similar
- **"Too few results" hints:** when a run finds very little, the report suggests how to widen
  the search (more days, more titles, another location tier)
- **Your own weights:** optional `scoring.weights` to make salary, location or skills count more

## Phase 1.2: Safe AI agent (optional) ✅
A ready-made [Claude Code](https://claude.com/claude-code) agent file in the repo, for people
who want an AI to read the shortlist like a recruiter would:
- runs `job-radar run`, then reads the full description of each top job
- re-ranks them with a plain-language reason ("good fit: Laravel + AWS; risk: asks for Vue")
- warns about scams, fake or misleading listings
- suggests keywords to add to your resume (only skills you confirm you have) and drafts a
  short cover note for the jobs you pick
- **never** logs in, fills in forms, sends messages or applies. You apply yourself

Also built for it (and usable without AI): `job-radar show`, `track` (saved → applied →
interview → offer, with follow-up reminders), `check-facts` (flags invented numbers or skills)
and `market` (skills the matching jobs ask for). Guide: [docs/AGENT.md](docs/AGENT.md).

It runs only when you start it, with your own Claude Code. Job text and the skills you choose
are then sent to the AI provider, so the agent says this clearly before it starts.

Fixes from the first real search (also in this release):
- Indian locations given only as a state code ("GJ, India") are read as the state, and the
  description is checked for a city in your tiers
- Naukri: optional `full_text` to fetch the full job description
- Two more warning signs: posted by a recruitment agency, very short description

## Phase 1.3: Profile check and step-by-step help ✅
- **`/radar-profile <site>`:** the agent reads your own profile on a job site and compares it
  with your real facts: what to keep, change (exact text), remove and ask about
  - you log in yourself in your own browser; the agent never sees a password
  - with a browser tool it only reads the page you opened (no clicks, no typing, no other
    pages, stops at login/OTP/CAPTCHA screens); otherwise a saved page or screenshots
- **`job-radar check-profile`:** the same check without AI, on a saved page (.html, .txt, .md):
  words you never want on a profile (`private/avoid.md`), dates or skills not in your facts,
  and real skills the profile is missing. Phone numbers and emails are never printed
- **Step by step:** every task you do comes one step at a time, waiting for "done", with the
  list saved in `job-radar-data/steps/` so you can continue later
- `/radar-search` suggests a profile check first if there's none from the last 30 days

## Phase 2: Set up in two minutes 🔲
- `job-radar init`: an interactive wizard that asks only what it needs (roles, skills,
  locations in priority order, salary, experience, job type, sources)
- `job-radar init --from-resume resume.pdf`: reads the resume **locally**, suggests roles,
  skills and years of experience, and **asks you to confirm** each before saving. The resume
  file and its text are never stored
- Ready-made profile templates for common roles (software, data, design, finance, sales, …)
- Config validation with clear error messages

## Phase 3: Check and improve 🔲
Already built in Phase 1.1 and 1.2: the job tracker, the market skills report, the fact check
and the main scam warnings. Still to do:
- **Resume keyword check (optional):** compare your resume against one job's description,
  locally, and list missing keywords. It never rewrites your resume and never adds a skill
  you didn't confirm
- **Resume readability check:** check your own resume PDF locally for text that applicant
  tracking systems can't read (broken fonts, joined letters like "ﬁ")
- **More warning signs:** unrealistic pay, and jobs that keep being reposted
- **Is it still open? (optional):** check the job page on its own site for "no longer
  accepting applications" before showing it
- **Role labels:** tag each job with a simple category (Backend, Full stack, DevOps, Data, …)
  so you can scan the report faster
- **Salary ranges** in the market report

## Phase 4: More good sources 🔲
- Company career boards on **Greenhouse, Lever and Ashby** (official public APIs): you list
  target companies, Job Radar watches them
- **Adzuna** (official API, free key you create yourself): covers India, the UK, the US and
  more, with salary data
- **The Muse** (official API, no key): mostly US and Europe
- More regional sources, only if they meet the rules in [docs/SOURCES.md](docs/SOURCES.md)

## Phase 5: Optional AI 🔲
- Off by default. Bring your own key (Gemini, OpenAI or a local model)
- Re-ranks only the top results using public job text and an anonymised skills summary
- Shows exactly what will be sent before sending
- Job descriptions are treated as untrusted text (a listing can't give the AI instructions)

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
