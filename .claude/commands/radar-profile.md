---
description: Check your own profile on a job site against your real facts, then fix it step by step
argument-hint: "<site, e.g. naukri, linkedin, indeed>"
---

Check the person's own profile on $ARGUMENTS and help them fix it, one step at a time. Follow
the hard rules in AGENTS.md (section A), especially rules 1, 3, 9 and 10. **You never change
the profile yourself.**

1. Read `private/resume.md` (and `private/avoid.md` if it exists). If `private/resume.md` is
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
   Every new text must pass `job-radar check-facts <file>`.
5. Turn the ✏️ and ❌ items into `job-radar-data/steps/<site>-profile.md`, one small step per
   line (`- [ ] …`), most important first (wrong dates and wrong facts before nice-to-haves).
6. Show a short summary (how many keep / change / remove / ask), then give **only step 1**:
   where to click, what to paste, and "tell me when it's done". After each "done", tick the
   step and give the next one. If the person sends a screenshot, check it before moving on.
7. When the list is done, offer to read the profile again to confirm, and suggest the next
   site or `/radar-search`.
