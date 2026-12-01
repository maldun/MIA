"""
The record tables and their validation: IF-302, provided to the Storage layer (REQ-RTB-001 to REQ-RTB-006).

All tables are versioned. Deletable are only the records a user may remove (history, memory, tasks, memos) and the run records of the Skill run view, which go with the chat history of their account (skill_runs, IF-302 v8, REQ-RTB-007); votes, accounts, run results, presets, gestures,
source trust, cases, counters and the lifecycle of workflows keep every version. validate() checks what the tables must be able to rely on and nothing else: required fields, the kind and status of a memory record when given, the four vote
categories and the vote value. It never changes a document (a task or memo comes back word for word, FR-28).
"""

TABLES = {name: {"versioned": True, "deletable": name in ("history", "memory", "tasks", "memos", "skill_runs")}
          for name in ("history", "memory", "votes", "tasks", "memos", "accounts", "presets", "gestures", "runs", "source_trust", "cases", "behaviours", "workflow_meta", "reports", "skill_runs", "transform_meta", "transforms", "current_versions", "snapshots", "arrangements", "graph_changes")}     # reports: the finished report of a task (REQ-WFM-038); cases: proposed benchmark cases (REQ-CHA-016); behaviours: the adaptation counters (REQ-CHA-017, -018)
REQUIRED = {"skill_runs": ("run", "skill", "skill_version", "account", "started", "state"), "reports": ("task", "skill", "skill_version", "question", "account", "model_pin", "report"), "workflow_meta": ("status",), "transform_meta": ("trust", "lifecycle"), "transforms": ("id", "version"), "current_versions": ("version",), "snapshots": ("name", "time", "author", "items", "pins"), "arrangements": ("graph", "positions"), "graph_changes": ("graph", "version", "from_version", "kind", "entries"), "cases": ("question", "answer", "status"), "behaviours": ("name", "net", "votes"), "memory": ("text", "source"), "votes": ("user", "subject", "category", "value"), "tasks": ("text",), "memos": ("text",),
            "runs": ("workflow", "workflow_version", "model_pin", "benchmark_version")}
CATEGORIES = ("answer_quality", "reactions", "character_behaviour", "service")
MEMORY_KINDS = ("fact", "preference", "commitment")       # IF-302 v2 (REQ-CHA-011): the optional fields `kind` and `status` of a memory record; `subject` and `updated` are free
MEMORY_STATUS = ("active", "replaced")
WORKFLOW_STATUS = ("draft", "tested", "trusted", "retired")      # IF-302 v3 (REQ-WFM-002): the lifecycle of a workflow; its specification and benchmark are free
TRANSFORM_TRUST = ("untrusted", "trusted")      # IF-302 v10 (A-110, REQ-RTB-008): trust and lifecycle of a transform; reason, evidence, baseline_allowed, shipped, changed_by are free
TRANSFORM_LIFECYCLE = ("draft", "tested", "retired")
CHANGE_KINDS = ("editor", "derived", "restore", "migrate")      # IF-302 v15 (A-172, REQ-RTB-011): `before_the_record` is only an answer of the changes route, never stored; v16 (A-241): `migrate`
MIGRATE_SOURCES = ("workflows", "context_graphs")      # IF-302 v16 (A-241, REQ-RTB-040): the old tables a moved graph version comes from


def _whole_number(value, least):
    return type(value) is int and value >= least      # a bool or a float is no number here, as for the vote value


def _is_place(place):
    return isinstance(place, dict) and set(place) == {"x", "y"} and all(type(place[k]) is int for k in ("x", "y"))


def _migrate_entries(entries):
    """IF-302 v16 (REQ-RTB-040): exactly one entry naming the old record a moved version came from; `n` must be there, its value is not checked
    (golden 6 and the mock, A-244)"""
    if len(entries) != 1 or not isinstance(entries[0], dict):
        return {"rule": "schema", "detail": "entries"}
    entry = entries[0]
    checks = (("n", lambda v: True), ("op", lambda v: v == "migrate"), ("source_table", lambda v: v in MIGRATE_SOURCES),
              ("source_id", lambda v: isinstance(v, str) and v != ""), ("source_version", lambda v: _whole_number(v, 1)),
              ("source_author", lambda v: isinstance(v, str) and v != ""), ("source_time", lambda v: isinstance(v, str)))
    for field, ok in checks:
        if field not in entry or not ok(entry[field]):
            return {"rule": "schema", "detail": field}
    return None


