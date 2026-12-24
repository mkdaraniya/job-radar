# Job Radar Principles

These are the rules Job Radar is built on. They are not marketing: every rule below is either
enforced by code and tests, or checked in every pull request review. If a change would break
one of these rules, it does not get merged.

---

## 1. Your data never leaves your computer

- Job Radar runs **only on your own machine**. There is no Job Radar server, no account and
  no sign-up.
- **No telemetry, analytics, crash reporting or tracking of any kind.** Not now, not as an
  opt-out, not "anonymous".
- The **only** network requests Job Radar makes are job searches to the sources **you
  enabled**. Each request carries only what a search needs: search keywords, a location,
  and filters such as "remote" or "posted in the last 3 days".
- Job Radar **never sends** your resume, name, email, phone number, address, salary history
  or any other personal detail to any job site.
- `job-radar sources` lists every website the tool can contact. Nothing outside that list is
  ever contacted.

## 2. We do not collect personal identifiers

- The configuration file has **no fields** for your name, email, phone, address, date of
  birth, ID numbers or social profiles. Job Radar does not need them, so it never asks.
- What you configure is about **the job you want**: roles, skills, locations, salary range,
  experience and job type.

## 3. Your resume stays private

- When you build your profile from a resume, the file is **read on your machine only**.
- Job Radar extracts skills, job titles and years of experience, **shows them to you for
  review**, and saves only what you approve into your local config.
- The resume file itself and its full text are **never copied, stored or uploaded** by Job Radar.
- If you use the optional AI agent, you keep your own facts file in `private/` (git-ignored). It
  is yours: Job Radar's code never uploads it, and you can delete it any time.

## 4. Storage is local, minimal and easy to delete

- Everything Job Radar saves lives in **one folder you choose** (default: `./job-radar-data/`).
- It stores only public job listing data (title, company, location, link, posted date,
  description) plus your own notes and statuses.
- Old results are removed automatically after a retention period you set (default 30 days).
- `job-radar clean` deletes all stored data in one command.
- Personal files are git-ignored by default, and a test fails if one is ever committed.

## 5. It never acts on your behalf

Job Radar **finds and ranks** jobs. **You** decide and apply. It will never:

- log in to any website, or ask for, store or use a password, cookie or session;
- apply to a job, fill an application form, or click "Apply";
- message, comment, connect or email anyone;
- solve or bypass a CAPTCHA, a rate limit, a block or a paywall;
- rotate proxies or disguise itself to avoid a website's limits.

## 6. It is polite to job websites

- Small result counts per run, delays between requests, and a cap on runs per day.
- If a source answers "too many requests" (HTTP 429) or "forbidden" (403), Job Radar **stops
  using that source for the run** and tells you. It does not retry around a block.
- Sources that forbid automated access or block it immediately (such as LinkedIn) are
  **not supported, by design**.
- Where a source asks for attribution (for example RemoteOK), Job Radar shows it.

## 7. AI is optional, off by default, and yours

- Job Radar works **fully without AI**. Scoring is rule-based and runs offline.
- If you choose to enable AI scoring later, you bring **your own API key**. The key is read
  from your local `.env` file and is never printed, logged or saved anywhere else.
- Before anything is sent, Job Radar shows **exactly what will be sent**: public job text plus
  an anonymised skills summary. Never your resume, never your identity.
- The optional AI agent ([docs/AGENT.md](docs/AGENT.md)) runs on your own AI assistant. It
  tells you before it starts that the job texts and resume facts it reads go to your AI
  provider. It never logs in, asks for a password, fills in forms, sends messages or applies,
  and every draft is checked against your real facts (`job-radar check-facts`).
- To check **your own** job-site profile, the agent may read the profile page that **you**
  opened, after **you** logged in yourself in your own browser, only if your AI assistant has
  a browser tool and you agree. It only reads: it never clicks, types, edits or opens other
  pages, and it stops at any login, OTP or CAPTCHA screen. Without a browser tool you give it a
  saved copy or screenshots instead. Job Radar's own code never opens these sites.

## 8. Honest results

- Every score comes with a **reason** ("Remote India, 8 of 10 skills match, product company,
  posted today"), so you can see why a job ranks where it does.
- Nothing is hidden silently: the report shows how many jobs were filtered out and why.
- Job Radar never invents or rewrites job details. Salary, location and dates are shown as the
  source gave them; anything unknown is shown as unknown.

## 9. Secure by default

- No secrets in the repository. API keys come only from environment variables or `.env`.
- Dependencies are few, well known, version-pinned and kept up to date (Dependabot).
- Tests and CI run on saved sample data only. **CI never contacts live job websites.**
- Adding a new network destination requires a pull request that updates
  [docs/SOURCES.md](docs/SOURCES.md) and explains the source's terms of use.

## 10. Transparent and open

- MIT licensed. All code is public and readable.
- Every source, its status and its rules are documented in [docs/SOURCES.md](docs/SOURCES.md).
- Security problems are reported privately (see [SECURITY.md](SECURITY.md)) and fixed in the open.

---

### How these rules are enforced

| Rule | Enforcement |
|---|---|
| Only listed websites are contacted | Test: every URL in the source code must be in the allow-list in `docs/SOURCES.md` |
| No personal identifier fields | Test: the config schema rejects name/email/phone/address-type fields |
| Personal files never committed | `.gitignore` + test that fails if a `*.local.*` file or the data folder is tracked |
| No live requests in CI | Tests run with networking disabled; sources are tested against saved fixtures |
| Stops on 429/403 | Unit tests for every source adapter |
| Reasons for every score | Test: every scored job has a non-empty reason |

*If you find a place where Job Radar breaks one of these rules, please report it. It is a bug.*
