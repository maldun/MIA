# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The run of a converted skill on the graph path, the part of the conversion that core and harness use at run time (FR-45; split from skill_converter, which keeps the skill
tables and the acceptance tools, owner 2026-12-22): the in-memory conversion and run of a skill, the acceptance records it may run on, the stages from the toolbox."""
import glob
import json
import os
import tempfile
import uuid

from . import checks, common_operations, control_flow, pipeline_graph
from .graph_run import GraphRunner, Stage
from .library import Library
from .skill_store import load_skill
from .storage import Storage
from .storage_files import FileBackend
from .toolbox import Toolbox, ToolboxError
from .workflow_library import WorkflowLibrary


class ConversionError(Exception):
    """a skill is marked converted without a passed equivalence check (REQ-WFM-057)"""


class ConvertedRun:
    """what run_converted returns: `status` of the runner, `answer` (the value of the conversion's result node), `values` (all data nodes), `named` (the refused nodes); `error` and `events` have the shape of the old
    run result (no run events yet on this path)"""
    def __init__(self, result, answer, events=None, budget_end=None):
        self.status, self.answer, self.values, self.named = result.status, answer, result.values, getattr(result, "named", None)
        self.error, self.events = (None if result.status == "done" else "the graph run ended with %s %s" % (result.status, self.named or "")), list(events or [])
        if result.status == "failed" and budget_end:       # a budget end is no failure (T-CV-06a): the status of the old runner, the key as the reason
            self.status, self.error = "budget", "budget: %s" % budget_end


def _latest_nodes(nodes_dir):
    """{node id: JSON of its highest version} of library/nodes"""
    latest = {}
    for path in sorted(glob.glob(os.path.join(nodes_dir, "*", "*.json"))):
        with open(path, encoding="utf-8") as handle:
            node = json.load(handle)
        if node["version"] > latest.get(node["id"], {"version": 0})["version"]:
            latest[node["id"]] = node
    return latest


def answer_step(name, skills_dir, library_dir):
    """the ID of the data step that holds skill `name`'s answer: the result step of its converted pipeline, which a stored graph must contain
    (REQ-RUN-064); a pipeline that cannot be converted raises ConversionError"""
    skill = load_skill(os.path.join(skills_dir, name + ".md"))
    pipeline = Library(library_dir).resolve(skill["pipeline"], "pipeline")
    found = pipeline_graph.convert({k: v for k, v in pipeline.items() if not k.startswith("_")}, _latest_nodes(os.path.join(library_dir, "nodes")),
                                   (skill.get("budget") or {}).get("seconds", 300))
    if found["graph"] is None:
        raise ConversionError("%s cannot be converted: %s" % (name, found["refused"]))
    return found["result"]


def run_converted(name, inputs, model=None, tools=None, skills_dir=None, library_dir=None, runs_dir=None, skill_changes=None, functions=None, sandbox=None, broker_factory=None, tool_calls=None, door_tools=None, should_stop=None, run_id=None, graph=None):
    """REQ-WFM-058, REQ-WFM-115 (A-125, D-253): runs skill `name` as a graph on the toolbox with the given model and tools. The pipeline is converted in memory at every call,
    bound to the skill and run by the GraphRunner; `graph` (REQ-RUN-042) is the stored graph of the skill, which then runs instead of the converted one (the conversion
    only names the data step that holds the answer, which the stored form does not say); `skill_changes` is merged into the skill first (a test plants a changed option with it). `runs_dir` stays unused:
    this path writes no run record yet. `run_id` (F-06) is the id the IF-402 door sees: the app gives the id of the run log record, so the door's events tie to it. Returns a ConvertedRun; a pipeline that cannot be converted raises ConversionError (the skill stays on the old runner)."""
    skill = load_skill(os.path.join(skills_dir, name + ".md"))
    pipeline = Library(library_dir).resolve(skill["pipeline"], "pipeline")
    nodes = _latest_nodes(os.path.join(library_dir, "nodes"))
    found = pipeline_graph.convert({k: v for k, v in pipeline.items() if not k.startswith("_")}, nodes, (skill.get("budget") or {}).get("seconds", 300))
    if found["graph"] is None:
        raise ConversionError("%s cannot be converted: %s" % (name, found["refused"]))
    if graph is None:
        graph = pipeline_graph.bind_skill(found["graph"], nodes, skill, skill_changes)
    setting = {**(skill.get("model") or {}), **((skill_changes or {}).get("model") or {})}
    # F-6: the steps inside a map or loop take the model setting of the graph that runs, as its top-level steps do over descriptor.model
    descriptor = next((n["data"].get("value") for n in graph["nodes"] if n.get("id") == "descriptor.model"), None)
    if isinstance(descriptor, dict):
        setting = {"profile": descriptor.get("model"), "options": descriptor.get("options") or {}}
    # the registries are process-wide: a run starts from what this call hands over
    common_operations.reset()
    if model is not None:
        common_operations.register_model(setting.get("profile"), model)
    # a tool is a function or a Tool(func, budget_key) as the old runner takes it; a tool of the IF-402 door (`tool_calls`, `door_tools` = {name: budget key}) has no function here
    keys = dict(door_tools or {})
    for tool_name, function in (tools or {}).items():
        if hasattr(function, "budget_key"):
            keys.setdefault(tool_name, function.budget_key)
            function = function.func
        if function is not None:
            common_operations.register_tool(tool_name, function)
    budget = {**(skill.get("budget") or {}), **((skill_changes or {}).get("budget") or {})}
    common_operations.register_run(budget=budget, tool_keys={n: k for n, k in keys.items() if k}, door=tool_calls, door_tools=door_tools, run_id=run_id or "converted-" + uuid.uuid4().hex[:8])
    # script_check is the function of the old runner (checks.make_script_check) on the router the caller hands over (T-CV-07a, D-259): no router, no script runs and the check says so;
    # `functions` binds more app-built functions (and may replace these) for this run only
    for function_name, function in {**checks.build_script_checks(sandbox, broker_factory), **(functions or {})}.items():
        common_operations.bind(function_name, function)
    with tempfile.TemporaryDirectory(prefix="converted-run-") as folder:
        box = Toolbox(WorkflowLibrary(Storage(FileBackend(folder))), lambda account: True, _NoEvents())
        box.seed_shipped(os.path.join(library_dir, "nodes"))
        box.seed_controls()
        common_operations.register_control(_node_call(box, nodes, setting), control_flow.Limits(seconds=budget.get("seconds"), steps=budget.get("steps"), should_stop=should_stop))
        stages, trust = stages_from_toolbox(graph, box)
        result = GraphRunner(trust).run(graph, stages, {"input." + field: value for field, value in (inputs or {}).items()})
    return ConvertedRun(result, result.values.get(found["result"]), common_operations.run_events(), common_operations.budget_end())


def _node_call(box, library_nodes, model_setting):
    """`call(use, args)` of the controllers (D-258): runs the library node `use` through its toolbox entry, so trust and lifecycle count, with the descriptor of the model or the tool
    that a top-level step gets from bind_skill"""
    def call(use, args):
        tid = str(use).split("@")[0]
        library = library_nodes[tid]
        inputs = dict(args)
        if library.get("kind") == "model":
            inputs["model"] = {"model": model_setting.get("profile"), "options": model_setting.get("options") or {}}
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
    """the toolbox reports changes to its events; a converted run in memory has no listener"""
    def record(self, event):
        return None


def load_checks(folder):
    """{skill: check} of the records in the folder; a missing folder, a damaged file, one without suite, run, pins and PASS counts as no record, so the skill stays on the old runner"""
    checks = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.json"))):
        try:
            with open(path, encoding="utf-8") as fp:
                check = json.load(fp)
        except (OSError, ValueError):
            continue
        if isinstance(check, dict) and check.get("verdict") == "PASS" and all(check.get(k) for k in ("suite", "run", "pins")):
            checks[os.path.splitext(os.path.basename(path))[0]] = check
    return checks


def pipeline_ref(pipeline):
    """"id@version" of a pipeline entry of the library (what a reference without a version resolves to today)"""
    return "%s@%s" % (pipeline["id"], pipeline["version"])


def bound_checks(folder, skills_dir, library_dir):
    """F-02: the records of `load_checks` that still describe what runs: skill file at the recorded version, the same pipeline reference, a reference without a version still
    resolving to what it resolved to when the record was made (`pipeline_resolved`, written by accept_conversion.py; an older record has none and is checked on the reference
    alone), and the run file of the record on disk. Anything else counts as no record, so the skill goes back to the old runner until the owner accepts it again."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # the repository, above the package
    library = Library(library_dir)
    bound = {}
    for name, check in load_checks(folder).items():
        try:
            skill = load_skill(os.path.join(skills_dir, name + ".md"))
            if check.get("skill_version") != skill["version"] or check.get("pipeline") != skill["pipeline"]:
                continue
            if check.get("pipeline_resolved") and check["pipeline_resolved"] != pipeline_ref(library.resolve(skill["pipeline"], "pipeline")):
                continue
        except Exception:                                  # a skill file or pipeline that cannot be read is no match
            continue
        if not os.path.isfile(os.path.join(root, check["run"])):         # an absolute path stays absolute
            continue
        bound[name] = check
    return bound


def stages_from_toolbox(graph, toolbox):
    """(nodes, trust) for GraphRunner.run (A-125 Q4, D-253): `nodes` = {node id: Stage(function)} for each transform or master node, built from the toolbox entry named by its
    `toolbox_id`; `trust(node id)` = the trust of that entry. The entry is looked up when the node runs, so a trust change between two runs counts."""
    entries = {n["id"]: n["data"]["toolbox_id"] for n in graph["nodes"] if n["data"].get("type") != "data"}

    def stage_of(tid):
        def call(inputs, outputs, node):
            # an entry with `stage` wants the three-argument call; one with `run` only the inputs (the code text is never read here, the entry decides)
            try:
                return toolbox.run_stage(tid, inputs, outputs, node)
            except ToolboxError as error:
                if error.code != "no_stage":
                    raise
            return toolbox.run(tid, dict(inputs), settings=node)
        return Stage(call)

    return {node_id: stage_of(tid) for node_id, tid in entries.items()}, lambda node_id: toolbox.look_up(entries[node_id])["trust"]
