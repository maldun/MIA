"""Mock of IF-408 v1, the context graphs of the core (protected, A-321). Complexity 3: stored context graphs in memory, a scripted builder that proposes one item
per non-empty line, synchronous builder runs. Fidelity: no model, no passages check, no rules of the context kind; the record is a reduced IF-107 record."""
import hashlib

TYPES = (".txt", ".md", ".pdf")


class BuilderRefused(Exception):
    def __init__(self, status, code, detail=None):
        super().__init__(code)
        self.status, self.code, self.detail = status, code, detail


def _cost(text):
    return -(-len(text) // 4)


class _Runs:
    def __init__(self, owner):
        self._owner, self._runs, self._count = owner, {}, 0

    def start(self, name, data, graph_id, model, account):
        if not name.lower().endswith(TYPES):
            raise BuilderRefused(422, "unsupported_type", name)
        graph = self._owner.graphs.get(graph_id)
        if graph is None or graph["kind"] != "context":
            raise BuilderRefused(404, "unknown_graph")
        if model not in ("light", "full"):
            raise BuilderRefused(422, "bad_model")
        self._count += 1
        run = "run-%d" % self._count
        if self._owner.build is None:
            self._runs[run] = {"state": "failed", "error": "no_builder"}
            return run
        record = self._owner.build_context(name, data, [], model)
        record["document"]["sha256"] = hashlib.sha256(data).hexdigest()
        version = self._owner.save(graph_id, graph["nodes"] + [{"id": p["id"], "data": {"name": p["name"], "proposed": True}} for p in record["proposals"]])
        self._runs[run] = {"state": "done", "result": record, "graph": graph_id, "version": version}
        return run

    def result(self, run):
        return self._runs.get(run)


class ContextGraphsMock:
    def __init__(self, build=True):
        self.graphs, self.build = {}, build
        self.builder_runs = _Runs(self)

    def add_graph(self, graph_id, kind="context", nodes=(), budget=None):
        self.graphs[graph_id] = {"kind": kind, "version": 1, "nodes": list(nodes), "budget": budget, "history": [list(nodes)]}

    def save(self, graph_id, nodes):
        graph = self.graphs[graph_id]
        graph["nodes"], graph["version"] = list(nodes), graph["version"] + 1
        graph["history"].append(list(nodes))
        return graph["version"]

    def confirm(self, graph_id, node_id):
        """stands for a change through the graph writer (IF-104 route 9): the proposed mark goes, in a new version"""
        graph = self.graphs[graph_id]
        nodes = [{"id": n["id"], "data": {k: v for k, v in n["data"].items() if k != "proposed"}} if n["id"] == node_id else n for n in graph["nodes"]]
        return self.save(graph_id, nodes)

    def build_context(self, name, data, graph_items, model="light"):
        lines = [x.strip() for x in data.decode("utf-8", "replace").splitlines() if x.strip()]
        return {"workflow": "context.build", "model": model, "document": {"name": name, "sha256": None},
                "proposals": [{"id": "p%d" % (i + 1), "kind": "item", "name": line} for i, line in enumerate(lines)]}

    def read_context(self, descriptor, question):
        graph = self.graphs.get(descriptor["graph"])
        if graph is None:
            raise ValueError("no such context graph")
        wanted = set(question.casefold().split())
        items = [n["data"] for n in graph["nodes"] if "proposed" not in n["data"]]
        items = sorted(items, key=lambda d: -len(wanted & set(d.get("name", "").casefold().split())))
        budgets = [b for b in (descriptor.get("budget"), graph["budget"]) if b is not None]
        budget = min(budgets) if budgets else None
        given, tokens = [], 0
        for data in items:
            if budget is not None and tokens + _cost(data.get("name", "")) > budget:
                break
            given.append(data)
            tokens += _cost(data.get("name", ""))
        return {"event": {"graph": descriptor["graph"], "version": graph["version"], "items": len(given), "tokens": tokens},
                "text": "\n".join("[%d] %s" % (n, d.get("name", "")) for n, d in enumerate(given, 1)), "items": given}
