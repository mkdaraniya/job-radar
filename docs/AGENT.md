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
| `/radar-profile naukri` | Your own profile on a job site, read-only, checked against your facts; then the fixes, one step at a time |
| `/radar-search` | A search, then each top job read in full and scored 1–5 with evidence, gaps and red flags |
| `/radar-tailor 3` | A tailored resume and a short cover note for job 3, checked against your real facts |
| `/radar-answers 3` | Copy-paste answers for job 3's application form, checked the same way |
| `/radar-interview 3` | Likely questions, STAR answer outlines from your real projects, questions to ask |
| `/radar-track` | Your applications, which ones need a follow-up, and draft follow-up notes |
| `/radar-market` | The skills the matching jobs ask for, and honest suggestions for your resume |

## Checking your own profile (`/radar-profile`)

Recruiters see your job-site profile before your resume, so it should match your real facts.

1. **You** open the site (Naukri, LinkedIn, Indeed, Instahyre, …) in your own browser and
   **log in yourself**. The agent never sees or asks for your password.
2. The agent reads your profile page in one of three ways:
   - **Browser tool** (for example a browser extension for your AI assistant), if you have one
     and agree: it reads only the page you opened, scrolling down. It never clicks Edit, Save,
     Apply or anything else, never types, never opens other pages, and stops at any login,
     OTP or CAPTCHA screen.
   - **Saved page:** Ctrl+S (HTML) or Ctrl+P → Save as PDF, or copy the text into a file.
   - **Screenshots** of each section.
3. It compares every section with `private/resume.md` and lists what to **keep**, **change**
   (with the exact text to paste), **remove** and **ask** you about. Words you never want on a
   profile (for example an unfinished degree) go in `private/avoid.md`.
4. Before suggesting text, it checks each field's limits (how many roles or locations, how
   many characters) and remembers what it learns in `job-radar-data/site-notes/`.
5. It gives you **one step at a time** and waits for "done". The list is saved in
   `job-radar-data/steps/`, so you can stop and continue the next day.

Some sites don't allow automated tools at all. If in doubt, use the saved page: it works the
same and touches nothing.

Without AI, run the same check yourself:

```bash
job-radar check-profile my-naukri-profile.html   # or .txt / .md
```

It lists words from `private/avoid.md` found on the profile, dates, numbers or skills that
aren't in your facts file (a wrong end date shows up here), and real skills the profile is
missing. It never prints phone numbers or email addresses.

## Step by step

Whenever you have something to do (update a profile, apply, fix a setting), the agent gives you
one small step: where to click, what to paste, then "tell me when it's done". It ticks each
step in `job-radar-data/steps/<task>.md` and picks up from the first open step next time.

## What it never does

- Log in, ask for a password or OTP, create accounts, fill in forms, click Apply, upload files
  or solve CAPTCHAs
- Change your profile on any site (it gives you the text; you paste it)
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
job-radar check-profile page.html # your saved profile page vs. private/resume.md
job-radar market               # skills the matching jobs ask for
```
