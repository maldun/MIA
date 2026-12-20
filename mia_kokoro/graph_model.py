# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Graph model of a workflow graph (N-2.3, G-V2.MODEL T-01): the stored graph.

It is checked with the rule set of its kind (G-V4.GRAPHAPI.RULES T-02).

- GraphModel(tables): `tables` has put(table, id, doc) -> version,
  get(table, id, version=None), versions(table, id).
- save_graph(graph) -> SaveResult(saved, version, named, rule, detail, rules): checks
  the kind, then the rule report of IF-301 v4 for the graph's kind (graph_rule_set,
  REQ-WFM-162), then the record checks; a refusal for broken rules carries the report in
  `rules` and names the parts of every item in `named`, in order, repeats kept
  (REQ-WFM-150, REQ-WFM-163).
- check_graph(graph) -> the same parts as a flat list (REQ-WFM-164).
- read_graph(graph_id, version=None) -> the stored graph dict; also of a kind the
  program does not know, its members from the known tables (REQ-WFM-172).
- topological_order(graph_id) -> the node IDs of a stored graph in an order in which
  every edge points forward.

Node fields are the proposal of goal.md: data nodes `value`, `parameters`; transform and
master `toolbox_id`; master `stop` ({"max_repetitions": n} and/or {"max_seconds": s},
the names of IF-301 v2).
"""

from collections.abc import Iterable, Sequence
from typing import Any, NamedTuple

from . import graph_rule_set, graph_tables
from .graph_constants import CONTEXT_HEADER, HEADER, MEMBER_TABLES, TABLE
from .json_types import Json

try:
    # inside the package MIA (the storage is not moved yet)
    from ..storage import StorageError
except ImportError:  # the flat layout: the repository on sys.path
    from storage import StorageError

__all__ = [
    "CONTEXT_HEADER",
    "HEADER",
    "MEMBER_TABLES",
    "TABLE",
    "GraphModel",
    "SaveResult",
    "StorageError",
    "check_graph",
    "live_store",
    "order_of",
]


class SaveResult(NamedTuple):
    """The result of save_graph.

    `rule` and `detail` are those of a StorageError("invalid") of the record checks (as
    StoreResult of skill_record.py); None for a refusal of the graph rules. `rules` is
    the rule report of a refusal for broken rules (ASM-8, REQ-WFM-163), None otherwise.
    """

    saved: bool
    version: int | None
    named: list[Any]
    rule: str | None = None
    detail: Any = None
    rules: list[Json] | None = None


def _kind(graph: Json) -> str | None:
    """The kind of a graph: `workflow` when it has none (REQ-WFM-153).

    None when it is not one of the two kinds (REQ-WFM-154).
    """
    kind = graph.get("kind", "workflow")
    return kind if isinstance(kind, str) and kind in MEMBER_TABLES else None


def _member_tables(kind: str) -> tuple[tuple[str, ...], ...]:
    """(node tables, edge tables) a header of `kind` pins its members in.

    Its own pair, or for a kind the program does not know every known pair, since a
    newer program may keep such a graph's members in either (REQ-WFM-172, round 05
    finding 7).
    """
    if kind in MEMBER_TABLES:
        return tuple((table,) for table in MEMBER_TABLES[kind])
    return tuple(tuple(pair[i] for pair in MEMBER_TABLES.values()) for i in (0, 1))


def _parts(report: Iterable[Json]) -> list[Any]:
    """The parts of every item of a rule report, in order, repeats kept.

    Requirements: REQ-WFM-150, REQ-WFM-164.
    """
    return [part for item in report for part in item["parts"]]


def _header(graph: Json, kind: str | None) -> Json:
    """The header fields of the graph as its kind stores them.

    The three of every graph, then those of a context graph it has.
    """
    optional = CONTEXT_HEADER if kind == "context" else ()
    return {
        **{key: graph[key] for key in HEADER},
        **{key: graph[key] for key in optional if key in graph},
    }


def check_graph(graph: Any) -> list[Any]:
    """The parts of every broken rule of the graph's rule report (REQ-WFM-164).

    [] when the graph keeps every rule. Kept for its callers: the rules themselves are
    in graph_rule_set (FR-63).
    """
    return _parts(graph_rule_set.rule_report(graph))


def live_store(backend: Any, author: str = "mia") -> "GraphModel":
    """The GraphModel on the live graph backend.

    The one function web_app.py calls for its Core's `graph_store=` (REQ-RUN-065,
    TR-MIGRATION-008); nothing is opened here, so a store that is down at the start does
    not stop it (REQ-API-050).
    """
    try:
        from ..storage import Storage
    except ImportError:
        from storage import Storage
    return GraphModel(Storage(backend), author)


# REQ-RUN-047 (A-190): the order lives in the rule set, so the graph run imports nothing
# of MIA but it; the same function for the callers here
order_of = graph_rule_set.order_of


def _local(record_id: str) -> str:
    """The local ID of a scoped record ID (REQ-WFM-144)."""
    parts = graph_tables.split_scoped(record_id)
    if parts is None:
        raise TypeError(f"not a scoped record ID: {record_id!r}")
    return parts[1]


class GraphModel:
    """The stored graphs on the tables of IF-102.

    `tables` is the real Storage layer (IF-102, tables graph_nodes, graph_edges and
    graphs of IF-301 v2) or the minimal fake of the red tests (TR-MODEL-001). On the
    Storage layer a graph is node records, edge records and a header that pins the
    version of each member; the caller gives the `author` of a write.
    """

    def __init__(self, tables: Any, author: str | None = None) -> None:
        """Keep the tables and the author of the writes."""
        self.tables = tables
        self.author = author
        self.real = hasattr(tables, "ids")

    def save_graph(self, graph: Json) -> SaveResult:
        """Check the graph and store it; the result says what was done or refused."""
        kind = _kind(graph)
        if kind is None:
            return SaveResult(False, None, [], "schema_break", "kind")
        rules = graph_rule_set.rule_report(graph)
        if rules:
            return SaveResult(False, None, _parts(rules), None, None, rules)
        if not self.real:
            return SaveResult(True, self.tables.put(TABLE, graph["id"], graph), [])
        return self._save_records(graph, kind)

    def _save_records(self, graph: Json, kind: str) -> SaveResult:
        """Store a graph of rules kept as records on the Storage layer."""
        nodes, edges = self._scoped(graph)
        refused = self._first_refusal(graph, kind, nodes, edges)
        if refused:
            return refused
        try:
            return self._write(graph, kind, nodes, edges)
        except StorageError as refusal:
            # a record the Storage layer refuses after all is a refused result; other
            # errors raise
            if refusal.code != "invalid":
                raise
            return SaveResult(False, None, [], refusal.rule, refusal.detail)

    def record_refusal(self, graph: Json) -> Json | None:
        """{"rule", "detail"} of the first record the Storage layer would refuse.

        When the graph is saved; or None; nothing is written. A graph of a kind without
        member tables gets None: its rules are all there is to check (TD-120's target,
        D-656: route 8 names it; REQ-WFM-171).
        """
        kind = _kind(graph)
        if kind is None or not self.real:
            return None
        refused = self._first_refusal(graph, kind, *self._scoped(graph))
        return {"rule": refused.rule, "detail": refused.detail} if refused else None

    @staticmethod
    def _scoped(graph: Json) -> tuple[list[Json], list[Json]]:
        """The record form of the steps and connections.

        Every ID, and the ends of a connection, as `<graph id>/<local id>`
        (REQ-WFM-144, REQ-GTB-029).
        """

        def scoped(local: str) -> str:
            return graph_tables.scoped(graph["id"], local)

        nodes = [{**n, "id": scoped(n["id"])} for n in graph["nodes"]]
        edges = [
            {
                **e,
                "id": scoped(e["id"]),
                "from": scoped(e["from"]),
                "to": scoped(e["to"]),
            }
            for e in graph["edges"]
        ]
        return nodes, edges

    def _first_refusal(
        self, graph: Json, kind: str, nodes: list[Json], edges: list[Json]
    ) -> SaveResult | None:
        """The refused result for the first record the Storage layer would refuse.

        Or None, found before anything is written (REQ-WFM-146, REQ-WFM-150). The header
        is tried with every member at version 1: that catches a graph ID with a slash
        through its steps (REQ-WFM-160).
        """
        node_table, edge_table = MEMBER_TABLES[kind]
        stored = {
            ("context_nodes" if kind == "context" else "nodes"): {
                n["id"]: [1] for n in nodes
            }
        }
        # each context step against the categories of its own graph's header
        # (REQ-WFM-171); the workflow types are fixed
        categories = graph_tables.category_schemas(graph) if kind == "context" else None
        checks = [(node_table, n, None) for n in nodes]
        checks += [(edge_table, e, stored) for e in edges]
        trial = {
            "kind": kind,
            "nodes": [{"id": n["id"], "version": 1} for n in nodes],
            "edges": [{"id": e["id"], "version": 1} for e in edges],
            **_header(graph, kind),
        }
        checks.append(("graphs", {"id": graph["id"], "data": trial}, None))
        for table, record, known in checks:
            broken = graph_tables.check_record(
                table,
                record,
                categories=categories,
                record_id=record["id"],
                stored=known,
            )
            if broken:
                return SaveResult(False, None, [], broken["rule"], broken["detail"])
        return None

    def _pin(self, table: str, record: Json) -> Json:
        """The pin of a member: its newest version, written first if different."""
        latest = self._latest(table, record["id"])
        if latest is not None and latest["doc"] == record:
            return {"id": record["id"], "version": latest["version"]}
        stored = self.tables.put(table, record["id"], record, self.author)
        return {"id": record["id"], "version": stored["version"]}

    def _write(
        self, graph: Json, kind: str, nodes: list[Json], edges: list[Json]
    ) -> SaveResult:
        """Members first, each only when it differs from its newest (REQ-WFM-148).

        The header last (REQ-WFM-147); an unchanged graph writes nothing (REQ-WFM-149).
        Repeating an interrupted save finds the members already written and adds the
        one header version (REQ-WFM-151).
        """
        pins: dict[str, list[Json]] = {}
        for key, table, records in zip(
            ("nodes", "edges"), MEMBER_TABLES[kind], (nodes, edges), strict=True
        ):
            pins[key] = [self._pin(table, record) for record in records]
        data = {"kind": kind, **pins, **_header(graph, kind)}
        head = self._latest("graphs", graph["id"])
        if head is not None and head["doc"]["data"] == data:
            return SaveResult(True, head["version"], [])
        header = {"id": graph["id"], "data": data}
        stored = self.tables.put("graphs", graph["id"], header, self.author)
        return SaveResult(True, stored["version"], [])

    def _latest(self, table: str, record_id: str) -> Any:
        """The newest version of a record, or None when it is not stored."""
        try:
            return self.tables.get(table, record_id)
        except StorageError as err:
            if err.code == "not_found":
                return None
            raise

    def _member(self, tables: Sequence[str], pin: Json) -> Json:
        """A pinned member with the graph ID taken off its ID and its ends."""
        doc = self._pinned(tables, pin)
        ends = {end: _local(doc[end]) for end in ("from", "to") if end in doc}
        return {**doc, "id": _local(doc["id"]), **ends}

    def read_graph(self, graph_id: str, version: int | None = None) -> Json:
        """The stored graph: its header of that version and the members it pinned."""
        if not self.real:
            return self.tables.get(TABLE, graph_id, version)
        # the members exactly as the header of that version pinned them (REQ-WFM-159),
        # with the graph ID taken off every ID and end (REQ-WFM-144)
        header = self.tables.get("graphs", graph_id, version)["doc"]
        data = header["data"]
        node_tables, edge_tables = _member_tables(data["kind"])
        # a workflow graph keeps the shape it had before (REQ-WFM-157)
        kind = {} if data["kind"] == "workflow" else {"kind": data["kind"]}
        return {
            "id": header["id"],
            **kind,
            **_header(data, data["kind"]),
            "nodes": [self._member(node_tables, pin) for pin in data["nodes"]],
            "edges": [self._member(edge_tables, pin) for pin in data["edges"]],
        }

    def _pinned(self, tables: Sequence[str], pin: Json) -> Json:
        """The record a header pins, from the first of `tables` that holds it.

        StorageError not_found naming the record when none does.
        """
        for table in tables:
            try:
                return self.tables.get(table, pin["id"], pin["version"])["doc"]
            except StorageError as err:
                if err.code != "not_found":
                    raise
        raise StorageError("not_found", detail=pin["id"])

    def graph_versions(self, graph_id: str) -> Any:
        """The versions of a stored graph, oldest first (REQ-WFM-158).

        [{"version", "author", "time"}].
        """
        return self.tables.history("graphs", graph_id)

    def step_history(self, graph_id: str, local_id: str) -> list[Any]:
        """The versions of one step or connection of ONE graph, oldest first.

        As the headers of that graph pinned them, with account and time (REQ-WFM-145): a
        step of another graph with the same local ID, and a version an interrupted save
        left unused, are not listed.
        """
        record_id = graph_tables.scoped(graph_id, local_id)
        pinned: list[tuple[str, int]] = []
        for entry in self.tables.history("graphs", graph_id):
            data = self.tables.get("graphs", graph_id, entry["version"])["doc"]["data"]
            for key, table in zip(
                ("nodes", "edges"), MEMBER_TABLES[data["kind"]], strict=True
            ):
                pinned += [
                    (table, pin["version"])
                    for pin in data[key]
                    if pin["id"] == record_id and (table, pin["version"]) not in pinned
                ]
        stored = {
            table: {e["version"]: e for e in self.tables.history(table, record_id)}
            for table in {t for t, _ in pinned}
        }
        return [
            stored[table][version]
            for table, version in sorted(pinned, key=lambda p: p[1])
        ]

    def topological_order(self, graph_id: str) -> list[Any]:
        """The node IDs of a stored graph, every edge pointing forward."""
        return order_of(self.read_graph(graph_id))
