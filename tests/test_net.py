import io
import urllib.error

import pytest

from job_radar import net
from job_radar.net import HostNotAllowed, HttpClient, NetworkError, SourceBlocked


class FakeOpener:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def open(self, request, timeout):
        self.calls.append(request)
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return io.BytesIO(item)


def http_error(code):
    return urllib.error.HTTPError("https://remotive.com", code, "x", {}, None)


def client(responses):
    opener = FakeOpener(responses)
    return HttpClient(opener=opener, delay=0), opener


def test_get_sends_only_user_agent_and_accept():
    c, opener = client([b"ok"])
    assert c.get("https://remotive.com/api/remote-jobs") == b"ok"
    headers = {k.lower() for k in opener.calls[0].headers}
    assert headers == {"user-agent", "accept"}  # no cookies, no auth


def test_blocked_host_never_requested():
    c, opener = client([b"ok"])
    with pytest.raises(HostNotAllowed):
        c.get("https://example.com/")
    assert opener.calls == []


@pytest.mark.parametrize("code", [429, 403])
def test_stops_source_on_429_or_403(code):
    c, opener = client([http_error(code), b"never"])
    with pytest.raises(SourceBlocked, match=str(code)):
        c.get("https://remotive.com/api")
    with pytest.raises(SourceBlocked):
        c.get("https://remotive.com/api")
    assert len(opener.calls) == 1  # second call never reached the site


def test_other_http_errors():
    c, _ = client([http_error(500)])
    with pytest.raises(NetworkError, match="HTTP 500"):
        c.get("https://remotive.com/api")


def test_response_size_limit(monkeypatch):
    monkeypatch.setattr(net, "MAX_BYTES", 10)
    c, _ = client([b"x" * 50])
    with pytest.raises(NetworkError, match="too large"):
        c.get("https://remotive.com/api")


def test_redirect_to_unlisted_host_blocked():
    handler = net._AllowListRedirects()
    with pytest.raises(HostNotAllowed):
        handler.redirect_request(None, None, 302, "Found", {}, "https://tracker.example.com/")


def test_requests_are_spaced_out():
    waits = []
    opener = FakeOpener([b"a", b"b"])
    c = HttpClient(opener=opener, delay=5, sleep=waits.append)
    c.get("https://remotive.com/a")
    c.get("https://remotive.com/b")
    assert waits and 0 < waits[0] <= 5
