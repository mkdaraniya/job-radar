# Job Radar

**A privacy-first, open-source job finder that runs on your own computer.**
It searches safe public job sources, removes duplicates and noise, and ranks every job
against *your* goals with a clear reason, so you spend time applying instead of scrolling.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Status](https://img.shields.io/badge/status-v0.1%20early-orange)
[![CI](https://github.com/mkdaraniya/job-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/mkdaraniya/job-radar/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Privacy](https://img.shields.io/badge/telemetry-none-brightgreen)

> **Status:** early development (v0.1). Searching, filtering, scoring and reports work today.
> The setup wizard and resume-based setup are next. See the [Roadmap](ROADMAP.md).

---

## Why Job Radar?

Job hunting means checking many sites every day, seeing the same job three times, and reading
listings that don't fit your stack, location or salary. Many "AI job tools" fix this by asking
for your passwords, logging in as you, or auto-applying to hundreds of jobs. Job Radar does
the opposite:

- **Your data stays with you.** No account, no server, no telemetry. Nothing personal is sent anywhere.
- **It never acts as you.** No logins, no auto-apply, no messages. You read the shortlist and apply yourself.
- **It works for any job.** Developer, designer, accountant, nurse, sales, any country.
  You describe what you want; Job Radar scores against that.
- **It explains itself.** Every job gets a score from 0 to 100 *and the reason*, and you can
  see what was filtered out and why.

## How it works

```
 your profile (local file)
          │
          ▼
 ┌────────────┐   ┌──────────────┐   ┌──────────┐   ┌──────────────┐   ┌─────────────┐
 │  Collect   │──▶│ Clean/dedupe │──▶│  Filter  │──▶│ Score + why  │──▶│ Local report│
 │ public jobs│   │ one schema   │   │ your     │   │ 0–100, with  │   │ Markdown/CSV│
 │ read-only  │   │ no duplicates│   │ rules    │   │ reasons      │   │ on your disk│
 └────────────┘   └──────────────┘   └──────────┘   └──────────────┘   └─────────────┘
                                                                              │
                                                                              ▼
                                                                    you apply yourself
```

1. **Collect:** sends only your search keywords and location to the sources you enabled.
2. **Clean:** puts every job into the same format and merges duplicates across sites.
3. **Filter:** drops jobs outside your stack, experience range, locations or job types.
4. **Score:** ranks the rest by role match, skills, location priority, salary, experience,
   company type and freshness.
5. **Report:** writes a shortlist grouped by your location priority, with apply links and
   source attribution.

## Our promises

These are the project's rules, enforced in code and tests. Full detail in
[PRINCIPLES.md](PRINCIPLES.md).

| Promise | What it means |
| --- | --- |
| Data never leaves your computer | Only search keywords/location go to sources you enable. No analytics, no tracking. |
| No personal data | The profile has no name, email or phone fields. Your resume is read locally and never stored. |
| Minimal local storage | Results live in `./job-radar-data/`, auto-deleted after 30 days; `job-radar clean` deletes everything. |
| Never acts on your behalf | No logins, passwords, cookies, auto-apply, form filling or CAPTCHA bypass. |
| Polite to job sites | Small requests, delays, and it stops on rate limits (HTTP 429/403). |
| AI is optional | Off by default. If you turn it on, you use your own key and see exactly what is sent. |

## Supported sources

| Source | Region | Access |
| --- | --- | --- |
| Naukri | India | public search |
| Indeed | India + 50 countries | public search |
| Remotive | Remote, worldwide | official API |
| RemoteOK | Remote, worldwide | official API |
| Arbeitnow | Europe + remote | official API |
| We Work Remotely | Remote, worldwide | official RSS |

**Not supported on purpose:** LinkedIn, Google Jobs, Glassdoor and any site that needs a
login or blocks automated access. Details, terms and the full allow-list:
[docs/SOURCES.md](docs/SOURCES.md).

## Your profile

You describe what you want in a simple YAML file. A full example with comments:
[config/profile.example.yaml](config/profile.example.yaml).

```yaml
roles:
  primary: ["Senior Backend Developer"]
skills:
  core: ["Python", "Django", "PostgreSQL"]
location:
  tiers:
    - { name: "Remote in my country", type: remote, countries: ["India"] }
    - { name: "Remote worldwide",     type: remote, countries: ["any"] }
salary: { currency: "INR", period: "year", minimum: 1200000 }
dealbreakers: ["night shift", "service bond"]
sources:
  remotive: { enabled: true }
```

Your real profile goes in `config/profile.local.yaml`, which is git-ignored.

## Quick start

Needs Python 3.10 or newer.

```bash
git clone https://github.com/mkdaraniya/job-radar.git
cd job-radar
python3 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -e .                  # remote job feeds only
pip install -e ".[jobsites]"      # add Naukri and Indeed

cp config/profile.example.yaml config/profile.local.yaml
# edit config/profile.local.yaml: your roles, skills, locations, salary; turn sources on

job-radar validate                # check your profile
job-radar run                     # search, score and write the report
job-radar sources                 # see supported sources and which are on
job-radar clean                   # delete all stored results
```

The report is saved in `job-radar-data/reports/` as Markdown and CSV. It shows:
- the top jobs grouped by your location priority, each with its score, the reasons and the apply link
- 🆕 for jobs you haven't seen in an earlier run
- ⚠️ warning signs: hidden company name, fee or deposit requests, "apply on WhatsApp", free-email recruiters
- every source's status and **exactly what was sent to it**
- how many jobs were filtered out and why, with every dropped job in a separate `-filtered.csv`
- ideas to widen the search when there are only a few matches

Coming in Phase 2: `job-radar init` (answer a few questions) and
`job-radar init --from-resume cv.pdf` (pre-fill from your resume, locally).

## Optional AI agent

If you use [Claude Code](https://claude.com/claude-code) (or a similar AI assistant), open it in
this folder and use the Job Radar agent:

| Command | What you get |
| --- | --- |
| `/radar-setup` | Your profile and private facts file, from your resume and a few questions |
| `/radar-profile naukri` | Your own Naukri (or LinkedIn, Indeed, …) profile checked against your real facts, then fixed with you **one step at a time** |
| `/radar-search` | Each top job read in full and scored 1–5 with evidence, gaps and red flags |
| `/radar-tailor 3` | A tailored resume and short cover note for job 3, fact-checked |
| `/radar-answers 3` | Copy-paste answers for job 3's application form, fact-checked |
| `/radar-interview 3` | Interview preparation from the job and your real projects |
| `/radar-track` | Your applications and follow-up reminders |
| `/radar-market` | Skills the matching jobs ask for, with honest resume suggestions |

**It prepares; you decide and click.** It never logs in, never asks for a password, and never
fills in forms, sends messages or applies. To check your own profile it reads the page you
opened yourself (or a saved copy), and only reads. Every task you do is given one step at a
time. Every draft is checked against your real facts, so nothing invented reaches an employer.
The job texts and resume facts it reads go to your AI provider; it tells you so before it starts.
Details: [docs/AGENT.md](docs/AGENT.md).

Without AI you get the same tools on the command line: `job-radar show`, `track`,
`check-facts`, `check-profile` and `market`.

## Roadmap

- **Phase 1 ✅:** collectors, filters, scoring with reasons, local report, offline tests
- **Phase 1.1 ✅:** new-vs-seen jobs, filtered-out list, must-haves, deal-breakers, work-permit
  check, warning signs, custom weights
- **Phase 1.2 ✅:** optional AI agent, tracker, fact check, market report
- **Phase 1.3 ✅:** profile check (read your own job-site profile, read-only) and step-by-step guidance
- **Phase 2:** setup wizard without AI (`job-radar init`), templates for more job types
- **Phase 3:** resume keyword and readability checks, more scam and ghost-job checks
- **Phase 4:** company career boards (Greenhouse, Lever, Ashby), Adzuna, The Muse
- **Phase 5:** optional AI re-ranking with your own key
- **Phase 6:** HTML report, daily schedule, `pipx` install

Full plan: [ROADMAP.md](ROADMAP.md). What changed in each release: [CHANGELOG.md](CHANGELOG.md).

## FAQ

**Is it free?** Yes, MIT licensed, free for personal and commercial use.

**Does it apply to jobs for me?** No, never. It finds and ranks; you decide and apply.

**Why no LinkedIn?** Its terms forbid scraping and it blocks automated requests quickly. We
only use sources that are safe and fair to use.

**Can it read my resume?** With the optional AI agent, yes: `/radar-setup` reads it, asks you to
confirm, and keeps the facts in your own git-ignored `private/` folder. A setup without AI
(`job-radar init`) is planned.

**Can the agent read my Naukri or LinkedIn profile?** Yes, your own, read-only, and never with
your password. You log in yourself in your own browser and open your profile. If your AI
assistant has a browser tool, the agent reads that page; otherwise you save the page (Ctrl+S
or Ctrl+P) or send screenshots. It compares the profile with your real facts and gives you the
fixes one by one. You make every change yourself.

**Does it send my data to an AI?** Job Radar itself never does. If you use the optional AI agent,
the job texts and resume facts it reads go to your AI provider, and it tells you so first.

**Can it write my cover letter?** The agent drafts one from your real facts only, and
`job-radar check-facts` flags any number or skill that isn't in your resume. You review and send it.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first: every change
must keep the privacy rules. To report a security or privacy problem, see
[SECURITY.md](SECURITY.md).

## Disclaimer

Job Radar reads publicly available listings. You are responsible for using it in line with
each source's terms and your local laws. Job data belongs to the original sites and employers;
always apply through the original listing. Job Radar is not affiliated with any job site.

## Acknowledgements

- [Remotive](https://remotive.com), [Remote OK](https://remoteok.com),
  [Arbeitnow](https://www.arbeitnow.com) and [We Work Remotely](https://weworkremotely.com)
  for their public feeds

## License

[MIT](LICENSE) © 2026 Milind Daraniya
