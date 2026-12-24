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

Setup instructions arrive with Phase 1 (see [ROADMAP.md](ROADMAP.md)).

## Code of conduct

Be respectful and constructive. Harassment or discrimination of any kind is not tolerated.
