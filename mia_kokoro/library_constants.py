# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the library of nodes and pipelines: kinds, statuses, limits, SQL."""

import re
from types import MappingProxyType
from typing import Final

NODE_KINDS: Final = ("model", "tool", "code", "script", "ask_user")
STATUSES: Final = ("draft", "tested", "trusted", "retired")
# what a selection and an unversioned reference may use
USABLE: Final = ("tested", "trusted")
COST_CLASSES: Final = ("cheap", "normal", "expensive")
SAFETY_FLAGS: Final = ("reads_web", "runs_code")
SEVERITIES: Final = ("info", "warn", "error")
ID_RE: Final = re.compile(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*")
LOCAL_ID_RE: Final = re.compile(r"[A-Za-z][\w\-]{0,39}")
NODE_KEYS: Final = frozenset(
    {
        "id",
        "version",
        "kind",
        "title",
        "description",
        "tags",
        "applies_to",
        "inputs",
        "outputs",
        "params",
        "body",
        "needs",
        "cost",
        "safety",
        "status",
        "origin",
        "rule",
    }
)
PIPELINE_KEYS: Final = frozenset(
    {
        "id",
        "version",
        "title",
        "description",
        "goal",
        "tags",
        "applies_to",
        "cost_class",
        "result",
        "nodes",
        "inputs",
        "needs",
        "cost",
        "status",
        "origin",
    }
)
# the body field that each kind of node must have
BODY_FIELD: Final = MappingProxyType(
    {
        "model": "template",
        "tool": "tool",
        "code": "function",
        "script": "script",
        "ask_user": "question",
    }
)
# the fields a node of a pipeline may have
USE_KEYS: Final = frozenset(
    {
        "id",
        "use",
        "params",
        "wire",
        "output",
        "plain",
        "on_error",
        "default",
        "tainted",
        "stakes",
    }
)
# the keys of a node of a pipeline that go to the node of the graph as they are
COPIED_KEYS: Final = ("output", "plain", "on_error", "default")
# the body keys of a model node and the keys they have in the graph
MODEL_BODY_KEYS: Final = (
    ("system", "system"),
    ("schema", "schema_def"),
    ("retries", "retries"),
)
# the nodes of a pipeline whose children are lists of nodes
CHILD_KEYS: Final = ("body", "then", "else")

MIN_RUNS_FOR_STATS: Final = 3  # fewer measured runs do not count in a selection
HASH_DIGITS: Final = 16  # hex digits of the content hash that are kept
HASH_VERSION: Final = "2:"  # marks this form of the hash
SECONDS_CAP: Final = 600  # the cost in seconds that counts against a candidate at most
SECONDS_SCALE: Final = 6000.0  # ... divided by this (a candidate of 600 s loses 0.1)
SCORE_DIGITS: Final = 4
SIMILAR_LIMIT: Final = 5  # cases that similar_cases returns at most
TIME_FORMAT: Final = "%Y-%m-%dT%H:%M:%SZ"
STATUS_FILE: Final = "status.json"

INDEX_SCHEMA: Final = """
    CREATE TABLE IF NOT EXISTS entries (ref TEXT PRIMARY KEY, id TEXT, version INTEGER,
        type TEXT, kind TEXT, title TEXT, status TEXT, tags TEXT, applies_to TEXT,
        cost TEXT, safety TEXT, source TEXT, path TEXT);
    CREATE TABLE IF NOT EXISTS deps (pipeline TEXT, node TEXT);
    CREATE TABLE IF NOT EXISTS seen (ref TEXT PRIMARY KEY, hash TEXT);
    CREATE TABLE IF NOT EXISTS stats (ref TEXT, task TEXT, runs INTEGER, ok INTEGER,
        errors INTEGER, seconds REAL, PRIMARY KEY (ref, task));
    CREATE TABLE IF NOT EXISTS cases (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT,
        task TEXT, text TEXT, tags TEXT, applied TEXT, verdict TEXT, outcome TEXT);
"""
INSERT_ENTRY: Final = "INSERT INTO entries VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)"
SELECT_STATS: Final = (
    "SELECT SUM(runs) r, SUM(ok) o, SUM(errors) e, SUM(seconds) s"
    " FROM stats WHERE ref=?"
)
SELECT_STATS_TASK: Final = SELECT_STATS + " AND task=?"
SELECT_CASES: Final = "SELECT * FROM cases ORDER BY id DESC"
SELECT_CASES_TASK: Final = "SELECT * FROM cases WHERE task=? ORDER BY id DESC"
INSERT_CASE: Final = (
    "INSERT INTO cases (at, task, text, tags, applied, verdict, outcome)"
    " VALUES (?,?,?,?,?,?,?)"
)

# Library.select: the options that may be given by position, in their order
SELECT_POSITIONAL: Final = (
    "tags",
    "applies_to",
    "max_seconds",
    "max_tokens",
    "tools",
    "sandbox",
    "allow_web",
    "allow_code",
    "task",
    "statuses",
)

# Library.add_case: the options that may be given by position, in their order
CASE_POSITIONAL: Final = ("verdict", "outcome")
