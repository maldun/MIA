"""The profile table of IF-104 v3 route 12 `kinds` (N-2.1, G-V4.EDIT, A-210): per kind of graph what the editor needs to build its forms.

The registry of kinds (rules, runs) stays graph_rule_set's (IF-301); this module adds the editor's profile of each kind (REQ-API-069 to 072).
A field is IF-301 v6's field language plus the form keys of IF-104 v3 (`label`, `message`, `list`, `filter`, `start` on a type).
The field lists stay here until G-V4.CONTEXT's IF-301 v6 gives them (D-614 (2)).
"""
import copy

try:
    from . import graph_rule_set
except ImportError:
    import graph_rule_set

NO_PROFILE = "The editor has no description of this kind of graph."      # REQ-API-071
UNKNOWN_REASON = "The program does not know this kind of graph."

_TOOL = {"name": "toolbox_id", "label": "tool (toolbox entry)", "input": "choice", "list": "toolbox", "required": True, "keep_unknown": True}
# REQ-API-070, TR-EDIT-001: the forms of prototype round 02, unchanged (round 05 finding 1)
_WORKFLOW = {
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
}
# REQ-API-067: the step types are the categories of the graph's own header; every step and connection needs a source note, a connection a relation
# of the header (labels and messages of prototype round 06)
_SOURCE = {"name": "source", "label": "source note (where this comes from)", "input": "text", "required": True,
           "message": "Every item needs a source note."}
_CONTEXT = {
    "editable": True,
    "types_from": "header",
    "node_types": [],
    "node_fields": [_SOURCE],
    "connection_fields": [{"name": "relation", "label": "relation", "input": "choice", "list": "relations", "required": True,
                           "message": "A connection needs a relation."}, _SOURCE],
}
PROFILES = {"workflow": _WORKFLOW, "context": _CONTEXT}
# REQ-API-071, ASM-11: a new kind of the registry is safe before its profile exists
_NOT_DESCRIBED = {"editable": False, "reason": NO_PROFILE, "node_types": [], "connection_fields": []}


def kinds_answer():
    """the answer of GET /api/v2/kinds: {"kinds": {kind: entry}, "unknown_reason": text} (REQ-API-069).
    The registry is read on every call, so a kind added to it is answered at once (as not editable until it has a profile)."""
    out = {}
    for kind, entry in graph_rule_set.kinds().items():
        out[kind] = {"rules": list(entry["rules"]), "runs": entry["runs"], **copy.deepcopy(PROFILES.get(kind, _NOT_DESCRIBED))}
    return {"kinds": out, "unknown_reason": UNKNOWN_REASON}
