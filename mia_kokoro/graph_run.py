# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Run of a workflow graph in topological order (N-2.4.1, G-V2.MODEL T-03 and T-04).

Also G-V2.CONVERT T-CV-03a. REQ-RUN-016 to 019 (order, refusals, failure) and
REQ-RUN-030 to 035 (Stage: three-argument call, per-output writes, wiring checks, start
values, order edge). The tests in tests/acceptance/test_graph_run.py fix this interface:
- GraphRunner(trust): `trust(node_id)` -> "trusted" or "untrusted" (stand-in for the
  toolbox of G-V2.TOOLBOX).
- run(graph, nodes, inputs) -> RunResult(status, named, named_status, values): `nodes`
  maps a transform or master node ID to a function of {input data node ID: value} that
  returns the value it writes; `inputs` maps data node IDs to their starting values.
  status is "done", "refused" (before any node ran: named = the node IDs, named_status =
  their status) or "failed" (named = [the failed node]); First the run check of IF-301
  v4 (graph_rule_set.run_check): when it refuses, the run is "refused" before any node
  ran and before the trust check, named = the parts of every item in the check's order,
  repeats kept, named_status = None (REQ-RUN-036 to 038, G-V4.GRAPHAPI.RULES T-03);
  `values` maps each data node ID to its value after the run.
- A function wrapped as Stage(function, prepare=None) is called as
  function(inputs, outputs, node) (A-124): inputs and outputs map the name (edge field
  `as`, else the data node ID) to the value of the data node, node is the settings
  object (the value of the input data node whose edge has `role: "settings"`, else {}).
  Start value of a data node: the run's `inputs`, else what
  `prepare(inputs, outputs, node)` returned under "inputs" or "outputs", else the
  `value` of the graph node, else None. An input edge with `role: "order"` orders the
  nodes (the writer of its data node runs first) but is not an input: no name, no value,
  for a Stage and a plain callable alike (REQ-RUN-035). A result
  {"outputs": {name: value}} (no other key) writes each output by name, any other result
  goes to every output node.
