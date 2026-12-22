# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The model access of the core (IF-409).

An Ollama server behind the small interface the runner uses,
chat(messages, schema, model, profile, options) -> text. The skill names a model profile
("full", "light", "current" = what the chat uses right now) or a model name; answers
with a schema are requested as constrained JSON (Ollama's `format`). The conversation
history of a chat is not touched: the stages are separate, narrow requests.

One model server serves everybody (CON-2: one model loaded on the 16 GB card):
ModelTurns lets one call run at a time (REQ-RUN-010), the waiting ones in the order they
came, and a waiting chat call before any waiting background call, so a long task yields
the server between its calls (REQ-RUN-009). TurnClient puts an ollama client behind
those turns: the chat's client takes chat turns, the runner's background turns.
"""

import collections
import itertools
import threading
from collections.abc import Callable, Iterator, Mapping
from typing import Any, Final

from .json_types import Json
from .pipeline_model_constants import KINDS

# a model name with its options, as a profile holds it
Choice = tuple[str, Any]


class ModelServerUnreachableError(Exception):
    """The model server does not answer.

    Its message is the plain sentence the user reads (REQ-RUN-003).
    """

    # the owner's wording (D-120)
    default_text: Final = "Can't reach my brain right now beep"

    def __init__(self, text: str | None = None) -> None:
        """Make the error with `text`, else `default_text`."""
        super().__init__(text or self.default_text)


# the former name, the same class
ModelServerUnreachable = ModelServerUnreachableError


class ModelTurns:
    """One model call at a time, chat calls before background calls."""

    def __init__(self) -> None:
        """Start free, with empty queues."""
        self._cond = threading.Condition()
        self._queues: dict[str, collections.deque[int]] = {
            kind: collections.deque() for kind in KINDS
        }
        self._tickets = itertools.count()
        self._holder: int | None = None
        self._depth = 0

    def waiting(self) -> dict[str, int]:
        """The number of waiting calls of each kind."""
        with self._cond:
            return {kind: len(queue) for kind, queue in self._queues.items()}

    def _next(self) -> int | None:
        """The ticket whose turn is next.

        The oldest chat call, else the oldest background call.
        """
        queues = (self._queues[k] for k in KINDS)
        return next((queue[0] for queue in queues if queue), None)

    def acquire(self, kind: str) -> None:
        """Wait for a turn of `kind`; the holder gets it again at once."""
        me = threading.get_ident()
        with self._cond:
            # the holder calling again (a repair during a streamed answer) must not
            # wait for itself
            if self._holder == me:
                self._depth += 1
                return
            ticket = next(self._tickets)
            self._queues[kind].append(ticket)
            while self._holder is not None or self._next() != ticket:
                self._cond.wait()
            self._queues[kind].popleft()
            self._holder, self._depth = me, 1

    def release(self) -> None:
        """Give back a turn; the last one of the holder frees the server."""
        with self._cond:
            self._depth -= 1
            if self._depth == 0:
                self._holder = None
                self._cond.notify_all()


def _unreachable(exc: Exception) -> bool:
    """Whether an error of the ollama library means the server cannot be reached.

    A plain call raises ConnectionError, a stream lets httpx.ConnectError through
    (ollama 0.6.3, F1 of N-2.4.1), a server that does not accept the connection in time
    httpx.ConnectTimeout (N2, D-129); a server that drops the connection without an
    answer (httpx.RemoteProtocolError) or ends it while the answer is read
    (httpx.ReadError) is as unreachable (V-15, A-313, D-949), a read that times out
    (httpx.ReadTimeout) too (A-316, D-951; the app's client has no read timeout, so only
    another client can raise it); no retry. httpx comes only with ollama, so it is
    matched by name, not imported.
    """
    return isinstance(exc, ConnectionError) or type(exc).__name__ in (
        "ConnectError",
        "ConnectTimeout",
        "RemoteProtocolError",
        "ReadError",
        "ReadTimeout",
    )


class TurnClient:
    """An ollama client whose chat and generate calls wait for a turn of `kind`.

    A streamed answer holds its turn until it is read to the end or closed.
    """

    def __init__(
        self,
        client: Any,
        turns: ModelTurns,
        kind: str,
        unreachable_text: str | None = None,
    ) -> None:
        """Put `client` behind the turns of `kind`.

        `unreachable_text`: the sentence of an unreachable server (the setting of that
        name; none = ModelServerUnreachableError.default_text).
        """
        self._client, self._turns, self.kind = client, turns, kind
        self.unreachable_text = unreachable_text

    def __getattr__(self, name: str) -> Any:
        """Everything else is the client's."""
        return getattr(self._client, name)

    def chat(self, *args: Any, **kwargs: Any) -> Any:
        """The client's chat, in a turn."""
        return self._call(self._client.chat, args, kwargs)

    def generate(self, *args: Any, **kwargs: Any) -> Any:
        """The client's generate, in a turn."""
        return self._call(self._client.generate, args, kwargs)

    def _call(
        self, method: Callable[..., Any], args: tuple[Any, ...], kwargs: Json
    ) -> Any:
        if kwargs.get("stream"):
            return self._stream(method, args, kwargs)
        self._turns.acquire(self.kind)
        try:
            return method(*args, **kwargs)
        except Exception as exc:
            if _unreachable(exc):
                raise ModelServerUnreachableError(self.unreachable_text) from exc
            raise
        finally:
            self._turns.release()

    def _stream(
        self, method: Callable[..., Any], args: tuple[Any, ...], kwargs: Json
    ) -> Iterator[Any]:
        self._turns.acquire(self.kind)
        try:
            yield from method(*args, **kwargs)
        except Exception as exc:
            if _unreachable(exc):
                raise ModelServerUnreachableError(self.unreachable_text) from exc
            raise
        finally:
            self._turns.release()


class ModelProfiles:
    """The model profiles as a value (G-V4.KOKORO prototype, finding 4).

    {profile name: (model name, options)} and the one that is current. `lookup` and
    `current` are what OllamaModel asks; `switch` is the model switch as an operation.
    MIA's Communicator holds this value for her chat (D-975, no second table); an agent
    without a Communicator builds it from its settings.
    """

    FULL, LIGHT, TINY = "full", "light", "tiny"

    def __init__(
        self, profiles: Mapping[str, Choice], current: str | None = None
    ) -> None:
        """Keep a copy of the profiles; the first one is current if none is named."""
        if not profiles:
            raise ValueError("at least one model profile")
        self.profiles: dict[str, Choice] = {
            name: (model, options) for name, (model, options) in profiles.items()
        }
        self.profile: str = (
            current
            if current is not None and current in self.profiles
            else next(iter(self.profiles))
        )

    @classmethod
    def from_settings(cls, cfg: Mapping[str, Any]) -> "ModelProfiles":
        """The table of the settings.

        `version`, `llm_options` (the full model), `version_light`,
        `llm_options_light`, `version_tiny`, `llm_options_tiny`, and `default_profile`.
        """
        found: dict[str, Choice] = {
            cls.FULL: (cfg.get("version", "llama3.2"), cfg.get("llm_options"))
        }
        for name, suffix in ((cls.LIGHT, "_light"), (cls.TINY, "_tiny")):
            if cfg.get("version" + suffix) is not None:
                found[name] = (
                    cfg["version" + suffix],
                    cfg.get("llm_options" + suffix),
                )
        return cls(found, cfg.get("default_profile"))

    def lookup(self, profile: str) -> Choice | None:
        """(model name, options) of a profile, None if unknown."""
        return self.profiles.get(profile)

    def current(self) -> Choice:
        """(model name, options) of the current profile."""
        return self.profiles[self.profile]

    def switch(self, profile: str) -> None:
        """The model switch as an operation (REQ-KOK-025).

        An unknown profile is a ValueError and the current one stays; unloading the old
        model is left to the caller.
        """
        if profile not in self.profiles:
            raise ValueError(f"unknown model profile: {profile}")
        self.profile = profile


class OllamaModel:
    """The model access of the runner over an ollama client."""

    @classmethod
    def from_profiles(
        cls, client: Any, profiles: ModelProfiles, **kwargs: Any
    ) -> "OllamaModel":
        """A model that reads its profiles from a ModelProfiles value.

        A switch of the value counts at the next call; no Communicator needed.
        """
        return cls(client, profiles.lookup, profiles.current, **kwargs)

    def __init__(
        self,
        client: Any,
        profile_lookup: Callable[[str], Choice | None],
        current: Callable[[], Choice],
        keep_alive: Any = None,
        think: bool = False,
    ) -> None:
        """Keep the client and how to read the profiles.

        client: ollama Client; profile_lookup(profile) -> (model name, options) or
        None; current() -> (model name, options).
        """
        self.client = client
        self._profile = profile_lookup
        self._current = current
        self.keep_alive = keep_alive
        self.think = think

    def resolve(self, model: str | None = None, profile: str | None = None) -> Choice:
        """(model name, options) of a model name, a profile or the current one."""
        if model:
            return model, (self._current()[1] if self._current()[0] == model else None)
        found = self._profile(profile) if profile and profile != "current" else None
        return found if found else self._current()

    def chat(
        self,
        messages: list[Json],
        schema: Json | None = None,
        model: str | None = None,
        profile: str | None = None,
        options: Json | None = None,
    ) -> Any:
        """The text of the model's answer."""
        return self.chat_with_usage(messages, schema, model, profile, options)[0]

    def chat_with_usage(
        self,
        messages: list[Json],
        schema: Json | None = None,
        model: str | None = None,
        profile: str | None = None,
        options: Json | None = None,
    ) -> tuple[Any, dict[str, int] | None]:
        """(text, {"tokens_in", "tokens_out"} as the server counted them, or None).

        The runner counts them against the budget tokens (REQ-RUN-008).
        """
        name, base = self.resolve(model, profile)
        merged: Json = {**(base or {}), **(options or {})}
        reply = self.client.chat(
            model=name,
            messages=messages,
            format=schema,
            stream=False,
            options=merged or None,
            think=self.think,
            keep_alive=self.keep_alive,
        )
        counts = [reply.get(key) for key in ("prompt_eval_count", "eval_count")]
        usage = (
            {"tokens_in": counts[0], "tokens_out": counts[1]}
            if all(isinstance(c, int) for c in counts)
            else None
        )
        return reply["message"]["content"], usage
