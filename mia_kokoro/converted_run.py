# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The run of a converted skill on the graph path.

It is the part of the conversion that core and harness use at run time (FR-45; split
from skill_converter, which keeps the skill tables and the acceptance tools, owner
2026-12-22): the in-memory conversion and run of a skill, the acceptance records it may
run on, the stages from the toolbox.
"""

import glob
import json
import os
import tempfile
import uuid
from collections.abc import Callable, Mapping
from contextlib import AbstractContextManager
from typing import Any, NamedTuple, TypedDict, Unpack

from . import checks, common_operations, control_flow, pipeline_graph
from .converted_run_constants import (
    CONVERT_POSITIONAL,
    DEFAULT_BUDGET_SECONDS,
    RUN_ID_HEX_CHARS,
)
from .graph_run import GraphRunner, RunResult, Stage
from .json_types import Json, is_dict
from .keywords import add_positional, check_keywords
from .library import Library
from .skill_store import load_skill
from .storage import Storage
from .storage_files import FileBackend
from .toolbox import Toolbox, ToolboxError
from .workflow_library import WorkflowLibrary


class ConversionError(Exception):
    """A skill is marked converted without a passed equivalence check (REQ-WFM-057)."""


class ConvertedRun:
    """What run_converted returns.

    `status` of the runner, `answer` (the value of the conversion's result node),
    `values` (all data nodes), `named` (the refused nodes); `error` and `events` have
    the shape of the old run result (no run events yet on this path).
    """

    def __init__(
        self,
        result: RunResult,
        answer: Any,
        events: list[Json] | None = None,
        budget_end: str | None = None,
    ) -> None:
        """Take the result of the graph runner and what the run collected."""
        self.status, self.answer = result.status, answer
        self.values, self.named = result.values, getattr(result, "named", None)
        self.error: str | None = None
        if result.status != "done":
            self.error = f"the graph run ended with {result.status} {self.named or ''}"
        self.events: list[Json] = list(events or [])
        # a budget end is no failure (T-CV-06a): the status of the old runner, the
        # key as the reason
        if result.status == "failed" and budget_end:
            self.status, self.error = "budget", f"budget: {budget_end}"


class ConvertOptions(TypedDict, total=False):
    """What `run_converted` takes besides the skill's name and its inputs.

    `graph` (REQ-RUN-042) is the stored graph of the skill, which then runs instead of
    the converted one (the conversion only names the data step that holds the answer,
    which the stored form does not say); `skill_changes` is merged into the skill
    first (a test plants a changed option with it). `runs_dir` stays unused: this path
    writes no run record yet. `run_id` (F-06) is the id the IF-402 door sees: the app
    gives the id of the run log record, so the door's events tie to it. `trusted_code`
    False (the agent's setting, REQ-KOK-045) refuses every trusted transform.
    `functions` are those the run has besides the core's common ones: the app-built
    ones and those of the agent, so that a graph calls what the old runner calls.
    """

    model: Any
    tools: Mapping[str, Any] | None
    skills_dir: str | None
    library_dir: str | None
    runs_dir: str | None
    skill_changes: Json | None
    functions: Mapping[str, Callable[..., Any]] | None
    sandbox: Any
    broker_factory: Callable[[], AbstractContextManager[object]] | None
    tool_calls: Any
    door_tools: Mapping[str, Any] | None
    should_stop: Callable[[], bool] | None
    run_id: str | None
    graph: Json | None
    trusted_code: bool


class _Prepared(NamedTuple):
    """The graph to run with what its run needs."""

    graph: Json
    nodes: Json
    setting: Json
    budget: Json
    library_dir: str


def _folder(path: str | None) -> str:
    if path is None:
        raise TypeError("expected str, bytes or os.PathLike object, not NoneType")
    return path


def _latest_nodes(nodes_dir: str) -> Json:
    """{node id: JSON of its highest version} of library/nodes."""
    latest: Json = {}
    for path in sorted(glob.glob(os.path.join(nodes_dir, "*", "*.json"))):
        with open(path, encoding="utf-8") as handle:
            node = json.load(handle)
        if node["version"] > latest.get(node["id"], {"version": 0})["version"]:
            latest[node["id"]] = node
    return latest


def _convert(
    name: str, skills_dir: str | None, library_dir: str | None
) -> tuple[Json, Json, Json]:
    """(skill, library nodes, conversion) of skill `name`.

    Raises:
        ConversionError: If the pipeline cannot be converted.
    """
    skill = load_skill(os.path.join(_folder(skills_dir), name + ".md"))
    pipeline = Library(_folder(library_dir)).resolve(skill["pipeline"], "pipeline")
    nodes = _latest_nodes(os.path.join(_folder(library_dir), "nodes"))
    budget: Json = skill.get("budget") or {}
    found = pipeline_graph.convert(
        {k: v for k, v in pipeline.items() if not k.startswith("_")},
        nodes,
        budget.get("seconds", DEFAULT_BUDGET_SECONDS),
    )
    if found["graph"] is None:
        raise ConversionError(f"{name} cannot be converted: {found['refused']}")
    return skill, nodes, found


def answer_step(name: str, skills_dir: str, library_dir: str) -> str:
    """The ID of the data step that holds skill `name`'s answer.

    It is the result step of its converted pipeline, which a stored graph must contain
    (REQ-RUN-064).

    Raises:
        ConversionError: If the pipeline cannot be converted.
    """
    return _convert(name, skills_dir, library_dir)[2]["result"]


def run_converted(
    name: str, inputs: Any, *positional: Any, **chosen: Unpack[ConvertOptions]
) -> ConvertedRun:
    """Run skill `name` as a graph on the toolbox with the given model and tools.

    REQ-WFM-058, REQ-WFM-115 (A-125, D-253). The pipeline is converted in memory at
    every call, bound to the skill and run by the GraphRunner.

    Args:
        name: The skill.
        inputs: What the run is started with.
        *positional: Options in the order of CONVERT_POSITIONAL.
        **chosen: See `ConvertOptions`.

    Raises:
        ConversionError: If the pipeline cannot be converted (the skill stays on the
            old runner).
    """
    given = ConvertOptions(
        **add_positional("run_converted", CONVERT_POSITIONAL, positional, chosen)
    )
    check_keywords("run_converted", given, ConvertOptions.__optional_keys__)
    library_dir = given.get("library_dir")
    skill, nodes, found = _convert(name, given.get("skills_dir"), library_dir)
    changes: Json = given.get("skill_changes") or {}
    graph = given.get("graph")
    if graph is None:
        graph = pipeline_graph.bind_skill(
            found["graph"], nodes, skill, given.get("skill_changes")
        )
    setting = _model_setting(skill, changes, graph)
    budget: Json = {**(skill.get("budget") or {}), **(changes.get("budget") or {})}
    _register(setting, budget, given)
    prepared = _Prepared(graph, nodes, setting, budget, _folder(library_dir))
    result = _run_graph(prepared, inputs, given)
    return ConvertedRun(
        result,
        result.values.get(found["result"]),
        common_operations.run_events(),
        common_operations.budget_end(),
    )


def _profile(setting: Json) -> Any:
    return setting.get("profile")


def _model_setting(skill: Json, changes: Json, graph: Json) -> Json:
    """The model setting of the run.

    F-6: the steps inside a map or loop take the model setting of the graph that runs,
    as its top-level steps do over descriptor.model.
    """
    descriptor = next(
        (
            n["data"].get("value")
            for n in graph["nodes"]
            if n.get("id") == "descriptor.model"
        ),
        None,
    )
    if is_dict(descriptor):
        found: Json = {
            "profile": descriptor.get("model"),
            "options": descriptor.get("options") or {},
        }
        if descriptor.get("name"):
            found["name"] = descriptor["name"]
        return found
    return {**(skill.get("model") or {}), **(changes.get("model") or {})}


def _register_tools(chosen: ConvertOptions) -> Json:
    """Register the tools of the run; returns {tool name: budget key}.

    A tool is a function or a Tool(func, budget_key) as the old runner takes it; a
    tool of the IF-402 door (`tool_calls`, `door_tools` = {name: budget key}) has no
    function here.
    """
    keys: Json = dict(chosen.get("door_tools") or {})
    for tool_name, given in (chosen.get("tools") or {}).items():
        function = given
        if hasattr(given, "budget_key"):
            keys.setdefault(tool_name, given.budget_key)
            function = given.func
        if function is not None:
            common_operations.register_tool(tool_name, function)
    return keys


def _register(setting: Json, budget: Json, chosen: ConvertOptions) -> None:
    """Set up the registries the common operations read."""
    # the registries are process-wide: a run starts from what this call hands over
    common_operations.reset()
    model = chosen.get("model")
    if model is not None:
        common_operations.register_model(_profile(setting), model)
    keys = _register_tools(chosen)
    run_id = chosen.get("run_id")
    common_operations.register_run(
        budget=budget,
        tool_keys={n: k for n, k in keys.items() if k},
        door=chosen.get("tool_calls"),
        door_tools=chosen.get("door_tools"),
        run_id=run_id or "converted-" + uuid.uuid4().hex[:RUN_ID_HEX_CHARS],
    )
    # script_check is the function of the old runner (checks.make_script_check) on the
    # router the caller hands over (T-CV-07a, D-259): no router, no script runs and
    # the check says so; `functions` binds more app-built functions (and may replace
    # these) for this run only; any other is a function of the agent, for this run too
    functions: dict[str, Callable[..., Any]] = {
        **checks.build_script_checks(
            chosen.get("sandbox"), chosen.get("broker_factory")
        ),
        **(chosen.get("functions") or {}),
    }
    for function_name, function in functions.items():
        common_operations.register_function(function_name, function)


def _run_graph(prepared: _Prepared, inputs: Any, chosen: ConvertOptions) -> RunResult:
    """Run the graph on a toolbox of its own, in a temporary folder."""
    graph, nodes, setting, budget, library_dir = prepared
    with tempfile.TemporaryDirectory(prefix="converted-run-") as folder:
        box = Toolbox(
            WorkflowLibrary(Storage(FileBackend(folder))),
            lambda account: True,
            _NoEvents(),
            trusted_code=chosen.get("trusted_code", True),
        )
        box.seed_shipped(os.path.join(library_dir, "nodes"))
        box.seed_controls()
        limits = control_flow.Limits(
            seconds=budget.get("seconds"),
            steps=budget.get("steps"),
            should_stop=chosen.get("should_stop"),
        )
        common_operations.register_control(_node_call(box, nodes, setting), limits)
        stages, trust = stages_from_toolbox(graph, box)
        values: Json = inputs or {}
        given = {"input." + field: value for field, value in values.items()}
        return GraphRunner(trust).run(graph, stages, given)


def _node_call(
    box: Toolbox, library_nodes: Json, model_setting: Json
) -> Callable[[object, Json], Any]:
    """`call(use, args)` of the controllers (D-258).

    It runs the library node `use` through its toolbox entry, so trust and lifecycle
    count, with the descriptor of the model or the tool that a top-level step gets
    from bind_skill.
    """

    def call(use: object, args: Json) -> Any:
        tid = str(use).split("@")[0]
        library = library_nodes[tid]
        inputs = dict(args)
        if library.get("kind") == "model":
            inputs["model"] = pipeline_graph.model_descriptor(model_setting)
        elif library.get("kind") == "tool":
            inputs["tool"] = {"tool": library["body"]["tool"], "settings": {}}
        try:
            return box.run_stage(tid, inputs, {}, {})
        except ToolboxError as error:
            if error.code != "no_stage":
                raise
        return box.run(tid, inputs)

    return call


class _NoEvents:
    """The events of a converted run in memory: the toolbox reports, nobody listens."""

    def record(self, event: object) -> None:
        return None


def load_checks(folder: str) -> Json:
    """{skill: check} of the records in the folder.

    A missing folder, a damaged file, one without suite, run, pins and PASS counts as
    no record, so the skill stays on the old runner.
    """
    records: Json = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.json"))):
        try:
            with open(path, encoding="utf-8") as fp:
                check = json.load(fp)
        except (OSError, ValueError):
            continue
        if _is_passed(check):
            records[os.path.splitext(os.path.basename(path))[0]] = check
    return records


def _is_passed(check: object) -> bool:
    return (
        is_dict(check)
        and check.get("verdict") == "PASS"
        and all(check.get(k) for k in ("suite", "run", "pins"))
    )


def pipeline_ref(pipeline: Json) -> str:
    """The "id@version" of a pipeline entry of the library.

    It is what a reference without a version resolves to today.
    """
    return f"{pipeline['id']}@{pipeline['version']}"


def bound_checks(
    folder: str, skills_dir: str, library_dir: str, root: str | None = None
) -> Json:
    """F-02: the records of `load_checks` that still describe what runs.

    Skill file at the recorded version, the same pipeline reference, a reference
    without a version still resolving to what it resolved to when the record was made
    (`pipeline_resolved`, written by accept_conversion.py; an older record has none and
    is checked on the reference alone), and the run file of the record on disk.
    Anything else counts as no record, so the skill goes back to the old runner until
    the owner accepts it again. `root` is the folder a relative run file is below
    (None = the working folder).
    """
    root = root or os.getcwd()
    library = Library(library_dir)
    bound: Json = {}
    for name, check in load_checks(folder).items():
        skill_path = os.path.join(skills_dir, name + ".md")
        if not _fits_skill(check, skill_path, library):
            continue
        # an absolute path stays absolute
        if os.path.isfile(os.path.join(root, check["run"])):
            bound[name] = check
    return bound


def _fits_skill(check: Json, skill_path: str, library: Library) -> bool:
    try:
        skill = load_skill(skill_path)
        if (
            check.get("skill_version") != skill["version"]
            or check.get("pipeline") != skill["pipeline"]
        ):
            return False
        resolved = check.get("pipeline_resolved")
        return not resolved or resolved == pipeline_ref(
            library.resolve(skill["pipeline"], "pipeline")
        )
    except Exception:  # a skill file or pipeline that cannot be read is no match
        return False


def stages_from_toolbox(
    graph: Json, toolbox: Toolbox
) -> tuple[dict[str, Stage], Callable[[str], str]]:
    """(nodes, trust) for GraphRunner.run (A-125 Q4, D-253).

    `nodes` = {node id: Stage(function)} for each transform or master node, built from
    the toolbox entry named by its `toolbox_id`; `trust(node id)` = the trust of that
    entry. The entry is looked up when the node runs, so a trust change between two
    runs counts.
    """
    entries: dict[str, str] = {
        n["id"]: n["data"]["toolbox_id"]
        for n in graph["nodes"]
        if n["data"].get("type") != "data"
    }

    def stage_of(tid: str) -> Stage:
        def call(inputs: Json, outputs: Json, node: Any) -> Any:
            # an entry with `stage` wants the three-argument call; one with `run` only
            # the inputs (the code text is never read here, the entry decides)
            try:
                return toolbox.run_stage(tid, inputs, outputs, node)
            except ToolboxError as error:
                if error.code != "no_stage":
                    raise
            return toolbox.run(tid, dict(inputs), settings=node)

        return Stage(call)

    def trust(node_id: str) -> str:
        return toolbox.look_up(entries[node_id])["trust"]

    return {node_id: stage_of(tid) for node_id, tid in entries.items()}, trust
