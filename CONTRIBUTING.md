# Contributing to Job Radar

Thanks for helping! Job Radar earns users' trust by being small, honest and private, so every
contribution must keep the rules in [PRINCIPLES.md](PRINCIPLES.md).

## Before you start

- For bigger changes, open an issue first to discuss the idea.
- Read [docs/SOURCES.md](docs/SOURCES.md) before adding or changing a job source.

## Rules for every pull request

1. **No new network destinations** unless the PR adds them to the allow-list in
   `docs/SOURCES.md` and explains the source's terms of use.
2. **No personal data**: no new config fields for name, email, phone, address or similar;
   never log or save resume text; never commit real profiles, reports or data.
3. **No acting on the user's behalf**: no logins, auto-apply, form filling, messaging,
   CAPTCHA solving or proxy rotation.
4. **Tests run offline.** Add saved sample responses (fixtures) for any source change.
   Remove personal data from fixtures before committing.
5. **Explain scoring changes.** If you change how jobs are scored, update the reasons shown
   to users and the docs.
6. Keep dependencies minimal. A new dependency needs a reason in the PR description.

## Development

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ruff check .
pytest -q
```

Tests block all network access (see `tests/conftest.py`). Source tests use saved samples in
`tests/fixtures/`; use made-up company names and no real people in fixtures.

Code map:
- `job_radar/net.py`: the only HTTP client, with the allow-list
- `job_radar/sources/`: one file per source, each turning its data into a `Job`
- `job_radar/pipeline.py`: dedupe, filter and score (pure functions)
- `job_radar/report.py`, `job_radar/storage.py` and `job_radar/tracker.py`: the only places that write files
- `job_radar/factcheck.py`, `job_radar/profilecheck.py` and `job_radar/market.py`: local tools used by the optional AI agent
- `AGENTS.md` and `.claude/commands/`: the agent's rules and commands

## Code of conduct

Be respectful and constructive. Harassment or discrimination of any kind is not tolerated.
