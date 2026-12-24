"""All supported job sources. Adding one needs a docs/SOURCES.md update (see CONTRIBUTING.md)."""

from __future__ import annotations

from job_radar.config import Profile
from job_radar.models import SourceResult
from job_radar.net import HttpClient, NetworkError
from job_radar.sources import arbeitnow, jobsites, remoteok, remotive, weworkremotely
from job_radar.sources.base import ResponseCache, fetch_cached

FEEDS = {m.NAME: m for m in (remotive, remoteok, arbeitnow, weworkremotely)}
LABELS = {**{n: m.LABEL for n, m in FEEDS.items()}, **jobsites.LABELS}
SITE_URLS = {
    "naukri": "https://www.naukri.com",
    "indeed": "https://www.indeed.com",
    "remotive": "https://remotive.com",
    "remoteok": "https://remoteok.com",
    "arbeitnow": "https://www.arbeitnow.com",
    "weworkremotely": "https://weworkremotely.com",
}


def collect(name: str, profile: Profile, client: HttpClient, cache: ResponseCache,
            scraper=None) -> SourceResult:
    if name in jobsites.LABELS:
        return jobsites.collect(name, profile, scraper=scraper, cache=cache)

    module = FEEDS[name]
    # Feeds are downloaded whole; nothing about you is sent, not even your search terms.
    result = SourceResult(source=name, sent={"request": module.URL, "search terms": "none"})
    try:
        result.jobs = module.parse(fetch_cached(client, cache, module.URL))
    except NetworkError as exc:
        result.error = str(exc)
    except (ValueError, KeyError, TypeError, AttributeError):
        result.error = "the feed format changed; please open an issue"
    return result
