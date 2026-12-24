"""The only place Job Radar talks to the internet (Naukri/Indeed: see sources/jobsites.py).

Rules enforced here (PRINCIPLES.md 1, 5, 6):
- Only hosts on ALLOWED_HOSTS can be contacted, including after redirects.
- Only HTTPS GET requests. No cookies, no login, no proxies.
- A source that answers 429 or 403 is stopped for the rest of the run.
- Responses are size-limited and requests are spaced out.
"""

from __future__ import annotations

import time
import urllib.error
import urllib.request
from urllib.parse import urlencode, urlparse

from job_radar import __version__

# Must match the allow-list in docs/SOURCES.md (a test checks this).
ALLOWED_HOSTS = (
    "naukri.com",
    "indeed.com",
    "remotive.com",
    "remoteok.com",
    "arbeitnow.com",
    "weworkremotely.com",
)

USER_AGENT = f"job-radar/{__version__} (+https://github.com/mkdaraniya/job-radar)"
TIMEOUT_SECONDS = 20
MAX_BYTES = 15 * 1024 * 1024
DELAY_SECONDS = 2.0


class NetworkError(Exception):
    """A request failed. The message is safe to show to the user."""


class SourceBlocked(NetworkError):
    """The site said 'stop' (HTTP 429 or 403). We stop asking it for this run."""


class HostNotAllowed(NetworkError):
    """A request (or redirect) tried to reach a host that is not on the allow-list."""


def host_allowed(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        return False
    host = parsed.hostname.lower().rstrip(".")
    return any(host == h or host.endswith("." + h) for h in ALLOWED_HOSTS)


def check_url(url: str) -> None:
    if not host_allowed(url):
        host = urlparse(url).hostname or url
        raise HostNotAllowed(f"blocked request to '{host}': not on the allow-list (docs/SOURCES.md)")


class _AllowListRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        check_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


# No cookie handler, no proxy handler: an empty ProxyHandler ignores proxy env variables.
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _AllowListRedirects())


class HttpClient:
    """Fetches allow-listed URLs politely. Pass a different `opener` in tests."""

    def __init__(self, opener=None, delay: float = DELAY_SECONDS, sleep=time.sleep):
        self._open = (opener or _opener).open
        self._delay = delay
        self._sleep = sleep
        self._last: float | None = None
        self._blocked: set[str] = set()

    def get(self, url: str, params: dict | None = None) -> bytes:
        if params:
            url = f"{url}?{urlencode(params)}"
        check_url(url)
        host = urlparse(url).hostname or ""
        if host in self._blocked:
            raise SourceBlocked(f"{host} asked us to stop earlier in this run")

        if self._last is not None and self._delay:
            wait = self._delay - (time.monotonic() - self._last)
            if wait > 0:
                self._sleep(wait)

        # Safe: check_url() above only lets https:// URLs on the allow-list through.
        request = urllib.request.Request(  # noqa: S310
            url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"}
        )
        try:
            with self._open(request, timeout=TIMEOUT_SECONDS) as response:
                data = response.read(MAX_BYTES + 1)
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 429):
                self._blocked.add(host)
                reason = "rate limited" if exc.code == 429 else "access refused"
                raise SourceBlocked(f"stopped: HTTP {exc.code} ({reason})") from None
            raise NetworkError(f"HTTP {exc.code}") from None
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, HostNotAllowed):
                raise exc.reason from None
            raise NetworkError("could not connect") from None
        except TimeoutError:
            raise NetworkError("timed out") from None
        finally:
            self._last = time.monotonic()

        if len(data) > MAX_BYTES:
            raise NetworkError("response too large")
        return data
