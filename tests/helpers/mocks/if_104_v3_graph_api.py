"""Mock of IF-104 v3, the editor's routes of the graph API (protected, amendment A-210; the v2 mock stays unchanged beside it).

Extends `if_104_v2_graph_api.GraphApiV2Mock` with what v3 adds (`contracts/IF-104-graph-api.md`, section "v3"):
- route 12 `kinds` (any session) from the registry of kinds and the editor's profiles; route 13 `toolbox` (any session); route 14 `copy_step`;
- the header fields `categories`, `relations`, `budget` of a context graph in the graph body of check and save, refused for any other kind;
- the entry `change_header` (derived, and accepted in an editor's list), one per changed header field or description; an editor's entry plays
  back only for a header target of the stored kind and from its stored `before` (interpretation, A-213, D-682);
- the guard of a kind the editor cannot change on save, restore and copy (`unknown_kind`, `not_editable`), before any other check of the body;
  on copy the two kinds (`kinds_differ`) and the target's guard come before the name and `same_graph` (A-270, D-804);
- since A-230 (G-V4.CONTEXT, D-655, D-656): the `context` entry of CONTEXT (editable, `types_from`, `node_fields`, the relation and the source
  note of a connection; REQ-API-067), the eight rules of IF-301 v6 for a context graph, and the record check's refusal in route 8 (golden 17).

Fidelity (beyond the v2 mock's, which hold here too: three rules, no record checks, a counter for the time):
- the registry of kinds is a fixed copy of IF-301 v4 `kinds()` (REGISTRY); a test may add a kind to `self.registry` (TC-API-073);
- the profiles are the ones of the contract's golden 9 (PROFILES; the workflow entry as TR-EDIT-001, the context entry as REQ-API-067);
- the toolbox is TOOLBOX_V3 (id -> trust, lifecycle); `retired` entries are left out of route 13, `controller` is an ID starting with `control.`;
- a workflow graph gets v2's three rules (the mock does not know `duplicate_connection` for it); a context graph gets the eight rules of IF-301 v6
  as the v6 mock reports them (`RuleSetV6Mock`, A-230);
- the record check (routes 8 to 10): only the steps of a workflow graph, against the v6 mock's `check_record` (a `transform` or `master` step
  with an empty `toolbox_id` is `schema_break toolbox_id`); route 8 names it as `refused` only when no rule is broken, as Keep would (golden 17).
Test setup (not routes): as v2, plus `seed` takes a graph of any `kind` (a kind the registry does not know is stored as a newer program would).
"""
import copy

try:
    from .errors import ApiError
    from .if_104_v2_graph_api import GraphApiV2Mock, apply_change, canonical as canonical_v2, derive as derive_v2, rule_report as rule_report_v2
    from .if_301_graph_tables_v6 import GraphTablesV6Mock, RuleSetV6Mock, CONTEXT_RULES
except ImportError:
    from errors import ApiError
    from if_104_v2_graph_api import GraphApiV2Mock, apply_change, canonical as canonical_v2, derive as derive_v2, rule_report as rule_report_v2
    from if_301_graph_tables_v6 import GraphTablesV6Mock, RuleSetV6Mock, CONTEXT_RULES

REGISTRY = {"workflow": {"rules": ["step_identity", "step_kind", "connection_endpoints", "duplicate_connection", "adjacency", "single_writer",
                                   "stop_limit", "cycle"], "runs": True},
            "context": {"rules": list(CONTEXT_RULES), "runs": False}}
NO_PROFILE = "The editor has no description of this kind of graph."
UNKNOWN_REASON = "The program does not know this kind of graph."
# REQ-API-067 (A-230): the source note every step and connection carries, and the relation of a connection from the header's relations;
# the labels and messages are those of prototype round 06 (graph_profiles_proto._CONTEXT at 079eb7e9, D-645)
SOURCE = {"name": "source", "label": "source note (where this comes from)", "input": "text", "required": True,
          "message": "Every item needs a source note."}