def definitions():
    return {table: dict(rules) for table, rules in TABLES.items()}


def validate(table, doc):
    """None for a valid document, else {"rule": "schema" | "category", "detail"}. A table that is not defined here is a ValueError (ask IF-301)."""
    if table not in TABLES:
        raise ValueError("not a record table: %s" % (table,))
    required = REQUIRED.get(table, ())
    if not isinstance(doc, dict):
        return {"rule": "schema", "detail": "a document must be a mapping"}
    for field in required:
        if field not in doc:
            return {"rule": "schema", "detail": field}
    if table == "memory":
        for field, allowed in (("kind", MEMORY_KINDS), ("status", MEMORY_STATUS)):
            if field in doc and doc[field] not in allowed:
                return {"rule": "schema", "detail": field}
    if table == "workflow_meta" and doc["status"] not in WORKFLOW_STATUS:
        return {"rule": "schema", "detail": "status"}
    if table == "transform_meta":
        for field, allowed in (("trust", TRANSFORM_TRUST), ("lifecycle", TRANSFORM_LIFECYCLE)):
            if doc[field] not in allowed:
                return {"rule": "schema", "detail": field}
    if table == "transforms":      # IF-302 v11 (A-112, REQ-RTB-009): inputs, outputs and code are free (a missing, empty or null code is a stub); the toolbox checks the exchange form
        if not isinstance(doc["id"], str) or not doc["id"]:
            return {"rule": "schema", "detail": "id"}
        if type(doc["version"]) is not int or doc["version"] < 1:      # a bool or a float is no version number, as for the vote value
            return {"rule": "schema", "detail": "version"}
    if table == "current_versions":      # IF-302 v13 (A-121, REQ-WFM-064): the pointer of an item to its current version; every other field is kept as given and never refused
        if type(doc["version"]) is not int or doc["version"] < 1:      # a bool or a float is no version number; that the version exists is checked by the library before the write
            return {"rule": "schema", "detail": "version"}
    if table == "snapshots":      # IF-302 v14 (A-161, REQ-WFM-061): written once, never deleted; the item list and the pins are checked by their type only, every other field is kept
        if not isinstance(doc["name"], str) or not doc["name"]:
            return {"rule": "schema", "detail": "name"}
        if not isinstance(doc["items"], list):
            return {"rule": "schema", "detail": "items"}
        if not isinstance(doc["pins"], dict):
            return {"rule": "schema", "detail": "pins"}
    if table == "arrangements":      # IF-302 v15 (A-172, REQ-RTB-010): one record per graph, a new version per save; other fields are kept
        if not isinstance(doc["graph"], str) or not doc["graph"]:
            return {"rule": "schema", "detail": "graph"}
        positions = doc["positions"]
        if not isinstance(positions, dict) or not all(isinstance(step, str) and _is_place(place) for step, place in positions.items()):
            return {"rule": "schema", "detail": "positions"}
    if table == "graph_changes":      # IF-302 v15 (A-172, REQ-RTB-011): written once per kept graph version (checked by the graph API, D-435); entries are IF-104 v2's
        if not isinstance(doc["graph"], str) or not doc["graph"]:
            return {"rule": "schema", "detail": "graph"}
        if not _whole_number(doc["version"], 1):
            return {"rule": "schema", "detail": "version"}
        if not _whole_number(doc["from_version"], 0 if doc["version"] == 1 else 1):      # v16: the first moved version has no version before it
            return {"rule": "schema", "detail": "from_version"}
        if doc["kind"] not in CHANGE_KINDS:
            return {"rule": "schema", "detail": "kind"}
        if not isinstance(doc["entries"], list):
            return {"rule": "schema", "detail": "entries"}
        if doc["kind"] == "migrate":
            return _migrate_entries(doc["entries"])
    if table == "votes":
        if doc["category"] not in CATEGORIES:
            return {"rule": "category", "detail": doc["category"]}
        if type(doc["value"]) is not int or doc["value"] not in (1, -1):      # a bool or a float equal to 1 is no vote value (D-161)
            return {"rule": "schema", "detail": "value"}
    return None
