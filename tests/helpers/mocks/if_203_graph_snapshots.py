"""Mock of IF-203 v4, stored graphs in snapshots (G-V4.GRAPHSTORE.MIGRATION, A-240, A-244; protected once installed). Complexity 2: the in-memory library of
the v2 mock (if_203_snapshots.py, unchanged) with stored graphs beside it. Run against tests/acceptance/contract/test_if_203_v4_graph_snapshots.py.

- snapshot(name, account) also writes one item {"kind": "graphs", "id", "version"} per stored graph, with its newest version.
- restore_snapshot(name, account) saves the content of a graph item's version as a new version with a `restore` record of changes; a graph whose
  newest content equals it gets no version and no pointer is written for graphs. An item of kind `workflows` or `context_graphs` whose record is
  gone restores the stored version whose `migrate` record (IF-302 v16) names that kind, ID and the greatest source version up to its own
  (a version the move did not keep had the content of the version before it, A-244); an item whose kind and ID no `migrate` record names (a
  derived document) is skipped and listed in the answer as `skipped`; one whose records all name later versions is `not_found`. A
  version that breaks a rule is `invalid` with the rule and {"graph", "version"}; every item changed so far is changed back, graphs by a new
  version with their content from before the call.
- The test side of the stored graphs (what the real side does through GraphModel and the backend): save_graph(graph, author), plant_version(graph)
  (a version below the save path, no rule checked), read_graph(id, version=None), graph_versions(id), change(id, version), put_snapshot(doc),
  moved(kind, id, version, graph) (the state after the move and the removal of one old record), retired(kind, id) (an old record removed
  without a move).
The rules of the mock: `cycle` for a workflow graph; for a context graph `category` for a step whose type is not a category of its header (checked first,
as IF-301 v6 orders its rules), then `source_note` for a step or connection without a text `source`."""
import copy
import itertools

try:
    from .errors import ServiceError
    from .if_203_snapshots import SnapshotLibraryMock
except ImportError:
    from errors import ServiceError
    from if_203_snapshots import SnapshotLibraryMock

OLD_KINDS = ("workflows", "context_graphs")


def _content(graph):
    return {k: v for k, v in graph.items() if k != "id"}


def _broken_rule(graph):
    """the first rule the graph breaks under the mock's rules, or None"""
    if graph.get("kind") == "context":
        known = {c.get("id") for c in graph.get("categories", []) if isinstance(c, dict)}
        if any(n.get("data", {}).get("type") not in known for n in graph.get("nodes", [])):
            return "category"
        items = graph.get("nodes", []) + graph.get("edges", [])
        if any(not (isinstance(i.get("data", {}).get("source"), str) and i["data"]["source"].strip()) for i in items):
            return "source_note"
        return None
    following = {}
    for edge in graph.get("edges", []):
        following.setdefault(edge["from"], []).append(edge["to"])
    state = {}

    def circle(node):
        state[node] = "open"
        for nxt in following.get(node, []):
            if state.get(nxt) == "open" or (nxt not in state and circle(nxt)):
                return True
        state[node] = "done"
        return False
    return "cycle" if any(n["id"] not in state and circle(n["id"]) for n in graph.get("nodes", [])) else None


