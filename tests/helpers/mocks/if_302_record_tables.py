"""Mock of IF-302 v17, record table definitions and validation (protected; v16, A-241: `graph_changes` of kind `migrate`; v17, A-263: `step_trust`). Complexity 1: static definitions and a pure function.
It stores nothing. The real schemas are written in N-3.3 and tested against the same suite."""

DEFINITIONS = {
    "history": {"versioned": True, "deletable": True}, "memory": {"versioned": True, "deletable": True},
    "votes": {"versioned": True, "deletable": False}, "tasks": {"versioned": True, "deletable": True},
    "memos": {"versioned": True, "deletable": True}, "accounts": {"versioned": True, "deletable": False},
    "presets": {"versioned": True, "deletable": False}, "gestures": {"versioned": True, "deletable": False},
    "runs": {"versioned": True, "deletable": False}, "source_trust": {"versioned": True, "deletable": False},
    "cases": {"versioned": True, "deletable": False}, "behaviours": {"versioned": True, "deletable": False},      # v1 (amendment A-08)
    "workflow_meta": {"versioned": True, "deletable": False},      # v3 (amendment A-15): status, specification and benchmark of a workflow
    "reports": {"versioned": True, "deletable": False},      # v4/v5 (amendments A-23, A-24): the finished report of a task
    "skill_runs": {"versioned": True, "deletable": True},      # v8 (amendment A-141): the record of a skill run, deleted with the chat history of its account
    "transform_meta": {"versioned": True, "deletable": False},      # v10 (amendment A-110): trust and lifecycle of a transform, one record per transform id
    "transforms": {"versioned": True, "deletable": False},      # v11 (amendment A-112): the versioned code of a transform, one record per transform id
    "snapshots": {"versioned": True, "deletable": False},      # v14 (amendment A-161): a named snapshot of the skill set, record id = its name
    "current_versions": {"versioned": True, "deletable": False},      # v13 (amendment A-121): the current-version pointer of an item, record id <kind>/<id>
    "arrangements": {"versioned": True, "deletable": False},      # v15 (amendment A-172): the saved arrangement of a graph, record id = the graph ID
    "step_trust": {"versioned": True, "deletable": False},      # v17 (amendment A-263): the owner's trust in a code step, record id <graph ID>/<step ID>
    "graph_changes": {"versioned": True, "deletable": False},      # v15 (amendment A-172): the record of changes of a graph version, record id <graph ID>/<version>, written once
}
REQUIRED = {"skill_runs": ("run", "skill", "skill_version", "account", "started", "state"), "reports": ("task", "skill", "skill_version", "question", "account", "model_pin", "report"), "workflow_meta": ("status",), "cases": ("question", "answer", "status"), "behaviours": ("name", "net", "votes"),"memory": ("text", "source"), "votes": ("user", "subject", "category", "value"), "tasks": ("text",), "memos": ("text",),
            "runs": ("workflow", "workflow_version", "model_pin", "benchmark_version"),
            "transform_meta": ("trust", "lifecycle"), "transforms": ("id", "version"), "current_versions": ("version",), "snapshots": ("name", "time", "author", "items", "pins"),
            "arrangements": ("graph", "positions"), "graph_changes": ("graph", "version", "from_version", "kind", "entries"),
            "step_trust": ("fingerprint", "by", "time")}
CATEGORIES = ("answer_quality", "reactions", "character_behaviour", "service")
MEMORY_FIELDS = {"kind": ("fact", "preference", "commitment"), "status": ("active", "replaced")}      # v2 (amendment A-10): optional, checked when present
TRANSFORM_META_FIELDS = {"trust": ("untrusted", "trusted"), "lifecycle": ("draft", "tested", "retired")}      # v10 (amendment A-110): exact values, the optional fields are free


def _migrate_entry(entry):
    """v16 (A-241): {n, op: "migrate", source_table, source_id, source_version, source_author, source_time}; a missing or wrong field is named"""
    text = lambda value: isinstance(value, str) and bool(value)      # noqa: E731
    checks = (("n", lambda v: True), ("op", lambda v: v == "migrate"), ("source_table", lambda v: v in ("workflows", "context_graphs")),
              ("source_id", text), ("source_version", lambda v: type(v) is int and v >= 1), ("source_author", text),
              ("source_time", lambda v: isinstance(v, str)))
    for field, ok in checks:
        if field not in entry or not ok(entry[field]):
            return {"rule": "schema", "detail": field}
    return None