RELATION = {"name": "relation", "label": "relation", "input": "choice", "list": "relations", "required": True,
            "message": "A connection needs a relation."}
CONTEXT_PROFILE = {"editable": True, "types_from": "header", "node_types": [], "node_fields": [SOURCE], "connection_fields": [RELATION, SOURCE]}
_TOOL = {"name": "toolbox_id", "label": "tool (toolbox entry)", "input": "choice", "list": "toolbox", "required": True, "keep_unknown": True}
PROFILES = {
    "workflow": {
        "editable": True,
        "node_types": [
            {"type": "data", "name": "data step", "start": {"type": "data"}, "closed": True,
             "fields": [{"name": "value", "label": "value (JSON)", "input": "json"},
                        {"name": "parameters", "label": "parameters (JSON object)", "input": "json", "object": True}]},
            {"type": "transform", "name": "processing step", "start": {"type": "transform", "toolbox_id": ""}, "closed": True,
             "fields": [dict(_TOOL, filter={"controller": False}, message="A processing step needs a tool.")]},
            {"type": "master", "name": "loop-controlling step", "start": {"type": "master", "toolbox_id": "", "stop": {"max_repetitions": 1}}, "closed": True,
             "fields": [dict(_TOOL, filter={"controller": True}, message="A loop-controlling step needs a tool."),
                        {"name": "stop.max_repetitions", "label": "stop after repetitions", "input": "number", "above": 0, "whole": True},
                        {"name": "stop.max_seconds", "label": "stop after seconds", "input": "number", "above": 0},
                        {"name": "task", "label": "task (JSON object)", "input": "json", "object": True}],
             "need_one_of": [{"fields": ["stop.max_repetitions", "stop.max_seconds"],
                              "message": "A loop-controlling step needs a limit: repetitions or seconds."}]},
        ],
        "connection_fields": [{"name": "role", "label": "role", "input": "choice", "options": ["", "settings", "order", "code"]},
                              {"name": "as", "label": "name", "input": "text"}],
    },
    "context": CONTEXT_PROFILE,
}
HEADER_FIELDS = {"context": ("categories", "relations", "budget")}
TOOLBOX_V3 = {"check.number": ("trusted", "tested"), "control.loop": ("trusted", "tested"), "control.wait": ("trusted", "tested"),
              "tool.a": ("trusted", "draft"), "tool.old": ("trusted", "retired")}
OPS_V3 = ("add_step", "remove_step", "change_step", "add_connection", "remove_connection", "change_connection", "change_header")


def _clone(x):
    return copy.deepcopy(x)


def rule_report(graph):
    """the rule report of the graph's kind: v2's three rules for a workflow graph, IF-301 v6's eight for a context graph (A-230)"""
    if graph.get("kind") == "context":
        return RuleSetV6Mock().rule_report(graph)
    return rule_report_v2(graph)


def record_refusal(graph):
    """the first refusal of the record check of the graph's steps ({"rule", "detail"}), or None: only the steps of a workflow graph
    (the rules of a context graph name what its record checks would refuse, IF-301 v6)"""
    if graph.get("kind", "workflow") != "workflow":
        return None
    tables = GraphTablesV6Mock()
    for node in graph["nodes"]:
        refused = tables.check_record("graph_nodes", {"id": "%s/%s" % (graph.get("id", "g"), node.get("id")), "data": node.get("data")})
        if refused:
            return refused
    return None


def _keepable(graph):
    """refuses a graph as Keep does: the rules first (rules_broken), then the record check (refused)"""
    broken = rule_report(graph)
    if broken:
        raise ApiError(422, "rules_broken", detail={"rules": broken})
    refused = record_refusal(graph)
    if refused:
        raise ApiError(422, "refused", rule=refused["rule"], detail={"detail": refused["detail"]})


def header_of(graph):
    """the description and the header fields of the graph's kind: what `change_header` entries are about"""
    out = {"description": graph.get("description")}
    for field in HEADER_FIELDS.get(graph.get("kind", "workflow"), ()):
        out[field] = graph.get(field)
    return out


