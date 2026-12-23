# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The events of a run: envelope, typed domain events, removal of secrets, run context.

Requirements: ui/REQUIREMENTS_CORE.md 13d, CG11 to CG16. The envelope of the pipeline
event, the typed domain events with a schema each, the removal of secrets, and the run
id / actor that travel to everything that logs (web log, scholar log, model calls,
checks) by a context variable.

  V1  one format: the lifecycle events of pipeline.py (kind: run_start, start, done,
      retry, error, note, run_end) and the domain events (type: query_issued,
      source_found, ...) are the same dict. A domain event has kind "event", a type, a
      payload that fits the schema of that type, an actor (the node or the role) and a
      parent (the seq it follows from)
  V2  an event that does not fit its schema is never written as it is: strict mode
      (tests) raises EventError, normal mode writes a log_error event with the problem.
      Nothing is dropped silently
  V3  secrets never reach a log (LG4): fields named like token, password, secret, key,
      authorization, cookie, e-mail are replaced, and e-mail addresses and bearer
      tokens in text are removed
  V4  seq is strictly increasing within a run and shared by both kinds of events;
      parent is always an earlier seq (checked by check_log)
  V6  an event inside an agent session carries the round (communication step) it
      belongs to; the trace of a session is the series of its rounds (4b of the core
      requirements)
  V5  text is not in the events when it is big: they carry a hash (digest()) and an
      excerpt; the content store (a later step) keeps the texts
