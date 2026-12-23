# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The library of nodes and pipelines (ui/REQUIREMENTS_CORE.md 4a).

Reusable, versioned, documented entries from which a task pulls what it needs.

  library/nodes/<id>/<version>.json        a node: one reusable step with a declared
                                           interface (check, view, tool, code ...)
  library/pipelines/<id>/<version>.json    a pipeline: a graph that wires nodes by
                                           reference ({"id", "use": "check.x@2",
                                           "params", "wire"})
  data/library/...                         the same structure for the entries of the
                                           user and of models, plus status.json
                                           (decisions about status)
  data/library.sqlite                      the index: searchable fields, dependencies,
                                           statistics, cases. Built from the files, can
                                           be deleted any time.

Files are the truth. A version is immutable (a changed entry is a new version); what can
change is the status (draft, tested, trusted, retired), which is kept in
data/library/status.json, so shipped files never change. expand() turns a pipeline entry
into the plain graph the runner executes (pipeline.py).
"""

import difflib
import json
import os
import sqlite3
import threading
import time
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from typing import Any, TypedDict, Unpack

from .json_types import Json, is_dict
from .keywords import add_positional, check_keywords
from .library_constants import (
    CASE_POSITIONAL,
    CHILD_KEYS,
    COST_CLASSES,
    ID_RE,
    INDEX_SCHEMA,
    INSERT_CASE,
    INSERT_ENTRY,
    LOCAL_ID_RE,
    MIN_RUNS_FOR_STATS,
    NODE_KEYS,
    NODE_KINDS,
    PIPELINE_KEYS,
    SAFETY_FLAGS,
    SCORE_DIGITS,
    SECONDS_CAP,
    SECONDS_SCALE,
    SELECT_CASES,
    SELECT_CASES_TASK,
    SELECT_POSITIONAL,
    SELECT_STATS,
    SELECT_STATS_TASK,
    SEVERITIES,
    SIMILAR_LIMIT,
    STATUS_FILE,
    STATUSES,
    TIME_FORMAT,
    USABLE,
)
from .library_entries import (
    LibraryError,
    content_hash,
    ref_of,
    split_ref,
    validate_node,
    validate_pipeline_entry,
)
from .library_expand import expand_pipeline

__all__ = [
    "CHILD_KEYS",
    "COST_CLASSES",
    "ID_RE",
    "LOCAL_ID_RE",
    "MIN_RUNS_FOR_STATS",
    "NODE_KEYS",
    "NODE_KINDS",
    "PIPELINE_KEYS",
    "SAFETY_FLAGS",
    "SEVERITIES",
    "STATUSES",
    "USABLE",
    "Library",
    "LibraryError",
    "content_hash",
    "ref_of",
    "split_ref",
    "validate_node",
    "validate_pipeline_entry",
]

type Table = dict[tuple[str, int], Json]
type Check = Callable[[object, str], list[str]]


class Wanted(TypedDict, total=False):
    """What a selection asks for besides the kind of entry (see `Library.select`)."""

    tags: Sequence[str]
    applies_to: Json | None
    max_seconds: float | None
    max_tokens: float | None
    tools: Iterable[str] | None
    sandbox: bool
    allow_web: bool
    allow_code: bool
    task: str | None
    statuses: Sequence[str]


class CaseResult(TypedDict, total=False):
    """What was decided and what came out of a case (see `Library.add_case`)."""

    verdict: str | None
    outcome: object


@dataclass(frozen=True)
class _Criteria:
    """The hard filters and the context of a selection."""

    tags: Sequence[str] = ()
    applies_to: Json | None = None
    max_seconds: float | None = None
    max_tokens: float | None = None
    tools: Iterable[str] | None = None
    sandbox: bool = False
    allow_web: bool = True
    allow_code: bool = True
    task: str | None = None
    statuses: Sequence[str] = USABLE


@dataclass
class _Tally:
    """The runs of one entry in one task, counted from the run log."""

    runs: int = 0
    ok: int = 0
    errors: int = 0
    seconds: float = 0.0


def _now(clock: Callable[[], float]) -> str:
    return time.strftime(TIME_FORMAT, time.gmtime(clock()))


def _tally_event(
    table: dict[tuple[str, str], _Tally],
    run: Json,
    starts: dict[tuple[Any, Any], float],
    event: Json,
) -> None:
    """Count a done or error event of a library node; remember when a node started."""
    library = event.get("library")
    if not library:
        return
    key = (event.get("node"), event.get("item"))
    if event.get("kind") == "start":
        starts[key] = event.get("at", 0.0)
    elif event.get("kind") in ("done", "error"):
        at = event.get("at", 0.0)
        seconds = max(0.0, at - starts.get(key, at))
        _tally_add(
            table, library, run.get("task") or "", event["kind"] == "done", seconds
        )


def _tally_add(
    table: dict[tuple[str, str], _Tally],
    ref: str,
    task: str,
    ok: bool,
    seconds: float | None,
) -> None:
    row = table.setdefault((ref, task), _Tally())
    row.runs += 1
    row.ok += 1 if ok else 0
    row.errors += 0 if ok else 1
    row.seconds += seconds or 0.0


def _tally_runs(runs: Iterable[Json]) -> dict[tuple[str, str], _Tally]:
    """Per entry version and task: runs, ok, errors and seconds of the run records."""
    table: dict[tuple[str, str], _Tally] = {}
    for run in runs:
        if run.get("pipeline") and run.get("pipeline_version"):
            ref = ref_of(run["pipeline"], run["pipeline_version"])
            done = run.get("status") == "done"
            _tally_add(table, ref, run.get("task") or "", done, run.get("seconds"))
        starts: dict[tuple[Any, Any], float] = {}
        for event in run.get("events", []):
            _tally_event(table, run, starts, event)
    return table


def _is_retired(entry: Json) -> bool:
    return entry["status"] == "retired"


class Library:
    """The shipped entries and those of the user, with the index and the statistics."""

    def __init__(
        self,
        shipped_dir: str,
        user_dir: str | None = None,
        index_path: str | None = None,
        clock: Callable[[], float] = time.time,
    ) -> None:
        """Read the entries of `shipped_dir` and, if given, `user_dir`.

        Args:
            shipped_dir: The folder of the entries that ship with the app.
            user_dir: The folder of the entries of the user and of models; it also
                holds the status decisions.
            index_path: The SQLite file of the index (none: no index, no statistics).
            clock: The time in seconds.
        """
        self.shipped_dir, self.user_dir, self.index_path = (
            shipped_dir,
            user_dir,
            index_path,
        )
        self._clock = clock
        self._lock = threading.RLock()
        # (id, version) -> entry (with "_path", "_source", "_hash")
        self.nodes: Table = {}
        self.pipelines: Table = {}
        self.errors: dict[str, str] = {}
        self.warnings: list[str] = []
        self.status_file = os.path.join(user_dir, STATUS_FILE) if user_dir else None
        self.reload()

    # -- loading --
    def reload(self) -> None:
        """Read the files again and rebuild the index."""
        with self._lock:
            self.nodes, self.pipelines, self.errors, self.warnings = {}, {}, {}, []
            overrides = self._read_status_file()
            self._load_all()
            self._apply_overrides(overrides)
            self._check_references()
            self._index()

    def _load_all(self) -> None:
        for source, root in (("shipped", self.shipped_dir), ("user", self.user_dir)):
            if not root:
                continue
            nodes, pipelines = (
                os.path.join(root, "nodes"),
                os.path.join(root, "pipelines"),
            )
            self._load_folder(nodes, source, self.nodes, validate_node)
            self._load_folder(
                pipelines, source, self.pipelines, validate_pipeline_entry
            )

    def _apply_overrides(self, overrides: Json) -> None:
        """The decisions about the status that the user made (status.json)."""
        for table in (self.nodes, self.pipelines):
            for key, entry in table.items():
                override = overrides.get(ref_of(*key))
                if override and override.get("status") in STATUSES:
                    entry["status"] = override["status"]
                    entry["_status_note"] = override.get("note", "")

    def _read_status_file(self) -> Json:
        if self.status_file and os.path.exists(self.status_file):
            try:
                with open(self.status_file, encoding="utf-8") as fp:
                    data = json.load(fp)
                return data if is_dict(data) else {}
            except (OSError, ValueError):
                self.warnings.append(
                    f"{self.status_file} cannot be read,"
                    " the status decisions in it are ignored"
                )
        return {}

    def _load_folder(
        self, folder: str, source: str, table: Table, check: Check
    ) -> None:
        if not os.path.isdir(folder):
            return
        for entry_id in sorted(os.listdir(folder)):
            sub = os.path.join(folder, entry_id)
            if not os.path.isdir(sub):
                continue
            for name in sorted(os.listdir(sub)):
                if name.endswith(".json"):
                    self._load_file(
                        os.path.join(sub, name),
                        (folder, entry_id, name),
                        source,
                        table,
                        check,
                    )

    def _load_file(
        self,
        path: str,
        where: tuple[str, str, str],
        source: str,
        table: Table,
        check: Check,
    ) -> None:
        """Load one entry file into `table`, or note why it cannot be used."""
        folder, entry_id, name = where
        try:
            with open(path, encoding="utf-8") as fp:
                entry = json.load(fp)
        except (OSError, ValueError) as exc:
            self.errors[path] = f"cannot be read ({exc})"
            return
        label = os.path.relpath(path, os.path.dirname(os.path.dirname(folder)))
        problems = check(entry, label)
        if not problems and (
            entry["id"] != entry_id or name != f"{entry['version']}.json"
        ):
            problems = [f"the file must be {entry['id']}/{entry['version']}.json"]
        if problems:
            self.errors[path] = "; ".join(problems)
            return
        key = (entry["id"], entry["version"])
        if key in table:
            self.errors[path] = (
                f"{ref_of(*key)} exists already in {table[key]['_path']}"
                " (versions are immutable, give the change a new version)"
            )
            return
        entry.setdefault("status", "draft")
        entry["_path"], entry["_source"], entry["_hash"] = (
            path,
            source,
            content_hash(entry),
        )
        table[key] = entry

    def _check_references(self) -> None:
        """Report and remove pipelines whose nodes do not resolve.

        S1: a broken entry does not stop MIA.
        """
        for key in list(self.pipelines):
            entry = self.pipelines[key]
            try:
                self.expand(entry)
            except LibraryError as exc:
                self.errors[entry["_path"]] = str(exc)
                del self.pipelines[key]

    # -- looking up --
    def _table(self, entry_type: str) -> Table:
        return self.pipelines if entry_type == "pipeline" else self.nodes

    def versions(self, entry_id: str, entry_type: str = "pipeline") -> list[int]:
        """The versions of an entry, ascending."""
        return sorted(v for (i, v) in self._table(entry_type) if i == entry_id)

    def resolve(
        self, ref: str, entry_type: str = "pipeline", allow_draft: bool = False
    ) -> Json:
        """The entry for a reference.

        Args:
            ref: "id" (the highest usable version) or "id@version" (that version,
                unless it is retired).
            entry_type: "pipeline" or "node".
            allow_draft: Whether a draft counts as usable for an "id" without version.

        Raises:
            LibraryError: If there is no such entry or it is retired.
        """
        table = self._table(entry_type)
        name, version = split_ref(ref)
        if version is not None:
            entry = table.get((name, version))
            if entry is None:
                raise LibraryError(f"there is no {entry_type} '{ref}'")
            if _is_retired(entry):
                raise LibraryError(f"{ref} is retired")
            return entry
        allowed = USABLE + (("draft",) if allow_draft else ())
        known = self.versions(name, entry_type)
        for number in reversed(known):
            if table[(name, number)]["status"] in allowed:
                return table[(name, number)]
        hint = " (only drafts or retired versions: use id@version)" if known else ""
        raise LibraryError(f"there is no usable {entry_type} '{name}'{hint}")

    def expand(self, pipeline: Json) -> tuple[Json, list[str], dict[str, bool]]:
        """Expand a pipeline entry.

        Returns:
            The graph for pipeline.Runner, the node refs it uses, and the safety flags
            it needs (the maximum of its nodes).
        """
        return expand_pipeline(self.resolve, pipeline)

    # -- the index (SQLite): rebuilt from the files, statistics and cases stay --
    def _connect(self) -> sqlite3.Connection:
        if not self.index_path:
            raise LibraryError("this library has no index file")
        connection = sqlite3.connect(self.index_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _index(self) -> None:
        if not self.index_path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.index_path)), exist_ok=True)
        with self._connect() as db:
            db.executescript(INDEX_SCHEMA)
            db.execute("DELETE FROM entries")
            db.execute("DELETE FROM deps")
            seen = {
                row["ref"]: row["hash"]
                for row in db.execute("SELECT ref, hash FROM seen")
            }
            for entry_type, table in (
                ("node", self.nodes),
                ("pipeline", self.pipelines),
            ):
                for key, entry in sorted(table.items()):
                    self._index_entry(db, entry_type, key, entry, seen)

    def _index_entry(
        self,
        db: sqlite3.Connection,
        entry_type: str,
        key: tuple[str, int],
        entry: Json,
        seen: dict[str, str],
    ) -> None:
        ref = ref_of(*key)
        safety = self._entry_safety(entry_type, entry)
        db.execute(
            INSERT_ENTRY,
            (
                ref,
                key[0],
                key[1],
                entry_type,
                entry.get("kind", "pipeline"),
                entry["title"],
                entry["status"],
                json.dumps(entry.get("tags", [])),
                json.dumps(entry.get("applies_to", {})),
                json.dumps(entry.get("cost", {})),
                json.dumps(safety),
                entry["_source"],
                entry["_path"],
            ),
        )
        if ref in seen and seen[ref].startswith("2:") and seen[ref] != entry["_hash"]:
            self.warnings.append(
                f"{ref} changed after it was first indexed: versions are immutable,"
                " give the change a new version"
            )
        db.execute("INSERT OR REPLACE INTO seen VALUES (?,?)", (ref, entry["_hash"]))
        if entry_type == "pipeline":
            for node_ref in self.expand(entry)[1]:
                db.execute("INSERT INTO deps VALUES (?,?)", (ref, node_ref))

    def _entry_safety(self, entry_type: str, entry: Json) -> dict[str, bool]:
        if entry_type == "node":
            declared: Json = entry.get("safety") or {}
            return {flag: bool(declared.get(flag)) for flag in SAFETY_FLAGS}
        return self.expand(entry)[2]

    def used_by(self, node_ref: str) -> list[str]:
        """The pipelines that use a node version."""
        if not self.index_path:
            return []
        with self._connect() as db:
            rows = db.execute(
                "SELECT pipeline FROM deps WHERE node=? ORDER BY pipeline", (node_ref,)
            )
            return [row["pipeline"] for row in rows]

    def rules(self) -> list[Json]:
        """The behaviour rules of the library: usable nodes with a `rule` block."""
        return [
            e for e in self.entries("node") if e.get("rule") and e["status"] in USABLE
        ]

    # -- searching and selecting --
    def entries(self, entry_type: str = "pipeline") -> list[Json]:
        """All entries of a type, ordered by ID and version."""
        table = self._table(entry_type)
        return [table[k] for k in sorted(table)]

    def search(
        self,
        text: str | None = None,
        entry_type: str = "pipeline",
        tags: Sequence[str] = (),
        kind: str | None = None,
        status: str | None = None,
    ) -> list[Json]:
        """Entries whose title, description, id or tags contain the text.

        They must also have all the tags, the kind and the status that are asked for.
        """
        found: list[Json] = []
        for entry in self.entries(entry_type):
            parts = [entry["id"], entry["title"], entry.get("description", "")]
            haystack = " ".join([*parts, " ".join(entry.get("tags", []))]).lower()
            if text and not all(word in haystack for word in text.lower().split()):
                continue
            missing_tag = any(tag not in entry.get("tags", []) for tag in tags)
            if missing_tag or (kind and entry.get("kind") != kind):
                continue
            if status and entry["status"] != status:
                continue
            found.append(entry)
        return found

    def stats(self, ref: str, task: str | None = None) -> Json | None:
        """The measured results of an entry version, summed over the tasks (or one).

        Returns:
            {"runs", "ok", "errors", "seconds" (mean per run)}; None when there is
            nothing yet.
        """
        if not self.index_path:
            return None
        with self._connect() as db:
            if task:
                row = db.execute(SELECT_STATS_TASK, (ref, task)).fetchone()
            else:
                row = db.execute(SELECT_STATS, (ref,)).fetchone()
        if not row or not row["r"]:
            return None
        return {
            "runs": row["r"],
            "ok": row["o"],
            "errors": row["e"],
            "seconds": row["s"] / row["r"],
        }

    def select(
        self,
        entry_type: str = "pipeline",
        *positional: Any,
        **wanted: Unpack[Wanted],
    ) -> Json:
        """Choose candidates by hard filters first, then by score.

        The score counts specificity, status, measured results and cost.

        Args:
            entry_type: "pipeline" or "node".
            *positional: Filters in the order of SELECT_POSITIONAL.
            **wanted: `tags` (all needed), `applies_to` ({key: value} the entry must
                not exclude), `max_seconds`, `max_tokens`, `tools` (names of the
                tools that exist; None = not checked), `sandbox` (whether scripts can
                run), `allow_web` / `allow_code` (what the asking skill may use),
                `task` (whose measurements count) and `statuses` (default: USABLE).

        Returns:
            {"selected": [{"ref", "title", "score", "why"}], "dropped": [{"ref",
            "reason"}]}
        """
        given = Wanted(
            **add_positional("Library.select", SELECT_POSITIONAL, positional, wanted)
        )
        criteria = _Criteria(**given)
        selected: list[Json] = []
        dropped: list[Json] = []
        for entry in self.entries(entry_type):
            ref = ref_of(entry["id"], entry["version"])
            reason = self._reject(entry_type, entry, criteria)
            if reason:
                dropped.append({"ref": ref, "reason": reason})
            else:
                selected.append(self._rank(entry, ref, criteria))
        selected.sort(key=lambda c: (-c["score"], c["ref"]))
        return {"selected": selected, "dropped": dropped}

    def _rank(self, entry: Json, ref: str, criteria: _Criteria) -> Json:
        """The candidate with its score and the reasons for it."""
        score, why = 0.0, list[str]()
        matched = [
            k for k in (criteria.applies_to or {}) if k in entry.get("applies_to", {})
        ]
        if matched:
            score += len(matched)
            why.append("declares " + ", ".join(matched))
        if entry["status"] == "trusted":
            score += 1
            why.append("trusted")
        measured = self.stats(ref, criteria.task)
        if measured and measured["runs"] >= MIN_RUNS_FOR_STATS:
            score += 2 * (measured["ok"] / measured["runs"])
            why.append(
                f"{measured['ok']} of {measured['runs']} runs ok,"
                f" {measured['seconds']:.1f} s"
            )
        else:
            why.append("no measurements yet")
        cost: Json = entry.get("cost") or {}
        seconds = (
            (measured["seconds"] if measured else None) or cost.get("seconds") or 0
        )
        score -= min(seconds, SECONDS_CAP) / SECONDS_SCALE
        return {
            "ref": ref,
            "title": entry["title"],
            "score": round(score, SCORE_DIGITS),
            "why": why,
        }

    @staticmethod
    def _reject_declared(entry: Json, criteria: _Criteria) -> str | None:
        """The reason the status, the tags or what it applies to rule an entry out."""
        if entry["status"] not in criteria.statuses:
            return f"status is {entry['status']}"
        missing = [t for t in criteria.tags if t not in entry.get("tags", [])]
        if missing:
            return "lacks tag " + ", ".join(missing)
        for key, wanted in (criteria.applies_to or {}).items():
            declared = entry.get("applies_to", {}).get(key)
            if declared is not None and wanted not in declared:
                return f"does not apply to {key}={wanted}"
        return None

    def _reject_cost(self, entry: Json, criteria: _Criteria) -> str | None:
        """The reason the time or the tokens it needs rule an entry out."""
        measured = self.stats(ref_of(entry["id"], entry["version"]), criteria.task)
        cost: Json = entry.get("cost") or {}
        seconds = (measured["seconds"] if measured else None) or cost.get("seconds")
        limit = criteria.max_seconds
        if limit is not None and seconds and seconds > limit:
            return f"takes about {seconds:.1f} s, more than {limit:.1f} s"
        tokens = cost.get("tokens")
        if criteria.max_tokens is not None and tokens and tokens > criteria.max_tokens:
            return (
                f"needs about {int(tokens)} tokens,"
                f" more than {int(criteria.max_tokens)}"
            )
        return None

    def _reject_tools(
        self, entry_type: str, entry: Json, criteria: _Criteria, runs_code: bool
    ) -> str | None:
        """The reason the tools or the sandbox it needs rule an entry out."""
        if entry_type == "node":
            needs: Json = entry.get("needs") or {}
            needed_tools: list[str] = needs.get("tools", [])
            sandboxed = needs.get("sandbox", False)
        else:
            needed_tools = sorted(set(self._pipeline_tools(entry)))
            sandboxed = runs_code
        if criteria.tools is not None:
            available = set(criteria.tools)
            absent = [t for t in needed_tools if t not in available]
            if absent:
                return "needs the tool " + ", ".join(absent)
        if sandboxed and not criteria.sandbox:
            return "needs the sandbox, which is not available"
        return None

    def _reject_needs(
        self, entry_type: str, entry: Json, criteria: _Criteria
    ) -> str | None:
        """The reason what it uses (web, code, tools, sandbox) rules an entry out."""
        safety = self._entry_safety(entry_type, entry)
        if safety["reads_web"] and not criteria.allow_web:
            return "reads the web"
        if safety["runs_code"] and not criteria.allow_code:
            return "runs code"
        return self._reject_tools(entry_type, entry, criteria, safety["runs_code"])

    def _reject(self, entry_type: str, entry: Json, criteria: _Criteria) -> str | None:
        """Why an entry is no candidate, or None."""
        return (
            self._reject_declared(entry, criteria)
            or self._reject_cost(entry, criteria)
            or self._reject_needs(entry_type, entry, criteria)
        )

    def _pipeline_tools(self, pipeline: Json) -> list[str]:
        names: list[str] = []
        for ref in self.expand(pipeline)[1]:
            node = self.resolve(ref, "node", allow_draft=True)
            if node["kind"] == "tool":
                names.append(node["body"]["tool"])
            needs: Json = node.get("needs") or {}
            names += needs.get("tools", [])
        return names

    # -- statistics from the run log --
    def recompute_stats(self, runs: Iterable[Json]) -> None:
        """Rebuild the statistics from run records (RunLog.read()).

        Counted are runs, ok, errors and seconds per pipeline and node version and
        task.
        """
        if not self.index_path:
            return
        table = _tally_runs(runs)
        with self._connect() as db:
            db.execute("DELETE FROM stats")
            db.executemany(
                "INSERT INTO stats VALUES (?,?,?,?,?,?)",
                [
                    (ref, task, row.runs, row.ok, row.errors, row.seconds)
                    for (ref, task), row in table.items()
                ],
            )

    # -- cases: what was checked and what came out --
    def add_case(
        self,
        task: str,
        text: str,
        tags: Iterable[str] = (),
        applied: Iterable[str] = (),
        *positional: Any,
        **result: Unpack[CaseResult],
    ) -> int | None:
        """Keep a case: what was checked, with which entries, and what came out.

        Args:
            task: The task the case came from.
            text: The text that was checked.
            tags: The words that describe it.
            applied: The entry refs that were applied.
            *positional: `verdict` and `outcome`.
            **result: `verdict` and `outcome`.

        Returns:
            The ID of the case.
        """
        given = CaseResult(
            **add_positional("Library.add_case", CASE_POSITIONAL, positional, result)
        )
        check_keywords("Library.add_case", given, CaseResult.__optional_keys__)
        with self._connect() as db:
            cursor = db.execute(
                INSERT_CASE,
                (
                    _now(self._clock),
                    task,
                    text,
                    json.dumps(list(tags)),
                    json.dumps(list(applied)),
                    given.get("verdict"),
                    json.dumps(given.get("outcome")),
                ),
            )
            return cursor.lastrowid

    def similar_cases(
        self, tags: Iterable[str], limit: int = SIMILAR_LIMIT, task: str | None = None
    ) -> list[Json]:
        """The cases with the most tags in common (embeddings come later).

        Newest first among equals.
        """
        wanted = set(tags)
        with self._connect() as db:
            if task:
                rows = db.execute(SELECT_CASES_TASK, (task,)).fetchall()
            else:
                rows = db.execute(SELECT_CASES).fetchall()
        scored = [(len(wanted & set(json.loads(r["tags"]))), r) for r in rows]
        scored = [(s, r) for s, r in scored if s > 0]
        scored.sort(key=lambda p: -p[0])
        return [
            {
                "id": r["id"],
                "task": r["task"],
                "text": r["text"],
                "tags": json.loads(r["tags"]),
                "applied": json.loads(r["applied"]),
                "verdict": r["verdict"],
                "outcome": json.loads(r["outcome"]) if r["outcome"] else None,
                "common": s,
            }
            for s, r in scored[:limit]
        ]

    # -- status: the decision of the user, kept outside the immutable files --
    def set_status(
        self, ref: str, status: str, note: str = "", by: str = "user"
    ) -> None:
        """Record the decision about the status of an entry version.

        Raises:
            LibraryError: If the status or the reference is not valid, or the library
                has no user folder to keep the decision in.
        """
        if status not in STATUSES:
            raise LibraryError(f"status must be one of {', '.join(STATUSES)}")
        name, version = split_ref(ref)
        known = (name, version) in self.nodes or (name, version) in self.pipelines
        if version is None or not known:
            raise LibraryError(f"there is no entry '{ref}' (use id@version)")
        if not self.status_file:
            raise LibraryError("this library has no user folder for status decisions")
        data = self._read_status_file()
        data[ref] = {"status": status, "note": note, "by": by, "at": _now(self._clock)}
        os.makedirs(os.path.dirname(self.status_file), exist_ok=True)
        with open(self.status_file, "w", encoding="utf-8") as fp:
            json.dump(data, fp, indent=1, ensure_ascii=False, sort_keys=True)
        self.reload()

    def _entry_lines(self, ref: str) -> list[str]:
        name, version = split_ref(ref)
        key = (name, version or 0)
        entry = (
            None if version is None else self.nodes.get(key) or self.pipelines.get(key)
        )
        if entry is None:
            raise LibraryError(f"there is no entry '{ref}'")
        shown = {k: v for k, v in entry.items() if not k.startswith("_")}
        return json.dumps(
            shown, indent=1, sort_keys=True, ensure_ascii=False
        ).splitlines()

    def diff(self, ref_a: str, ref_b: str) -> str:
        """A unified diff of two entries (same type)."""
        lines = difflib.unified_diff(
            self._entry_lines(ref_a),
            self._entry_lines(ref_b),
            ref_a,
            ref_b,
            lineterm="",
        )
        return "\n".join(lines)

    # -- writing drafts (by hand, by a model): always a new version, always a draft --
    def add_draft(self, entry_type: str, entry: Json, by: str = "user") -> str:
        """Store a new entry as a draft in the user folder.

        Returns:
            Its reference.

        Raises:
            LibraryError: If the library has no user folder, the entry is not valid or
                that version exists.
        """
        if not self.user_dir:
            raise LibraryError("this library has no user folder")
        entry = json.loads(json.dumps(entry))
        entry["status"] = "draft"
        entry["origin"] = {
            **entry.get("origin", {}),
            "by": by,
            "created": _now(self._clock),
        }
        check = validate_node if entry_type == "node" else validate_pipeline_entry
        problems = check(entry, entry_type)
        if problems:
            raise LibraryError("; ".join(problems))
        ref = ref_of(entry["id"], entry["version"])
        table = self.nodes if entry_type == "node" else self.pipelines
        if (entry["id"], entry["version"]) in table:
            raise LibraryError(
                f"{ref} exists already: versions are immutable,"
                " use the next version number"
            )
        path = os.path.join(
            self.user_dir, entry_type + "s", entry["id"], f"{entry['version']}.json"
        )
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fp:
            json.dump(entry, fp, indent=1, ensure_ascii=False)
            fp.write("\n")
        self.reload()
        if path in self.errors:
            os.remove(path)
            message = self.errors[path]
            self.reload()
            raise LibraryError(message)
        return ref