class GraphSnapshotLibraryMock(SnapshotLibraryMock):
    def __init__(self, owner="anna", pins=None):
        super().__init__(owner=owner, pins=pins)
        self._graphs = {}          # graph id -> [stored form per version]
        self._changes = {}         # "<graph>/<version>" -> record of changes (written once)

    # --- the test side of the stored graphs ----------------------------------------------------------------------------------------------
    def save_graph(self, graph, author):
        if _broken_rule(graph):
            raise ServiceError("invalid", rule=_broken_rule(graph), detail=graph["id"])
        versions = self._graphs.setdefault(graph["id"], [])
        if versions and _content(versions[-1]) == _content(graph):
            return len(versions)
        versions.append(copy.deepcopy(graph))
        return len(versions)

    def plant_version(self, graph):
        self._graphs.setdefault(graph["id"], []).append(copy.deepcopy(graph))
        return len(self._graphs[graph["id"]])

    def read_graph(self, graph_id, version=None):
        versions = self._graphs[graph_id]
        return copy.deepcopy(versions[-1 if version is None else version - 1])

    def graph_versions(self, graph_id):
        return list(range(1, len(self._graphs.get(graph_id, [])) + 1))

    def change(self, graph_id, version):
        return copy.deepcopy(self._changes["%s/%d" % (graph_id, version)])

    def put_snapshot(self, doc):
        self._snapshots[doc["name"]] = copy.deepcopy(doc)

    def moved(self, kind, record_id, version, graph):
        number = self.save_graph(graph, "migration")
        self._changes["%s/%d" % (graph["id"], number)] = {
            "graph": graph["id"], "version": number, "from_version": number - 1, "kind": "migrate",
            "entries": [{"n": 1, "op": "migrate", "source_table": kind, "source_id": record_id, "source_version": version,
                         "source_author": "library", "source_time": "2026-10-28T09:00:00"}]}
        self.retired(kind, record_id)

    def retired(self, kind, record_id):
        self._rows.pop((kind, record_id), None)
        self._pointer.pop((kind, record_id), None)

    # --- IF-203 v4 -----------------------------------------------------------------------------------------------------------------------
    def _write_snapshot(self, name, account):
        made = super()._write_snapshot(name, account)
        self._snapshots[name]["items"] += [{"kind": "graphs", "id": g, "version": len(v)} for g, v in sorted(self._graphs.items()) if v]
        return made

    def _migrated(self, item):
        """(graph, stored version) for an old item whose record is gone, or None when no `migrate` record names its kind and ID (skipped)"""
        named = [r for r in self._changes.values()
                 if r["kind"] == "migrate" and (r["entries"][0]["source_table"], r["entries"][0]["source_id"]) == (item["kind"], item["id"])]
        if not named:
            return None
        earlier = [r for r in named if r["entries"][0]["source_version"] <= item["version"]]
        if not earlier:
            raise ServiceError("not_found", detail=dict(item))
        best = max(earlier, key=lambda r: r["entries"][0]["source_version"])
        return best["graph"], best["version"]

    def _restore_graph(self, graph_id, version, name, before):
        if graph_id not in self._graphs or not 1 <= version <= len(self._graphs[graph_id]):
            raise ServiceError("not_found", detail={"graph": graph_id, "version": version})
        target = self._graphs[graph_id][version - 1]
        rule = _broken_rule(target)
        if rule:
            raise ServiceError("invalid", rule=rule, detail={"graph": graph_id, "version": version})
        newest = self._graphs[graph_id][-1]
        before.setdefault(graph_id, copy.deepcopy(newest))
        if _content(newest) == _content(target):
            return
        self._graphs[graph_id].append(copy.deepcopy(target))
        number = len(self._graphs[graph_id])
        self._changes["%s/%d" % (graph_id, number)] = {
            "graph": graph_id, "version": number, "from_version": number - 1, "kind": "restore",
            "entries": [{"n": 1, "op": "restore", "target": version, "before": None, "after": None, "reason": "restore of %s" % name}]}

    def restore_snapshot(self, name, account):
        self._owner_only(account)
        stored = self.read_snapshot(name)
        kept = "before restore of %s" % name
        suffix = itertools.count(2)
        while kept in self._snapshots:
            kept = "before restore of %s (%d)" % (name, next(suffix))
        self._write_snapshot(kept, account)
        before = ({k: v for k, v in self._pointer.items()}, {k: dict(v) for k, v in self._meta.items()})
        graphs_before = {}
        skipped = []
        self._restoring = 1
        try:
            for item in stored["items"]:
                if item["kind"] == "graphs":
                    self._restore_graph(item["id"], item["version"], name, graphs_before)
                elif item["kind"] in OLD_KINDS and (item["kind"], item["id"]) not in self._rows:
                    target = self._migrated(item)
                    if target is None:
                        skipped.append(dict(item))
                        continue
                    self._restore_graph(*target, name, graphs_before)
                else:
                    self.set_current_version(item["kind"], item["id"], item["version"], account)
                    if item["kind"] == "transforms":
                        self.set_trust(item["id"], item["trust"], account)
                        self.set_lifecycle(item["id"], item["lifecycle"], account, evidence="restore of %s" % name)
        except Exception:
            self._pointer.clear(); self._pointer.update(before[0])     # the items already changed are changed back; the automatic snapshot stays
            self._meta.clear(); self._meta.update(before[1])
            for graph_id, graph in graphs_before.items():             # a graph is changed back by a new version with its content from before
                if _content(self._graphs[graph_id][-1]) != _content(graph):
                    self._graphs[graph_id].append(graph)
            raise
        finally:
            self._restoring = 0
        return dict({"kept_as": kept}, **({"skipped": skipped} if skipped else {}))
