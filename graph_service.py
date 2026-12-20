"""The graph services of the core, with no web framework: the reads (GraphReader) and the checked writes (GraphWriter) of stored graphs on an IF-102 backend,
and the builder runs (BuilderRuns: a document in, a run in the background, its state and result out). The routes of graph_api_v2 only translate them to
HTTP; any other agent calls them directly (G-V4.KOKORO prototype, findings 2 and 14).
"""
import hashlib
import math
import threading
import uuid
from copy import deepcopy

try:
    from . import context_builder, graph_model, graph_profiles, graph_rule_set
    from .graph_edit import HEADER_FIELDS, KIND_HEADER_FIELDS, NotFound, Refused, _stored, derive, editor_entries, keep, problems_of, restore_version
    from .storage import Storage, StorageError
    from .toolbox import Toolbox, ToolboxError
    from .workflow_library import WorkflowLibrary
except ImportError:  # used as plain script / in tests
    import context_builder
    import graph_model
    import graph_profiles
    import graph_rule_set
    from graph_edit import HEADER_FIELDS, KIND_HEADER_FIELDS, NotFound, Refused, _stored, derive, editor_entries, keep, problems_of, restore_version
    from storage import Storage, StorageError
    from toolbox import Toolbox, ToolboxError
    from workflow_library import WorkflowLibrary


def steps_of(graph, toolbox):
    """the kind of each step and, for a processing or loop-controlling step, the marks of its toolbox entry (REQ-API-027, 028); a context graph's steps carry the kind only"""
    if graph.get("kind") == "context":
        return {n["id"]: {"kind": (n.get("data") or {}).get("type", "unknown")} for n in graph["nodes"]}
    coded = {e["to"] for e in graph["edges"] if (e.get("data") or {}).get("role") == "code"}
    steps = {}
    for node in graph["nodes"]:
        data = node.get("data") or {}
        info = {"kind": data.get("type", "unknown")}
        if info["kind"] in ("transform", "master"):
            try:
                entry = toolbox.look_up(data.get("toolbox_id"))
                marks = {"trust": entry["trust"], "lifecycle": entry["lifecycle"], "reason": entry["reason"] or "it is in the toolbox"}
            except ToolboxError:
                marks = {"trust": "untrusted", "lifecycle": None, "reason": "it is not in the toolbox"}
            # changed_since_trusted is fixed until G-V4.GRAPHAPI.CODE records the trusted content (REQ-API-028)
            info.update(marks, code=node["id"] in coded, changed_since_trusted=False)
        steps[node["id"]] = info
    return steps


