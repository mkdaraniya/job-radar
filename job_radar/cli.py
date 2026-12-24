"""Command line: job-radar run | sources | validate | clean."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone

from job_radar import __version__, report, storage
from job_radar.config import SOURCE_NAMES, ConfigError, Profile, load_profile
from job_radar.net import ALLOWED_HOSTS, HttpClient
from job_radar.pipeline import process
from job_radar.sources import LABELS, ResponseCache, collect

DEFAULT_PROFILE = "config/profile.local.yaml"
OFFICIAL = {"remotive": "official API", "remoteok": "official API", "arbeitnow": "official API",
            "weworkremotely": "official RSS", "naukri": "public search",
            "indeed": "public search"}


def _load(path: str) -> Profile:
    try:
        return load_profile(path)
    except ConfigError as exc:
        print(f"Profile problem: {exc}", file=sys.stderr)
        raise SystemExit(2) from None


def cmd_run(args) -> int:
    profile = _load(args.profile)
    names = profile.enabled_sources()
    if not names:
        print("No sources are enabled. Turn some on under 'sources:' in your profile "
              "(see docs/SOURCES.md).", file=sys.stderr)
        return 2
    try:
        folder = storage.open_folder(profile.storage_folder)
    except storage.StorageError as exc:
        print(f"Storage problem: {exc}", file=sys.stderr)
        return 2
    removed = storage.purge_old(folder, profile.retention_days)
    if removed:
        print(f"Deleted {removed} file(s) older than {profile.retention_days} days.")

    client = HttpClient()
    cache = ResponseCache(None if args.no_cache else folder / "cache")
    results = []
    for name in names:
        print(f"→ {LABELS[name]} …", end=" ", flush=True)
        result = collect(name, profile, client, cache)
        results.append(result)
        print(f"{len(result.jobs)} listings" + (f" ({result.error})" if result.error else ""))

    now = datetime.now(timezone.utc)
    rejected: list = []
    kept, dropped = process([j for r in results for j in r.jobs], profile, now, rejected)
    today = now.date().isoformat()
    seen = storage.load_seen(folder, profile.retention_days, today)
    new = storage.mark_seen(folder, kept, seen, today)
    md_path, csv_path = report.write(folder, kept, dropped, results, profile, now, rejected)

    print(f"\nKept {len(kept)} of {sum(len(r.jobs) for r in results)} listings "
          f"({new} new since your last run). Top matches:")
    for job in kept[:5]:
        mark = "🆕" if job.is_new else "  "
        warn = "  ⚠️ " + job.flags[0] if job.flags else ""
        print(f"  {job.score:>3} {mark} {job.title} · {job.company} · {job.tier}{warn}")
    for tip in report.hints(kept, dropped, results, profile):
        print(f"  tip: {tip}")
    print(f"\nReport: {md_path}\nCSV:    {csv_path}")
    return 0


def cmd_sources(args) -> int:
    enabled: set[str] = set()
    try:
        enabled = set(load_profile(args.profile).enabled_sources())
    except ConfigError:
        pass
    print("Supported sources (details and terms: docs/SOURCES.md)\n")
    for name in SOURCE_NAMES:
        mark = "on " if name in enabled else "off"
        print(f"  [{mark}] {LABELS[name]:<17} {OFFICIAL[name]}")
    print("\nJob Radar can only contact: " + ", ".join(ALLOWED_HOSTS))
    print("Not supported on purpose: LinkedIn, Google Jobs, Glassdoor, sites that need a login.")
    return 0


def cmd_validate(args) -> int:
    profile = _load(args.profile)
    print(f"Profile OK: {args.profile}")
    print(f"  roles:    {', '.join(profile.primary_roles + profile.secondary_roles) or '-'}")
    print(f"  skills:   {', '.join(profile.core_skills) or '-'}")
    print(f"  tiers:    {' → '.join(t.name for t in profile.tiers)}")
    print(f"  queries:  {', '.join(profile.queries)}  (sent to Naukri/Indeed only)")
    print(f"  sources:  {', '.join(LABELS[n] for n in profile.enabled_sources()) or 'none enabled'}")
    return 0


def cmd_clean(args) -> int:
    folder = "./job-radar-data"
    try:
        folder = load_profile(args.profile).storage_folder
    except ConfigError:
        pass
    if not args.yes:
        answer = input(f"Delete all Job Radar data in '{folder}'? [y/N] ").strip().lower()
        if answer not in ("y", "yes"):
            print("Nothing deleted.")
            return 0
    try:
        deleted = storage.clean(folder)
    except storage.StorageError as exc:
        print(f"Not deleted: {exc}", file=sys.stderr)
        return 2
    print(f"Deleted {deleted}." if deleted else "Nothing to delete.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="job-radar",
        description="Privacy-first job finder. Everything runs and stays on your computer.",
    )
    parser.add_argument("--version", action="version", version=f"job-radar {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name, func, help_text):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--profile", default=DEFAULT_PROFILE, help=f"profile file (default {DEFAULT_PROFILE})")
        p.set_defaults(func=func)
        return p

    run = add("run", cmd_run, "search enabled sources, score jobs and write a report")
    run.add_argument("--no-cache", action="store_true", help="ignore cached feed responses")
    add("sources", cmd_sources, "list supported sources and which are enabled")
    add("validate", cmd_validate, "check your profile file")
    clean = add("clean", cmd_clean, "delete all stored Job Radar data")
    clean.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)
