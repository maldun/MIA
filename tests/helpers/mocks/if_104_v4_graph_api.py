"""Mock of IF-104 v4, create a graph and the limits for the page (protected, amendment A-400; the v3 mock stays unchanged beside it).

Extends `if_104_v3_graph_api.GraphApiV3Mock` with what v4 adds (`contracts/IF-104-graph-api.md`, section "v4"):
- route 15 `create`: an empty graph of an editable kind as version 1, with the refusals in the contract's order (ID, kind, ID in use, rules and
  record check as a save does); the record of changes holds one `editor` item with no entries and `from_version` `null`;
- the key `limits` of route 1 (`label_chars`, 50 unless a test sets `self.limits`), and the ID limit (64) as `self.limits["id_chars"]`.

Fidelity (beyond the v3 mock's): the ID rule is the contract's (A-408): a text of 1 to the limit characters of `A-Z a-z 0-9 . - _ :`, not `.` or `..`;
a test may add a kind to `self.registry` and `self.profiles` (as TC-API-073 does) to see the rules refusal; the real backend reads the two limits
from its options, the mock from `self.limits` (the contract suite uses the defaults only; the options are checked by TC-API-105).
Test setup (not routes): as v3.
"""
import re

try:
    from .errors import ApiError
    from .if_104_v3_graph_api import GraphApiV3Mock, _keepable
except ImportError:
    from errors import ApiError
    from if_104_v3_graph_api import GraphApiV3Mock, _keepable

# A-408 (D-1084): the safe character set; fullmatch, as "$" would let a trailing newline through
ID_PATTERN = re.compile(r"[A-Za-z0-9._:-]+")
DEFAULT_LIMITS = {"label_chars": 50, "id_chars": 64}


class GraphApiV4Mock(GraphApiV3Mock):
    def __init__(self, accounts=None, store="files"):
        super().__init__(accounts, store)
        self.limits = dict(DEFAULT_LIMITS)

    def me(self, session):
        """route 1 with the key `limits`"""
        out = super().me(session)
        out["limits"] = {"label_chars": self.limits["label_chars"]}
        return out

    def _id_refused(self, graph_id):
        return (not isinstance(graph_id, str) or not ID_PATTERN.fullmatch(graph_id) or len(graph_id) > self.limits["id_chars"]
                or graph_id in (".", ".."))

    def create(self, session, graph_id, kind, description=None):
        """POST /api/v2/graphs: the guards of a write route, then the ID, the kind, the ID in use, the rules and the record check"""
        user = self._user(session, owner=True)
        if self._id_refused(graph_id):
            raise ApiError(422, "invalid", detail={"detail": "id"})
        if not isinstance(kind, str):
            raise ApiError(422, "invalid", detail={"detail": "kind"})
        entry = self._kinds().get(kind)
        if entry is None:
            raise ApiError(422, "unknown_kind", detail={"kind": kind})
        if not entry["editable"]:
            raise ApiError(422, "not_editable", detail={"kind": kind, "reason": entry["reason"]})
        if graph_id in self._graphs:
            raise ApiError(409, "graph_exists")
        graph = {"id": graph_id, "context_graph_id": "", "testbench_id": "", "description": description if isinstance(description, str) else "",
                 "nodes": [], "edges": []}
        if kind != "workflow":
            graph["kind"] = kind
        if kind == "context":
            graph.update(categories=[], relations=[])
        _keepable(graph)
        version = self._put(graph_id, graph, user)
        self._changes[(graph_id, version)] = {"from_version": None, "kind": "editor", "author": user, "time": self._entry(graph_id, version)["time"], "entries": []}
        return {"graph": graph_id, "kind": kind, "version": version}