def canonical(graph):
    """v2's canonical form plus the header fields, so a header-only change is a change"""
    return canonical_v2(graph) + repr(sorted((k, repr(v)) for k, v in header_of(graph).items() if k != "description"))


def derive(before, after):
    """v2's derived entries, then one `change_header` per changed field (description first, then the header fields in contract order)"""
    entries = derive_v2(before, after)
    old, new = header_of(before), header_of(after)
    for field in ("description",) + HEADER_FIELDS.get(after.get("kind", "workflow"), ()):
        if old.get(field) != new.get(field):
            entries.append({"op": "change_header", "target": field, "before": _clone(old.get(field)), "after": _clone(new.get(field)), "reason": None})
    return entries


def replay(graph, change):
    """v2's play-back of one entry, plus `change_header`: only a header target of the graph's kind, and only from its stored value
    (IF-104 v3 interpretation, A-213, D-682; ValueError otherwise, which the save answers `changes_do_not_match`)"""
    if change.get("op") != "change_header":
        return apply_change(graph, change)
    stored = header_of(graph)
    if change.get("target") not in stored or change.get("before") != stored[change["target"]]:
        raise ValueError("change_header %r does not fit" % (change.get("target"),))
    out = _clone(graph)
    if change["after"] is None:
        out.pop(change["target"], None)
    else:
        out[change["target"]] = _clone(change["after"])
    return out


