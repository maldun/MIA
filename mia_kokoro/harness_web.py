# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The recorded web of the harness.

The real fetcher, safety rules, search and text extraction run on fixed pages.
"""

import re
from collections.abc import Iterator, Mapping
from typing import Any

import requests

from . import checks, research_score, web_tools
from .harness_constants import (
    CHUNK_BYTES,
    FIXTURE_HOST_ADDRESS,
    HTML_TYPE,
    HTTP_OK,
    KEYWORD_RESULTS,
    SEARXNG_FIXTURE_URL,
    SNIPPET_CHARS,
)
from .json_types import Json
from .pipeline import Tool
from .research_constants import STOP_WORDS


class FixtureResponse:
    """A stand-in for a response of requests, over a fixed body."""

    def __init__(
        self,
        status: int = HTTP_OK,
        body: str = "",
        content_type: str = HTML_TYPE,
        headers: Mapping[str, str] | None = None,
        json_data: Any = None,
    ) -> None:
        """Keep what the fetcher and the search read of a response."""
        self.status_code, self._json = status, json_data
        self._body = body.encode("utf-8")
        self.headers = dict({"Content-Type": content_type}, **(headers or {}))
        self.encoding, self.raw, self.text = "utf-8", None, body

    def iter_content(self, chunk_size: int = 1) -> Iterator[bytes]:
        """The body in parts of a fixed size, whatever size is asked for."""
        for i in range(0, len(self._body), CHUNK_BYTES):
            end = i + CHUNK_BYTES
            yield self._body[i:end]

    def json(self) -> Any:
        """The data of a search answer.

        Raises:
            ValueError: the response holds none.
        """
        if self._json is None:
            raise ValueError("no json")
        return self._json

    def close(self) -> None:
        """Nothing is open."""


class FixtureWebSession:
    """A stand-in for requests.Session that answers from a fixture file.

    The file: {"pages": {url: {status, content_type, body, headers, error}},
    "searches": {query: [results]}}. A body may contain {{PAD:n}}, replaced by n
    characters of filler (long pages). "error": "timeout" or "unreachable" raises like
    the network would. Searches are answered as a SearXNG would; a query without an
    entry finds nothing; the entry "__down__": true makes the search backend
    unreachable. With "keyword_search": true a query without an entry is answered by a
    tiny search engine over the pages (words of the query found in the title, text or
    the "search_text" of a page, best first, at most five): a research pipeline writes
    its own queries, so exact queries cannot be recorded. A page that is unreachable
    can still be found through its "search_text".
    """

    def __init__(self, fixtures: Json) -> None:
        """Take the pages and the recorded searches of the fixtures."""
        self.pages: Json = fixtures.get("pages", {})
        self.searches: Json = fixtures.get("searches", {})
        self.keyword_search = bool(fixtures.get("keyword_search"))
        self.calls: list[str] = []
        self._index: list[tuple[str, str, str, set[str]]] | None = None

    def _search_index(self) -> list[tuple[str, str, str, set[str]]]:
        if self._index is None:
            self._index = [
                _indexed(url, entry) for url, entry in sorted(self.pages.items())
            ]
        return self._index

    def _keyword_results(self, query: Any) -> list[Json]:
        wanted = set(_words(query))
        scored = [
            (len(wanted & words), url, title, text)
            for url, title, text, words in self._search_index()
        ]
        best = sorted(scored, key=lambda x: (-x[0], x[1]))
        found = [
            {
                "title": title,
                "url": url,
                "snippet": " ".join(text.split())[:SNIPPET_CHARS],
            }
            for score, url, title, text in best
            if score > 0
        ]
        return found[:KEYWORD_RESULTS]

    @staticmethod
    def _pad(body: str) -> str:
        return research_score.expand_pad(body)

    def get(
        self, url: str, params: Json | None = None, **kwargs: Any
    ) -> FixtureResponse:
        """Answer a request of the search or the fetcher from the fixtures.

        Raises:
            requests.ConnectionError: the search backend or the host is not there.
            requests.ConnectTimeout: the page is recorded as one that times out.
        """
        self.calls.append(url if not params else f"{url}?q={params.get('q')}")
        if url.startswith(SEARXNG_FIXTURE_URL):
            return self._search((params or {}).get("q"))
        return self._page(url)

    def _search(self, query: Any) -> FixtureResponse:
        if self.searches.get("__down__"):
            raise requests.ConnectionError("search backend down")
        if query in self.searches:
            found = self.searches[query]
        else:
            found = self._keyword_results(query) if self.keyword_search else []
        results = [
            dict(r, engines=["fixture"], content=r.get("snippet", "")) for r in found
        ]
        return FixtureResponse(
            json_data={"results": results, "unresponsive_engines": []}
        )

    def _page(self, url: str) -> FixtureResponse:
        entry = self.pages.get(url)
        if entry is None or entry.get("error") == "unreachable":
            raise requests.ConnectionError("no such host: " + url)
        if entry.get("error") == "timeout":
            raise requests.ConnectTimeout("timed out")
        return FixtureResponse(
            entry.get("status", HTTP_OK),
            self._pad(entry.get("body", "")),
            entry.get("content_type", HTML_TYPE),
            entry.get("headers"),
        )


def _indexed(url: str, entry: Json) -> tuple[str, str, str, set[str]]:
    """A page of the keyword search: url, title, text and its words."""
    html = entry.get("search_text") or re.sub(
        r"\{\{PAD:\d+\}\}", " ", entry.get("body", "")
    )
    extracted = web_tools.extract_text(html)
    text = extracted["text"] or html
    words = set(_words(extracted["title"] + " " + text))
    return (url, extracted["title"] or url, text, words)


def _words(text: Any) -> list[str]:
    found: list[str] = re.findall(r"[^\W_]{3,}", str(text).casefold())
    return [w for w in found if w not in STOP_WORDS]


def _resolve_host(host: str) -> list[str]:
    """Every host of the recorded web has the same public address."""
    return [FIXTURE_HOST_ADDRESS]


def _web_tools(session: FixtureWebSession) -> Json:
    """The real search and fetcher with their safety rules over the session."""
    tools, _, _ = web_tools.build_web_tools(
        {"search_backends": ["searxng"]},
        None,
        session=session,
        resolver=_resolve_host,
    )
    return tools


def fixture_tools(fixtures: Json) -> tuple[dict[str, Tool], FixtureWebSession]:
    """The web tools of a run over the recorded web of the fixtures.

    Returns:
        ({"web_search": Tool, "fetch_page": Tool}, session).
    """
    session = FixtureWebSession(fixtures)
    tools = _web_tools(session)
    return {name: Tool(*pair) for name, pair in tools.items()}, session


def fixture_checks(
    core: Any, fixtures: Json
) -> tuple[checks.CheckRunner, FixtureWebSession]:
    """A CheckRunner whose web checks use the recorded web of the fixtures.

    The web checks are citation and web confirmation; everything else is the Core's.
    """
    session = FixtureWebSession(fixtures)
    tools = _web_tools(session)
    functions = dict(
        checks.build_web_checks(tools["web_search"][0], tools["fetch_page"][0])
    )
    names = [*core.runner.tools, "web_search", "fetch_page"]
    runner = checks.CheckRunner(
        core.library,
        lambda: {**core.runner.functions, **functions},
        lambda: names,
        sandbox=core.sandbox,
    )
    return runner, session
