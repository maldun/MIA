"""
The record tables and their validation: IF-302, provided to the Storage layer (REQ-RTB-001 to REQ-RTB-006).

All tables are versioned. Deletable are only the records a user may remove (history, memory, tasks, memos) and the run records of the Skill run view, which go with the chat history of their account (skill_runs, IF-302 v8, REQ-RTB-007); votes, accounts, run results, presets, gestures,
source trust, cases, counters and the lifecycle of workflows keep every version. validate() checks what the tables must be able to rely on and nothing else: required fields, the kind and status of a memory record when given, the four vote
categories and the vote value. It never changes a document (a task or memo comes back word for word, FR-28).

G-V4.KOKORO prototype (finding 3): the tables every agent needs are in core_tables.py. This module holds MIA's own (history, memory, votes, tasks, memos, accounts, presets,
gestures, cases, behaviours) and the union view of both that its callers have always had. MIA hands them to the Storage layer as a TableSet (table_set(), namespace "": her records keep their plain names);
any agent does the same: Storage(backend, tables=...) (tests: tests/helpers/mia_agent.py); the layer has no default.
"""

try:
    from . import core_tables
except ImportError:  # used as plain script / in tests
    import core_tables
CHANGE_KINDS, MIGRATE_SOURCES, WORKFLOW_STATUS = core_tables.CHANGE_KINDS, core_tables.MIGRATE_SOURCES, core_tables.WORKFLOW_STATUS      # the names callers took from here
TRANSFORM_LIFECYCLE, TRANSFORM_TRUST = core_tables.TRANSFORM_LIFECYCLE, core_tables.TRANSFORM_TRUST
_is_place, _migrate_entries, _whole_number = core_tables._is_place, core_tables._migrate_entries, core_tables._whole_number

MIA_TABLES = {name: {"versioned": True, "deletable": name in ("history", "memory", "tasks", "memos")}
              for name in ("history", "memory", "votes", "tasks", "memos", "accounts", "presets", "gestures", "cases", "behaviours")}     # cases: proposed benchmark cases (REQ-CHA-016); behaviours: the adaptation counters (REQ-CHA-017, -018)
MIA_REQUIRED = {"cases": ("question", "answer", "status"), "behaviours": ("name", "net", "votes"), "memory": ("text", "source"), "votes": ("user", "subject", "category", "value"), "tasks": ("text",), "memos": ("text",)}
TABLES = {**MIA_TABLES, **core_tables.TABLES}
REQUIRED = {**MIA_REQUIRED, **core_tables.REQUIRED}
CATEGORIES = ("answer_quality", "reactions", "character_behaviour", "service")
MEMORY_KINDS = ("fact", "preference", "commitment")       # IF-302 v2 (REQ-CHA-011): the optional fields `kind` and `status` of a memory record when given; `subject` and `updated` are free
MEMORY_STATUS = ("active", "replaced")


def definitions():
    return {table: dict(rules) for table, rules in TABLES.items()}


def mia_definitions():
    return {table: dict(rules) for table, rules in MIA_TABLES.items()}


def validate(table, doc):
    """None for a valid document, else {"rule": "schema" | "category", "detail"}. A table that is not defined here is a ValueError (ask IF-301)."""
    if table not in TABLES:
        raise ValueError("not a record table: %s" % (table,))
    if table in core_tables.TABLES:
        return core_tables.validate(table, doc)
    return validate_mia(table, doc)


def validate_mia(table, doc):
    """the checks of MIA's own tables"""
    if not isinstance(doc, dict):
        return {"rule": "schema", "detail": "a document must be a mapping"}
    for field in MIA_REQUIRED.get(table, ()):
        if field not in doc:
            return {"rule": "schema", "detail": field}
    if table == "memory":
        for field, allowed in (("kind", MEMORY_KINDS), ("status", MEMORY_STATUS)):
            if field in doc and doc[field] not in allowed:
                return {"rule": "schema", "detail": field}
    if table == "votes":
        if doc["category"] not in CATEGORIES:
            return {"rule": "category", "detail": doc["category"]}
        if type(doc["value"]) is not int or doc["value"] not in (1, -1):      # a bool or a float equal to 1 is no vote value (D-161)
            return {"rule": "schema", "detail": "value"}
    return None


def table_set(table_set_class):
    """MIA's tables as the TableSet of the Storage layer (the class is handed in, so this module imports nothing of the layer)"""
    return table_set_class("mia", mia_definitions(), validate_mia, CATEGORIES, namespace="")      # MIA keeps her plain record names (FR-118, REQ-KOK-011)