class RecordTablesMock:
    def definitions(self):
        return {t: dict(d) for t, d in DEFINITIONS.items()}

    def validate(self, table, doc):
        if table not in DEFINITIONS:
            raise ValueError("not a record table: %s" % table)
        if not isinstance(doc, dict):      # v6 (amendment A-61): in every table, also those without a required field
            return {"rule": "schema", "detail": "a document must be a mapping"}
        for field in REQUIRED.get(table, ()):
            if field not in doc:
                return {"rule": "schema", "detail": field}
        if table == "memory":
            for field, allowed in MEMORY_FIELDS.items():
                if field in doc and doc[field] not in allowed:
                    return {"rule": "schema", "detail": field}
        if table == "transform_meta":
            for field, allowed in TRANSFORM_META_FIELDS.items():
                if doc[field] not in allowed:
                    return {"rule": "schema", "detail": field}
        if table == "transforms":      # v11 (amendment A-112): inputs, outputs and code are free, an empty, missing or null code is valid
            if not isinstance(doc["id"], str) or not doc["id"]:
                return {"rule": "schema", "detail": "id"}
            if type(doc["version"]) is not int or doc["version"] < 1:      # a bool or a float is no version number (as for the vote value)
                return {"rule": "schema", "detail": "version"}
        if table == "snapshots":      # v14 (A-161): name a non-empty text, items a list, pins a mapping; other fields are kept, never refused
            if not isinstance(doc["name"], str) or not doc["name"]:
                return {"rule": "schema", "detail": "name"}
            if not isinstance(doc["items"], list):
                return {"rule": "schema", "detail": "items"}
            if not isinstance(doc["pins"], dict):
                return {"rule": "schema", "detail": "pins"}
        if table == "arrangements":      # v15 (A-172): graph a non-empty text, positions a mapping of step ID -> {x, y} integers; other fields are kept
            if not isinstance(doc["graph"], str) or not doc["graph"]:
                return {"rule": "schema", "detail": "graph"}
            places = doc["positions"]
            if not isinstance(places, dict) or not all(isinstance(xy, dict) and all(type(xy.get(k)) is int for k in ("x", "y")) for xy in places.values()):
                return {"rule": "schema", "detail": "positions"}
        if table == "step_trust":      # v17 (A-263): fingerprint a non-empty text or None (trust taken back), by and time non-empty texts; other fields are kept
            if doc["fingerprint"] is not None and (not isinstance(doc["fingerprint"], str) or not doc["fingerprint"]):
                return {"rule": "schema", "detail": "fingerprint"}
            for field in ("by", "time"):
                if not isinstance(doc[field], str) or not doc[field]:
                    return {"rule": "schema", "detail": field}
        if table == "graph_changes":      # v15 (A-172): the record of a version; entries are kept as given (IF-104 v2 defines them)
            if not isinstance(doc["graph"], str) or not doc["graph"]:
                return {"rule": "schema", "detail": "graph"}
            for field in ("version", "from_version"):
                lowest = 0 if field == "from_version" and type(doc["version"]) is int and doc["version"] == 1 else 1      # v16 (A-241): a moved version 1 has none before it
                if type(doc[field]) is not int or doc[field] < lowest:
                    return {"rule": "schema", "detail": field}
            if doc["kind"] not in ("editor", "derived", "restore", "migrate"):
                return {"rule": "schema", "detail": "kind"}
            if not isinstance(doc["entries"], list):
                return {"rule": "schema", "detail": "entries"}
            if doc["kind"] == "migrate":      # v16 (A-241): exactly one entry, naming the old record the version came from
                if len(doc["entries"]) != 1 or not isinstance(doc["entries"][0], dict):
                    return {"rule": "schema", "detail": "entries"}
                return _migrate_entry(doc["entries"][0])
        if table == "current_versions" and (type(doc["version"]) is not int or doc["version"] < 1):      # v13 (A-121): a bool or a float is no version number; other fields are kept, never refused
            return {"rule": "schema", "detail": "version"}
        if table == "workflow_meta" and doc["status"] not in ("draft", "tested", "trusted", "retired"):
            return {"rule": "schema", "detail": "status"}
        if table == "votes" and doc["category"] not in CATEGORIES:
            return {"rule": "category", "detail": doc["category"]}
        if table == "votes" and (type(doc["value"]) is not int or doc["value"] not in (1, -1)):      # v6 (A-61): a bool or a float equal to 1 is no vote value
            return {"rule": "schema", "detail": "value"}
        return None