"""

from collections.abc import Callable, Mapping
from typing import Any, NamedTuple

from . import graph_rule_set
from .graph_rule_set import order_of
from .json_types import Json, is_dict

Connection = tuple[Any, Any, Json]


class RunResult(NamedTuple):
    """The end of a run: its status, the nodes it names, their status, the values."""

    status: str
    named: list[Any]
    named_status: Any
    values: dict[str, Any]


class Stage:
    """Marks a function that wants function(inputs, outputs, node) as its call.

    The other form is function({input data node id: value}) (A-124, REQ-RUN-030).
    `prepare(inputs, outputs, node)` may give default inputs and start values of outputs
    (REQ-RUN-034).
    """

    def __init__(
        self,
        function: Callable[[Json, Json, Any], Any],
        prepare: Callable[[Json, Json, Any], Any] | None = None,
    ) -> None:
        """Wrap the function; `prepare` is called once before it."""
        self.function, self.prepare = function, prepare


def _into(loaded: Any, node_id: str) -> list[Connection]:
    """(from, to, data) of the connections into a step, in their stored order."""
    found = sorted(loaded.in_edges(node_id, data=True), key=lambda e: e[2]["position"])
    return [(a, b, d["data"]) for a, b, d in found]


def _out_of(loaded: Any, node_id: str) -> list[Connection]:
    """(from, to, data) of the connections out of a step, in their stored order."""
    found = sorted(loaded.out_edges(node_id, data=True), key=lambda e: e[2]["position"])
    return [(a, b, d["data"]) for a, b, d in found]


def _given(
    loaded: Any, nodes: Mapping[str, Any], inputs: Mapping[str, Any]
) -> set[str]:
    """The data steps the run check counts as given.

    The run's inputs, and every data step read by a Stage with a prepare function, which
    may give that input a default the graph does not show (REQ-RUN-039, D-418 (1)). A
    malformed connection is not in the loaded graph; the run check refuses it.
    """
    preparing = [
        i
        for i, f in nodes.items()
        if isinstance(f, Stage) and f.prepare and i in loaded
    ]
    return set(inputs) | {start for i in preparing for start, _, _ in _into(loaded, i)}


def _data_values(kinds: Mapping[str, Any], values: Mapping[str, Any]) -> dict[str, Any]:
    return {i: v for i, v in values.items() if kinds.get(i) == "data"}


def _is_settings(data: Json) -> bool:
    return data.get("role") == "settings"


def _is_order(data: Json) -> bool:
    return data.get("role") == "order"


def _name(data: Json, data_id: str) -> str:
    return data.get("as", data_id)


def _bad_wiring(loaded: Any, node_id: str) -> bool:
    """REQ-RUN-033: wiring of a Stage that cannot be called by name.

    More than one settings edge into the transform, or two output edges with the same
    name.
    """
    settings = [d for _, _, d in _into(loaded, node_id) if _is_settings(d)]
    names = [_name(d, end) for _, end, d in _out_of(loaded, node_id)]
    return len(settings) > 1 or len(names) != len(set(names))


def _start(values: Mapping[str, Any], defaults: Mapping[str, Any], data_id: str) -> Any:
    """The start value of a data node: the run beats prepare beats the graph.

    REQ-RUN-034; key presence counts, so a given None stays None.
    """
    return values[data_id] if data_id in values else defaults.get(data_id)


def _fill(
    target: Json,
    pairs: list[tuple[str, str]],
    given: Mapping[str, Any] | None,
    values: Mapping[str, Any],
) -> None:
    """Take from `given` the value of each name whose data node the run did not give."""
    given = given or {}
    for name, data_id in pairs:
        if data_id not in values and name in given:
            target[name] = given[name]


def _run_stage(
    stage: Stage,
    loaded: Any,
    node_id: str,
    values: Mapping[str, Any],
    defaults: Mapping[str, Any],
) -> dict[str, Any]:
    """Build inputs, outputs and settings, call prepare once, call the function.

    Returns {output data node id: value} to write.
    """
    into = _into(loaded, node_id)
    reads = [
        (_name(d, start), start)
        for start, _, d in into
        if not _is_settings(d) and not _is_order(d)
    ]
    writes = [(_name(d, end), end) for _, end, d in _out_of(loaded, node_id)]
    settings = next((start for start, _, d in into if _is_settings(d)), None)
    inputs = {name: _start(values, defaults, d) for name, d in reads}
    outputs = {name: _start(values, defaults, d) for name, d in writes}
    setting: Any = _start(values, defaults, settings) if settings else None
    node: Json = {} if setting is None else setting
    if stage.prepare:
        prepared: Json = stage.prepare(dict(inputs), dict(outputs), node) or {}
        _fill(inputs, reads, prepared.get("inputs"), values)
        _fill(outputs, writes, prepared.get("outputs"), values)
    result = stage.function(inputs, outputs, node)
    if is_dict(result) and set(result) == {"outputs"}:
        by_name = dict(writes)
        # an unknown name raises, so the run fails this node (REQ-RUN-019)
        return {by_name[name]: value for name, value in result["outputs"].items()}
    return {d: result for _, d in writes}


def _call_node(
    function: Any,
    loaded: Any,
    node_id: str,
    values: Mapping[str, Any],
    defaults: Mapping[str, Any],
) -> dict[str, Any]:
    """Call one step: a Stage by name, a plain function with its input values."""
    if isinstance(function, Stage):
        return _run_stage(function, loaded, node_id, values, defaults)
    # an order edge only orders (REQ-RUN-035): it is no input of a plain callable either
    reads = [start for start, _, data in _into(loaded, node_id) if not _is_order(data)]
    result = function({d: values[d] for d in reads if d in values})
    return {end: result for _, end, _ in _out_of(loaded, node_id)}


class GraphRunner:
    """Runs a stored workflow graph with functions for its steps."""

    def __init__(self, trust: Callable[[str], str]) -> None:
        """Set the trust check: `trust(node_id)` gives "trusted" or another status."""
        self.trust = trust

    def _untrusted(self, kinds: Mapping[str, Any]) -> dict[str, str]:
        """The status of every transform and master node that is not trusted.

        REQ-RUN-017: check every one before the first runs. Any status except "trusted"
        counts as untrusted, so an unknown status never lets a node run.
        """
        statuses = {i: self.trust(i) for i, k in kinds.items() if k != "data"}
        return {i: s for i, s in statuses.items() if s != "trusted"}

    def _refusal(
        self,
        loaded: Any,
        kinds: Mapping[str, Any],
        order: list[str],
        nodes: Mapping[str, Any],
        shown: dict[str, Any],
    ) -> RunResult | None:
        """The refusal by trust or by the wiring of a Stage, or None."""
        untrusted = self._untrusted(kinds)
        if untrusted:
            named = [i for i in order if i in untrusted]
            return RunResult("refused", named, untrusted[named[0]], shown)
        bad = [
            i
            for i in order
            if isinstance(nodes.get(i), Stage) and _bad_wiring(loaded, i)
        ]
        return RunResult("refused", bad, None, shown) if bad else None

    def run(
        self, graph: Any, nodes: Mapping[str, Any], inputs: Mapping[str, Any]
    ) -> RunResult:
        """Run the graph; see the module text for the result."""
        # REQ-RUN-041: types, roles and names come from the loaded graph (IF-301 v5),
        # the one the order and the rules read
        loaded = graph_rule_set.load(graph)
        kinds = {i: data["data"].get("type") for i, data in loaded.nodes(data=True)}
        shown = _data_values(kinds, dict(inputs))
        # REQ-RUN-036, 037: the run check comes first, so a graph that breaks a rule or
        # lacks an input is refused whatever its trust (REQ-RUN-038)
        check = graph_rule_set.run_check(graph, _given(loaded, nodes, inputs))
        if check["status"] == "refused":
            named = [part for item in check["broken"] for part in item["parts"]]
            return RunResult("refused", named, None, shown)
        order = order_of(graph)
        refused = self._refusal(loaded, kinds, order, nodes, shown)
        if refused:
            return refused
        defaults = {
            i: data["data"].get("value")
            for i, data in loaded.nodes(data=True)
            if kinds[i] == "data"
        }
        values = dict(inputs)
        # REQ-RUN-040: one step after the other; the next starts only when the one
        # before has returned. A master node runs once, like a transform; its stop
        # criterion is stored and unused until debates (FR-39).
        for node_id in (i for i in order if kinds[i] != "data"):
            try:
                written = _call_node(nodes[node_id], loaded, node_id, values, defaults)
            except Exception:
                return RunResult("failed", [node_id], None, _data_values(kinds, values))
            values.update(written)
        return RunResult("done", [], None, _data_values(kinds, values))
