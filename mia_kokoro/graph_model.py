"""Graph model of a workflow graph (N-2.3, G-V2.MODEL T-01): the stored graph, checked with the rule set of its kind (G-V4.GRAPHAPI.RULES T-02).

- GraphModel(tables): `tables` has put(table, id, doc) -> version, get(table, id, version=None), versions(table, id).
- save_graph(graph) -> SaveResult(saved, version, named, rule, detail, rules): checks the kind, then the rule report of IF-301 v4 for the graph's kind
  (graph_rule_set, REQ-WFM-162), then the record checks; a refusal for broken rules carries the report in `rules` and names the parts of every item
  in `named`, in order, repeats kept (REQ-WFM-150, REQ-WFM-163).
- check_graph(graph) -> the same parts as a flat list (REQ-WFM-164).
- read_graph(graph_id, version=None) -> the stored graph dict; also of a kind the program does not know, its members from the known tables (REQ-WFM-172).
- topological_order(graph_id) -> the node IDs of a stored graph in an order in which every edge points forward.

Node fields are the proposal of goal.md: data nodes `value`, `parameters`; transform and master `toolbox_id`; master `stop`
({"max_repetitions": n} and/or {"max_seconds": s}, the names of IF-301 v2).
"""

from collections import namedtuple

from . import graph_rule_set, graph_tables
try:
    from ..storage import StorageError      # inside the package MIA (the storage is not moved yet)
except ImportError:                         # the flat layout: the repository on sys.path
    from storage import StorageError

# `rule` and `detail` are those of a StorageError("invalid") of the record checks (as StoreResult of skill_record.py); None for a refusal of the graph rules.
# `rules` is the rule report of a refusal for broken rules (ASM-8, REQ-WFM-163), None otherwise.
SaveResult = namedtuple("SaveResult", "saved version named rule detail rules", defaults=(None, None, None))

TABLE = "workflow_graphs"      # the table of the fake; the real Storage keeps the graph as records
HEADER = ("context_graph_id", "testbench_id", "description")
# a context graph's header also keeps its categories, relations and budget, each only when given (REQ-WFM-169, REQ-WFM-170, ASM-15)
CONTEXT_HEADER = ("categories", "relations", "budget")
MEMBER_TABLES = {"workflow": ("graph_nodes", "graph_edges"), "context": ("context_nodes", "context_edges")}     # the kind selects the tables (REQ-WFM-152)


def _kind(graph):
    """The kind of a graph: `workflow` when it has none (REQ-WFM-153), None when it is not one of the two kinds (REQ-WFM-154)."""
    kind = graph.get("kind", "workflow")
    return kind if isinstance(kind, str) and kind in MEMBER_TABLES else None


def _member_tables(kind):
    """(node tables, edge tables) a header of `kind` pins its members in: its own pair, or for a kind the program does not know every known pair,
    since a newer program may keep such a graph's members in either (REQ-WFM-172, round 05 finding 7)"""
    if kind in MEMBER_TABLES:
        return tuple((table,) for table in MEMBER_TABLES[kind])
    return tuple(tuple(pair[i] for pair in MEMBER_TABLES.values()) for i in (0, 1))


def _parts(report):
    """The parts of every item of a rule report, in order, repeats kept (REQ-WFM-150, REQ-WFM-164)."""
    return [part for item in report for part in item["parts"]]


def _header(graph, kind):
    """The header fields of the graph as its kind stores them: the three of every graph, then those of a context graph it has."""
    optional = CONTEXT_HEADER if kind == "context" else ()
    return {**{key: graph[key] for key in HEADER}, **{key: graph[key] for key in optional if key in graph}}


def check_graph(graph):
    """The parts of every broken rule of the graph's rule report, or [] when the graph keeps every rule (REQ-WFM-164). Kept for its callers: the
    rules themselves are in graph_rule_set (FR-63)."""
    return _parts(graph_rule_set.rule_report(graph))


