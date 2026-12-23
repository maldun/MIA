# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The pipeline runner (ui/REQUIREMENTS_CORE.md 4, 5).

A pipeline is a tree of nodes in JSON (pipeline_validate.py describes the file); the
runner executes it, keeps the budgets, checks the stop flag, emits an event for each
node and writes the run log. It knows nothing about Flask, Ollama or the UI: the model,
the tools and the functions are given to it, which makes it testable with fakes.
"""

import contextvars
import json
import math
import random
import secrets
import threading
import time
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from contextlib import AbstractContextManager
from dataclasses import dataclass, field
from typing import (
    Any,
    NamedTuple,
    Protocol,
    TypedDict,
    Unpack,
    cast,
    runtime_checkable,
)

from . import events as ev
from .constants import MIN_PARALLEL_ITEMS
from .json_types import Json, is_dict, is_sequence
from .keywords import add_positional, check_keywords
from .pipeline_constants import (
    BRIEF_CHARS,
    CHARS_PER_TOKEN,
    DEFAULT_LINES,
    DEFAULT_MAX_INPUT_TOKENS,
    DEFAULT_SECONDS,
    DEFAULT_STEPS,
    FENCED_JSON,
    IF401_TYPES,
    INTERNET_TOOLS,
    KINDS,
    LIMIT_KEYS,
    MARKER_CHARS,
    MAX_LOOP,
    MAX_PLAIN,
    MISSING,
    NOT_COUNTED,
    ON_ERROR,
    OPERATION_KEYS,
    OPS,
    PROBLEMS_SHOWN,
    PROBLEMS_TOLD,
    QUESTION_CHARS,
    RUN_ID_BYTES,
    RUN_POSITIONAL,
    RUNNER_POSITIONAL,
    SCRIPT_TIMEOUT,
    SECONDS_DIGITS,
    STOP_DETAIL_CHARS,
    STOP_REASONS,
)
from .pipeline_errors import (
    BudgetExceeded,
    BudgetExceededError,
    NodeError,
    PipelineError,
    Stopped,
    StoppedError,
)
from .pipeline_model import ModelServerUnreachableError
from .pipeline_refs import lookup, render, resolve, test_condition
from .pipeline_validate import reaches_internet, validate_pipeline
from .sandbox import Operation
from .schema_check import check as check_schema

__all__ = [
    "DEFAULT_LINES",
    "IF401_TYPES",
    "INTERNET_TOOLS",
    "KINDS",
    "MAX_LOOP",
    "MAX_PLAIN",
    "NOT_COUNTED",
    "ON_ERROR",
    "OPS",
    "BudgetExceeded",
    "BudgetExceededError",
    "NodeError",
    "PipelineError",
    "RunResult",
    "Runner",
    "RunnerOptions",
    "Stopped",
    "StoppedError",
    "Tool",
    "lookup",
    "reaches_internet",
    "render",
    "resolve",
    "test_condition",
    "validate_pipeline",
]


class Tool(NamedTuple):
    """A tool of a run: the function and the budget key its calls are counted under."""

    func: Callable[..., Any] | None
    budget_key: str | None


class RunPort(Protocol):
    """A run in the run log (run_log.Run): collects the events, written at the end."""

    id: str
    events: list[Any]

    def event(self, event: Json) -> None:
        """Keep one event."""
        ...

    def finish(
        self,
        status: str,
        output: object = None,
        seconds: float = 0.0,
        error: str | None = None,
    ) -> None:
        """End the run and write its record."""
        ...


class RunLogPort(Protocol):
    """The run log (run_log.RunLog): starts the record of a run."""

    def start(
        self,
        task: str,
        skill: str | None = None,
        skill_version: object = None,
        **details: Any,
    ) -> RunPort:
        """Begin the record of a run (pipeline, model, input, uses ...)."""
        ...


class ChatModel(Protocol):
    """The model of a run (IF-409): `chat_with_usage` is used if it has one."""

    def chat(
        self,
        messages: list[Json],
        schema: Json | None = None,
        model: str | None = None,
        profile: str | None = None,
        options: Json | None = None,
    ) -> object:
        """The reply to a conversation."""
        ...


@runtime_checkable
class UsageChatModel(Protocol):
    """A model that also reports the tokens it spent."""

    def chat_with_usage(
        self,
        messages: list[Json],
        schema: Json | None = None,
        model: str | None = None,
        profile: str | None = None,
        options: Json | None = None,
    ) -> tuple[object, Json | None]:
        """The reply to a conversation and what it cost (tokens_in, tokens_out)."""
        ...


class ToolCallsPort(Protocol):
    """The door of IF-402: calls a tool and counts it against the limits of the run."""

    def call(self, run: Json, tool: str, args: Json) -> Json:
        """Call `tool`; the answer holds "output" and "trust"."""
        ...


class RunEventsPort(Protocol):
    """IF-401: the events of a run, written beside the run log (REQ-RUN-012)."""

    def emit(
        self,
        run_id: str | None,
        type_: str,
        payload: Json,
        user: str,
        **where: Any,
    ) -> object:
        """Write one event; `actor` and `plain` say who and in words."""
        ...


class SandboxResult(Protocol):
    """What a script left behind (sandbox.SandboxResult)."""

    status: str
    error: Json | None
    problems: list[str]

    def as_dict(self) -> Json:
        """The result as the output of the node."""
        ...


class SandboxPort(Protocol):
    """The router of the sandbox (sandbox.SandboxRouter)."""

    def run(self, script: str, data: Json, **options: object) -> SandboxResult:
        """Run a script on `data`."""
        ...


class ContentPort(Protocol):
    """A content store (content_store.ContentStore): keeps texts by their hash."""

    def put(self, content: object) -> object:
        """Keep a content."""
        ...


class RunnerOptions(TypedDict, total=False):
    """The settings of a `Runner` besides model, tools, functions and run log.

    max_input_tokens is the largest model input, half of the context window
    (REQ-RUN-005; num_ctx 8192); a step whose options set num_ctx uses half of it.
    environment is a dict or a function returning one (events.environment()), written
    into run_start. strict_events: a domain event that does not fit its schema raises
    (tests) instead of becoming a log_error event. tool_calls is the door of IF-402,
    door_tools {tool name: budget key or None} the tools called through it. run_events
    is IF-401, written beside the run log (REQ-RUN-012). store is a
    content_store.ContentStore; store_texts(skill) says for which skills prompts and
    answers are kept in full (default: all but those marked personal, LG3, D-128; the
    setting store_chat_texts keeps them all). default_user is the user of a run that is
    given none (the setting of that name, REQ-KOK-037). sandbox is a
    sandbox.SandboxRouter, broker_factory makes a web broker per script.
    """

    rng: random.Random | None
    clock: Callable[[], float]
    sandbox: SandboxPort | None
    broker_factory: Callable[[], AbstractContextManager[object]] | None
    environment: Json | Callable[[], Json] | None
    strict_events: bool
    store: ContentPort | None
    store_texts: Callable[[Json], bool] | None
    max_input_tokens: int
    default_user: str
    tool_calls: ToolCallsPort | None
    door_tools: Mapping[str, str | None] | None
    run_events: RunEventsPort | None


class RunOptions(TypedDict, total=False):
    """What `Runner.run` takes besides skill, graph and inputs.

    user is the user the events of IF-401 are attributed to; started_by is "command"
    (a command of a user, the harness, a workflow run) or "message" (a chat message): a
    task that reaches the internet is refused when a message started it, before any
    step runs (REQ-RUN-001). The default is "message": a run that does not say who
    started it is treated as the less trusted one (fail closed, D-133); every command
    path says started_by="command".
    """

    on_event: Callable[[Json], object] | None
    should_stop: Callable[[], bool] | None
    ask: Callable[[Json], Any] | None
    functions: Mapping[str, Callable[..., Any]] | None
    tools: Mapping[str, Any] | None
    task: str | None
    started_by: str
    user: str


@dataclass(eq=False)
class RunResult:
    """What a run gave.

    `missing` are the budgets that ended the run (REQ-RUN-008); `cost` is {steps,
    seconds, calls, tokens} the run spent.
    """

    run_id: str | None
    status: str
    answer: Any
    context: Json
    seconds: float
    error: str | None = None
    events: list[Json] = field(default_factory=list[Json])
    missing: list[str] = field(default_factory=list[str])
    cost: Json = field(default_factory=dict[str, Any])

    def __post_init__(self) -> None:
        """A caller may hand in None for what it has none of."""
        self.events = self.events or []
        self.missing = self.missing or []
        self.cost = self.cost or {}

    @property
    def ok(self) -> bool:
        """Whether the run is done."""
        return self.status == "done"


class _RunEventsSink:
    """The run log and IF-401 side by side (REQ-RUN-012, D-120).

    Every event goes to the run log, those of the IF-401 vocabulary also through
    RunEvents.
    """

    def __init__(
        self,
        run: RunPort | None,
        run_events: RunEventsPort,
        run_id: str | None,
        user: str,
    ) -> None:
        self.run, self.run_events, self.run_id, self.user = (
            run,
            run_events,
            run_id,
            user,
        )

    def event(self, event: Json) -> None:
        """Write the event to the run log and, if it is one of IF-401, to RunEvents."""
        if self.run is not None:
            self.run.event(event)
        is_event = event.get("kind") == "event"
        kind = event.get("type") if is_event else event.get("kind")
        if kind in IF401_TYPES:
            self.run_events.emit(
                self.run_id,
                kind,
                event.get("payload") or {},
                self.user,
                actor=event.get("actor"),
                plain=event.get("plain") or "",
            )


@dataclass
class _Hooks:
    """What the caller hands to one run: callbacks, extra functions and tools."""

    on_event: Callable[[Json], object] | None
    should_stop: Callable[[], bool] | None
    ask: Callable[[Json], Any] | None
    functions: Mapping[str, Callable[..., Any]]
    tools: Mapping[str, Tool]
    user: str


class _State:
    """What one run has spent and where its events go."""

    def __init__(
        self,
        runner: "Runner",
        skill: Json,
        ctx: Json,
        hooks: _Hooks,
        run: RunPort | None,
    ) -> None:
        self.skill, self.ctx, self.run, self.hooks = skill, ctx, run, hooks
        self.should_stop, self.ask = hooks.should_stop, hooks.ask
        self.functions, self.tools, self.user = hooks.functions, hooks.tools, hooks.user
        self.t0 = runner.clock()
        self.steps = 0
        self.calls: dict[str, int] = {}
        self.model_calls = 0
        self.tokens = 0
        # IF-401 and IF-402 need a run id also without a run log
        neighbours = runner.run_events is not None or runner.tool_calls is not None
        self.run_id: str | None = None
        if run:
            self.run_id = run.id
        elif neighbours:
            self.run_id = f"r-{secrets.token_hex(RUN_ID_BYTES)}"
        sink = run
        if runner.run_events is not None:
            sink = _RunEventsSink(run, runner.run_events, self.run_id, hooks.user)
        self.stream = ev.EventStream(
            self.run_id,
            sink=sink,
            on_event=hooks.on_event,
            clock=runner.clock,
            t0=self.t0,
            strict=runner.strict_events,
        )
        self.lock = threading.Lock()
        self.budget: Json = skill["budget"]


class EmitOptions(TypedDict, total=False):
    """The details of a lifecycle event besides its kind and node."""

    plain: str | None
    payload: Json | None
    item: object
    ctx: Json | None


@dataclass
class _ModelCall:
    """One call of the model, for the `model_call` event."""

    settings: Json
    prompt_hash: str
    messages: list[Json]
    reply: object
    seconds: float
    valid: bool
    attempt: int
    schema_name: str | None
    usage: Json


def _as_tools(tools: Mapping[str, Any] | None) -> dict[str, Tool]:
    """Every tool as a `Tool`: a plain function has no budget key."""
    return {
        k: v if isinstance(v, Tool) else Tool(v, None) for k, v in (tools or {}).items()
    }


def _keeps_texts(skill: Json) -> bool:
    """Prompts and answers are kept in full for all skills but the personal ones."""
    return not skill.get("personal")


def _text(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def _strip_fence(text: str) -> str:
    found = FENCED_JSON.match(text)
    return found.group(1) if found else text


def _brief(value: Any, limit: int = BRIEF_CHARS) -> str:
    text = value if isinstance(value, str) else _text(value)
    return text if len(text) <= limit else text[:limit] + "…"


def _parse_reply(reply: str, schema: Json) -> tuple[Any, list[str]]:
    """The JSON value in a reply and what is wrong with it against the schema."""
    try:
        value = json.loads(_strip_fence(reply))
        return value, check_schema(value, schema)
    except ValueError as exc:
        return None, [f"the reply is not valid JSON ({exc})"]


class Runner:
    """Runs the pipelines of skills with the model, tools and functions it is given."""

    def __init__(
        self,
        model: ChatModel | None = None,
        tools: Mapping[str, Any] | None = None,
        functions: Mapping[str, Callable[..., Any]] | None = None,
        run_log: RunLogPort | None = None,
        *positional: Any,
        **extra: Unpack[RunnerOptions],
    ) -> None:
        """Set up a runner.

        Args:
            model: The object that answers (IF-409): chat(messages, schema=None,
                model=None, profile=None, options=None) -> text.
            tools: {name: callable | Tool}.
            functions: {name: callable}.
            run_log: The log the runs are written to, or None.
            *positional: Options in the order of RUNNER_POSITIONAL.
            **extra: See `RunnerOptions`.
        """
        given = RunnerOptions(
            **add_positional("Runner.__init__", RUNNER_POSITIONAL, positional, extra)
        )
        check_keywords("Runner.__init__", given, RunnerOptions.__optional_keys__)
        self.max_input_tokens = given.get("max_input_tokens", DEFAULT_MAX_INPUT_TOKENS)
        self.model = model
        self.tools = _as_tools(tools)
        self.tool_calls = given.get("tool_calls")
        self.door_tools = dict(given.get("door_tools") or {})
        self.run_events = given.get("run_events")
        self.tools.update(
            {name: Tool(None, key) for name, key in self.door_tools.items()}
        )
        self.functions = dict(functions or {})
        self.run_log = run_log
        self.environment = given.get("environment")
        self.strict_events = given.get("strict_events", False)
        self.store = given.get("store")
        self.store_texts = given.get("store_texts") or _keeps_texts
        self.sandbox = given.get("sandbox")
        self.broker_factory = given.get("broker_factory")
        self.rng = given.get("rng") or secrets.SystemRandom()
        self.clock = given.get("clock", time.monotonic)
        self.default_user = given.get("default_user", "mia")

    # -- public ----
    def run(
        self,
        skill: Json,
        graph: Json,
        inputs: Any,
        *positional: Any,
        **extra: Unpack[RunOptions],
    ) -> RunResult:
        """Run the pipeline `graph` of `skill` on `inputs`.

        Args:
            skill: The skill (settings, prompts, schemas, budget).
            graph: The pipeline.
            inputs: What the run was started with ("$input" in the pipeline).
            *positional: Options in the order of RUN_POSITIONAL.
            **extra: See `RunOptions`.

        Raises:
            PipelineError: If the pipeline is not valid, or the task reaches the
                internet and a chat message started it.
        """
        given = RunOptions(
            **add_positional("Runner.run", RUN_POSITIONAL, positional, extra)
        )
        check_keywords("Runner.run", given, RunOptions.__optional_keys__)
        if given.get("started_by", "message") == "message" and reaches_internet(skill):
            raise PipelineError(
                f"'{skill.get('name')}' reaches the internet and starts only by a"
                " command, not by a chat message"
            )
        hooks = _Hooks(
            given.get("on_event"),
            given.get("should_stop"),
            given.get("ask"),
            {**self.functions, **(given.get("functions") or {})},
            {**self.tools, **_as_tools(given.get("tools"))},
            given.get("user", self.default_user),
        )
        problems = validate_pipeline(
            graph, tools=hooks.tools, functions=hooks.functions, skill=skill
        )
        if problems:
            raise PipelineError("; ".join(problems))
        run = self._start_log(skill, graph, inputs, given.get("task"))
        ctx: Json = {"input": inputs}
        st = _State(self, skill, ctx, hooks, run)
        with ev.activate(st.stream):
            return self._run_state(st, graph, ctx, run)

    def _start_log(
        self, skill: Json, graph: Json, inputs: Any, task: str | None
    ) -> RunPort | None:
        if self.run_log is None:
            return None
        settings: Json = skill["model"] or {}
        return self.run_log.start(
            task or skill["name"],
            skill["name"],
            skill["version"],
            pipeline=graph.get("name"),
            pipeline_version=graph.get("version"),
            model=settings.get("name") or settings.get("profile"),
            input=inputs,
            uses=graph.get("uses"),
        )

    def _start_payload(self, skill: Json, graph: Json, ctx: Json) -> Json:
        payload: Json = {
            "skill": skill["name"],
            "show": skill["status_block"],
            "nodes": self._outline(graph["nodes"], ctx),
        }
        given = ctx.get("input")
        question = None
        if is_dict(given):
            question = given.get("question") or given.get("text")
        elif isinstance(given, str):
            question = given
        if isinstance(question, str) and question:
            # the root of the context graph (13c); long texts are in the store
            payload["question"] = ev.excerpt(question, QUESTION_CHARS)
        env = self.environment() if callable(self.environment) else self.environment
        if env:
            payload["env"] = env
        return payload

    def _execute(
        self, st: _State, graph: Json, ctx: Json
    ) -> tuple[str, str | None, list[str]]:
        """Run the nodes; the status, the error and the budgets that ended the run."""
        status, error, missing = "done", None, []
        try:
            self._run_nodes(st, graph["nodes"], ctx)
            if st.tokens > st.budget.get("tokens", math.inf):
                # the last step passed the budget: the outputs stay, the run says what
                # it spent
                raise BudgetExceededError("tokens")
        except StoppedError:
            status = "stopped"
        except BudgetExceededError as exc:
            status, error, missing = "budget", f"budget exceeded: {exc}", [str(exc)]
            self._emit(st, "error", None, plain=error)
        except ModelServerUnreachableError as exc:
            # said as it is, without the node and the type of the error (REQ-RUN-003)
            status, error = "error", str(exc)
            self._emit(st, "error", None, plain=error)
        except NodeError as exc:
            status, error = "error", str(exc)
        except Exception as exc:
            # a bug in a tool or function must not take MIA down
            status, error = "error", f"{type(exc).__name__}: {exc}"
            self._emit(st, "error", None, plain=error)
        return status, error, missing

    def _run_state(
        self, st: _State, graph: Json, ctx: Json, run: RunPort | None
    ) -> RunResult:
        skill = st.skill
        self._emit(
            st,
            "run_start",
            None,
            plain=skill.get("description", skill["name"]),
            payload=self._start_payload(skill, graph, ctx),
        )
        status, error, missing = self._execute(st, graph, ctx)
        seconds = self.clock() - st.t0
        answer = lookup(graph["result"], ctx)
        answer = None if answer is MISSING else answer
        reason = STOP_REASONS.get(status, "error")
        detail = ev.excerpt(error or status, STOP_DETAIL_CHARS)
        ev.emit("stop_decision", {"reason": reason, "detail": detail}, actor="runner")
        self._emit(
            st,
            "run_end",
            None,
            plain=status,
            payload={"status": status, "seconds": round(seconds, SECONDS_DIGITS)},
        )
        if run is not None:
            run.finish(status, {"answer": answer}, seconds, error)
        cost = {
            "steps": st.steps,
            "seconds": round(seconds, SECONDS_DIGITS),
            "calls": st.model_calls,
            "tokens": st.tokens,
        }
        events = run.events if run else []
        return RunResult(
            st.run_id, status, answer, ctx, seconds, error, events, missing, cost
        )

    # -- events ----
    def _outline(self, nodes: list[Json], ctx: Json) -> list[Json]:
        return [
            {
                "id": n["id"],
                "kind": n["kind"],
                "plain": render(n.get("plain", n["id"]), ctx, strict=False),
            }
            for n in nodes
        ]

    def _playful(self, st: _State, node: Json) -> str:
        lines = st.skill["lines"]
        found = (
            lines.get(node["id"])
            or lines.get(node["kind"])
            or DEFAULT_LINES.get(node["kind"])
            or [""]
        )
        return self.rng.choice(found)

    @staticmethod
    def _event_text(node: Json | None, plain: str | None, ctx: Json) -> str:
        """The text of the status line: given, or the `plain` of the node."""
        text = plain
        if text is None and node is not None:
            try:
                text = render(node.get("plain", node["id"]), ctx, strict=False)
            except Exception:
                text = node["id"]
        if text and len(text) > MAX_PLAIN:
            # the status line shows what happens, not whole documents
            text = text[: MAX_PLAIN - 1] + "…"
        return text or ""

    def _emit(
        self, st: _State, kind: str, node: Json | None, **more: Unpack[EmitOptions]
    ) -> Json:
        """Write a lifecycle event; the stream gives it run, seq and time.

        It also removes secrets from it.

        Returns:
            The event written.
        """
        given = more.get("ctx")
        text = self._event_text(
            node, more.get("plain"), st.ctx if given is None else given
        )
        playful = self._playful(st, node) if node and kind == "start" else ""
        return st.stream.record(
            {
                "node": node["id"] if node else None,
                "node_kind": node["kind"] if node else None,
                "library": node.get("library") if node else None,
                "kind": kind,
                "item": more.get("item"),
                "playful": playful,
                "plain": text,
                "payload": more.get("payload") or {},
                "actor": node["id"] if node else None,
            }
        )

    # -- execution ----
    def _guard(self, st: _State) -> None:
        if st.should_stop is not None and st.should_stop():
            raise StoppedError
        if self.clock() - st.t0 > st.budget.get("seconds", DEFAULT_SECONDS):
            raise BudgetExceededError("seconds")
        if st.tokens > st.budget.get("tokens", math.inf):
            # known only after a call: the step that passed the budget keeps its output
            raise BudgetExceededError("tokens")
        with st.lock:
            if st.steps >= st.budget.get("steps", DEFAULT_STEPS):
                raise BudgetExceededError("steps")
            # counted only when the step runs, so the cost is what was spent
            st.steps += 1

    def _run_nodes(
        self, st: _State, nodes: list[Json], ctx: Json, item: object = None
    ) -> None:
        for node in nodes:
            self._run_node(st, node, ctx, item)

    def _failed(
        self, st: _State, node: Json, exc: Exception, item: object, ctx: Json
    ) -> Any:
        """The value of a node that failed, or the error that ends the run.

        `on_error` says what a failure is worth: "fail" ends the run, "skip" gives
        None, "default" the default of the node.
        """
        message = (
            str(exc) if isinstance(exc, NodeError) else f"{type(exc).__name__}: {exc}"
        )
        plain = f"{node['id']} failed: {message}"
        self._emit(st, "error", node, plain=plain, item=item, ctx=ctx)
        policy = node.get("on_error", "fail")
        if policy == "fail":
            raise NodeError(f"{node['id']}: {message}") from exc
        return node.get("default") if policy == "default" else None

    def _run_node(self, st: _State, node: Json, ctx: Json, item: object = None) -> None:
        self._guard(st)
        kind = node["kind"]
        start = self._emit(st, "start", node, item=item, ctx=ctx)
        with ev.acting(node["id"], parent=start["seq"], item=item):
            try:
                value = getattr(self, "_do_" + kind)(st, node, ctx, item)
            except (StoppedError, BudgetExceededError, ModelServerUnreachableError):
                raise
            except Exception as exc:
                value = self._failed(st, node, exc, item, ctx)
        if node.get("output") and kind != "map":
            ctx[node["output"]] = value
        payload = {"output": _brief(value)} if value is not None else None
        self._emit(st, "done", node, item=item, payload=payload, ctx=ctx)

    def _do_code(self, st: _State, node: Json, ctx: Json, item: object) -> Any:
        function = st.functions[node["function"]]
        return function(**resolve(node.get("args", {}), ctx))

    def _do_script(self, st: _State, node: Json, ctx: Json, item: object) -> Json:
        if self.sandbox is None:
            raise NodeError("no sandbox is configured, scripts cannot run")
        spec: Json = node.get("operation") or {}
        operation = Operation(**{k: v for k, v in spec.items() if k in OPERATION_KEYS})
        data = resolve(node.get("data", {}), ctx)
        given: Json = node.get("limits") or {}
        limits = {k: v for k, v in given.items() if k in LIMIT_KEYS}
        broker = None
        if node.get("web"):
            if self.broker_factory is None:
                raise NodeError("web access for scripts is not configured")
            broker = self.broker_factory()
        if broker is not None:
            with broker:
                run = self.sandbox.run(
                    node["script"],
                    data,
                    operation=operation,
                    broker=broker,
                    **{"timeout": SCRIPT_TIMEOUT, **limits},
                )
        else:
            run = self.sandbox.run(node["script"], data, operation=operation, **limits)
        if run.status != "ok":
            detail = (
                (run.error or {}).get("message")
                or "; ".join(run.problems)
                or run.status
            )
            raise NodeError(f"the script {run.status}: {detail}")
        return run.as_dict()

    def _reserve_call(
        self, st: _State, key: str | None, door: bool
    ) -> tuple[int | None, Any]:
        """Count a call of a tool against its budget key before the call.

        It is reserved before the call: a budget key may be shared by several tools,
        and map items run in parallel.

        Returns:
            The count including this call and the limit of the key (None: none).

        Raises:
            BudgetExceededError: If the call is over the limit.
        """
        if not key:
            return None, None
        with st.lock:
            st.calls[key] = st.calls.get(key, 0) + 1
            count = st.calls[key]
        limit = st.budget.get(key)
        if limit is not None and (count > limit or not door):
            ev.emit(
                "budget_spent",
                {"name": key, "amount": 1, "used": count, "limit": limit},
            )
        if limit is not None and count > limit:
            raise BudgetExceededError(key)
        return count, limit

    def _door_refused(
        self, st: _State, key: str | None, exc: Exception, spent: tuple[int | None, Any]
    ) -> None:
        """A call the door refused: give the reserved call back, or count it."""
        count, limit = spent
        # _call_door turns the door's `budget` into BudgetExceeded
        refusal = exc.__cause__ if isinstance(exc, BudgetExceededError) else exc
        if key and getattr(refusal, "code", None) in NOT_COUNTED:
            with st.lock:
                # IF-402: a call the door refuses counts nothing, so the runner gives
                # the reserved call back (N-6)
                st.calls[key] -= 1
        elif limit is not None:
            ev.emit(
                "budget_spent",
                {"name": key, "amount": 1, "used": count, "limit": limit},
            )

    def _do_tool(self, st: _State, node: Json, ctx: Json, item: object) -> Any:
        tool = st.tools[node["tool"]]
        key = tool.budget_key
        # a tool of the door; one handed to this run (run(tools=)) has its own
        # function and wins (F11)
        door = tool.func is None
        count, limit = self._reserve_call(st, key, door)
        args = resolve(node.get("args", {}), ctx)
        if tool.func is not None:
            return tool.func(**args)
        try:
            found = self._call_door(st, node, args)
        except Exception as exc:
            self._door_refused(st, key, exc, (count, limit))
            raise
        if limit is not None:
            ev.emit(
                "budget_spent",
                {"name": key, "amount": 1, "used": count, "limit": limit},
            )
        return found

    def _call_door(self, st: _State, node: Json, args: Json) -> Any:
        """Call a tool of IF-402.

        The door counts it against the limits of the run (the same budgets) and labels
        its trust (REQ-RUN-012).
        """
        name = node["tool"]
        limits = {
            tool: st.budget[key]
            for tool, key in self.door_tools.items()
            if key in st.budget
        }
        door = self.tool_calls
        if door is None:
            raise NodeError("no door for the tools of IF-402 is configured")
        try:
            found = door.call({"id": st.run_id, "limits": limits}, name, args)
        except Exception as exc:
            if getattr(exc, "code", None) == "budget":
                raise BudgetExceededError(self.door_tools[name] or name) from exc
            raise
        if self.run_events is not None:
            payload = {"tool": name, "trust": found["trust"]}
            self.run_events.emit(
                st.run_id, "tool_call", payload, st.user, actor=node["id"], plain=name
            )
        return found["output"]

    def _do_ask_user(self, st: _State, node: Json, ctx: Json, item: object) -> Any:
        if st.ask is None:
            raise NodeError("the pipeline asks the user, but nobody can answer")
        answer = st.ask(
            {
                "node": node["id"],
                "question": render(node["question"], ctx),
                "options": resolve(node.get("options"), ctx),
            }
        )
        if answer is None:
            raise NodeError("no answer from the user")
        return answer

    def _do_branch(self, st: _State, node: Json, ctx: Json, item: object) -> None:
        taken = test_condition(node["if"], ctx)
        marker = ev.excerpt(json.dumps(node["if"], default=str), MARKER_CHARS)
        ev.emit(
            "router_decision",
            {
                "strategy": f"{node['id']}:{'then' if taken else 'else'}",
                "markers": [marker],
            },
        )
        self._run_nodes(st, node.get("then" if taken else "else") or [], ctx, item)

    def _do_loop(self, st: _State, node: Json, ctx: Json, item: object) -> None:
        for _ in range(node["max"]):
            self._run_nodes(st, node["body"], ctx, item)
            if node.get("until") is not None and test_condition(node["until"], ctx):
                break

    def _do_map(self, st: _State, node: Json, ctx: Json, item: object) -> list[Any]:
        values = resolve(node["over"], ctx)
        if not is_sequence(values):
            raise NodeError("'over' must be a list")
        results: list[Any] = [None] * len(values)

        def one(index: int) -> None:
            sub = dict(ctx)
            sub[node["as"]] = values[index]
            sub["index"] = index
            self._run_nodes(st, node["body"], sub, index)
            results[index] = sub.get(node.get("collect") or node["as"])

        workers = max(1, int(node.get("workers", 1)))
        if workers == 1 or len(values) < MIN_PARALLEL_ITEMS:
            for index in range(len(values)):
                one(index)
        else:
            # the run id and the actor reach the threads
            contexts = [contextvars.copy_context() for _ in values]
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = [
                    pool.submit(contexts[i].run, one, i) for i in range(len(values))
                ]
                for future in futures:
                    future.result()  # the first error / stop / budget ends the run
        if node.get("output"):
            ctx[node["output"]] = results
        return results

    def _messages(
        self, skill: Json, node: Json, variables: Json
    ) -> tuple[list[Json], Json | None]:
        """The conversation a model node starts with, and the schema of its answer."""
        if node.get("template"):
            prompt = render(node["template"], variables)
            system = node.get("system")
            schema = node.get("schema_def")
        else:
            prompt = render(skill["prompts"][node["prompt"]], variables)
            example = skill["examples"].get(node["prompt"])
            if example:
                prompt += "\n\nExamples:\n" + render(example, variables, strict=False)
            system = skill["prompts"].get("system")
            schema = (
                skill["schemas"].get(node["schema"]) if node.get("schema") else None
            )
        messages: list[Json] = []
        if system:
            messages.append(
                {"role": "system", "content": render(system, variables, strict=False)}
            )
        messages.append({"role": "user", "content": prompt})
        return messages, schema

    def _do_model(self, st: _State, node: Json, ctx: Json, item: object) -> Any:
        variables = {**ctx, **resolve(node.get("inputs", {}), ctx)}
        messages, schema = self._messages(st.skill, node, variables)
        settings: Json = st.skill["model"] or {}
        retries = int(node.get("retries", 1))
        for attempt in range(retries + 1):
            value, problems, reply = self._ask_once(
                st, node, (messages, schema, settings), attempt
            )
            if not problems:
                return value
            if attempt >= retries:
                shown = "; ".join(problems[:PROBLEMS_SHOWN])
                raise NodeError(f"the model's answer does not fit the schema: {shown}")
            plain = f"{node['id']}: answer did not fit ({problems[0]}), asking again"
            self._emit(st, "retry", node, plain=plain, item=item, ctx=ctx)
            told = "; ".join(problems[:PROBLEMS_TOLD])
            messages = [
                *messages,
                {"role": "assistant", "content": reply},
                {
                    "role": "user",
                    "content": f"Your reply was not valid: {told}. Answer again with"
                    " only valid JSON that fits the schema.",
                },
            ]
        return None

    def _ask_once(
        self,
        st: _State,
        node: Json,
        asked: tuple[list[Json], Json | None, Json],
        attempt: int,
    ) -> tuple[Any, list[str], object]:
        """One call of the model and the check of its reply.

        Returns:
            The value (the reply itself without a schema), the problems with it, and
            the reply.
        """
        messages, schema, settings = asked
        prompt_hash, started = ev.digest(messages), self.clock()
        reply, usage = self._ask_model(st, messages, schema, settings)
        seconds = self.clock() - started
        value, problems = (reply, []) if schema is None else _parse_reply(reply, schema)
        schema_name = None if schema is None else node.get("schema")
        call = _ModelCall(
            settings,
            prompt_hash,
            messages,
            reply,
            seconds,
            not problems,
            attempt,
            schema_name,
            usage,
        )
        self._model_call(st, call)
        return value, problems, reply

    def _check_input_size(self, messages: list[Json], settings: Json) -> None:
        """Refuse a conversation that is too long before the call (REQ-RUN-005).

        It is not counted either.
        """
        window: Json = settings.get("options") or {}
        num_ctx = window.get("num_ctx")
        limit = num_ctx // 2 if num_ctx else self.max_input_tokens
        chars = sum(len(str(m["content"])) for m in messages)
        estimate = math.ceil(chars / CHARS_PER_TOKEN)
        if estimate > limit:
            raise NodeError(
                f"the input is about {estimate} tokens, more than half of the"
                f" context window ({limit} tokens)"
            )

    def _ask_model(
        self, st: _State, messages: list[Json], schema: Json | None, settings: Json
    ) -> tuple[Any, Json]:
        """One model call counted against the budgets calls and tokens (REQ-RUN-008).

        A model that reports no count is estimated at 4 characters a token.
        """
        self._check_input_size(messages, settings)
        with st.lock:
            if st.model_calls >= st.budget.get("calls", math.inf):
                raise BudgetExceededError("calls")
            st.model_calls += 1
        model = self.model
        if model is None:
            raise NodeError("no model is configured")
        args: Json = {
            "schema": schema,
            "model": settings.get("name"),
            "profile": settings.get("profile"),
            "options": settings.get("options"),
        }
        reply: object
        usage: Json | None
        # hasattr, not isinstance: a wrapper may forward the method by __getattr__
        if hasattr(model, "chat_with_usage"):
            counting = cast("UsageChatModel", model)
            reply, usage = counting.chat_with_usage(messages, **args)
        else:
            reply, usage = model.chat(messages, **args), None
        if usage is None:
            text = reply if isinstance(reply, str) else _text(reply)
            chars = sum(len(m["content"]) for m in messages)
            usage = {
                "tokens_in": math.ceil(chars / CHARS_PER_TOKEN),
                "tokens_out": math.ceil(len(text) / CHARS_PER_TOKEN),
            }
        with st.lock:
            st.tokens += usage["tokens_in"] + usage["tokens_out"]
        return reply, usage

    def _model_call(self, st: _State, call: _ModelCall) -> None:
        """Write the model_call event (13d).

        It has what was asked and answered by hash, how long it took and whether the
        answer fitted; the digest of the model is filled in by the environment.
        """
        reply = call.reply
        text = reply if isinstance(reply, str) else _text(reply)
        if self.store is not None and self.store_texts(st.skill):
            # the same hash as prompt_hash (events.digest and the store: one function)
            self.store.put(call.messages)
            self.store.put(text)
        settings = call.settings
        ev.emit(
            "model_call",
            {
                "model": settings.get("name"),
                "profile": settings.get("profile"),
                "digest": None,
                "options": settings.get("options"),
                "prompt_hash": call.prompt_hash,
                "response_hash": ev.digest(text),
                "response_chars": len(text),
                "seconds": round(call.seconds, SECONDS_DIGITS),
                "tokens_in": call.usage["tokens_in"],
                "tokens_out": call.usage["tokens_out"],
                "schema": call.schema_name,
                "valid": bool(call.valid),
                "attempt": call.attempt,
            },
        )
