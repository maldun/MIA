"""Mock of IF-106, the build route of the Backend for the command and the editor (protected, A-291). Complexity 3: a stateful fake as an
in-process object; a run answers `running` once and then `done`, and its proposals become a new version of the context graph, marked proposed.
Fidelity: the results are the fixed records of the IF-107 stub, chosen by file name (inject.md flagged, long.md limit_seconds, many.md
limit_proposals, nothing.md empty, any other fixed); no model, no real save path, no rules beyond the shape of the saved form; one owner."""
import copy
import hashlib

try:
    from .errors import ApiError
    from .if_107_builder_result import record, same
except ImportError:
    from errors import ApiError
    from if_107_builder_result import record, same

FORMATS = (".txt", ".md", ".pdf")
BY_NAME = {"inject.md": "flagged", "long.md": "limit_seconds", "many.md": "limit_proposals", "nothing.md": "empty"}
CATEGORIES = {"item": ["name"], "definition": ["term", "definition"], "fact": ["statement"]}


def _category(cid):
    fields = [{"name": f, "input": "text", "required": True} for f in CATEGORIES[cid]]
    return {"id": cid, "fields": fields + [{"name": "proposed", "input": "json"}]}


class BuilderRoutesMock:
    def __init__(self, accounts=None, owner="maldun", graphs=("ctx.t",)):
        self.accounts = accounts or {"maldun": "pw-owner", "anna": "pw-anna"}
        self.owner = owner
        self._sessions, self._runs = {}, {}
        self._graphs = {g: [{"version": 1, "header": {"categories": [], "relations": []}, "nodes": [], "edges": []}] for g in graphs}
        self._graphs["wf.x"] = None          # a graph of another kind: unknown_graph for the builder

    def login(self, user, password):
        if self.accounts.get(user) != password:
            raise ApiError(401, "bad_credentials")
        token = "s%d" % (len(self._sessions) + 1)
        self._sessions[token] = user
        return token

    def _owner(self, session):
        user = self._sessions.get(session)
        if user is None:
            raise ApiError(401, "unauthenticated")
        if user != self.owner:
            raise ApiError(403, "forbidden")
        return user

    def start(self, session, name, data, graph, model="light"):
        self._owner(session)
        if not str(name).lower().endswith(FORMATS):
            raise ApiError(422, "unknown_format", detail="accepted: .txt, .md, .pdf")
        if not self._graphs.get(graph):
            raise ApiError(404, "unknown_graph")
        if model not in ("light", "full"):
            raise ApiError(422, "bad_model")
        if not str(name).lower().endswith(".pdf"):
            try:
                text = bytes(data).decode("utf-8")
            except UnicodeDecodeError:
                raise ApiError(422, "not_utf8")
        else:
            text = bytes(data).decode("latin-1")          # the fake reads a PDF's bytes as its text
        if not text.strip():
            raise ApiError(422, "no_text")
        run = "b%d" % (len(self._runs) + 1)
        result = record(BY_NAME.get(name, "fixed"))
        result["document"].update(name=name, sha256=hashlib.sha256(bytes(data)).hexdigest(), format=name.rsplit(".", 1)[-1].lower(), chars=len(text))
        result["model"] = "MP-full" if model == "full" else "MP-light"
        if model == "full":
            result["unmeasured"] = ["items and relations", "definitions and facts"]
        self._runs[run] = {"state": "running", "result": result, "graph": graph, "asked": 0}
        return {"run": run}

    def result(self, session, run):
        self._owner(session)
        entry = self._runs.get(run)
        if entry is None:
            raise ApiError(404, "unknown_run")
        entry["asked"] += 1
        if entry["asked"] == 1:
            return {"state": "running"}
        if entry["state"] == "running":
            entry["version"] = self._save(entry["graph"], run, entry["result"])
            entry["state"] = "done"
        return {"state": "done", "result": copy.deepcopy(entry["result"]), "graph": entry["graph"], "version": entry["version"]}

    def graph(self, session, graph):
        self._owner(session)
        if not self._graphs.get(graph):
            raise ApiError(404, "unknown_graph")
        return copy.deepcopy(self._graphs[graph][-1])

    def _save(self, graph, run, result):
        new = copy.deepcopy(self._graphs[graph][-1])
        new["version"] += 1
        doc = result["document"]
        by_name = {same(n.get("name", "")): n["id"] for n in new["nodes"] if n["data"].get("type") == "item"}

        def mark(p):
            return {"run": run, "document": doc["name"], "sha256": doc["sha256"], "passages": list(p["passages"]), "passage_match": copy.deepcopy(p["passage_match"]),
                    "original": copy.deepcopy(p)}

        def add_category(cid):
            if cid not in [c["id"] for c in new["header"]["categories"]]:
                new["header"]["categories"].append(_category(cid))

        def item_step(name, p):
            key = same(name)
            if key not in by_name:
                nid = "%s.n%d" % (run, len(new["nodes"]) + 1)
                new["nodes"].append({"id": nid, "data": {"type": "item", "name": name, "source": "%s: %s" % (doc["name"], p["passages"][0]), "proposed": mark(p)}})
                by_name[key] = nid
                add_category("item")
            return by_name[key]

        for p in result["proposals"]:
            if p["kind"] == "item":
                item_step(p["name"], p)
            elif p["kind"] == "relation":
                a, b = item_step(p["source"], p), item_step(p["target"], p)
                if p["relation"] not in [r["name"] for r in new["header"]["relations"]]:
                    new["header"]["relations"].append({"name": p["relation"], "from": ["item"], "to": ["item"]})
                new["edges"].append({"id": "%s.e%d" % (run, len(new["edges"]) + 1), "from": a, "to": b,
                                     "data": {"relation": p["relation"], "source": "%s: %s" % (doc["name"], p["passages"][0]), "proposed": mark(p)}})
            else:
                add_category(p["kind"])
                fields = {f: p[f] for f in CATEGORIES[p["kind"]]}
                new["nodes"].append({"id": "%s.n%d" % (run, len(new["nodes"]) + 1),
                                     "data": dict(fields, type=p["kind"], source="%s: %s" % (doc["name"], p["passages"][0]), proposed=mark(p))})
        self._graphs[graph].append(new)
        return new["version"]
