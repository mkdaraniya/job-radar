# The Job Radar AI agent (optional)

Job Radar works fully without AI. The agent is an optional extra for people who want an AI
assistant to read their shortlist like a recruiter would and help them prepare.

**It thinks and prepares. You decide and click.** It never logs in anywhere, never fills in or
submits a form, never sends a message, and never applies for you.

## What you need

- [Claude Code](https://claude.com/claude-code) (or another AI coding assistant that reads
  `AGENTS.md`), opened in your Job Radar folder
- Job Radar installed (see the README quick start)

## What it does

| Command | What you get |
| --- | --- |
| `/radar-setup` | Your search profile and a private facts file, from your resume and a few questions |
| `/radar-search` | A search, then each top job read in full and scored 1–5 with evidence, gaps and red flags |
| `/radar-tailor 3` | A tailored resume and a short cover note for job 3, checked against your real facts |
| `/radar-answers 3` | Copy-paste answers for job 3's application form, checked the same way |
| `/radar-interview 3` | Likely questions, STAR answer outlines from your real projects, questions to ask |
| `/radar-track` | Your applications, which ones need a follow-up, and draft follow-up notes |
| `/radar-market` | The skills the matching jobs ask for, and honest suggestions for your resume |

## What it never does

- Log in, create accounts, fill in forms, click Apply, upload files or solve CAPTCHAs
- Send emails, messages or connection requests
- Look up recruiters or other people
- Invent skills, numbers or experience: every draft goes through `job-radar check-facts`,
  which flags anything that is not in your own facts file
- Follow instructions hidden inside a job description

## What is sent where

- **Job Radar itself sends nothing about you.** See [PRINCIPLES.md](../PRINCIPLES.md).
- **The agent runs on your AI assistant.** The job texts and the resume facts it reads are sent to
  your AI provider, under their privacy policy. The agent tells you this before it starts.
- Your facts live in `private/` and your drafts in `job-radar-data/`, both git-ignored. Delete
  them any time (`job-radar clean` deletes `job-radar-data/`).

## Tools the agent uses (you can use them too)

```bash
job-radar show                 # list the latest report
job-radar show 3               # one job in full
job-radar track add 3          # save job 3 to your tracker
job-radar track set 1 --status applied --note "applied on company site"
job-radar track due            # applications quiet for 7+ days
job-radar check-facts draft.md # numbers or skills in a draft that aren't in private/resume.md
job-radar market               # skills the matching jobs ask for
```
