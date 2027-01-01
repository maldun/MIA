"""Mock of IF-104 v5, trusted code steps of the graph API (protected, amendments A-260, A-269, G-V4.GRAPHAPI.CODE; the v3 and v2 mocks stay unchanged beside it).

Extends `if_104_v3_graph_api.GraphApiV3Mock` with what v5 adds (`contracts/IF-104-graph-api.md`, section "v5"):
- route 16 `trust_step` and route 17 `untrust_step` (owner only): the step trust record of a code step (REQ-CODE-001, 002, 004);
- `steps` of route 4: `step_trust` for a code step (null or {fingerprint, by, time}), a real `changed_since_trusted` (REQ-CODE-014) and the
  reason of the toolbox entry as stored (REQ-CODE-020);
- the refusals `not_code_step` (route 16) and `not_trusted` (route 17);
- route 18 `trust_tool` and route 19 `untrust_tool` (A-422, REQ-CODE-021; owner only): the trust of the code tool's entry, `not_code_tool` for another ID.

Fidelity (beyond the v3 mock's):
- the fingerprint is the mock's own SHA-256 over the five parts of REQ-CODE-003 (code text of the data step joined by the `code` connection,
  tool ID, the other keys of the step's data, the sorted names of its input and output connections); the real provider's formula is pinned by
  TC-CODE-003, so no contract case compares a fingerprint with a value, only with the answers of the routes (equal, different);
- step trust lives in a dictionary of the mock; the real provider keeps it in IF-302 `step_trust`, apart from the graph (no graph version);
- the toolbox is TOOLBOX_V5: the v3 entries plus `tool.imp` (untrusted, draft, reason "imported, not reviewed"); a trusted entry has an empty reason
  as the real toolbox answers it (IF-203 `look_up`: the reason is kept only while the entry is untrusted);
- time: the counter of the v2 mock.
Test setup (not routes): as v3.
"""
import hashlib
import json

try:
    from .errors import ApiError
    from .if_104_v3_graph_api import GraphApiV3Mock, TOOLBOX_V3, _clone
except ImportError:
    from errors import ApiError
    from if_104_v3_graph_api import GraphApiV3Mock, TOOLBOX_V3, _clone

TOOLBOX_V5 = dict(TOOLBOX_V3, **{"tool.imp": ("untrusted", "draft")})
REASONS_V5 = {"tool.imp": "imported, not reviewed"}
NOT_IN_TOOLBOX = "it is not in the toolbox"


def fingerprint(graph, step_id):
    """the five parts of REQ-CODE-003 of one step of `graph`, hashed"""
    nodes = {n["id"]: n for n in graph["nodes"]}
    node = nodes[step_id]
    data = node.get("data") or {}
    code_text = None
    inputs, outputs = [], []
    for e in graph["edges"]:
        edata = e.get("data") or {}
        if e["to"] == step_id:
            if edata.get("role") == "code":
                code_text = (nodes.get(e["from"], {}).get("data") or {}).get("value")
            else:
                inputs.append(edata.get("as", ""))
        if e["from"] == step_id:
            outputs.append(edata.get("as", ""))
    settings = {k: v for k, v in data.items() if k not in ("type", "toolbox_id")}
    parts = [code_text, data.get("toolbox_id"), settings, sorted(inputs), sorted(outputs)]
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode("utf-8")).hexdigest()


CODE_TOOL = "code.python"                 # not in TOOLBOX_V5: route 18 makes the entry where it is missing (A-422)


