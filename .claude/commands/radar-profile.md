---
description: Check your own profile on a job site against your real facts, then fix it step by step
argument-hint: "<site, e.g. naukri, linkedin, indeed>"
---

Check the person's own profile on $ARGUMENTS and help them fix it, one step at a time. Follow
the hard rules in AGENTS.md (section A), especially rules 1, 3, 9, 10 and 11. **You never change
the profile yourself.**

1. Read `private/resume.md` (and `private/avoid.md` if it exists), and the site notes in
   `job-radar-data/site-notes/<site>.md` if they exist (field limits learned last time). If `private/resume.md` is
   missing, run `/radar-setup` first.
2. Get the live profile (rule 9). Ask which way they prefer:
   - **Browser:** if a browser tool is connected, ask the person to open $ARGUMENTS in their
     own browser, log in themselves and open their profile page, then tell you. Read that page
     only, top to bottom (scroll; expand "show more" only if it changes nothing). Never click
     anything that edits or sends. Stop at any login, OTP or CAPTCHA screen.
   - **Saved page:** Ctrl+S (HTML) or Ctrl+P → Save as PDF, or copy the text into a file.
   - **Screenshots** of each section.
   Say once that the page text goes to their AI provider.
3. Save the page text as `job-radar-data/profile-checks/<site>-<today>.md`. Remove phone
   numbers and email addresses from what you save. If you have it as .txt, .md or .html, run:
   `job-radar check-profile <file>`. It lists words to remove, dates, numbers or skills that
   aren't in the facts file, and real skills the profile is missing.
4. Go through the profile section by section (headline, summary, skills, employment with
   dates, projects, education, salary, notice period, locations, links, resume file) and
   write a fix list under the page text:
   - ✅ **keep**: already right
   - ✏️ **change**: the exact new text to paste, within the site's length limit
   - ❌ **remove**: wrong dates, skills they don't have, anything from `private/avoid.md`
   - ❓ **ask**: things you can't tell from the facts file (for example years per skill)
   Every new text must pass `job-radar check-facts <file>`. Before writing a ✏️ item, check
   that field's limit (rule 10): items, characters, allowed options. If you don't know it, say
   so in the step and give the items ranked, most important first.
   Also check what is **not** there: missing sections and empty fields (for example skills
   with 0 years, no work samples, an old resume file date).
5. Turn the ✏️ and ❌ items into `job-radar-data/steps/<site>-profile.md`, one small step per
   line (`- [ ] …`), most important first (wrong dates and wrong facts before nice-to-haves).
6. Show a short summary (how many keep / change / remove / ask), then give **only step 1**:
   where to click, what to paste, and "tell me when it's done". After each "done", tick the
   step and give the next one. After each step, read the page again (a new saved copy, the
   browser, or a screenshot) and confirm the change really happened: sites sometimes replace
   items instead of adding them. If the person tells you a limit, add it to the site notes.
7. When the list is done, offer to read the profile again to confirm, and suggest the next
   site or `/radar-search`.
