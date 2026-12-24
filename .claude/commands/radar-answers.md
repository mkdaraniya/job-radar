---
description: Copy-paste answers for one job's application questions, fact-checked
argument-hint: "<job number from the latest report>"
---

Draft answers the person can copy into the application form for job $ARGUMENTS. Follow the hard
rules in AGENTS.md (section A). **You never open, fill in or submit the form.**

1. Run `job-radar show $ARGUMENTS`. Read `private/resume.md` and `private/answers.md`.
2. Ask the person to paste the form's questions if they have them. Otherwise draft the usual ones:
   - a short summary / "About you" (3–4 sentences)
   - "Why do you want to work here?" and "Why this role?" (specific to this job's text)
   - years of experience with the main skills the job asks for (only real numbers)
   - notice period, availability, relocation, expected salary, work authorisation: take these
     **only** from `private/answers.md` or ask the person. Never guess. If they prefer to leave
     salary open, write "Open to discussion based on the role" only if they agree.
3. Save to `job-radar-data/applications/<company>-<role>/answers.md`, one question per heading.
4. Run `job-radar check-facts <file>` and fix every issue until it passes.
5. Show the answers. Remind them: they open the form, paste, review and press Submit themselves.
   Then they can run `job-radar track set <tracker number> --status applied`.