class GraphApiV5Mock(GraphApiV3Mock):
    def __init__(self, accounts=None, store="files"):
        super().__init__(accounts, store)
        self.toolbox_entries = dict(TOOLBOX_V5)
        self.reasons = dict(REASONS_V5)
        self._trust = {}                      # (graph ID, step ID) -> the records, oldest first: {fingerprint, by, time} or {taken_back, by, time}

    # --- v5 helpers -------------------------------------------------------------------------------------------------------------
    def _current_trust(self, graph_id, step_id):
        records = self._trust.get((graph_id, step_id), [])
        if records and "fingerprint" in records[-1]:
            return records[-1]
        return None

    def _code_step(self, graph_id, step_id):
        """the node of a code step of the current version: 404 unknown graph or step, 422 `not_code_step`"""
        graph = self._entry(graph_id)["graph"]
        if not isinstance(step_id, str):
            raise ApiError(422, "invalid", detail={"detail": "step"})
        if not any(n["id"] == step_id for n in graph["nodes"]):
            raise ApiError(404, "not_found", detail={"detail": "step"})
        code_edges = [e for e in graph["edges"] if e["to"] == step_id and (e.get("data") or {}).get("role") == "code"]
        data_steps = {n["id"] for n in graph["nodes"] if (n.get("data") or {}).get("type") == "data"}
        if len(code_edges) != 1 or code_edges[0]["from"] not in data_steps:
            raise ApiError(422, "not_code_step", detail={"step": step_id})
        return graph

    def _steps_of(self, graph_id, graph):
        code = {e["to"] for e in graph["edges"] if (e.get("data") or {}).get("role") == "code"}
        out = {}
        for n in graph["nodes"]:
            data = n.get("data") or {}
            info = {"kind": data.get("type", "unknown")}
            if graph.get("kind", "workflow") == "workflow" and info["kind"] in ("transform", "master"):
                entry = self.toolbox_entries.get(data.get("toolbox_id"))
                trust, lifecycle = entry if entry else ("untrusted", None)
                reason = NOT_IN_TOOLBOX if entry is None else (self.reasons.get(data.get("toolbox_id"), "") if trust == "untrusted" else "")
                is_code = n["id"] in code
                info.update(trust=trust, lifecycle=lifecycle, reason=reason, code=is_code, changed_since_trusted=False)
                if is_code:
                    record = self._current_trust(graph_id, n["id"])
                    info["step_trust"] = None if record is None else {"fingerprint": record["fingerprint"], "by": record["by"], "time": record["time"]}
                    if record is not None:
                        info["changed_since_trusted"] = fingerprint(graph, n["id"]) != record["fingerprint"]
            out[n["id"]] = info
        return out

    # --- routes -----------------------------------------------------------------------------------------------------------------
    def read_graph(self, session, graph_id, version=None):
        """route 4 with the v5 fields of `steps` (the marks come from the shown version of the graph)"""
        shown = super().read_graph(session, graph_id, version)
        shown["steps"] = self._steps_of(graph_id, shown["graph"]) if shown["graph"].get("kind", "workflow") == "workflow" else shown["steps"]
        return shown

    def trust_step(self, session, graph_id, step):
        """POST /api/v2/graphs/<id>/trust-step: owner only; the record is written for the step as the current version has it"""
        user = self._user(session, owner=True)
        graph = self._code_step(graph_id, step)
        record = {"fingerprint": fingerprint(graph, step), "by": user, "time": self._now()}
        self._trust.setdefault((graph_id, step), []).append(record)
        return {"graph": graph_id, "step": step, "trusted": True, "fingerprint": record["fingerprint"], "by": user, "time": record["time"]}

    def untrust_step(self, session, graph_id, step):
        """POST /api/v2/graphs/<id>/untrust-step: owner only; the earlier records stay"""
        user = self._user(session, owner=True)
        if not isinstance(step, str):
            raise ApiError(422, "invalid", detail={"detail": "step"})
        if not any(n["id"] == step for n in self._entry(graph_id)["graph"]["nodes"]):
            raise ApiError(404, "not_found", detail={"detail": "step"})
        if self._current_trust(graph_id, step) is None:
            raise ApiError(409, "not_trusted", detail={"step": step})
        record = {"taken_back": True, "by": user, "time": self._now()}
        self._trust[(graph_id, step)].append(record)
        return {"graph": graph_id, "step": step, "trusted": False, "by": user, "time": record["time"]}

    def _code_tool(self, tool):
        """the ID of the code tool, else 422 `not_code_tool`"""
        if tool != CODE_TOOL:
            raise ApiError(422, "not_code_tool", detail={"id": tool})
        return tool

    def trust_tool(self, session, tool):
        """POST /api/v2/toolbox/<id>/trust: owner only; only the code tool; a missing entry is made"""
        user = self._user(session, owner=True)
        self.toolbox_entries[self._code_tool(tool)] = ("trusted", "tested")
        return {"id": tool, "trust": "trusted", "by": user}

    def untrust_tool(self, session, tool):
        """POST /api/v2/toolbox/<id>/untrust: owner only; 409 while it is not trusted"""
        user = self._user(session, owner=True)
        if self.toolbox_entries.get(self._code_tool(tool), ("untrusted", None))[0] != "trusted":
            raise ApiError(409, "not_trusted", detail={"id": tool})
        self.toolbox_entries[tool] = ("untrusted", "tested")
        return {"id": tool, "trust": "untrusted", "by": user}
