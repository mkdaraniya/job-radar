---
description: Tailored resume and short cover note for one job, fact-checked
argument-hint: "<job number from the latest report>"
---

Prepare a tailored resume and a short cover note for job $ARGUMENTS. Follow the hard rules in
AGENTS.md (section A), especially rule 4 (never invent).

1. Run `job-radar show $ARGUMENTS` and read the job. Read `private/resume.md`.
2. Write `job-radar-data/applications/<company>-<role>/resume.md`:
   - keep their real current or most recent job title at the top
   - reorder and reword their real experience so the parts this job asks for come first; use the
     job's wording only where it truthfully describes what they did
   - never add a skill, tool, number, employer or result that is not in `private/resume.md`
   - keep it to 1–2 pages, plain headings, no tables or images (easy for applicant tracking systems)
3. Write `cover-note.md` in the same folder: under 200 words, specific to this company and job,
   based only on real facts. No clichés, no flattery.
4. Run `job-radar check-facts <file>` on both files. Fix or remove every issue it lists, then
   run it again until it passes. If a missing fact would help, ask the person instead.
5. Show both drafts. Remind them to read every line, and that they apply themselves.
6. Offer the next step: `/radar-answers $ARGUMENTS`.
