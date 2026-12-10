"""Downloads from developer.apple.com only, with gzip, retries and backoff."""
from __future__ import annotations

import gzip
import http.client
import json
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib

ALLOWED_HOST = "developer.apple.com"
USER_AGENT = "swiftui-hig-skill/1.0 (local HIG copy for a Claude Code skill)"


class FetchError(Exception):
    """A download failed for good (after retries, or with a 404/410). `status` is the HTTP code if any."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def check_host(url: str) -> None:
    """Raise ValueError unless `url` is plain https on developer.apple.com (no credentials, default port)."""
    parts = urllib.parse.urlsplit(url)
    if (parts.scheme != "https" or parts.hostname != ALLOWED_HOST or parts.username is not None
            or parts.port not in (None, 443) or "@" in parts.netloc or "\\" in url):
        raise ValueError(f"refusing to fetch {url!r}: only https://{ALLOWED_HOST} is allowed")


class _AppleOnlyRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        check_host(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_AppleOnlyRedirects)


def fetch(url: str, tries: int = 8, timeout: float = 60.0, opener=None, sleep=time.sleep) -> bytes:
    """Return the body of `url`. Retries dropped connections with backoff (1, 2, 4 ... 20 s)."""
    check_host(url)
    open_url = opener or _OPENER.open
    last: Exception | None = None
    for attempt in range(tries):
        # Some Apple CDN edges drop the body of a gzip response when the request also says
        # "Connection: close", which urllib always sends, so every other retry asks for plain text.
        headers = {"User-Agent": USER_AGENT}
        if attempt % 2 == 0:
            headers["Accept-Encoding"] = "gzip"
        request = urllib.request.Request(url, headers=headers)
        try:
            with open_url(request, timeout=timeout) as response:
                body = response.read()
                if (response.headers.get("Content-Encoding") or "").lower() == "gzip":
                    body = gzip.decompress(body)
                return body
        except urllib.error.HTTPError as error:
            if error.code in (404, 410):
                raise FetchError(f"HTTP {error.code} for {url}", status=error.code) from error
            last = error
        except (urllib.error.URLError, http.client.HTTPException, ConnectionError,
                socket.timeout, EOFError, OSError, zlib.error) as error:
            last = error
        if attempt + 1 < tries:
            sleep(min(2 ** attempt, 20))
    raise FetchError(f"giving up on {url} after {tries} tries: {last!r}")


def fetch_json(url: str, **kwargs) -> dict:
    return json.loads(fetch(url, **kwargs).decode("utf-8"))