class GraphReader:
    """the read routes on the Storage layer of the backend (REQ-API-023 to 029, 043, 049)"""

    def __init__(self, backend):
        self.storage = Storage(backend)
        self.model = graph_model.GraphModel(self.storage)
        self.toolbox = Toolbox(WorkflowLibrary(self.storage), lambda account: False, None)       # look_up only: no events, no owner needed

    def list_graphs(self):
        out = []
        for graph_id in self.storage.ids("graphs"):
            head = self.storage.get("graphs", graph_id)
            data = head["doc"]["data"]
            out.append({"id": graph_id, "kind": data["kind"], "version": head["version"], "author": head["author"], "time": head["time"],
                        "description": data.get("description"), "steps": len(data["nodes"]), "connections": len(data["edges"])})
        return out

    def read_graph(self, graph_id, version=None):
        current = len(_stored(self.storage.history, "graphs", graph_id))
        if version is not None and not 1 <= version <= current:
            raise NotFound("version")
        entry = self.storage.get("graphs", graph_id, version)
        graph = self.model.read_graph(graph_id, entry["version"])
        return {"graph": graph, "version": entry["version"], "current": current, "author": entry["author"], "time": entry["time"],
                "problems": problems_of(graph), "steps": steps_of(graph, self.toolbox)}

    def versions(self, graph_id):
        return _stored(self.storage.history, "graphs", graph_id)

    def read_arrangement(self, graph_id):
        _stored(self.storage.history, "graphs", graph_id)
        try:
            entry = self.storage.get("arrangements", graph_id)
        except StorageError as err:
            if err.code == "not_found":
                return {"positions": None}
            raise
        return {"positions": entry["doc"]["positions"], "version": entry["version"], "author": entry["author"], "time": entry["time"]}

    def changes(self, graph_id):
        """one item per version, oldest first: its record of changes, or `before_the_record` for a version kept without one (REQ-API-042)"""
        items = []
        for entry in self.versions(graph_id):
            try:
                doc = self.storage.get("graph_changes", "%s/%d" % (graph_id, entry["version"]))["doc"]
                record = {"kind": doc["kind"], "from_version": doc["from_version"], "entries": doc["entries"]}
            except StorageError as err:
                if err.code != "not_found":
                    raise
                record = {"kind": "before_the_record", "entries": []}
            items.append({"version": entry["version"], **record, "author": entry["author"], "time": entry["time"]})
        return items

    def toolbox_entries(self):
        """route 13 (REQ-API-073): every entry that is not retired, sorted by ID; the loop controllers are the IDs starting with `control.`"""
        return [{"id": tid, "trust": entry["trust"], "lifecycle": entry["lifecycle"], "controller": tid.startswith("control.")}
                for tid, entry in ((tid, self.toolbox.look_up(tid)) for tid in self.toolbox.offer())]

    def sent_graph(self, graph_id, body):
        """the graph a request describes: the sent steps and connections under the stored header; `description` and the header fields of the
        stored kind taken when sent, a header field of another kind refused (IF-104 v2 save body, v3 graph body)"""
        stored = self.read_graph(graph_id)
        graph = body.get("graph") if isinstance(body, dict) else None
        if not isinstance(graph, dict) or not isinstance(graph.get("nodes"), list) or not _connections_with_ids(graph.get("edges")):
            raise Refused(422, "invalid", detail="graph")
        allowed = KIND_HEADER_FIELDS.get(stored["graph"].get("kind", "workflow"), ())
        for field in HEADER_FIELDS:
            if field in graph and field not in allowed:
                raise Refused(400, "bad_request", field=field)      # REQ-API-076: a workflow header stays as CORE stores it
        header = {k: v for k, v in stored["graph"].items() if k not in ("nodes", "edges")}
        sent = {k: graph[k] for k in ("description",) + allowed if k in graph}      # taken when sent, kept when not (IF-104 v3 graph body)
        return stored, {**header, **sent, "nodes": graph["nodes"], "edges": graph["edges"]}


def _connections_with_ids(edges):
    """a list whose connection objects carry a text `id`: derive() keys them by it and broke with a 500 (REQ-API-048, V-5); every other
    wrong form of a step or connection is answered by the rule report (`rules_broken`) as before"""
    return isinstance(edges, list) and all(not isinstance(e, dict) or isinstance(e.get("id"), str) for e in edges)


def a_place(xy):
    """a place of the arrangement body: x and y finite numbers, a boolean is none (IF-104 v2, REQ-API-048)"""
    number = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)      # noqa: E731
    return isinstance(xy, dict) and number(xy.get("x")) and number(xy.get("y"))