def live_store(backend, author="mia"):
    """the GraphModel on the live graph backend, the one function web_app.py calls for its Core's `graph_store=` (REQ-RUN-065, TR-MIGRATION-008);
    nothing is opened here, so a store that is down at the start does not stop it (REQ-API-050)"""
    try:
        from ..storage import Storage
    except ImportError:
        from storage import Storage
    return GraphModel(Storage(backend), author)


# REQ-RUN-047 (A-190): the order lives in the rule set, so the graph run imports nothing of MIA but it; the same function for the callers here
order_of = graph_rule_set.order_of


class GraphModel:
    """`tables` is the real Storage layer (IF-102, tables graph_nodes, graph_edges and graphs of IF-301 v2) or the minimal fake of the red tests (TR-MODEL-001).
    On the Storage layer a graph is node records, edge records and a header that pins the version of each member; the caller gives the `author` of a write."""

    def __init__(self, tables, author=None):
        self.tables = tables
        self.author = author
        self.real = hasattr(tables, "ids")

    def save_graph(self, graph):
        kind = _kind(graph)
        if kind is None:
            return SaveResult(False, None, [], "schema_break", "kind")
        rules = graph_rule_set.rule_report(graph)
        if rules:
            return SaveResult(False, None, _parts(rules), None, None, rules)
        if not self.real:
            return SaveResult(True, self.tables.put(TABLE, graph["id"], graph), [])
        nodes, edges = self._scoped(graph)
        refused = self._first_refusal(graph, kind, nodes, edges)
        if refused:
            return refused
        try:
            return self._write(graph, kind, nodes, edges)
        except StorageError as refusal:     # a record the Storage layer refuses after all is a refused result; other errors raise
            if refusal.code != "invalid":
                raise
            return SaveResult(False, None, [], refusal.rule, refusal.detail)

    def record_refusal(self, graph):
        """{"rule", "detail"} of the first record the Storage layer would refuse when the graph is saved, or None; nothing is written. A graph of a
        kind without member tables gets None: its rules are all there is to check (TD-120's target, D-656: route 8 names it; REQ-WFM-171)."""
        kind = _kind(graph)
        if kind is None or not self.real:
            return None
        refused = self._first_refusal(graph, kind, *self._scoped(graph))
        return {"rule": refused.rule, "detail": refused.detail} if refused else None

    def _scoped(self, graph):
        """The record form of the steps and connections: every ID, and the ends of a connection, as `<graph id>/<local id>` (REQ-WFM-144, REQ-GTB-029)."""
        scoped = lambda local: graph_tables.scoped(graph["id"], local)      # noqa: E731
        nodes = [{**n, "id": scoped(n["id"])} for n in graph["nodes"]]
        edges = [{**e, "id": scoped(e["id"]), "from": scoped(e["from"]), "to": scoped(e["to"])} for e in graph["edges"]]
        return nodes, edges

    def _first_refusal(self, graph, kind, nodes, edges):
        """The refused result for the first record the Storage layer would refuse, or None, found before anything is written (REQ-WFM-146, REQ-WFM-150).
        The header is tried with every member at version 1: that catches a graph ID with a slash through its steps (REQ-WFM-160)."""
        node_table, edge_table = MEMBER_TABLES[kind]
        stored = {("context_nodes" if kind == "context" else "nodes"): {n["id"]: [1] for n in nodes}}
        # each context step against the categories of its own graph's header (REQ-WFM-171); the workflow types are fixed
        categories = graph_tables.category_schemas(graph) if kind == "context" else None
        checks = [(node_table, n, None) for n in nodes] + [(edge_table, e, stored) for e in edges]
        trial = {"kind": kind, "nodes": [{"id": n["id"], "version": 1} for n in nodes], "edges": [{"id": e["id"], "version": 1} for e in edges],
                 **_header(graph, kind)}
        checks.append(("graphs", {"id": graph["id"], "data": trial}, None))
        for table, record, known in checks:
            broken = graph_tables.check_record(table, record, categories=categories, record_id=record["id"], stored=known)
            if broken:
                return SaveResult(False, None, [], broken["rule"], broken["detail"])
        return None

    def _write(self, graph, kind, nodes, edges):
        """Members first, each only when it differs from its newest version (REQ-WFM-148), the header last (REQ-WFM-147); an unchanged graph writes
        nothing (REQ-WFM-149). Repeating an interrupted save finds the members already written and adds the one header version (REQ-WFM-151)."""
        pins = {}
        for key, table, records in zip(("nodes", "edges"), MEMBER_TABLES[kind], (nodes, edges)):
            pins[key] = []
            for record in records:
                latest = self._latest(table, record["id"])
                same = latest is not None and latest["doc"] == record
                pins[key].append({"id": record["id"], "version": latest["version"] if same else self.tables.put(table, record["id"], record, self.author)["version"]})
        data = {"kind": kind, **pins, **_header(graph, kind)}
        head = self._latest("graphs", graph["id"])
        if head is not None and head["doc"]["data"] == data:
            return SaveResult(True, head["version"], [])
        return SaveResult(True, self.tables.put("graphs", graph["id"], {"id": graph["id"], "data": data}, self.author)["version"], [])

    def _latest(self, table, record_id):
        """The newest version of a record, or None when it is not stored."""
        try:
            return self.tables.get(table, record_id)
        except StorageError as err:
            if err.code == "not_found":
                return None
            raise

    def read_graph(self, graph_id, version=None):
        if not self.real:
            return self.tables.get(TABLE, graph_id, version)
        # the members exactly as the header of that version pinned them (REQ-WFM-159), with the graph ID taken off every ID and end (REQ-WFM-144)
        header = self.tables.get("graphs", graph_id, version)["doc"]
        data = header["data"]
        local = lambda record_id: graph_tables.split_scoped(record_id)[1]      # noqa: E731

        def member(tables, pin):
            doc = self._pinned(tables, pin)
            ends = {end: local(doc[end]) for end in ("from", "to") if end in doc}
            return {**doc, "id": local(doc["id"]), **ends}
        node_tables, edge_tables = _member_tables(data["kind"])
        kind = {} if data["kind"] == "workflow" else {"kind": data["kind"]}        # a workflow graph keeps the shape it had before (REQ-WFM-157)
        return {"id": header["id"], **kind, **_header(data, data["kind"]),
                "nodes": [member(node_tables, pin) for pin in data["nodes"]], "edges": [member(edge_tables, pin) for pin in data["edges"]]}

    def _pinned(self, tables, pin):
        """The record a header pins, from the first of `tables` that holds it; StorageError not_found naming the record when none does."""
        for table in tables:
            try:
                return self.tables.get(table, pin["id"], pin["version"])["doc"]
            except StorageError as err:
                if err.code != "not_found":
                    raise
        raise StorageError("not_found", detail=pin["id"])

    def graph_versions(self, graph_id):
        """The versions of a stored graph, oldest first: [{"version", "author", "time"}] (REQ-WFM-158)."""
        return self.tables.history("graphs", graph_id)

    def step_history(self, graph_id, local_id):
        """The versions of one step or connection of ONE graph as the headers of that graph pinned them, oldest first, with account and time
        (REQ-WFM-145): a step of another graph with the same local ID, and a version an interrupted save left unused, are not listed."""
        record_id = graph_tables.scoped(graph_id, local_id)
        pinned = []
        for entry in self.tables.history("graphs", graph_id):
            data = self.tables.get("graphs", graph_id, entry["version"])["doc"]["data"]
            for key, table in zip(("nodes", "edges"), MEMBER_TABLES[data["kind"]]):
                pinned += [(table, pin["version"]) for pin in data[key] if pin["id"] == record_id and (table, pin["version"]) not in pinned]
        stored = {table: {e["version"]: e for e in self.tables.history(table, record_id)} for table in {t for t, _ in pinned}}
        return [stored[table][version] for table, version in sorted(pinned, key=lambda p: p[1])]

    def topological_order(self, graph_id):
        return order_of(self.read_graph(graph_id))
