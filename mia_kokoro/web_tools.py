# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The web tools of the pipelines: a search tool and a page fetcher.

See ui/REQUIREMENTS_CORE.md 11 and 13.1. The search tool has backends (SearXNG first,
DuckDuckGo as fallback); the fetcher and the search follow the safety rules:

  X1  web text is data: untrusted() wraps it in delimiters the page cannot forge,
      injection_signals() flags phrases that look like instructions (a hint for the
      log, not a protection; the protection is that stages which read the web have
      narrow tools and schemas)
  X2  only http(s) to public addresses on ordinary ports, checked for every redirect
      and for the address that was really connected; timeouts, size limit,
      content-type filter, no cookies, no scripts; localhost, the LAN, the tailnet and
      cloud metadata addresses are blocked
  X4  every query and every fetch is written to the web log
      (data/runs/web-YYYY-MM.jsonl): what MIA asked the internet

Search results are untrusted as well: a result that points to a private address is
dropped.
"""

import contextlib
import importlib
import ipaddress
import json
import os
import re
import socket
import threading
import time
from collections.abc import Callable, Iterable, Sequence
from html.parser import HTMLParser
from typing import Any
from urllib.parse import (
    ParseResult,
    parse_qs,
    parse_qsl,
    urlencode,
    urljoin,
    urlparse,
    urlunparse,
)

import requests

from . import events, evidence
from .json_types import Json, is_sequence
from .web_tools_constants import (
    ALLOWED_PORTS,
    ALLOWED_SCHEMES,
    ALLOWED_TYPES,
    ANOMALY_WINDOW,
    BACKEND_TIMEOUT,
    CHUNK_BYTES,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    CLIENT_SIGNATURE,
    CLIENT_TIMEOUT,
    CUT_AFTER,
    DECLARED_FACTOR,
    DEFAULT_SEARXNG_PORT,
    FIRST_ERROR_STATUS,
    HIDDEN_STYLE,
    HTML_TYPES,
    HTTP_FORBIDDEN,
    HTTP_OK,
    INJECTION_PATTERNS,
    LIMITING_STATUSES,
    LINE_BREAK_TAGS,
    LOCAL_SUFFIXES,
    MAX_BYTES,
    MAX_CHARS,
    MAX_SNIPPET,
    MAX_TITLE,
    MIN_INTERVAL,
    MOST_RESULTS,
    MS_PER_SECOND,
    PARAGRAPH_TAGS,
    REDIRECT_STATUSES,
    RESULT_COUNT,
    SAFE_CLOSE,
    SAFE_OPEN,
    SKIPPED_TAGS,
    TAIL_PARTS,
    TIME_RANGES,
    TOOLS_SIGNATURE,
    TRACKING,
    UNTRUSTED_NOTE,
    USER_AGENT,
    VOID_TAGS,
)

__all__ = [
    "ALLOWED_PORTS",
    "ALLOWED_TYPES",
    "DEFAULT_SEARXNG_PORT",
    "LOCAL_SUFFIXES",
    "MAX_SNIPPET",
    "TRACKING",
    "UNTRUSTED_NOTE",
    "USER_AGENT",
    "DuckDuckGoBackend",
    "HttpStatusError",
    "Search",
    "SearchError",
    "SearxngBackend",
    "UnsafeUrl",
    "UnsafeUrlError",
    "UnsupportedContent",
    "UnsupportedContentError",
    "WebClient",
    "WebError",
    "WebLog",
    "build_web_tools",
    "check_url",
    "chunk_text",
    "extract_text",
    "injection_signals",
    "ip_is_public",
    "normalize_url",
    "parse_duckduckgo",
    "searxng_url",
    "system_resolver",
    "untrusted",
]

Resolver = Callable[[str], Sequence[str]]


class WebError(Exception):
    """A web access failed."""


class UnsafeUrlError(WebError):
    """The address may not be contacted (X2)."""


# the former name, the same class
UnsafeUrl = UnsafeUrlError


class UnsupportedContentError(WebError):
    """The page is of a kind or size that is not read."""


# the former name, the same class
UnsupportedContent = UnsupportedContentError


class HttpStatusError(WebError):
    """The server answered with an error status.

    404 and 410 mean the page is gone, 5xx and 429 mean try again later.
    """

    def __init__(self, status: int) -> None:
        """Keep the status the server answered."""
        super().__init__(f"the server answered {status:d}")
        self.status = status


class SearchError(WebError):
    """No answer to a search; `errors` says why, per backend."""

    def __init__(self, message: str, errors: list[str] | None = None) -> None:
        """Keep the messages of the backends."""
        super().__init__(message)
        self.errors: list[str] = errors or []


# --- X2: which addresses may be contacted -----------------------------------------


def system_resolver(host: str) -> list[str]:
    """The addresses of a host as the system resolves them."""
    found = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
    return sorted({str(address[0]) for *_, address in found})


def ip_is_public(address: str) -> bool:
    """True for an address of the public internet, also when it is wrapped in IPv6."""
    ip = ipaddress.ip_address(address)
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    if isinstance(ip, ipaddress.IPv6Address) and ip.sixtofour:
        ip = ip.sixtofour
    return ip.is_global and not ip.is_multicast


def _parse_address(url: str) -> tuple[ParseResult, int | None]:
    """The parts of an address and its port; UnsafeUrl when it cannot be read."""
    try:
        parts = urlparse(url.strip())
        return parts, parts.port
    except ValueError as exc:
        raise UnsafeUrlError("not a valid address") from exc


def _host_of(parts: ParseResult) -> str:
    """The host of an address of the web, without a user name; UnsafeUrl else."""
    if parts.scheme not in ALLOWED_SCHEMES:
        raise UnsafeUrlError("only http and https are allowed")
    if parts.username or parts.password:
        raise UnsafeUrlError("addresses with a user name or password are not allowed")
    host = (parts.hostname or "").rstrip(".").lower()
    if not host:
        raise UnsafeUrlError("no host in the address")
    return host


def _is_literal(host: str) -> bool:
    """True when the host is written as an IP address."""
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    return True


def _refuse_local(
    host: str, port: int | None, literal: bool, ports: Sequence[int]
) -> None:
    """Refuse an unusual port and a name of the local network."""
    if port is not None and port not in ports:
        raise UnsafeUrlError(f"port {port:d} is not allowed")
    if not literal and (
        "." not in host or host == "localhost" or host.endswith(LOCAL_SUFFIXES)
    ):
        raise UnsafeUrlError(f"'{host}' is a local name")


def _addresses_of(host: str, literal: bool, resolver: Resolver) -> Sequence[str]:
    """The addresses of the host; UnsafeUrl when there is none."""
    try:
        addresses: Sequence[str] = [host] if literal else resolver(host)
    except (OSError, UnicodeError) as exc:
        raise UnsafeUrlError(f"'{host}' cannot be resolved ({exc})") from exc
    if not addresses:
        raise UnsafeUrlError(f"'{host}' has no address")
    return addresses


def _refuse_private(host: str, addresses: Iterable[str]) -> None:
    """Refuse a host with any address that is not public."""
    for address in addresses:
        if not ip_is_public(address):
            raise UnsafeUrlError(
                f"'{host}' points to a private or reserved address ({address})"
            )


def check_url(
    url: str,
    resolver: Resolver | None = None,
    allow_private: bool = False,
    ports: Sequence[int] = ALLOWED_PORTS,
) -> tuple[str, list[str]]:
    """Decide whether the address may be contacted (X2).

    Returns:
        The address without surrounding blanks and the addresses of its host.

    Raises:
        UnsafeUrl: with the reason, when it may not be contacted.
    """
    resolver = resolver or system_resolver
    parts, port = _parse_address(url)
    host = _host_of(parts)
    literal = _is_literal(host)
    if not allow_private:
        _refuse_local(host, port, literal, ports)
    addresses = _addresses_of(host, literal, resolver)
    if not allow_private:
        _refuse_private(host, addresses)
    return url.strip(), list(addresses)


# --- the log of what MIA asked the internet (X4) ----------------------------------


def _ms(started: float) -> int:
    """The milliseconds since `started` (a value of time.time)."""
    return int((time.time() - started) * MS_PER_SECOND)


class WebLog:
    """The web log: one file of JSON lines per month."""

    def __init__(
        self, folder: str | None, clock: Callable[[], float] = time.time
    ) -> None:
        """Write into `folder`; without a folder nothing is written."""
        self.folder = folder
        self._clock = clock
        self._lock = threading.Lock()

    def record(self, kind: str, **fields: Any) -> None:
        """Add one line about a search or a fetch."""
        if not self.folder:
            return
        now = self._clock()
        # the run and the acting node (CG12) when a run is active;
        # secrets and e-mail addresses are removed (LG4)
        entry = {
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)),
            "kind": kind,
            **events.current_ids(),
            **fields,
        }
        line = json.dumps(events.redact(entry), ensure_ascii=False, default=str)
        name = "web-{}.jsonl".format(time.strftime("%Y-%m", time.gmtime(now)))
        # logging must never break a run
        with contextlib.suppress(OSError):
            self._append(self.folder, name, line)

    def _append(self, folder: str, name: str, line: str) -> None:
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, name)
        with self._lock, open(path, "a", encoding="utf-8") as fp:
            fp.write(line + "\n")


# --- fetching a page --------------------------------------------------------------


def _read_type(response: Any, accept: Sequence[str]) -> str:
    """The content type of an answer that is read; refuse the others."""
    if response.status_code >= FIRST_ERROR_STATUS:
        raise HttpStatusError(response.status_code)
    header: str = response.headers.get("Content-Type", "")
    content_type = header.split(";")[0].strip().lower()
    if content_type and content_type not in accept:
        raise UnsupportedContentError(f"content type '{content_type}' is not read")
    return content_type


def _read_body(response: Any, max_bytes: int) -> tuple[bytes, bool]:
    """The body up to `max_bytes`, and whether it was cut."""
    declared: str = response.headers.get("Content-Length", "")
    if declared.isdigit() and int(declared) > max_bytes * DECLARED_FACTOR:
        raise UnsupportedContentError(f"the page is much too big ({declared} bytes)")
    body = bytearray()
    for block in response.iter_content(chunk_size=CHUNK_BYTES):
        body.extend(block)
        if len(body) > max_bytes:
            del body[max_bytes:]
            return bytes(body), True
    return bytes(body), False


def _decode(body: bytes, encoding: str) -> str:
    """The text of the body; an unknown encoding counts as UTF-8."""
    try:
        return body.decode(encoding, errors="replace")
    except LookupError:
        return body.decode("utf-8", errors="replace")


class WebClient:
    """The page fetcher with the safety rules (X2)."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Take the settings by position or by name, as CLIENT_SIGNATURE lists them.

        Args:
            args: timeout, max_bytes, max_redirects, allow_private (for tests only,
                deliberately not a configuration key), resolver, session, log,
                user_agent.
            kwargs: the same by name.
        """
        given = CLIENT_SIGNATURE.bind(self, *args, **kwargs)
        given.apply_defaults()
        settings = given.arguments
        self.timeout: tuple[Any, ...] = tuple(settings["timeout"])
        self.max_bytes: int = settings["max_bytes"]
        self.max_redirects: int = settings["max_redirects"]
        self.allow_private: bool = settings["allow_private"]
        self.resolver: Resolver | None = settings["resolver"]
        self.session: Any = settings["session"] or requests.Session()
        self.log: WebLog = settings["log"] or WebLog(None)
        self.headers: dict[str, str] = {
            "User-Agent": settings["user_agent"],
            "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9,*/*;q=0.1",
            "Accept-Language": "en,de;q=0.8",
        }

    def get(
        self,
        url: str,
        accept: Sequence[str] | None = None,
        max_bytes: int | None = None,
    ) -> Json:
        """Fetch a page, following redirects.

        Args:
            url: the address.
            accept: the content types the caller reads (default ALLOWED_TYPES; a caller
                that converts PDFs in a wall adds application/pdf).
            max_bytes: a bigger limit than the client's for this call.

        Returns:
            {"url" (final), "status", "content_type", "text", "body" (the bytes),
            "bytes", "truncated", "redirects"}.

        Raises:
            WebError: and its subclasses.
        """
        started = time.time()
        headers = self.headers
        if accept is not None:
            wanted = ", ".join(accept) + ";q=0.9,*/*;q=0.1"
            headers = {**self.headers, "Accept": wanted}
        limits = (accept or ALLOWED_TYPES, max_bytes or self.max_bytes)
        current, redirects = url, list[str]()
        try:
            for _ in range(self.max_redirects + 1):
                current, _ = check_url(current, self.resolver, self.allow_private)
                target, answer = self._ask(current, headers, limits)
                if answer is not None:
                    return self._done(current, redirects, started, answer)
                redirects.append(current)
                current = urljoin(current, target)
            raise WebError("too many redirects")
        except WebError as exc:
            self.log.record(
                "fetch",
                url=url,
                final=current,
                redirects=redirects,
                error=str(exc),
                kind_of_error=type(exc).__name__,
                ms=_ms(started),
            )
            raise
        except requests.RequestException as exc:
            self.log.record(
                "fetch",
                url=url,
                final=current,
                redirects=redirects,
                error=str(exc),
                ms=_ms(started),
            )
            raise WebError(f"the page could not be loaded: {exc}") from exc

    def _ask(
        self,
        url: str,
        headers: dict[str, str],
        limits: tuple[Sequence[str], int],
    ) -> tuple[str, Json | None]:
        """One request: (where it redirects to, None) or ("", the page)."""
        response: Any = self.session.get(
            url,
            headers=headers,
            timeout=self.timeout,
            stream=True,
            allow_redirects=False,
        )
        try:
            if response.status_code in REDIRECT_STATUSES and response.headers.get(
                "Location"
            ):
                return response.headers["Location"], None
            self._check_peer(response)
            return "", self._read(response, limits)
        finally:
            response.close()

    def _check_peer(self, response: Any) -> None:
        """Check the address that was really connected, too.

        A name can change its address between the check and the connection.
        """
        if self.allow_private:
            return
        try:
            peer: str = response.raw._connection.sock.getpeername()[0]
        except Exception:
            # not available (a fake session, a closed connection):
            # the check before the connection stays
            return
        if not ip_is_public(peer):
            raise UnsafeUrlError(f"the connection went to a private address ({peer})")

    def _read(self, response: Any, limits: tuple[Sequence[str], int]) -> Json:
        """The status, type and content of an answer that is read."""
        accept, max_bytes = limits
        content_type = _read_type(response, accept)
        body, truncated = _read_body(response, max_bytes)
        return {
            "status": response.status_code,
            "content_type": content_type,
            "text": _decode(body, response.encoding or "utf-8"),
            "body": body,
            "bytes": len(body),
            "truncated": truncated,
        }

    def _done(
        self, url: str, redirects: list[str], started: float, answer: Json
    ) -> Json:
        """Log the page that was read and give it out."""
        # every address a redirect passed through left the host too,
        # so the log names each of them (REQ-TLS-007)
        self.log.record(
            "fetch",
            url=url,
            status=answer["status"],
            content_type=answer["content_type"],
            bytes=answer["bytes"],
            truncated=answer["truncated"],
            redirects=redirects,
            ms=_ms(started),
        )
        return {"url": url, **answer, "redirects": redirects}


vars(WebClient.__init__)["__signature__"] = CLIENT_SIGNATURE


# --- text from a page -------------------------------------------------------------


def _breaks_for(tag: str) -> int:
    """How many line breaks a tag makes."""
    if tag in PARAGRAPH_TAGS:
        return 2
    return 1 if tag in LINE_BREAK_TAGS else 0


def _is_hidden(tag: str, attrs: dict[str, str | None]) -> bool:
    """True for an element that a reader does not see."""
    return (
        "hidden" in attrs
        or attrs.get("aria-hidden") == "true"
        or bool(HIDDEN_STYLE.search(attrs.get("style") or ""))
        or (tag == "input" and attrs.get("type") == "hidden")
    )


class _TextExtractor(HTMLParser):
    """Collect the visible text of a page.

    Scripts, styles, menus and hidden elements (a favourite place for instructions
    aimed at models) are dropped.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.title = ""
        self._stack: list[tuple[str, bool]] = []  # (tag, drops text)
        self._in_title = False

    def _break(self, count: int) -> None:
        """Make the text so far end with at least `count` line breaks.

        A break at the end of one block and at the start of the next count once.
        """
        if not count or not self.parts:
            return
        tail = "".join(self.parts[-TAIL_PARTS:]).rstrip(" \t\u00a0")
        have = len(tail) - len(tail.rstrip("\n"))
        if have < count:
            self.parts.append("\n" * (count - have))

    def _dropping(self) -> bool:
        return any(drop for _, drop in self._stack)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Note the element and whether its text is dropped."""
        if tag == "title":
            self._in_title = True
        if tag in VOID_TAGS:
            self._void(tag)
            return
        self._stack.append((tag, tag in SKIPPED_TAGS or _is_hidden(tag, dict(attrs))))
        if not self._dropping():
            self._break(_breaks_for(tag))

    def _void(self, tag: str) -> None:
        """An element without content: at most a line break."""
        if self._dropping():
            return
        if tag == "br":
            self.parts.append("\n")
        else:
            self._break(_breaks_for(tag))

    def handle_endtag(self, tag: str) -> None:
        """Close the element and all that was left open inside it."""
        if tag == "title":
            self._in_title = False
        for index in range(len(self._stack) - 1, -1, -1):
            if self._stack[index][0] == tag:
                del self._stack[index:]
                break
        if not self._dropping():
            self._break(_breaks_for(tag))

    def handle_data(self, data: str) -> None:
        """Keep the text that is seen."""
        if self._in_title:
            self.title += data
            return
        if self._dropping():
            return
        if not any(tag == "pre" for tag, _ in self._stack):
            # as in a browser: whitespace in the source is a space,
            # only <pre> keeps its lines
            data = re.sub(r"\s+", " ", data)
        self.parts.append(data)


def extract_text(html: str) -> dict[str, str]:
    """{"title", "text"}: readable text, one blank line between blocks, no markup."""
    extractor = _TextExtractor()
    extractor.feed(html)
    extractor.close()
    text = "".join(extractor.parts)
    text = re.sub(r"[ \t\r\f\v\u00a0]+", " ", text)
    text = re.sub(r" ?\n ?", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return {"title": re.sub(r"\s+", " ", extractor.title).strip(), "text": text}


def _chunk_end(text: str, start: int, size: int) -> int:
    """Where the chunk that begins at `start` ends."""
    end = min(len(text), start + size)
    if end >= len(text):
        return end
    window = text[start:end]
    cut = max(window.rfind("\n\n"), window.rfind(". "), window.rfind("\n"))
    return start + cut + 1 if cut > size * CUT_AFTER else end


def chunk_text(
    text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP
) -> list[str]:
    """Cut a text into pieces of about `size` characters, with a little overlap.

    The pieces end at paragraph or sentence breaks where possible.
    """
    text = text.strip()
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = _chunk_end(text, start, size)
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return [c for c in chunks if c]


# --- X1: web text is data ---------------------------------------------------------


def untrusted(text: Any, source: str = "") -> str:
    """Put web text between delimiters.

    The delimiters inside the text are replaced, so a page cannot close the block and
    continue with instructions.
    """
    safe = str(text).replace("<<<", SAFE_OPEN).replace(">>>", SAFE_CLOSE)
    origin = " from " + re.sub(r"[<>\s]+", "", source) if source else ""
    return f"<<<WEB TEXT{origin}\n{safe}\n>>>"


def injection_signals(text: str) -> list[str]:
    """The phrases in the text that look like instructions to a model.

    For the log and the status block; a hint, not a protection.
    """
    found = (pattern.search(text) for pattern in INJECTION_PATTERNS)
    return sorted({match.group(0).lower() for match in found if match})


# --- search -----------------------------------------------------------------------


def normalize_url(url: str) -> str:
    """The form of an address for comparing results.

    Lower case host, no fragment, no tracking parameters, no trailing slash.
    """
    parts = urlparse(url.strip())
    pairs = parse_qsl(parts.query, keep_blank_values=True)
    query = urlencode([(k, v) for k, v in pairs if not TRACKING.match(k)])
    path = parts.path.rstrip("/") or "/"
    host = parts.netloc.lower().removeprefix("www.")
    return urlunparse((parts.scheme.lower(), host, path, "", query, ""))


def _engine_warning(entry: Any) -> str:
    """One unresponsive engine as SearXNG names it."""
    if is_sequence(entry) and len(entry) > 1:
        return f"{entry[0]}: {entry[1]}"
    return str(entry)


def _searxng_result(found: Json) -> Json:
    """One result of SearXNG in the form of the backends."""
    return {
        "title": found.get("title", ""),
        "url": found.get("url", ""),
        "snippet": found.get("content", "") or "",
        "engine": ", ".join(found.get("engines") or [found.get("engine", "")]),
        "date": found.get("publishedDate"),
    }


def _searxng_data(response: Any) -> Any:
    """The JSON of an answer of SearXNG; WebError when it gives none."""
    if response.status_code == HTTP_FORBIDDEN:
        raise WebError(
            "SearXNG refused the request (403): enable 'json' under search.formats"
            " in its settings.yml"
        )
    if response.status_code != HTTP_OK:
        raise WebError(f"SearXNG answered {response.status_code:d}")
    try:
        return response.json()
    except ValueError as exc:
        raise WebError(
            "SearXNG did not answer with JSON: enable 'json' under search.formats"
            " in its settings.yml"
        ) from exc


class SearxngBackend:
    """Search with a SearXNG of one's own."""

    name = "searxng"

    def __init__(
        self, base_url: str, session: Any = None, timeout: float = BACKEND_TIMEOUT
    ) -> None:
        """Ask the SearXNG at `base_url`."""
        self.base_url = base_url.rstrip("/")
        self.session: Any = session or requests.Session()
        self.timeout = timeout
        self.warnings: list[str] = []

    def search(
        self,
        query: str,
        count: int = RESULT_COUNT,
        language: str | None = None,
        time_range: str | None = None,
    ) -> list[Json]:
        """The results of SearXNG, about twice `count` at most."""
        params: Json = {"q": query, "format": "json", "safesearch": 1}
        if language:
            params["language"] = language
        if time_range in TIME_RANGES:
            params["time_range"] = time_range
        try:
            response: Any = self.session.get(
                self.base_url + "/search",
                params=params,
                headers={"User-Agent": USER_AGENT},
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise WebError(
                f"SearXNG cannot be reached at {self.base_url} ({exc})"
            ) from exc
        data = _searxng_data(response)
        unresponsive = data.get("unresponsive_engines", [])
        self.warnings = [_engine_warning(e) for e in unresponsive]
        results = [_searxng_result(r) for r in data.get("results", []) if r.get("url")]
        return results[: max(count * 2, count)]


class DuckDuckGoBackend:
    """Search with the HTML page of DuckDuckGo.

    No official API exists, so this can break when the page changes or when it asks
    for a CAPTCHA (the reason it is the fallback).
    """

    name = "duckduckgo"
    URL = "https://html.duckduckgo.com/html/"

    def __init__(
        self,
        session: Any = None,
        timeout: float = BACKEND_TIMEOUT,
        min_interval: float = MIN_INTERVAL,
        sleep: Callable[[float], object] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Wait at least `min_interval` seconds between two requests."""
        self.session: Any = session or requests.Session()
        self.timeout = timeout
        self.min_interval = min_interval
        self._sleep, self._clock = sleep, clock
        self._last: float | None = None
        self.warnings: list[str] = []

    def search(
        self,
        query: str,
        count: int = RESULT_COUNT,
        language: str | None = None,
        time_range: str | None = None,
    ) -> list[Json]:
        """The results of the page, about twice `count` at most."""
        self._wait()
        data = {"q": query}
        if time_range is not None and time_range in TIME_RANGES:
            data["df"] = time_range[0]
        response = self._post(data, language)
        status = response.status_code
        if (
            status in LIMITING_STATUSES
            or "anomaly" in response.text[:ANOMALY_WINDOW].lower()
        ):
            raise WebError(
                f"DuckDuckGo is limiting requests (status {status:d}), try again later"
            )
        if status != HTTP_OK:
            raise WebError(f"DuckDuckGo answered {status:d}")
        return parse_duckduckgo(response.text)[: max(count * 2, count)]

    def _wait(self) -> None:
        if self._last is not None and self._clock() - self._last < self.min_interval:
            self._sleep(self.min_interval - (self._clock() - self._last))

    def _post(self, data: dict[str, str], language: str | None) -> Any:
        try:
            return self.session.post(
                self.URL,
                data=data,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept-Language": language or "en",
                },
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise WebError(f"DuckDuckGo cannot be reached ({exc})") from exc
        finally:
            self._last = self._clock()


def _target_of(href: str) -> str:
    """The address a link of the result page leads to ("" for none)."""
    url = "https:" + href if href.startswith("//") else href
    if "duckduckgo.com/l/" not in url:
        return url
    target = parse_qs(urlparse(url).query).get("uddg")
    return target[0] if target else ""


def _text_of(node: Any) -> str:
    return " ".join(node.text_content().split())


def _duckduckgo_result(node: Any) -> Json | None:
    """The result of one block of the page; None for ads and links that are none."""
    if "result--ad" in (node.get("class") or ""):
        return None
    link = node.xpath(".//a[contains(@class, 'result__a')]")
    if not link:
        return None
    url = _target_of(link[0].get("href") or "")
    if not url.startswith("http") or "duckduckgo.com/y.js" in url:
        return None
    snippet = node.xpath(".//*[contains(@class, 'result__snippet')]")
    return {
        "title": _text_of(link[0]),
        "url": url,
        "snippet": _text_of(snippet[0]) if snippet else "",
        "engine": "duckduckgo",
        "date": None,
    }


def parse_duckduckgo(html: str) -> list[Json]:
    """The results in the HTML page of DuckDuckGo."""
    # loaded here: only this backend needs it
    lxml_html: Any = importlib.import_module("lxml.html")
    document = lxml_html.fromstring(html)
    nodes = document.xpath(
        "//div[contains(concat(' ', normalize-space(@class), ' '), ' result ')]"
    )
    found = (_duckduckgo_result(node) for node in nodes)
    return [result for result in found if result is not None]


def _form_is_safe(url: str) -> bool:
    """Check only the form: names are resolved when the page is fetched."""
    try:
        check_url(url, resolver=lambda host: ["93.184.216.34"])
    except UnsafeUrlError:
        return False
    return True


def _clean_result(item: Json, backend_name: str) -> Json:
    return {
        "title": " ".join(str(item.get("title", "")).split())[:MAX_TITLE],
        "url": item["url"],
        "snippet": " ".join(str(item.get("snippet", "")).split())[:MAX_SNIPPET],
        "engine": item.get("engine", ""),
        "date": item.get("date"),
        "backend": backend_name,
    }


class Search:
    """The backends in order.

    A backend that fails or finds nothing hands over to the next.
    """

    def __init__(
        self,
        backends: Iterable[Any],
        log: WebLog | None = None,
        max_results: int = RESULT_COUNT,
    ) -> None:
        """Ask the backends in this order."""
        self.backends: list[Any] = list(backends)
        self.log = log or WebLog(None)
        self.max_results = max_results

    def search(
        self,
        query: Any,
        count: int | None = None,
        language: str | None = None,
        time_range: str | None = None,
    ) -> Json:
        """Search with the first backend that finds something.

        Returns:
            {"query", "backend", "results": [{title, url, snippet, engine, date,
            backend}], "errors": [..], "warnings": [..]}.

        Raises:
            SearchError: when no backend answered.
        """
        query = " ".join(str(query).split())
        if not query:
            raise SearchError("the search query is empty")
        count = max(1, min(int(count or self.max_results), MOST_RESULTS))
        errors: list[str] = []
        warnings: list[str] = []
        answer: Json = {
            "query": query,
            "backend": None,
            "results": [],
            "errors": errors,
            "warnings": warnings,
        }
        request = (query, count, language, time_range)
        for backend in self.backends:
            results = self._ask(backend, request, errors, warnings)
            if results:
                return {**answer, "backend": backend.name, "results": results}
        if len(errors) == len(self.backends) and any(
            "no results" not in e for e in errors
        ):
            raise SearchError(
                "no search backend answered: " + "; ".join(errors), errors
            )
        return answer

    def _ask(
        self,
        backend: Any,
        request: tuple[str, int, str | None, str | None],
        errors: list[str],
        warnings: list[str],
    ) -> list[Json]:
        """The results of one backend; why there are none goes into `errors`."""
        query, count = request[0], request[1]
        started = time.time()
        try:
            found = backend.search(*request)
        except WebError as exc:
            errors.append(f"{backend.name}: {exc}")
            self.log.record(
                "search",
                query=query,
                backend=backend.name,
                error=str(exc),
                ms=_ms(started),
            )
            return []
        clean = self._clean(found, count, backend.name)
        warnings += getattr(backend, "warnings", [])
        self.log.record(
            "search",
            query=query,
            backend=backend.name,
            found=len(found),
            kept=len(clean),
            warnings=getattr(backend, "warnings", []),
            ms=_ms(started),
        )
        if not clean:
            errors.append(f"{backend.name}: no results")
        return clean

    @staticmethod
    def _clean(found: Iterable[Json], count: int, backend_name: str) -> list[Json]:
        """The first `count` safe results, each address once."""
        seen: set[str] = set()
        kept: list[Json] = []
        for item in found:
            if not _form_is_safe(item["url"]):
                continue
            key = normalize_url(item["url"])
            if key in seen:
                continue
            seen.add(key)
            kept.append(_clean_result(item, backend_name))
            if len(kept) >= count:
                break
        return kept


# --- the tools for the pipelines --------------------------------------------------


def searxng_url(cfg: Json) -> str:
    """Where SearXNG listens.

    "searxng_url" if given (another machine, a proxy), else localhost on
    "searxng_port" (default 8590; tools/searxng/run.sh uses the same port).
    """
    given: str = cfg.get("searxng_url") or ""
    if given:
        return given
    port = int(cfg.get("searxng_port", DEFAULT_SEARXNG_PORT))
    return f"http://localhost:{port}"


def _backends(cfg: Json, session: Any, timeout: float) -> list[Any]:
    """The backends the configuration names; unknown names are passed over."""
    backends: list[Any] = []
    for name in cfg.get("search_backends", ["searxng", "duckduckgo"]):
        if name == "searxng":
            backends.append(
                SearxngBackend(searxng_url(cfg), session=session, timeout=timeout)
            )
        elif name == "duckduckgo":
            backends.append(DuckDuckGoBackend(session=session, timeout=timeout))
    return backends


def _search_tool(search: Search, trust: Any) -> Callable[..., Json]:
    def web_search(
        query: str,
        count: int | None = None,
        language: str | None = None,
        time_range: str | None = None,
    ) -> Json:
        try:
            result = search.search(query, count, language, time_range)
        except SearchError as exc:
            evidence.search_done(query, error=str(exc))
            raise
        evidence.search_done(result["query"], result, trust=trust)
        return result

    return web_search


def _page_result(url: str, page: Json, max_chars: int) -> Json:
    """What a fetched page gives the pipeline."""
    if page["content_type"] in HTML_TYPES:
        extracted = extract_text(page["text"])
    else:
        extracted = {"title": "", "text": page["text"].strip()}
    text = extracted["text"]
    clipped = len(text) > max_chars
    text = text[:max_chars]
    return {
        "url": page["url"],
        "ref": url,
        "title": extracted["title"],
        "text": text,
        "clipped": clipped or page["truncated"],
        "content_type": page["content_type"],
        "signals": injection_signals(text),
    }


def _fetch_tool(client: WebClient, max_chars: int, store: Any) -> Callable[..., Json]:
    def fetch_page(url: str, max_chars: int = max_chars) -> Json:
        try:
            page = client.get(url)
        except WebError as exc:
            evidence.fetch_failed(url, exc)
            raise
        result = _page_result(url, page, max_chars)
        evidence.fetch_done(url, result, store)
        return result

    return fetch_page


def build_web_tools(*args: Any, **kwargs: Any) -> tuple[Json, Search, WebClient]:
    """Build the two web tools of the pipeline runner from the configuration.

    Creating them touches no network. Inside a run both tools write their evidence
    events (evidence.py).

    Args:
        args: cfg (keys: search_backends, searxng_port, searxng_url, web_timeout,
            web_max_bytes, web_max_chars, search_results), runs_dir, and optionally
            session, resolver, store (a content_store.ContentStore that keeps the text
            of every page read), trust (a function url -> {"class", "score"},
            source_trust.TrustTable.for_url).
        kwargs: the same by name.

    Returns:
        (tools, search, client): tools = {"web_search": (callable, "search_calls"),
        "fetch_page": (callable, "fetch_calls")}.
    """
    given = TOOLS_SIGNATURE.bind(*args, **kwargs)
    given.apply_defaults()
    settings = given.arguments
    cfg: Json = settings["cfg"]
    session: Any = settings["session"]
    log = WebLog(settings["runs_dir"])
    timeout: Any = cfg.get("web_timeout", list(CLIENT_TIMEOUT))
    search = Search(
        _backends(cfg, session, timeout[-1]),
        log,
        max_results=cfg.get("search_results", RESULT_COUNT),
    )
    client = WebClient(
        timeout=timeout,
        max_bytes=cfg.get("web_max_bytes", MAX_BYTES),
        resolver=settings["resolver"],
        session=session,
        log=log,
    )
    tools: Json = {
        "web_search": (_search_tool(search, settings["trust"]), "search_calls"),
        "fetch_page": (
            _fetch_tool(client, cfg.get("web_max_chars", MAX_CHARS), settings["store"]),
            "fetch_calls",
        ),
    }
    return tools, search, client


vars(build_web_tools)["__signature__"] = TOOLS_SIGNATURE
