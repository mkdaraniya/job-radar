# Security Policy

Job Radar is built to keep your data on your own machine (see [PRINCIPLES.md](PRINCIPLES.md)).
A break of those principles, for example a request to an unlisted website or personal data
written anywhere it shouldn't be, is treated as a **security bug**.

## Reporting a vulnerability

Please report security problems **privately** through GitHub:

1. Go to the repository's **Security** tab.
2. Click **Report a vulnerability**.
3. Describe the problem, how to reproduce it, and the impact.

Please do not open a public issue for security problems.

You can expect an acknowledgement within a few days. Confirmed issues are fixed as a priority
and credited in the release notes (unless you prefer to stay anonymous).

## Supported versions

Only the latest release on the `main` branch receives security fixes.

## Good practice for users

- Keep your real profile in `config/profile.local.yaml` (git-ignored). Never commit it.
- If you enable optional AI features, keep your API key only in `.env` (git-ignored).
- Run `job-radar clean` to delete all locally stored job data at any time.
