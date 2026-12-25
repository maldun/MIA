# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The core of an agent's tasks (ui/REQUIREMENTS_CORE.md).

Skills (skills/*.md), the library of nodes and pipelines (library.py), the runner and
the run log together. `Core.run("research", {"text": ...})` loads the skill, takes its
pipeline from the library (the highest tested or trusted version, or the one the skill
pins as "id@version"), expands it into the graph of the runner, checks that the skill
may use what the pipeline needs (web access, code), runs it and logs the run with the
library entries it used.
"""

import logging
import random
import time
from collections.abc import Callable, Mapping, Sequence
from contextlib import AbstractContextManager
from typing import Any, NamedTuple, TypedDict, Unpack

from . import (
    agent_registry,
    checks,
    context_builder,
    converted_run,
    extraction,
    graph_rule_set,
    number_gate,
    research,
    verification,
)
from .core_constants import (
    CORE_POSITIONAL,
    SECONDS_DIGITS,
)
from .graph_model import GraphModel
from .json_types import Json
from .keywords import add_positional, check_keywords
from .library import Library, LibraryError
from .pipeline import (
    ChatModel,
    ContentPort,
    PipelineError,
    RunEventsPort,
    Runner,
    RunnerOptions,
    RunResult,
    Tool,
    ToolCallsPort,
    reaches_internet,
    validate_pipeline,
)
from .run_log import Run, RunLog
from .skill_store import SkillStore
from .storage import StorageError

log = logging.getLogger("core")

# the functions the common operations already know; what differs is an agent's own
_CORE_FUNCTIONS: dict[str, Callable[..., Any]] = {
    **checks.OFFLINE_FUNCTIONS,
    **extraction.FUNCTIONS,
    **verification.FUNCTIONS,
    **number_gate.FUNCTIONS,
    **research.FUNCTIONS,
    **context_builder.FUNCTIONS,
}

# (graph ID, version, stored form) of a skill's graph in the store
Stored = tuple[str, int, Json]


class _Begun(NamedTuple):
    """A converted run that has its record: what its end needs."""

    record: Run
    skill: Json
    inputs: Any
    started: float


class CoreOptions(TypedDict, total=False):
    """The settings of a `Core` besides the folders and the library.

    conversion_dir: the folder of the acceptance records (accept_conversion.py,
    D-256): a skill with a record runs on the graph path, see run; None = every skill
    on the old runner. registry: the agent_registry.Registry of the agent's parts
    (None = the core's own functions only, no default agent). sandbox: a
    sandbox.SandboxRouter (None = no scripts can run). broker_factory: makes a web
    broker per script (broker.WebBroker), None = scripts have no web. graph_store: a
    GraphModel; a skill whose graph is stored runs from it (REQ-RUN-042, D-480).
    trusted_code: False refuses every trusted transform of a graph run
    (REQ-KOK-045). The
    others are those of `pipeline.RunnerOptions`.
    root: the agent's folder; relative run files of the acceptance records and
    relative input references are below it (None = the working folder).
    """

    model: ChatModel | None
    tools: Mapping[str, Any] | None
    functions: Mapping[str, Callable[..., Any]] | None
    rng: random.Random | None
    sandbox: Any
    broker_factory: Callable[[], AbstractContextManager[object]] | None
    environment: Json | Callable[[], Json] | None
    store: ContentPort | None
    store_texts: Callable[[Json], bool] | None
    tool_calls: ToolCallsPort | None
    door_tools: Mapping[str, str | None] | None
    run_events: RunEventsPort | None
    conversion_dir: str | None
    graph_store: GraphModel | None
    registry: agent_registry.Registry | None
    default_user: str | None
    trusted_code: bool
    root: str | None


class Core:
    """The skills, the library, the runner and the run log of an agent."""

    def __init__(
        self,
        skills_dir: str,
        library: Library,
        runs_dir: str,
        *positional: Any,
        **chosen: Unpack[CoreOptions],
    ) -> None:
        """Set up the core.

        Args:
            skills_dir: The folder of the skill files.
            library: The library of nodes and pipelines.
            runs_dir: The folder of the run log.
            *positional: Options in the order of CORE_POSITIONAL.
            **chosen: See `CoreOptions`.
        """
        given = CoreOptions(
            **add_positional("Core.__init__", CORE_POSITIONAL, positional, chosen)
        )
        check_keywords("Core.__init__", given, CoreOptions.__optional_keys__)
        self.skills = SkillStore(skills_dir)
        self.conversion_dir = given.get("conversion_dir")
        self.root = given.get("root")
        # REQ-KOK-045: False refuses every trusted transform on the graph path too
        self.trusted_code = given.get("trusted_code", True)
        self.graph_store = given.get("graph_store")
        self.library = library
        self.run_log = RunLog(runs_dir)
        tools = dict(given.get("tools") or {})
        tools.setdefault("library_select", Tool(self._select, None))
        tools.setdefault("library_describe", Tool(self._describe, None))
        self.sandbox = given.get("sandbox")
        self.registry = given.get("registry") or agent_registry.Registry()
        self.runner = self._make_runner(tools, given)
        # the hard checks of the library, picked per claim (checks.CheckRunner); the
        # web variant needs a skill that may read the web
        self.checks = checks.CheckRunner(
            library,
            lambda: self.runner.functions,
            lambda: list(self.runner.tools),
            sandbox=self.sandbox,
        )
        self.runner.functions.setdefault(
            "hard_checks_offline", self._hard_checks_offline
        )
        self.runner.functions.setdefault("hard_checks_web", self._hard_checks_web)

    def _make_runner(self, tools: Json, chosen: CoreOptions) -> Runner:
        broker_factory = chosen.get("broker_factory")
        graph_store = chosen.get("graph_store")
        functions: dict[str, Callable[..., Any]] = {
            **checks.OFFLINE_FUNCTIONS,
            **extraction.FUNCTIONS,
            **self.registry.functions(),
            **verification.FUNCTIONS,
            **number_gate.FUNCTIONS,
            **research.FUNCTIONS,
            **context_builder.FUNCTIONS,
            **context_builder.build_read_context(graph_store),
            **checks.build_script_checks(self.sandbox, broker_factory),
            **(chosen.get("functions") or {}),
        }
        extra: RunnerOptions = {
            "rng": chosen.get("rng"),
            "sandbox": self.sandbox,
            "broker_factory": broker_factory,
            "environment": chosen.get("environment"),
            "store": chosen.get("store"),
            "store_texts": chosen.get("store_texts"),
            "tool_calls": chosen.get("tool_calls"),
            "door_tools": chosen.get("door_tools"),
            "run_events": chosen.get("run_events"),
        }
        default_user = chosen.get("default_user")
        if default_user is not None:
            extra["default_user"] = default_user
        return Runner(
            model=chosen.get("model"),
            tools=tools,
            functions=functions,
            run_log=self.run_log,
            **extra,
        )

    def own_functions(
        self, run_functions: Mapping[str, Callable[..., Any]] | None = None
    ) -> dict[str, Callable[..., Any]]:
        """The functions a graph run needs besides the core's common ones.

        Those of the agent's parts and settings, the ones this core built and the
        `run_functions` of one run, as the old runner sees them.
        """
        seen = {**self.runner.functions, **(run_functions or {})}
        return {
            name: function
            for name, function in seen.items()
            if _CORE_FUNCTIONS.get(name) is not function
        }

    def _hard_checks_offline(self, claim: Any, fail_fast: bool = True) -> Any:
        return self.checks.run(claim, include_web=False, fail_fast=fail_fast)

    def _hard_checks_web(self, claim: Any, fail_fast: bool = True) -> Any:
        return self.checks.run(claim, include_web=True, fail_fast=fail_fast)

    # -- the library as tools for planning steps (reading only; new entries are drafts
    # made by people or on request) --
    def _select(
        self,
        entry_type: str = "pipeline",
        tags: Sequence[str] = (),
        applies_to: Json | None = None,
        max_seconds: float | None = None,
        task: str | None = None,
    ) -> Json:
        return self.library.select(
            entry_type,
            tags=tags,
            applies_to=applies_to,
            max_seconds=max_seconds,
            task=task,
            tools=self.runner.tools,
            sandbox=self.sandbox is not None and self.sandbox.available,
        )

    def _describe(self, ref: str, entry_type: str = "pipeline") -> Json:
        entry = self.library.resolve(ref, entry_type, allow_draft=True)
        return {k: v for k, v in entry.items() if not k.startswith("_")}

    def graph(self, skill: Json) -> tuple[Json, list[str], dict[str, bool]]:
        """(graph, uses, safety) of the pipeline the skill names.

        Raises:
            PipelineError: If the pipeline cannot be expanded or needs more than the
                skill allows.
        """
        try:
            entry = self.library.resolve(skill["pipeline"], "pipeline")
            graph, uses, safety = self.library.expand(entry)
        except LibraryError as exc:
            raise PipelineError(str(exc)) from exc
        allowed: Json = skill.get("max_safety") or {}
        for flag, needed in safety.items():
            if needed and not allowed.get(flag):
                raise PipelineError(
                    f"the pipeline '{skill['pipeline']}' needs '{flag}', which the "
                    f"skill '{skill['name']}' does not allow (max_safety)"
                )
        return graph, uses, safety

    def check(
        self, functions: Mapping[str, Callable[..., Any]] | None = None
    ) -> dict[str, list[str]]:
        """The problems of every skill with its pipeline.

        {skill name: [problems]} (skills without problems are left out); file errors
        under their path.
        """
        self.skills.reload()
        found = {path: [message] for path, message in self.skills.errors.items()}
        found.update({path: [message] for path, message in self.library.errors.items()})
        all_functions = {**self.runner.functions, **(functions or {})}
        for name in self.skills.names():
            problems = self._problems(self.skills.skills[name], all_functions)
            if problems:
                found[name] = problems
        return found

    def _problems(
        self, skill: Json, functions: Mapping[str, Callable[..., Any]]
    ) -> list[str]:
        try:
            graph = self.graph(skill)[0]
            return validate_pipeline(
                graph, tools=self.runner.tools, functions=functions, skill=skill
            )
        except PipelineError as exc:
            return [str(exc)]

    def run(
        self,
        task: str,
        inputs: Any,
        pipeline: str | None = None,
        **kwargs: Any,
    ) -> RunResult:
        """Run the skill of the task.

        `pipeline` ("research.decompose@1") runs another pipeline of the library under
        the skill's settings; `kwargs` are those of `pipeline.RunOptions`.

        Raises:
            PipelineError: If there is no such skill, its pipeline is not usable, or
                a message started a task that reaches the internet.
        """
        skill = self.skills.get(task)
        if skill is None:
            raise PipelineError(f"there is no skill '{task}'")
        if pipeline:
            skill = dict(skill, pipeline=pipeline)
        graph = self.graph(skill)[0]
        # REQ-RUN-042, 043: a skill whose graph is in the store runs from its newest
        # version; a variant (`pipeline=`) is not the skill's graph, so it stays on
        # the old runner
        stored, unused = self._lookup(skill, pipeline)
        if stored is not None:
            converted = self._run_converted(
                task, skill, graph, inputs, stored=stored, **kwargs
            )
            if converted is not None:
                return converted
            unused = _not_run(graph, stored, kwargs.get("ask"))
        if self._is_accepted(task, pipeline):
            converted = self._run_converted(
                task, skill, graph, inputs, unused=unused, **kwargs
            )
            if converted is not None:
                return converted
        fields = {"graph_unused": unused} if unused else {}
        with self.run_log.next_run_fields(**fields):
            return self.runner.run(skill, graph, inputs, task=task, **kwargs)

    def _is_accepted(self, task: str, pipeline: str | None) -> bool:
        """Whether the skill runs as a graph without a stored one (D-257, F-02).

        It does with an acceptance record that still fits the skill file, the
        pipeline and the run file; a variant (`pipeline=`) is not the accepted
        skill, so it stays on the old runner.
        """
        if pipeline or not self.conversion_dir:
            return False
        return task in converted_run.bound_checks(
            self.conversion_dir, self.skills.folder, self.library.shipped_dir, self.root
        )

    def _lookup(
        self, skill: Json, pipeline: str | None
    ) -> tuple[Stored | None, Json | None]:
        """(the stored graph or None, the `graph_unused` of a run without it or None).

        No store = neither (REQ-RUN-061, 063). A storage error other than not_found
        runs the skill without its stored graph, so a store that is down does not
        stop every skill (TD-99).
        """
        if self.graph_store is None:
            return None, None
        if pipeline:
            return None, {"reason": "variant"}
        try:
            stored = self._stored_graph(skill)
        except StorageError as error:
            return None, {"reason": "store_error", "detail": error.code}
        return stored, None if stored is not None else {"reason": "none_stored"}

    def _stored_graph(self, skill: Json) -> Stored | None:
        """The skill's graph `<pipeline>@<version>` in the store.

        (graph ID, newest version, stored form), None when the store has none
        (REQ-RUN-042, 043).
        """
        store = self.graph_store
        if store is None:
            return None
        graph_id = converted_run.pipeline_ref(
            self.library.resolve(skill["pipeline"], "pipeline")
        )
        try:
            versions = store.graph_versions(graph_id)
            if not versions:
                return None
            newest = versions[-1]["version"]
            return graph_id, newest, store.read_graph(graph_id)
        except StorageError as error:
            if error.code != "not_found":
                raise
            return None
        # a driver error (lost connection) is a store that is down too (REQ-RUN-063,
        # A-244)
        except Exception as error:
            log.warning(
                "graph store lookup of %s failed: %s: %s",
                graph_id,
                type(error).__name__,
                error,
            )
            raise StorageError("unavailable") from error

    def _missing_answer(self, task: str, stored: Stored) -> str | None:
        """The error when the stored graph lacks the step of the skill's answer.

        REQ-RUN-064 (TD-97), else None; a pipeline that no longer converts is left to
        the run, which then falls back (REQ-RUN-062).
        """
        graph_id, version, stored_graph = stored
        try:
            step = converted_run.answer_step(
                task, self.skills.folder, self.library.shipped_dir
            )
        except converted_run.ConversionError:
            return None
        if step in {node["id"] for node in stored_graph["nodes"]}:
            return None
        return _missing_answer_text(step, graph_id, version)

    def _run_converted(
        self,
        task: str,
        skill: Json,
        graph: Json,
        inputs: Any,
        **chosen: Any,
    ) -> RunResult | None:
        """The run of an accepted skill on the graph path.

        It has the guards and the record of the old runner: the trust rule of
        REQ-RUN-001, the validation of the pipeline, a run log record, a result of
        the old shape. What it lacks so far: the events of single nodes (only
        run_start, run_end and the tool events), a stop in the middle of a top-level
        step, the cost of tokens and steps.

        Args:
            task: The task of the run.
            skill: The skill.
            graph: The graph of its pipeline on the old runner.
            inputs: What the run was started with.
            **chosen: Those of `pipeline.RunOptions` (others are ignored), `stored`
                = (graph ID, version, stored form), which runs that graph instead of
                the converted one and names it in the record (REQ-RUN-042, 044), and
                `unused`, why a stored graph is not used.

        Returns:
            None where the old runner runs the skill: a run that asks the user, or a
            pipeline that cannot be converted.
        """
        tools = self._admit(skill, graph, chosen)
        if chosen.get("ask") is not None and _asks_user(graph):
            return None
        started = time.monotonic()
        record = self._start_record(task, skill, inputs, chosen)
        begun = _Begun(record, skill, inputs, started)
        stored: Stored | None = chosen.get("stored")
        refused = stored and (
            _refusal(*stored, inputs) or self._missing_answer(task, stored)
        )
        if refused:
            return _refused_result(begun, refused)
        should_stop = chosen.get("should_stop")
        ended = None
        if should_stop is None or not should_stop():
            try:
                ended = self._run_graph(task, inputs, tools, record.id, chosen)
            except converted_run.ConversionError:
                return None
        return _result(begun, ended, chosen)

    def _admit(self, skill: Json, graph: Json, chosen: Json) -> dict[str, Any]:
        """The tools of the run, after the guards of the old runner."""
        by_message = chosen.get("started_by", "message") == "message"
        if by_message and reaches_internet(skill):
            raise PipelineError(
                f"'{skill.get('name')}' reaches the internet and starts only by a "
                "command, not by a chat message"
            )
        given: Mapping[str, Any] = chosen.get("tools") or {}
        all_tools: dict[str, Any] = {
            **self.runner.tools,
            **{
                k: v if isinstance(v, Tool) else Tool(v, None) for k, v in given.items()
            },
        }
        problems = validate_pipeline(
            graph,
            tools=all_tools,
            functions={**self.runner.functions, **(chosen.get("functions") or {})},
            skill=skill,
        )
        if problems:
            raise PipelineError("; ".join(problems))
        return all_tools

    def _start_record(self, task: str, skill: Json, inputs: Any, chosen: Json) -> Run:
        model: Json = skill["model"] or {}
        record = self.run_log.start(
            task,
            skill["name"],
            skill["version"],
            pipeline=skill["pipeline"],
            pipeline_version=None,
            model=model.get("name") or model.get("profile"),
            input=inputs,
        )
        if chosen.get("unused"):
            record.record.update(graph_unused=chosen["unused"])
        if chosen.get("stored"):
            graph_id, version, _ = chosen["stored"]
            record.record.update(graph=graph_id, graph_version=version)
        return record

    def _run_graph(
        self,
        task: str,
        inputs: Any,
        tools: dict[str, Any],
        run_id: str,
        chosen: Json,
    ) -> converted_run.ConvertedRun:
        stored: Stored | None = chosen.get("stored")
        return converted_run.run_converted(
            task,
            inputs,
            model=self.runner.model,
            tools=tools,
            skills_dir=self.skills.folder,
            library_dir=self.library.shipped_dir,
            sandbox=self.sandbox,
            broker_factory=self.runner.broker_factory,
            tool_calls=self.runner.tool_calls,
            door_tools=self.runner.door_tools,
            trusted_code=self.trusted_code,
            should_stop=chosen.get("should_stop"),
            run_id=run_id,
            graph=stored[2] if stored else None,
            functions=self.own_functions(chosen.get("functions")),
        )


def _asks_user(graph: Json) -> bool:
    return any(node.get("kind") == "ask_user" for node in graph["nodes"])


def _not_run(graph: Json, stored: Stored, ask: object) -> Json:
    """REQ-RUN-062: why the stored graph exists but this run takes another path."""
    reason = "ask_user" if ask is not None and _asks_user(graph) else "not_convertible"
    return {"reason": reason, "graph": stored[0], "version": stored[1]}


def _refused_result(begun: _Begun, error: str) -> RunResult:
    seconds = time.monotonic() - begun.started
    begun.record.finish("refused", {"answer": None}, seconds, error)
    cost = {"seconds": 0.0, "converted": True}
    context = {"input": begun.inputs}
    run_id = begun.record.id
    return RunResult(run_id, "refused", None, context, 0.0, error, [], [], cost)


def _outcome(
    ended: converted_run.ConvertedRun | None,
    should_stop: Callable[[], bool] | None,
) -> tuple[str, str | None, list[str]]:
    """(status, error, missing budgets) of the end of a graph run."""
    if ended is not None and ended.status == "done":
        return "done", None, []
    if ended is not None and ended.status == "budget":
        key = (ended.error or "").split(":", 1)[-1].strip()
        return "budget", f"budget exceeded: {key}", [key]
    if ended is None or (should_stop is not None and should_stop()):
        return "stopped", None, []
    return "error", ended.error, []


def _result(
    begun: _Begun,
    ended: converted_run.ConvertedRun | None,
    chosen: Json,
) -> RunResult:
    """The events, the record and the result of the end of a graph run."""
    record = begun.record
    seconds = time.monotonic() - begun.started
    status, error, missing = _outcome(ended, chosen.get("should_stop"))
    answer = None if ended is None else ended.answer
    events: list[Json] = [] if ended is None else list(ended.events)
    on_event = chosen.get("on_event")
    if on_event is not None:
        for event in _framed(begun.skill, events, status, seconds):
            on_event(dict(event, run=record.id))
    record.finish(status, {"answer": answer}, seconds, error)
    cost = {"seconds": round(seconds, SECONDS_DIGITS), "converted": True}
    context = {"input": begun.inputs}
    return RunResult(
        record.id, status, answer, context, seconds, error, events, missing, cost
    )


def _framed(skill: Json, events: list[Json], status: str, seconds: float) -> list[Json]:
    """The events of the run between its run_start and run_end."""
    start: Json = {
        "kind": "run_start",
        "plain": skill.get("description", skill["name"]),
        "payload": {
            "skill": skill["name"],
            "show": skill["status_block"],
            "nodes": [],
        },
    }
    end: Json = {
        "kind": "run_end",
        "plain": status,
        "payload": {"status": status, "seconds": round(seconds, SECONDS_DIGITS)},
    }
    return [start, *events, end]


def _missing_answer_text(step: str, graph_id: str, version: int) -> str:
    return f"the stored graph {graph_id} version {version} lacks the answer step {step}"


def _refusal(
    graph_id: str, version: int, stored_graph: Json, inputs: Any
) -> str | None:
    """REQ-RUN-045: the error of a stored graph the run check refuses.

    It names each broken rule with its parts, the graph ID and the version; None when
    the graph can run.
    """
    values: Json = inputs or {}
    given = {"input." + field for field in values}
    check = graph_rule_set.run_check(stored_graph, given)
    if check["status"] != "refused":
        return None
    broken = "; ".join(
        f"{item['rule']} ({', '.join(str(p) for p in item['parts'])})"
        for item in check["broken"]
    )
    return f"the stored graph {graph_id} version {version} cannot run: {broken}"