class GraphWriter:
    """the routes that check or change (REQ-API-031 to 037, 041, 044, 048): a new version authored by the account with its record of changes,
    or a refusal that writes nothing"""

    def __init__(self, backend, reader):
        self.storage, self.reader = Storage(backend), reader

    def check(self, graph_id, body):
        """the rule report of a working copy under the stored graph's kind; nothing is stored (REQ-API-031). With no rule broken also the record
        check's refusal as `refused`, so the page withholds Keep before Keep refuses (TD-120's target, D-656; only then, D-657 Q-5)."""
        graph = self.reader.sent_graph(graph_id, body)[1]
        rules = graph_rule_set.rule_report(graph)
        refused = None if rules else graph_model.GraphModel(self.storage).record_refusal(graph)
        return {"rules": rules, **({"refused": refused} if refused else {})}

    def editable(self, graph_id):
        """the guard of save and restore, before the body (REQ-API-074, 075, ASM-12): the stored kind against the same answer as route 12"""
        kind = _stored(self.storage.get, "graphs", graph_id)["doc"]["data"]["kind"]
        entry = graph_profiles.kinds_answer()["kinds"].get(kind)
        if entry is None:
            raise Refused(422, "unknown_kind", kind=kind)
        if not entry["editable"]:
            raise Refused(422, "not_editable", kind=kind, reason=entry["reason"])

    def save(self, graph_id, body, author):
        self.editable(graph_id)
        stored, graph = self.reader.sent_graph(graph_id, body)
        current = stored["current"]
        if body.get("expected_version") is not None and body["expected_version"] != current:
            raise Refused(409, "conflict", current=current)
        if body.get("changes") is None:
            kind, entries_of = "derived", lambda: derive(stored["graph"], graph)
        else:
            kind, entries_of = "editor", lambda: editor_entries(stored["graph"], graph, body["changes"])
        kept = self._keep(graph_id, stored, graph, author, kind, entries_of)
        if kept is None:
            return {"version": current, "changed": False, "logged": None, "entries": 0}
        version, entries, logged = kept
        return {"version": version, "changed": True, "logged": logged, "entries": entries}

    def restore(self, graph_id, body, author):
        """the content of an earlier version as a new version with one `restore` entry; nothing is deleted (REQ-API-041)"""
        self.editable(graph_id)
        version = body.get("version") if isinstance(body, dict) else None
        if not isinstance(version, int) or isinstance(version, bool):
            raise NotFound("version")
        reason = body.get("reason").strip() if isinstance(body.get("reason"), str) and body["reason"].strip() else None
        return restore_version(self.storage, graph_id, version, author, reason)

    def _keep(self, graph_id, stored, graph, author, kind, entries_of):
        return keep(self.storage, graph_id, stored, graph, author, kind, entries_of)

    def save_arrangement(self, graph_id, body, author):
        """the places of the graph's steps, rounded, as the one arrangement record of the graph; places of unknown steps ignored (REQ-API-044)"""
        steps = {n["id"] for n in self.reader.read_graph(graph_id)["graph"]["nodes"]}
        positions = body.get("positions") if isinstance(body, dict) else None
        if not isinstance(positions, dict):
            raise Refused(422, "invalid", detail="positions")
        kept = {}
        for step, xy in positions.items():
            if step in steps:
                if not a_place(xy):
                    raise Refused(422, "invalid", detail=step)
                kept[step] = {"x": round(xy["x"]), "y": round(xy["y"])}
        saved = self.storage.put("arrangements", graph_id, {"graph": graph_id, "positions": kept}, author)
        return {"version": saved["version"], "saved": len(kept)}

    def copy_step(self, graph_id, body, author):
        """route 14 (REQ-API-096 to 100): step `step` of `graph_id` (of `version`, default the current one) as a new step `name` of `target` with
        the same data and no connection, kept as route 9 keeps a version, with one `add_step` entry; the refusals in IF-104 v3's one order
        (A-270, D-804): the kinds of both graphs before the name, so two kinds are refused also with an empty name"""
        body = body if isinstance(body, dict) else {}
        step, target, name, version = body.get("step"), body.get("target"), body.get("name"), body.get("version")
        if not isinstance(step, str) or not isinstance(target, str):
            raise Refused(422, "invalid", detail="step and target")
        if version is not None and (not isinstance(version, int) or isinstance(version, bool)):
            raise NotFound("version")
        current = self.reader.read_graph(graph_id)["graph"]      # the kind is the stored graph's, so the kind refusals precede the version (IF-104 v3)
        stored = self.reader.read_graph(target)
        from_kind, to_kind = current.get("kind", "workflow"), stored["graph"].get("kind", "workflow")
        if from_kind != to_kind:
            raise Refused(422, "kinds_differ", from_kind=from_kind, to_kind=to_kind)
        self.editable(target)
        name = step if name is None else name
        if not isinstance(name, str) or not name or "/" in name:
            raise Refused(422, "invalid", detail="name")
        if target == graph_id:
            raise Refused(422, "same_graph")
        source = current if version is None else self.reader.read_graph(graph_id, version)["graph"]
        node = next((n for n in source["nodes"] if n["id"] == step), None)
        if node is None:
            raise NotFound("step")
        if any(n["id"] == name for n in stored["graph"]["nodes"]):
            raise Refused(409, "name_taken", name=name)
        data = deepcopy(node.get("data") or {})      # a deep copy: a later change of either step leaves the other as it was (REQ-API-096)
        graph = {**stored["graph"], "nodes": stored["graph"]["nodes"] + [{"id": name, "data": data}]}
        entry = {"op": "add_step", "target": name, "before": None, "after": deepcopy(data), "reason": None}
        kept = self._keep(target, stored, graph, author, "editor", lambda: [entry])
        return {"graph": target, "step": name, "version": kept[0], "changed": True}