class GraphApiV3Mock(GraphApiV2Mock):
    def __init__(self, accounts=None, store="files"):
        super().__init__(accounts, store)
        self.registry = _clone(REGISTRY)
        self.profiles = _clone(PROFILES)
        self.toolbox_entries = dict(TOOLBOX_V3)

    # --- v3 helpers -------------------------------------------------------------------------------------------------------------
    def _kinds(self):
        out = {}
        for kind, entry in self.registry.items():
            profile = self.profiles.get(kind, {"editable": False, "reason": NO_PROFILE, "node_types": [], "connection_fields": []})
            out[kind] = {"rules": list(entry["rules"]), "runs": entry["runs"], **_clone(profile)}
        return out

    def _guard(self, graph_id):
        """the kind of the stored graph against the kinds answer: unknown_kind or not_editable before any check of the body"""
        kind = self._entry(graph_id)["graph"].get("kind", "workflow")
        entry = self._kinds().get(kind)
        if entry is None:
            raise ApiError(422, "unknown_kind", detail={"kind": kind})
        if not entry["editable"]:
            raise ApiError(422, "not_editable", detail={"kind": kind, "reason": entry["reason"]})
        return kind

    def _sent(self, graph_id, body_graph):
        stored = self._entry(graph_id)["graph"]
        sent = super()._sent(graph_id, body_graph)
        allowed = HEADER_FIELDS.get(stored.get("kind", "workflow"), ())
        for field in ("categories", "relations", "budget"):
            if field in body_graph and field not in allowed:
                raise ApiError(400, "bad_request", detail={"field": field})
            if field in allowed and field in body_graph:
                sent[field] = _clone(body_graph[field])
        return sent

    # --- v3 routes --------------------------------------------------------------------------------------------------------------
    def kinds(self, session):
        """GET /api/v2/kinds: any session; answers without the store (rules only from IF-301)"""
        if session not in self._sessions:
            raise ApiError(401, "unauthenticated")
        return {"kinds": self._kinds(), "unknown_reason": UNKNOWN_REASON}

    def toolbox(self, session):
        """GET /api/v2/toolbox: any session; every entry that is not retired, sorted by ID"""
        self._user(session)
        return [{"id": tid, "trust": trust, "lifecycle": lifecycle, "controller": tid.startswith("control.")}
                for tid, (trust, lifecycle) in sorted(self.toolbox_entries.items()) if lifecycle != "retired"]

    def check(self, session, graph_id, graph):
        """route 8: the rule report; with no rule broken, the record check's refusal as `refused` (golden 17, TD-120's target, D-656)"""
        self._user(session, owner=True)
        sent = self._sent(graph_id, graph)
        rules = rule_report(sent)
        refused = None if rules else record_refusal(sent)
        return {"rules": rules, **({"refused": refused} if refused else {})}

    def save(self, session, graph_id, graph, expected_version=None, changes=None):
        user = self._user(session, owner=True)
        self._guard(graph_id)
        current = self._entry(graph_id)
        sent = self._sent(graph_id, graph)
        if expected_version is not None and expected_version != current["version"]:
            raise ApiError(409, "conflict", detail={"current": current["version"]})
        _keepable(sent)
        if changes is not None:
            try:
                if not isinstance(changes, list) or any(not isinstance(c, dict) or c.get("op") not in OPS_V3 for c in changes):
                    raise ValueError("not a list of entries")
                replayed = current["graph"]
                for c in changes:
                    replayed = replay(replayed, c)
            except (ValueError, KeyError, TypeError):
                raise ApiError(422, "changes_do_not_match")
            if canonical(replayed) != canonical(sent):
                raise ApiError(422, "changes_do_not_match")
            entries, kind = [{"op": c["op"], "target": c["target"], "before": c.get("before"), "after": c.get("after"),
                              "reason": c["reason"].strip() if isinstance(c.get("reason"), str) and c["reason"].strip() else None} for c in changes], "editor"
        else:
            entries, kind = derive(current["graph"], sent), "derived"
        if canonical(sent) == canonical(current["graph"]):
            return {"version": current["version"], "changed": False, "logged": None, "entries": len(entries)}
        version = self._put(graph_id, sent, user)
        self._record(graph_id, current["version"], version, kind, entries, user)
        return {"version": version, "changed": True, "logged": True, "entries": len(entries)}

    def restore(self, session, graph_id, version, reason=None):
        self._user(session, owner=True)
        self._guard(graph_id)
        _keepable(self._entry(graph_id, version)["graph"])
        return super().restore(session, graph_id, version, reason)

    def copy_step(self, session, graph_id, step, target, name=None, version=None):
        """POST /api/v2/graphs/<id>/copy-step, the refusals in one fixed order (D-611 (6)): the texts step and target, the two graphs, the
        kinds (differing, unknown, not editable) before any other check of the body, then the name, the same graph, the step, the name taken,
        the rules (IF-104 v3 "Kinds the editor cannot change", REQ-API-098; the order of A-270, D-804)"""
        user = self._user(session, owner=True)
        if not isinstance(step, str) or not isinstance(target, str):
            raise ApiError(422, "invalid", detail={"detail": "step and target"})
        source = self._entry(graph_id, version)["graph"]
        goal = self._entry(target)
        from_kind, to_kind = source.get("kind", "workflow"), goal["graph"].get("kind", "workflow")
        if from_kind != to_kind:
            raise ApiError(422, "kinds_differ", detail={"from_kind": from_kind, "to_kind": to_kind})
        self._guard(target)
        if name is not None and (not isinstance(name, str) or not name or "/" in name):
            raise ApiError(422, "invalid", detail={"detail": "name"})
        if target == graph_id:
            raise ApiError(422, "same_graph")
        node = next((n for n in source["nodes"] if n["id"] == step), None)
        if node is None:
            raise ApiError(404, "not_found", detail={"detail": "step"})
        new_id = name if name is not None else step
        if any(n["id"] == new_id for n in goal["graph"]["nodes"]):
            raise ApiError(409, "name_taken", detail={"name": new_id})
        after = _clone(goal["graph"])
        after["nodes"].append({"id": new_id, "data": _clone(node.get("data") or {})})
        broken = rule_report(after)
        if broken:
            raise ApiError(422, "rules_broken", detail={"rules": broken})
        new_version = self._put(target, after, user)
        self._record(target, goal["version"], new_version, "editor",
                     [{"op": "add_step", "target": new_id, "before": None, "after": _clone(node.get("data") or {}), "reason": None}], user)
        return {"graph": target, "step": new_id, "version": new_version, "changed": True}