"""

import contextlib
import contextvars
import hashlib
import json
import platform
import re
import subprocess
import threading
import time
from collections.abc import Callable, Generator, Iterable, Mapping
from typing import Any, NamedTuple, Protocol, TypedDict, Unpack

from .events_constants import (
    BOOL,
    DIGEST_LENGTH,
    DROP_REASONS,
    ENVELOPE_VERSION,
    GIT_TIMEOUT_SECONDS,
    INT,
    MAX_EXCERPT,
    MAX_PROBLEM_CHARS,
    MAX_PROBLEMS_SHOWN,
    MAX_REDACT_DEPTH,
    MAX_TYPE_CHARS,
    NUM,
    REDACTED,
    REF,
    SCHEMAS,
    SHORT,
    STOP_REASONS,
    STR,
    STREAM_POSITIONAL,
    SUBTASK,
    TEXT,
    TIME_DIGITS,
    VERDICTS,
    WHERE_POSITIONAL,
)
from .json_types import Json, is_dict, is_sequence
from .keywords import add_positional, check_keywords
from .schema_check import check as check_schema

# the vocabulary of events_constants stays reachable here under its old names
__all__ = [
    "BOOL",
    "DROP_REASONS",
    "ENVELOPE_VERSION",
    "INT",
    "MAX_EXCERPT",
    "NUM",
    "REDACTED",
    "REF",
    "SCHEMAS",
    "SHORT",
    "STOP_REASONS",
    "STR",
    "SUBTASK",
    "TEXT",
    "VERDICTS",
    "EventError",
    "EventStream",
    "acting",
    "activate",
    "active",
    "check_log",
    "clean_text",
    "current_ids",
    "current_item",
    "digest",
    "emit",
    "environment",
    "excerpt",
    "model_digests",
    "redact",
    "validate",
]

_SECRET_KEY = re.compile(
    r"(^|[_\-.])(token|password|passwd|secret|authorization|cookie|mailto|email"
    r"|e-mail|apikey|api[_\-]key|[a-z]+[_\-]key)$",
    re.IGNORECASE,
)
_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")
_BEARER = re.compile(r"\b(?:Bearer|Basic)\s+[A-Za-z0-9._~+/=\-]{8,}")


class EventError(ValueError):
    """An event that does not fit its schema, in strict mode."""


# --- secrets, hashes -----------------------------------------------------------------


def _redact_dict(value: dict[Any, Any], depth: int) -> Json:
    """The dict without secrets: a secret-like name hides any non-empty value."""
    return {
        k: (
            REDACTED
            if isinstance(k, str) and _SECRET_KEY.search(k) and v != ""
            else redact(v, depth + 1)
        )
        for k, v in value.items()
    }


def _redact_container(value: Any, depth: int) -> Any:
    """A dict, list or tuple without secrets; any other value as it is."""
    if is_dict(value):
        return _redact_dict(value, depth)
    if is_sequence(value):
        return [redact(v, depth + 1) for v in value]
    return value


def redact(value: Any, _depth: int = 0) -> Any:
    """A copy without secrets (V3).

    Values of fields with a secret-like name go whatever their type (IF-401, D-144; an
    empty text holds nothing), and so do e-mail addresses and bearer tokens in strings.
    """
    if _depth > MAX_REDACT_DEPTH:
        return REDACTED
    if isinstance(value, str):
        return _BEARER.sub(REDACTED, _EMAIL.sub(REDACTED, value))
    return _redact_container(value, _depth)


def clean_text(value: Any) -> str:
    """The text of a value as it is hashed and stored (V3).

    A string as it is, anything else as canonical JSON, secrets and e-mail addresses
    removed first.
    """
    text = (
        value
        if isinstance(value, str)
        else json.dumps(redact(value), sort_keys=True, ensure_ascii=False, default=str)
    )
    return redact(text)


def digest(value: Any) -> str:
    """A short name for content: the hash of its cleaned text (clean_text).

    The content store uses the same function as its key.
    """
    sha = hashlib.sha256(clean_text(value).encode("utf-8", "replace")).hexdigest()
    return "h:" + sha[:DIGEST_LENGTH]


def excerpt(text: Any, limit: int = MAX_EXCERPT) -> str:
    """The text on one line, cut to the limit with an ellipsis."""
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


_commit_cache: dict[str, str | None] = {}


def _git_commit(root: str) -> str | None:
    """The commit of the code at root, None where git cannot say (asked once)."""
    if root not in _commit_cache:
        _commit_cache[root] = _ask_git(root)
    return _commit_cache[root]


def _ask_git(root: str) -> str | None:
    try:
        out = subprocess.run(
            ["/usr/bin/env", "git", "rev-parse", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=GIT_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def environment(
    cfg: Any = None,
    root: str | None = None,
    models: Iterable[Any] | None = None,
    versions: Mapping[str, Any] | None = None,
) -> Json:
    """What a run needs to be reproduced (13d, run_start).

    The code version, the python version, a hash of the configuration (secrets removed
    first), the models with their digests (a tag can be pulled again and change, so the
    digest matters) and the versions of skill, pipeline and library entries.
    """
    return {
        "commit": _git_commit(root) if root else None,
        "python": platform.python_version(),
        "config_hash": digest(redact(cfg)) if cfg is not None else None,
        "models": list(models or []),
        "versions": dict(versions or {}),
    }


def _field(entry: Any, name: str) -> Any:
    """A field of a list entry that is a dict or an object."""
    if is_dict(entry):
        return entry.get(name)
    return getattr(entry, name, None)


def _known_models(client: Any) -> dict[str, Any]:
    """{name: digest} of the models the client lists, empty when it cannot be asked."""
    known: dict[str, Any] = {}
    try:
        for entry in client.list().get("models", []):
            name = _field(entry, "model")
            if name:
                known[name] = _field(entry, "digest")
    except Exception:
        return {}
    return known


def model_digests(client: Any, names: Iterable[str | None]) -> list[Json]:
    """[{"name", "digest"}] for the models of a run, read from an Ollama client's list.

    The digest is None when the server cannot be asked or does not know the model (a
    tag can be pulled again and change, so the name alone does not say which model
    answered).
    """
    known = _known_models(client)
    return [
        {"name": n, "digest": known.get(n) or known.get(n + ":latest")}
        for n in names
        if n
    ]


# --- the vocabulary: one schema per type (events_constants) -----------------------


def validate(type_: Any, payload: Any) -> list[str]:
    """Readable problems (empty list: the payload fits)."""
    if type_ not in SCHEMAS:
        return [f"unknown event type {type_!r}"]
    if not isinstance(payload, dict):
        return ["payload must be an object"]
    return check_schema(payload, SCHEMAS[type_])


# --- the stream of one run -----------------------------------------------------------


class _Sink(Protocol):
    """Where the events go: a run_log.Run or anything with .event(dict)."""

    def event(self, event: Json, /) -> object:
        """Take one event."""


class StreamOptions(TypedDict, total=False):
    """The keyword options of an EventStream."""

    clock: Callable[[], float]
    t0: float | None
    strict: bool


class Where(TypedDict, total=False):
    """The keyword arguments of a domain event: who, after what, where."""

    actor: str | None
    parent: int | None
    node: str | None
    item: Any
    plain: str
    round: int | None


class _Context(NamedTuple):
    """What the active code context knows: the stream, who acts, after what, where."""

    stream: "EventStream | None" = None
    actor: Any = None
    parent: Any = None
    node: Any = None
    round: Any = None
    item: Any = None


class EventStream:
    """The events of one run.

    Sequence numbers (shared by lifecycle and domain events), the envelope, the schema
    check, the removal of secrets, and where they go (sink: a run_log.Run or anything
    with .event(dict); on_event: the display). strict=True raises on an event that does
    not fit (tests).
    """

    def __init__(
        self,
        run_id: str | None = None,
        sink: _Sink | None = None,
        on_event: Callable[[Json], object] | None = None,
        *positional: Any,
        **extra: Unpack[StreamOptions],
    ) -> None:
        """Start a stream; options: clock (default time.monotonic), t0, strict."""
        given = StreamOptions(
            **add_positional(
                "EventStream.__init__", STREAM_POSITIONAL, positional, extra
            )
        )
        check_keywords("EventStream.__init__", given, StreamOptions.__optional_keys__)
        self.run_id, self.sink, self.on_event = run_id, sink, on_event
        self.clock = given.get("clock", time.monotonic)
        self.strict = given.get("strict", False)
        t0 = given.get("t0")
        self.t0 = self.clock() if t0 is None else t0
        self._seq = 0
        self._lock = threading.Lock()
        self.problems: list[tuple[str, list[str]]] = []

    def record(self, event: Mapping[str, Any]) -> Json:
        """A lifecycle event built by the pipeline.

        It gets run, seq and time, loses secrets, goes to the sink and the display.
        """
        with self._lock:
            self._seq += 1
            seq = self._seq
        written: Json = redact(dict(event))
        at = round(self.clock() - self.t0, TIME_DIGITS)
        written.update({"run": self.run_id, "seq": seq, "at": at})
        if self.sink is not None:
            self.sink.event(written)
        if self.on_event is not None:
            with contextlib.suppress(Exception):  # the display must not break a run
                self.on_event(written)
        return written

    def _fit(self, type_: str, payload: Json) -> tuple[str, Json]:
        """The type and payload to write: a log_error where the payload did not fit."""
        problems = validate(type_, payload)
        if not problems:
            return type_, payload
        self.problems.append((type_, problems))
        shown = "; ".join(problems[:MAX_PROBLEMS_SHOWN])
        if self.strict:
            raise EventError(f"{type_}: {shown}")
        return "log_error", {
            "problem": shown[:MAX_PROBLEM_CHARS],
            "original_type": str(type_)[:MAX_TYPE_CHARS],
        }

    def emit(
        self,
        type_: str,
        payload: Json | None = None,
        *positional: Any,
        **where: Unpack[Where],
    ) -> Json:
        """A domain event.

        Returns the event written (a log_error event if the payload did not fit and
        strict is off). Keyword arguments: actor, parent, node, item, plain, round.
        """
        given = Where(
            **add_positional("EventStream.emit", WHERE_POSITIONAL, positional, where)
        )
        check_keywords("EventStream.emit", given, Where.__optional_keys__)
        ctx = _context()
        type_, payload = self._fit(type_, {} if payload is None else payload)
        item, parent, round_ = (
            given.get("item"),
            given.get("parent"),
            given.get("round"),
        )
        event: Json = {
            "kind": "event",
            "type": type_,
            "schema": ENVELOPE_VERSION,
            "node": given.get("node") or ctx.node,
            "node_kind": None,
            "library": None,
            "item": item if item is not None else ctx.item,
            "playful": "",
            "plain": excerpt(given.get("plain", "")),
            "payload": payload,
            "actor": given.get("actor") or ctx.actor,
            "parent": parent if parent is not None else ctx.parent,
            "round": round_ if round_ is not None else ctx.round,
        }
        return self.record(event)


def _event_problems(
    event: Mapping[str, Any], seq: Any, last: int, seen: set[Any]
) -> list[str]:
    """The problems of one event of a log: its seq, its parent and its payload."""
    problems: list[str] = []
    if not isinstance(seq, int) or seq <= last:
        problems.append(f"seq {seq!r} after {last!r} is not increasing")
    parent = event.get("parent")
    if parent is not None and parent not in seen:
        problems.append(
            f"event {seq!r} points to a parent {parent!r} that is not an earlier event"
        )
    if event.get("kind") == "event":
        found = validate(event.get("type"), event.get("payload"))
        if found:
            problems.append(f"event {seq!r} ({event.get('type')}): {found[0]}")
    return problems


def check_log(events: Iterable[Mapping[str, Any]]) -> list[str]:
    """Problems in the events of one run (V4).

    Seq strictly increasing, parent an earlier seq, domain events with a known type and
    a payload that fits.
    """
    problems: list[str] = []
    last = 0
    seen: set[Any] = set()
    for event in events:
        seq = event.get("seq")
        problems += _event_problems(event, seq, last, seen)
        if isinstance(seq, int) and seq > last:
            last = seq
        seen.add(seq)
    return problems


# --- the context: which stream, which actor ------------------------------------------

_current: contextvars.ContextVar[_Context | None] = contextvars.ContextVar(
    "mia_events", default=None
)


def _context() -> _Context:
    value = _current.get()
    return value if value else _Context()


@contextlib.contextmanager
def activate(stream: EventStream) -> Generator[EventStream, None, None]:
    """Make the stream the one the events of this context go to."""
    token = _current.set(_Context(stream))
    try:
        yield stream
    finally:
        _current.reset(token)


@contextlib.contextmanager
def acting(
    actor: str | None,
    parent: int | None = None,
    node: str | None = None,
    round: int | None = None,
    item: Any = None,
) -> Generator[None, None, None]:
    """Inside an active stream: events emitted here belong to this actor.

    The actor is a node or a role and the events follow from parent. round: the
    communication step of an agent session (the trace of a session is the series of its
    rounds, as in a co-simulation); nested actors inherit it unless they give their
    own. item: the element of a map the node works on.
    """
    stream, _, _, _, outer_round, outer_item = _context()
    token = None
    if stream is not None:
        token = _current.set(
            _Context(
                stream,
                actor,
                parent,
                node if node is not None else actor,
                round if round is not None else outer_round,
                item if item is not None else outer_item,
            )
        )
    try:
        yield
    finally:
        if token is not None:
            _current.reset(token)


def active() -> bool:
    """Is a run's stream active here (events would be written)?"""
    return _context().stream is not None


def current_item() -> Any:
    """The item (index of the map element) the active node works on, or None."""
    return _context().item


def emit(
    type_: str, payload: Json | None = None, **kwargs: Unpack[Where]
) -> Json | None:
    """Emit a domain event into the active stream.

    It does nothing (returns None) outside a run, so tools work without one.
    """
    stream = _context().stream
    return stream.emit(type_, payload, **kwargs) if stream is not None else None


def current_ids() -> Json:
    """{"run", "actor"} of the active stream for the other logs (CG12).

    Empty outside a run.
    """
    stream, actor, _, _, _, _ = _context()
    if stream is None:
        return {}
    ids: Json = {"run": stream.run_id} if stream.run_id else {}
    if actor:
        ids["actor"] = actor
    return ids
