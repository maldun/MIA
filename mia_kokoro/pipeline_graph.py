# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Pipeline-to-graph converter of the converted skills.

G-V2.CONVERT, task T-CV-03d, A-123 P2 and P3, D-246, D-252.

`convert(pipeline, library_nodes, budget_seconds)` turns the JSON of a pipeline of
library/pipelines into a workflow graph and returns {"graph", "inputs", "result",
"notes", "refused"}; it is pure (no store, no model, no network). `library_nodes` maps
a node ID to its JSON.

- IDs: a call is the transform `step.<id>` (toolbox ID = the library node ID), a
  variable the data node `var.<name>` (written again: `var.<name>#2`, `#3`), a pipeline
  input `input.<field>`, a literal of a wire `literal.<step id>.<parameter>` (the
  literal is `value`), the settings of a construct `settings.<step id>`.
- A wire becomes edges into the step named by `as` (the parameter); the output becomes
  an edge `as: "output"` into the variable. A reference with a field (`$raw.claims`)
  goes through the pick transform `pick.<step>.<parameter>` (code.pick_field, settings
  node {"path": ...}, writes `var.pick.<step>.<parameter>`).
- A branch, map or loop is ONE node `control.<kind>` with the settings node
  {"construct", "node"}; it reads every variable its JSON refers to (edge name =
  variable name, `input.<field>` for an input) and writes every variable assigned
  inside as a new version. It is a master node when it contains a map or a loop (stop:
  the largest loop `max` as `max_repetitions` and `max_seconds` = the skill budget),
  otherwise a transform. A map without a bound of its own is noted.
- Steps and picks are chained in the order of the pipeline (graph_order.order_steps).
  What cannot be placed (a library node that is missing, an unknown node kind, an
  unknown variable, an ID used twice) refuses the whole pipeline: graph None,
  `refused` = [{"node", "reason"}] (the skill stays on the old runner, REQ-WFM-057).