class BuilderRefused(Exception):
    """a build the service does not start: the status and error code of IF-106, and a detail for a refused document"""

    def __init__(self, status, code, detail=None):
        super().__init__(code)
        self.status, self.code, self.detail = status, code, detail


class BuilderRuns:
    """the build runs of IF-106 on `backend` (an IF-102 backend): `build(name, data, graph_items, model) -> IF-107 record` is the run's seam; without it a run
    fails (`no_builder`) because the model is wired by the app, not here. On success one new version of the chosen context graph holds the accepted
    proposals marked proposed. The state is in memory; the lock also keeps two runs on one graph from saving over each other's version."""

    def __init__(self, backend, build=None):
        self.backend, self.build = backend, build
        self.runs, self.lock = {}, threading.Lock()

    def start(self, name, data, graph_id, model, account):
        """checks the build, starts the run in the background and returns its ID; BuilderRefused before anything starts"""
        try:
            context_builder.read_document(name, data)      # the refusals of REQ-CGB-007, 008 before anything starts
        except context_builder.Refused as err:
            raise BuilderRefused(422, err.code, err.detail) from err
        try:
            graph = graph_model.GraphModel(Storage(self.backend), account).read_graph(graph_id)
        except StorageError as err:
            if err.code != "not_found":
                raise
            graph = None
        if graph is None or graph.get("kind") != "context":
            raise BuilderRefused(404, "unknown_graph")
        if model not in ("light", "full"):
            raise BuilderRefused(422, "bad_model")
        items = [(n["id"], n["data"].get("name", "")) for n in graph["nodes"] if n["data"].get("type") == "item"]
        run = uuid.uuid4().hex
        self.runs[run] = {"state": "running"}
        threading.Thread(target=self._run, args=(run, name, data, graph_id, model, items, account), daemon=True).start()
        return run

    def result(self, run):
        """the state of a run, or None for a run nobody started"""
        return self.runs.get(run)

    def _run(self, run, name, data, graph_id, model, items, account):
        try:
            if self.build is None:
                raise RuntimeError("no_builder")
            record = self.build(name, data, items, model)
            record["document"]["sha256"] = hashlib.sha256(data).hexdigest()      # the marks name the bytes this route received
            with self.lock:
                models = graph_model.GraphModel(Storage(self.backend), account)
                graph = models.read_graph(graph_id)
                number = models.graph_versions(graph_id)[-1]["version"]
                before = {"version": number, "header": {"categories": graph.get("categories", []), "relations": graph.get("relations", [])},
                          "nodes": graph["nodes"], "edges": graph["edges"]}
                after = context_builder.saved_version(before, record, run)
                saved = models.save_graph({**graph, **after["header"], "nodes": after["nodes"], "edges": after["edges"]})
                if not saved.saved:
                    raise RuntimeError("save refused: %s" % (saved.rule or saved.detail or "the rules of the context kind"))
            result = {"state": "done", "result": record, "graph": graph_id, "version": saved.version}
        except Exception as err:      # a failed run is its answer, never a crashed thread nobody sees (IF-106 `failed`)
            result = {"state": "failed", "error": str(err) or type(err).__name__}
        self.runs[run] = result
