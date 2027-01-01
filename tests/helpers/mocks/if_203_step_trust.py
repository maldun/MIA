"""Mock of IF-203 v6, the step trust services (protected, amendments A-262, A-269, G-V4.GRAPHAPI.CODE; the mocks of v1 to v5 stay unchanged beside it).

Complexity 2: an in-memory library and toolbox with the operations of `contracts/IF-203-workflow-library.md`, section "Step trust [v6]": the library's `put_step_trust`,
`step_trust_history` and the toolbox's `fingerprint`, `trust_step`, `untrust_step`, `step_trust`, `step_trust_history`, `changed_since_trusted`, `run_check`. The owner is the account `anna`;
a graph is passed as a value.

Fidelity (what the mock does NOT do like the real provider):
- storage: the records live in a dictionary; the real provider writes them as versions of the table `step_trust` of IF-302 v17;
- the toolbox: a tool is `trusted` or `untrusted` as a test sets it (`set_tool_trust`); an unknown tool is `untrusted`; the real provider asks the Toolbox;
- graphs: passed as values (the caller reads the current version), none stored;
- time: a counter, not the clock.
"""
import hashlib
import json

try:
    from .errors import ServiceError
except ImportError:
    from errors import ServiceError

OWNER = "anna"
CODE_TOOL = "code.python"      # the shipped code tool (D-729); the ID is to be confirmed in the Plan of the tool


def _clone(x):
    return json.loads(json.dumps(x))


def code_edges(graph, step_id):
    return [e for e in graph["edges"] if e["to"] == step_id and (e.get("data") or {}).get("role") == "code"]


def is_code_step(graph, step_id):
    """well formed: exactly one connection of role `code`, from a data step (REQ-CODE-008)"""
    edges = code_edges(graph, step_id)
    data_steps = {n["id"] for n in graph["nodes"] if (n.get("data") or {}).get("type") == "data"}
    return len(edges) == 1 and edges[0]["from"] in data_steps


def fingerprint(graph, step_id):
    """SHA-256 over the code text, the tool ID, the settings, and the names of the inputs and outputs (REQ-CODE-003)"""
    nodes = {n["id"]: n for n in graph["nodes"]}
    data = nodes[step_id].get("data") or {}
    edges = code_edges(graph, step_id)
    code_text = (nodes[edges[0]["from"]].get("data") or {}).get("value") if edges else None
    inputs = sorted((e.get("data") or {}).get("as", "") for e in graph["edges"] if e["to"] == step_id and (e.get("data") or {}).get("role") not in ("code", "settings"))
    outputs = sorted((e.get("data") or {}).get("as", "") for e in graph["edges"] if e["from"] == step_id)
    # the settings are the values of the data steps joined by a connection of role `settings`; description, reason text and place are not part of it
    settings = sorted(json.dumps((nodes[e["from"]].get("data") or {}).get("value"), sort_keys=True) for e in graph["edges"]
                      if e["to"] == step_id and (e.get("data") or {}).get("role") == "settings")
    return hashlib.sha256(json.dumps([code_text, data.get("toolbox_id"), settings, inputs, outputs], sort_keys=True).encode("utf-8")).hexdigest()


class Check(list):
    """the refusals of run_check, a plain list; `ran`: what each code step runs with when none is refused (A-421)"""
    ran = None


class StepTrustMock:
    def __init__(self):
        self._tools, self._records, self._tick = {}, {}, 0

    # --- test setup (not operations) --------------------------------------------------------------------------------------------
    def set_tool_trust(self, tool_id, trust):
        self._tools[tool_id] = trust

    # --- the library --------------------------------------------------------------------------------------------------------------
    def put_step_trust(self, graph_id, step_id, doc, author):
        for field in ("fingerprint", "by", "time"):
            if field not in doc or (field != "fingerprint" and not doc[field]) or (field == "fingerprint" and doc[field] is not None and not doc[field]):
                raise ServiceError("invalid", rule="schema", detail=field)
        self._records.setdefault((graph_id, step_id), []).append(dict(doc))
        return {"version": len(self._records[(graph_id, step_id)])}

    def step_trust_history(self, graph_id, step_id):
        return [dict(r) for r in self._records.get((graph_id, step_id), [])]

    # --- the toolbox --------------------------------------------------------------------------------------------------------------
    def fingerprint(self, graph, step_id):
        return fingerprint(graph, step_id)

    def _now(self):
        self._tick += 1
        return "2026-12-29T10:%02d:%02d" % (self._tick // 60, self._tick % 60)

    def _step(self, graph, step_id, account):
        if account != OWNER:
            raise ServiceError("owner_only")
        if not any(n["id"] == step_id for n in graph["nodes"]):
            raise ServiceError("unknown_step", detail=step_id)

    def trust_step(self, graph, step_id, account):
        self._step(graph, step_id, account)
        if not is_code_step(graph, step_id):
            raise ServiceError("invalid", rule="not_code_step", detail=step_id)
        record = {"fingerprint": fingerprint(graph, step_id), "by": account, "time": self._now()}
        self.put_step_trust(graph["id"], step_id, record, account)
        return {"graph": graph["id"], "step": step_id, "trusted": True, **record}

    def untrust_step(self, graph, step_id, account):
        self._step(graph, step_id, account)
        if self.step_trust(graph["id"], step_id) is None:
            raise ServiceError("not_trusted", detail=step_id)
        record = {"fingerprint": None, "by": account, "time": self._now()}
        self.put_step_trust(graph["id"], step_id, record, account)
        return {"graph": graph["id"], "step": step_id, "trusted": False, "by": account, "time": record["time"]}

    def step_trust(self, graph_id, step_id):
        records = self._records.get((graph_id, step_id), [])
        return dict(records[-1]) if records and records[-1]["fingerprint"] is not None else None

    def changed_since_trusted(self, graph, step_id):
        record = self.step_trust(graph["id"], step_id)
        return bool(record is not None and is_code_step(graph, step_id) and fingerprint(graph, step_id) != record["fingerprint"])

    def run_check(self, graph, sandbox_available=True):
        refused, coded = Check(), []
        for node in graph["nodes"]:
            step_id, data = node["id"], node.get("data") or {}
            if not code_edges(graph, step_id) and data.get("toolbox_id") != CODE_TOOL:
                continue          # not a code step: no connection of role code and not the code tool
            coded.append(step_id)
            if not is_code_step(graph, step_id):
                refused.append({"step": step_id, "reason": "malformed_code_step"})
            elif not sandbox_available:
                refused.append({"step": step_id, "reason": "no_sandbox"})
            elif self._tools.get(data.get("toolbox_id"), "untrusted") != "trusted":
                refused.append({"step": step_id, "reason": "tool_untrusted"})
            elif self.step_trust(graph["id"], step_id) is None:
                refused.append({"step": step_id, "reason": "step_untrusted"})
        if coded and not refused:
            refused.ran = [{"step": s, "fingerprint": fingerprint(graph, s), "changed_since_trusted": self.changed_since_trusted(graph, s)} for s in coded]
        return refused