"""

import copy
from typing import Any

from .graph_order import order_steps
from .json_types import Json, is_dict, is_list
from .pipeline_graph_constants import (
    CONSTRUCTS,
    CONTROL_PREFIX,
    DESCRIPTOR_MODEL,
    DESCRIPTOR_TOOL_PREFIX,
    INPUT,
    INPUT_PREFIX,
    LITERAL_PREFIX,
    LOOPING,
    NOTE_UNBOUNDED_MAP,
    PICK,
    PICK_PREFIX,
    REASON_MISSING_NODE,
    REASON_NO_PLACE,
    REASON_NO_RESULT,
    REASON_NODE_TWICE,
    REASON_STEP_TWICE,
    REASON_TWICE,
    REASON_UNKNOWN_VARIABLE,
    SETTINGS_PREFIX,
    STEP_PREFIX,
    VARIABLE_PREFIX,
)

__all__ = ["CONSTRUCTS", "PICK", "bind_skill", "convert", "model_descriptor"]

type Reads = list[tuple[str, str | None]]


def _children(node: Json) -> list[Json]:
    found: list[Json] = []
    for key in ("body", "then", "else"):
        items = node.get(key)
        if is_list(items):
            found += [c for c in items if is_dict(c)]
    return found


def _inside(node: Json) -> list[Json]:
    """The nodes below a construct, depth first."""
    found: list[Json] = []
    for child in _children(node):
        found.append(child)
        found += _inside(child)
    return found


def _refs_in_dict(value: Json) -> list[str]:
    found: list[str] = []
    for key, item in value.items():
        if key == "ref" and isinstance(item, str):
            found.append(item)
        else:
            found += _refs(item)
    return found


def _refs(value: object) -> list[str]:
    """The references of a JSON text in order.

    They are the `$name.path` strings and the `ref` of a condition.
    """
    if isinstance(value, str):
        return [value[1:]] if value.startswith("$") else []
    if is_dict(value):
        return _refs_in_dict(value)
    if is_list(value):
        return [ref for item in value for ref in _refs(item)]
    return []


def _refusals(nodes: list[Json], library_nodes: Json) -> list[Json]:
    """The nodes of a list (and below) that cannot be placed."""
    refused: list[Json] = []
    for node in nodes:
        if "use" in node:
            if str(node["use"]).split("@")[0] not in library_nodes:
                reason = REASON_MISSING_NODE.format(use=node["use"])
                refused.append({"node": node.get("id"), "reason": reason})
        elif node.get("kind") in CONSTRUCTS:
            refused += _refusals(_children(node), library_nodes)
        else:
            reason = REASON_NO_PLACE.format(kind=node.get("kind"))
            refused.append({"node": node.get("id"), "reason": reason})
    return refused


def _head(reference: str) -> str:
    """The variable a reference starts with: `input.<field>` for an input field."""
    parts = reference.split(".")
    return ".".join(parts[:2]) if parts[0] == INPUT else parts[0]


def _result(
    graph: Json | None,
    inputs: Json,
    result: str | None,
    notes: list[str],
    refused: list[Json],
) -> Json:
    return {
        "graph": graph,
        "inputs": inputs,
        "result": result,
        "notes": notes,
        "refused": refused,
    }


class _Conversion:
    """The state of the conversion of one pipeline: the steps made so far."""

    def __init__(self, library_nodes: Json, budget_seconds: float) -> None:
        self.budget_seconds = budget_seconds
        self.refused: list[Json] = []
        self.versions: dict[str, int] = {}  # variable name -> number of writes so far
        self.inputs: dict[str, str] = {}  # field -> data node ID
        self.values: Json = {}  # data node ID -> value (literals and settings)
        self.steps: list[Json] = []
        self.notes: list[str] = []
        # (data node ID, step ID) pairs that are settings, not named inputs
        self.settings_edges: set[tuple[str, str]] = set()
        self.masters: dict[str, Json] = {}  # step ID -> stop

    def variable_node(self, name: str) -> str:
        count = self.versions[name]
        if count == 1:
            return f"{VARIABLE_PREFIX}{name}"
        return f"{VARIABLE_PREFIX}{name}#{count}"

    def write(self, name: str) -> str:
        self.versions[name] = self.versions.get(name, 0) + 1
        return self.variable_node(name)

    def source(self, name: str) -> str | None:
        """The data node ID of the variable `name` (or an input field), or None."""
        if name == INPUT:
            return None
        if name.startswith(INPUT_PREFIX):
            field = name.split(".")[1]
            self.inputs.setdefault(field, INPUT_PREFIX + field)
            return self.inputs[field]
        return self.variable_node(name) if name in self.versions else None

    def refuse(self, step_id: object, reason: str) -> None:
        self.refused.append({"node": step_id, "reason": reason})

    def _wire(self, node: Json, parameter: str, wire: object) -> tuple[str, str] | None:
        """The data node a wire reads and the name it reads it as; None if refused."""
        if not (isinstance(wire, str) and wire.startswith("$")):
            literal = f"{LITERAL_PREFIX}{node['id']}.{parameter}"
            self.values[literal] = wire
            return literal, parameter
        parts = wire[1:].split(".")
        # a field of an input is `input.<field>`: the field is the variable, the
        # rest of the path is picked
        head = ".".join(parts[:2]) if parts[0] == INPUT else parts[0]
        path = ".".join(parts[2:] if parts[0] == INPUT else parts[1:])
        found = self.source(head)
        if found is None:
            self.refuse(node["id"], REASON_UNKNOWN_VARIABLE.format(name=head))
            return None
        if not path:
            return found, parameter
        pick = f"{PICK_PREFIX}{node['id']}.{parameter}"
        settings = SETTINGS_PREFIX + pick
        self.values[settings] = {"path": path}
        out = VARIABLE_PREFIX + pick
        reads: Reads = [(found, "value"), (settings, None)]
        self.steps.append(
            {
                "id": pick,
                "toolbox_id": PICK,
                "reads": reads,
                "writes": [(out, "output")],
            }
        )
        self.settings_edges.add((settings, pick))
        return out, parameter

    def add_call(self, node: Json) -> None:
        """A step that calls a library node."""
        reads: Reads = []
        wires: Json = node.get("wire") or {}
        for parameter, wire in wires.items():
            wired = self._wire(node, parameter, wire)
            if wired is not None:
                reads.append(wired)
        writes = [(self.write(node["output"]), "output")] if node.get("output") else []
        self.steps.append(
            {
                "id": STEP_PREFIX + node["id"],
                "toolbox_id": str(node["use"]).split("@")[0],
                "reads": reads,
                "writes": writes,
            }
        )

    def add_construct(self, node: Json) -> None:
        """One node that reads what its JSON refers to and writes what it assigns."""
        step_id = STEP_PREFIX + node["id"]
        every = [node, *_inside(node)]
        assigned: list[str] = []
        for item in every:
            if item.get("output") and item["output"] not in assigned:
                assigned.append(item["output"])
        local = {i["as"] for i in every if i.get("kind") == "map" and i.get("as")}
        reads: Reads = []
        seen: set[str] = set()
        for ref in _refs(node):
            head = _head(ref)
            if head in seen:
                continue
            seen.add(head)
            found = self.source(head)
            if found is not None:
                reads.append((found, head))
            elif head not in assigned and head not in local:
                self.refuse(node["id"], REASON_UNKNOWN_VARIABLE.format(name=head))
        settings = SETTINGS_PREFIX + step_id.removeprefix(STEP_PREFIX)
        self.values[settings] = {"construct": node["kind"], "node": node}
        self.settings_edges.add((settings, step_id))
        reads.append((settings, None))
        writes = [(self.write(name), name) for name in assigned]
        self.steps.append(
            {
                "id": step_id,
                "toolbox_id": CONTROL_PREFIX + node["kind"],
                "reads": reads,
                "writes": writes,
            }
        )
        self._note_and_stop(step_id, every)

    def _note_and_stop(self, step_id: str, every: list[Json]) -> None:
        """Note the maps without a bound; a map or loop makes the node a master."""
        for item in every:
            if item.get("kind") == "map" and "max" not in item:
                self.notes.append(NOTE_UNBOUNDED_MAP.format(id=item["id"]))
        if any(item.get("kind") in LOOPING for item in every):
            stop: Json = {"max_seconds": self.budget_seconds}
            maxima = [i["max"] for i in every if i.get("kind") == "loop" and "max" in i]
            if maxima:
                stop["max_repetitions"] = max(maxima)
            self.masters[step_id] = stop

    def check_result(self, result: str | None) -> str | None:
        """The data node of the result variable; refuses it when it is never written."""
        result_node = self.source(result) if result else None
        if result and result_node is None:
            self.refuse("result", REASON_NO_RESULT.format(name=result))
        step_ids = [s["id"] for s in self.steps]
        if len(step_ids) != len(set(step_ids)):
            self.refuse("graph", REASON_STEP_TWICE)
        return result_node

    def graph(self, graph_id: str) -> tuple[Json | None, Json]:
        """The graph in the order of the steps, or None and the refusal."""
        graph = order_steps(graph_id, self.steps)
        by_id = {n["id"]: n["data"] for n in graph["nodes"]}
        step_ids = {s["id"] for s in self.steps}
        clash = [i for i in self.values if i in step_ids]
        if clash or len(by_id) != len(graph["nodes"]):
            reason = REASON_NODE_TWICE.format(ids=", ".join(clash))
            return None, {"node": "graph", "reason": reason}
        for node_id, value in self.values.items():
            by_id[node_id]["value"] = value
        for step_id, stop in self.masters.items():
            by_id[step_id]["type"] = "master"
            by_id[step_id]["stop"] = stop
        for edge in graph["edges"]:
            if (edge["from"], edge["to"]) in self.settings_edges:
                edge["data"] = {"role": "settings"}
        return graph, {}


def convert(pipeline: Json, library_nodes: Json, budget_seconds: float) -> Json:
    """Turn a pipeline of library/pipelines into a workflow graph.

    Args:
        pipeline: The JSON of the pipeline.
        library_nodes: {node ID: JSON of the library node}.
        budget_seconds: The skill budget; the `max_seconds` of a master node.

    Returns:
        {"graph", "inputs", "result", "notes", "refused"}; graph is None and
        `refused` = [{"node", "reason"}] when the pipeline cannot be placed.
    """
    nodes: list[Json] = pipeline.get("nodes") or []
    ids: list[Any] = [n.get("id") for n in nodes]
    twice = sorted({x for x in ids if ids.count(x) > 1})
    refused = _refusals(nodes, library_nodes) + [
        {"node": i, "reason": REASON_TWICE} for i in twice
    ]
    if refused:
        return _result(None, {}, None, [], refused)
    work = _Conversion(library_nodes, budget_seconds)
    for node in nodes:
        if "use" in node:
            work.add_call(node)
        else:
            work.add_construct(node)
    result = pipeline.get("result")
    result_node = work.check_result(result)
    if work.refused:
        return _result(None, {}, None, work.notes, work.refused)
    graph, refusal = work.graph(f"{pipeline['id']}@{pipeline['version']}")
    if graph is None:
        return _result(None, {}, None, work.notes, [refusal])
    return _result(graph, work.inputs, result_node, work.notes, [])


def _bind_edge(graph: Json, source: str, target: str, name: str) -> None:
    graph["edges"].append(
        {
            "id": f"{source}>{target}",
            "from": source,
            "to": target,
            "data": {"as": name},
        }
    )


def model_descriptor(setting: Json) -> Json:
    """What `descriptor.model` holds for a skill's `model` setting.

    "name" is there only where the setting names a model.
    """
    descriptor: Json = {
        "model": setting.get("profile"),
        "options": setting.get("options") or {},
    }
    if setting.get("name"):
        descriptor["name"] = setting["name"]
    return descriptor


def bind_skill(
    graph: Json, library_nodes: Json, skill: Json, changes: Json | None = None
) -> Json:
    """A new graph with the descriptors the common operations read.

    A-125 Q2, D-253. The data node `descriptor.model` ({"model": profile, "options":
    ...} of the skill's `model` setting, see `model_descriptor`; `changes["model"]`
    replacing what it gives) gets an edge {"as": "model"} into every transform
    whose library node is of kind model; `descriptor.tool.<name>` ({"tool": name,
    "settings": {}}) gets an edge {"as": "tool"} into every tool step. No descriptor
    node is added where no step needs it.

    Args:
        graph: The converted graph; it is not changed.
        library_nodes: {node ID: JSON of the library node}.
        skill: The skill (its `model` setting).
        changes: Changed settings of the skill, such as {"model": {...}}.

    Returns:
        The graph with the descriptor nodes and edges added.
    """
    bound = copy.deepcopy(graph)
    setting: Json = {
        **(skill.get("model") or {}),
        **((changes or {}).get("model") or {}),
    }
    descriptor = model_descriptor(setting)
    added: dict[str, Any] = {}
    for node in graph["nodes"]:
        library = library_nodes.get(node["data"].get("toolbox_id"))
        if not library or node["data"].get("type") == "data":
            continue
        if library.get("kind") == "model":
            added.setdefault(DESCRIPTOR_MODEL, descriptor)
            _bind_edge(bound, DESCRIPTOR_MODEL, node["id"], "model")
        elif library.get("kind") == "tool":
            name = library["body"]["tool"]
            tool_node = DESCRIPTOR_TOOL_PREFIX + name
            added.setdefault(tool_node, {"tool": name, "settings": {}})
            _bind_edge(bound, tool_node, node["id"], "tool")
    for node_id, value in added.items():
        bound["nodes"].append({"id": node_id, "data": {"type": "data", "value": value}})
    return bound
