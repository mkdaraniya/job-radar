---
description: Application tracker and follow-up reminders
argument-hint: "[optional: a status like applied or interview]"
---

Help the person manage their applications. Follow the hard rules in AGENTS.md (section A).

1. Run `job-radar track list` (add `--status $ARGUMENTS` if they gave a status) and
   `job-radar track due`.
2. Summarise: how many saved, applied, in interview, offers, rejected; and which applications
   have gone quiet for 7+ days.
3. For each quiet application, offer a short, polite follow-up message (3–4 sentences) based on
   the job and their real facts. Save it in that job's application folder. **They send it
   themselves**; never send anything.
4. Update statuses only when the person tells you what happened:
   `job-radar track set <number> --status <status> --note "<short note>"`.
