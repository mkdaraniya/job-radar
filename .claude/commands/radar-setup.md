---
description: Set up Job Radar from your resume and a few questions
---

Set up Job Radar for this person. Follow the hard rules in AGENTS.md (section A).

1. Say the privacy note from AGENTS.md rule 5. Then ask for the path to their resume
   (PDF, Word or text). If they don't want to share it, build the facts by asking questions.
2. Read the resume and write `private/resume.md`, using `examples/private/resume.example.md` as
   the layout. Copy facts faithfully: job titles, employers, dates, projects, skills, numbers.
   Do not improve, inflate or add anything. Show a short summary and ask them to correct it.
3. Ask only for what the resume doesn't answer, **one question at a time**:
   - the job titles they want, in priority order, and titles to avoid
   - must-have skills, and stacks they don't want as the main job
   - where they want to work, in priority order (e.g. remote in my country, hybrid in my city,
     on-site, remote worldwide), their home country, and other countries they may legally work in
   - salary: currency, period, the minimum, and a target
   - job types (full-time, contract, …) and deal-breakers (e.g. night shift, service bond)
   - which sources to turn on: explain that Naukri and Indeed suit India (they need
     `pip install -e ".[jobsites]"`), and the four remote feeds suit remote work
4. Write `config/profile.local.yaml`, starting from `config/profile.example.yaml`. It must contain
   **no** name, email, phone, address or other personal details (the schema rejects them).
   Keep `search.queries` short (2–3 phrases).
5. Optionally fill `private/answers.md` from `examples/private/answers.example.md` with the
   answers they choose to give (notice period, availability, salary policy). Never guess them.
6. Run `job-radar validate` and fix any problem it reports. Tell them the next step:
   `/radar-search`.
