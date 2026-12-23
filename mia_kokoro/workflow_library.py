# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The library of workflows and context graphs (IF-203; REQ-WFM-002, -003, -004, -026).

Versioned graph documents with a lifecycle and an estimate. Versions, history and the
graph rules (cycle, adjacent data nodes, session without stopping criterion) are the job
of the Storage (IF-102), which refuses a broken document and consumes no version; this
module is the only caller of those tables for workflows (REQ-WFM-025). What the Storage
does not hold is the lifecycle: status, specification and benchmark of a workflow are
one record of the table `workflow_meta` (IF-302 v3, amendment A-15), a new version for
every change, so that who promoted what and when stays in the history. `meta`
(get(id) -> dict, put(id, dict, author)) can be replaced in tests. Errors are
WorkflowLibraryError with the codes of contracts/IF-203-workflow-library.md: invalid,
not_found, conflict, not_promotable.
"""

from collections.abc import Callable, Mapping, Sequence
from typing import Any, Protocol, TypedDict, TypeGuard, Unpack

from . import context_graph, graph_edit, snapshot_store
from .constants import MODEL_KEY, MODEL_LIGHT_KEY
from .json_types import Json, is_dict, is_list
from .keywords import add_positional
from .storage import Storage, StorageError
from .workflow_library_constants import (
    COST_KEYS,
    DEFAULT_STEP_BUDGET,
    KINDS,
    LIBRARY_POSITIONAL,
    LIBRARY_SIGNATURE,
    NEEDS,
    NO_COST,
    POINTER,
    PROMOTED,
    SNAPSHOTS,
    STATUSES,
    TRANSFORM_FIELDS,
    TRANSFORM_META,
    WORKFLOW_META,
)

__all__ = [
    "DEFAULT_STEP_BUDGET",
    "KINDS",
    "MODEL_KEY",
    "MODEL_LIGHT_KEY",
    "NEEDS",
    "NO_COST",
    "POINTER",
    "SNAPSHOTS",
    "STATUSES",
    "TRANSFORM_FIELDS",
    "TRANSFORM_META",
    "TableMeta",
    "WorkflowLibrary",
    "WorkflowLibraryError",
    "pins_from_config",
]

# node id -> {"seconds", "calls", "tokens"}
Costs = Mapping[str, Mapping[str, float]]


def pins_from_config(cfg: Mapping[str, Any]) -> dict[str, str]:
    """{pin id: model name} of the models the app is set to use (IF-203 `pins()`).

    Ids of eval-spec.md: the light model is MP-light, the full model MP-full. An entry
    that is missing, empty or not a text leaves its pin out; no name is made up. Digests
    are not part of it: they belong to the deployment record, and a snapshot must not
    need the model server.
    """
    pins: dict[str, str] = {}
    for pin, key in (("MP-light", MODEL_LIGHT_KEY), ("MP-full", MODEL_KEY)):
        name = cfg.get(key)
        if isinstance(name, str) and name:
            pins[pin] = name
    return pins


class WorkflowLibraryError(Exception):
    """A refusal of the library with the code, rule and detail of IF-203."""

    def __init__(self, code: str, rule: str | None = None, detail: Any = None) -> None:
        """Make the error; its text is the code, then the rule when there is one."""
        super().__init__(f"{code}: {rule}" if rule else f"{code}")
        self.code, self.rule, self.detail = code, rule, detail


class MetaStore(Protocol):
    """Where the lifecycle record of a workflow is kept."""

    def get(self, record_id: str) -> Json:
        """The record, {} for a workflow without one."""
        ...

    def put(self, record_id: str, meta: Json, author: str) -> None:
        """Keep a new version of the record."""
        ...


class TableMeta:
    """The lifecycle records in the table `workflow_meta` of the Storage."""

    TABLE = WORKFLOW_META

    def __init__(self, storage: Storage) -> None:
        """Keep the records in `storage`."""
        self._storage = storage

    def get(self, record_id: str) -> Json:
        """The record, {} for a workflow without one."""
        try:
            return self._storage.get(self.TABLE, record_id)["doc"]
        except StorageError as err:
            if err.code == "not_found":
                return {}
            raise

    def put(self, record_id: str, meta: Json, author: str) -> None:
        """Keep a new version of the record; its status is `draft` when it has none."""
        doc = dict(meta, status=meta.get("status", "draft"))
        self._storage.put(self.TABLE, record_id, doc, author)


class _Accounts:
    """The accounts as the snapshot store asks them."""

    def __init__(self, is_owner: Callable[[str], bool]) -> None:
        self._is_owner = is_owner

    def is_owner(self, account: str) -> bool:
        return self._is_owner(account)


def _storage_call(call: Callable[..., Any], *args: Any, **kw: Any) -> Any:
    """The call of the Storage, its refusal as an error of the library."""
    try:
        return call(*args, **kw)
    except StorageError as err:
        raise WorkflowLibraryError(err.code, err.rule, err.detail) from err


def _check_budgets(doc: object) -> None:
    """A node's `budget_tokens` is a whole number of at least 1 (REQ-WFM-008)."""
    nodes = doc.get("nodes") if is_dict(doc) else None
    for node in nodes if is_list(nodes) else []:
        budget = node.get("budget_tokens") if is_dict(node) else None
        if budget is not None and not _is_token_budget(budget):
            raise WorkflowLibraryError(
                "invalid", rule="budget_tokens", detail=node.get("id")
            )


def _is_token_budget(budget: object) -> bool:
    return not isinstance(budget, bool) and isinstance(budget, int) and budget >= 1


def _check_variant(doc: object) -> None:
    """The name of a character variant is a text that says something (REQ-WFM-010)."""
    if not is_dict(doc) or doc.get("variant") is None:
        return
    variant = doc["variant"]
    if not (isinstance(variant, str) and variant.strip()):
        raise WorkflowLibraryError("invalid", rule="variant", detail=variant)


def _parts_of(doc: Json) -> tuple[Json, set[str]]:
    """The nodes by ID and the edges as `from->to` of a graph document."""
    nodes = {n["id"]: n for n in doc.get("nodes", [])}
    edges = {f"{e['from']}->{e['to']}" for e in doc.get("edges", [])}
    return nodes, edges


def _migrated_entry(doc: Json) -> Json:
    """The entry of a `migrate` record, {} for any other record."""
    if doc.get("kind") == "migrate" and doc.get("entries"):
        return doc["entries"][0]
    return {}


def _cost_of(node: Json, costs: Costs) -> dict[str, Any]:
    """What one node costs; a session node counts its maximum cycles."""
    if node["kind"] != "process":
        return dict(NO_COST)
    cost: dict[str, Any] = dict(costs.get(node["id"], NO_COST))
    if node.get("session"):
        stop: Json = node.get("stop") or {}
        cycles: Any = stop.get("max_cycles") or 1
        cost = {key: value * cycles for key, value in cost.items()}
    return cost


def _longest_chains(
    nodes: Json, edges: list[Json], cost: Json
) -> tuple[list[str], dict[str, float], dict[str, Any]]:
    """A topological order, and per node the longest chain by seconds that ends there.

    Returns:
        (order, {node: seconds of its chain}, {node: the node before it or None}).
    """
    successors: dict[str, list[str]] = {i: [] for i in nodes}
    predecessors: dict[str, list[str]] = {i: [] for i in nodes}
    for edge in edges:
        successors[edge["from"]].append(edge["to"])
        predecessors[edge["to"]].append(edge["from"])
    order: list[str] = []
    best: dict[str, float] = {}
    via: dict[str, Any] = {}
    waiting = {i: len(predecessors[i]) for i in nodes}
    ready = sorted(i for i in nodes if not waiting[i])
    while ready:
        i = ready.pop(0)
        order.append(i)
        prev = max(((best[p], p) for p in predecessors[i]), default=(0.0, None))
        best[i], via[i] = prev[0] + cost[i]["seconds"], prev[1]
        ready += _now_ready(successors[i], waiting)
    return order, best, via


def _now_ready(successors: list[str], waiting: dict[str, int]) -> list[str]:
    """The successors that wait for nothing any more, after one predecessor is done."""
    ready: list[str] = []
    for node in successors:
        waiting[node] -= 1
        if not waiting[node]:
            ready.append(node)
    return ready


def _critical_path(best: dict[str, float], via: dict[str, Any]) -> list[str]:
    """The longest chain, from its end back to its start."""
    critical: list[str] = []
    end = max(best, key=lambda node: best[node]) if best else None
    while end is not None:
        critical.append(end)
        end = via[end]
    return critical


class LibraryOptions(TypedDict, total=False):
    """The further settings of a WorkflowLibrary, all optional.

    is_owner: account -> bool, the account that creates accounts (REQ-WFM-066);
    without it nobody is the owner and every snapshot call is `forbidden`. pins: the
    model pins in force (eval-spec.md) as stored in a snapshot; a mapping or a
    function that gives it.
    costs: node id -> {"seconds", "calls", "tokens"} as measured by the runs (IF-202),
    or a function that gives them. meta: where the lifecycle records are kept. graphs:
    the Storage of the stored graphs and their records of changes; left out, the
    library's own (A-243, REQ-WFM-232).
    """

    costs: Costs | Callable[[], Costs] | None
    meta: MetaStore | None
    is_owner: Callable[[str], bool] | None
    pins: Mapping[str, str] | Callable[[], Json] | None
    graphs: Storage | None


def _is_function(value: Any) -> TypeGuard[Callable[[], Any]]:
    """Whether a setting is given as the function of its value."""
    return callable(value)


def _given_costs(costs: Any) -> Callable[[], Costs]:
    """The costs as a function, whether a function or the mapping itself is given."""
    if _is_function(costs):
        return costs
    return lambda: costs or {}


def _given_pins(pins: Any) -> Callable[[], Json]:
    """The pins as a function; a given mapping is copied at every call."""
    if _is_function(pins):
        return pins
    return lambda: dict(pins or {})


def _nobody(account: str) -> bool:
    """Without `is_owner` no account is the owner."""
    return False


class WorkflowLibrary:
    """Versioned workflows, context graphs, skills and transforms with their state."""

    def __init__(
        self,
        storage: Storage,
        *positional: Any,
        **extra: Unpack[LibraryOptions],
    ) -> None:
        """Work on `storage`; the further settings are those of LibraryOptions.

        Args:
            storage: The Storage of the library.
            *positional: Settings in the order of LIBRARY_POSITIONAL.
            **extra: The settings of LibraryOptions.
        """
        given = LibraryOptions(
            **add_positional(
                "WorkflowLibrary.__init__", LIBRARY_POSITIONAL, positional, extra
            )
        )
        unknown = [n for n in given if n not in LibraryOptions.__annotations__]
        if unknown:
            raise TypeError(f"unexpected keyword argument {unknown[0]!r}")
        self._storage = storage
        self._meta: MetaStore = given.get("meta") or TableMeta(storage)
        self._graphs = given.get("graphs") or storage
        self._costs = _given_costs(given.get("costs"))
        self._is_owner = given.get("is_owner") or _nobody
        self._pins = _given_pins(given.get("pins"))
        # test seam (TC-IF-203-17): the n-th pointer move of a snapshot restore fails
        # once with `unavailable`
        self.fail_set_current_version_at: int | None = None
        self._restore_moves: int | None = None

    @property
    def storage(self) -> Storage:
        """The Storage of the library.

        Where the review extension looks for the old review (REQ-WFM-226, 233).
        """
        return self._storage

    @property
    def graph_storage(self) -> Storage:
        """The Storage of the stored graphs.

        Where the review extension seeds its graph (REQ-WFM-233).
        """
        return self._graphs

    @staticmethod
    def _kind(kind: str) -> None:
        if kind not in (*KINDS, SNAPSHOTS):
            raise WorkflowLibraryError("not_found", detail=kind)

    def list_ids(self, kind: str) -> list[str]:
        """The IDs of the records of a kind."""
        self._kind(kind)
        return _storage_call(self._storage.ids, kind)

    def read(self, kind: str, record_id: str, version: int | None = None) -> Json:
        """A version of a record, the current one by default, with its status."""
        self._kind(kind)
        if kind == "transforms":
            return self._read_transform(record_id, version)
        wanted = version or self._current(kind, record_id) or None
        entry = _storage_call(self._storage.get, kind, record_id, wanted)
        entry["status"] = (
            self._meta.get(record_id).get("status", "draft")
            if kind == "workflows"
            else "draft"
        )
        return entry

    def save(
        self,
        kind: str,
        record_id: str,
        doc: Json,
        author: str,
        expected_version: int | None = None,
    ) -> dict[str, int]:
        """Write a new version of a record, which becomes the current one."""
        self._kind(kind)
        if kind == "transforms":
            return self._save_transform(record_id, doc, author, expected_version)
        _check_budgets(doc)
        if kind == "workflows":
            _check_variant(doc)
        return self._put(kind, record_id, doc, author, expected_version)

    # --- the current-version pointer (IF-203 v2, A-121, D-241): `restore` of v0 stays a
    # new version with the old content; the pointer move creates and deletes nothing ---

    def _newest(self, kind: str, record_id: str) -> int:
        try:
            return len(self._storage.history(kind, record_id))
        except StorageError as err:
            if err.code == "not_found":
                return 0
            raise

    def _current(self, kind: str, record_id: str) -> int:
        """The current version of an item; 0 for an item that does not exist.

        The pointer when it has one, else its newest version (data from before v2 needs
        no migration).
        """
        try:
            pointer = self._storage.get(POINTER, f"{kind}/{record_id}")
            return pointer["doc"]["version"]
        except StorageError as err:
            if err.code == "not_found":
                return self._newest(kind, record_id)
            raise

    def _move(
        self, kind: str, record_id: str, version: int, author: str, reason: str
    ) -> None:
        pointer = {"version": version, "reason": reason}
        self._storage.put(POINTER, f"{kind}/{record_id}", pointer, author)

    def _put(
        self,
        kind: str,
        record_id: str,
        doc: Json,
        author: str,
        expected_version: int | None,
    ) -> dict[str, int]:
        """A new version max+1 that becomes the current one.

        expected_version is checked against the current version, not the newest (A-121).
        """
        if expected_version is not None:
            current = self._current(kind, record_id)
            if expected_version != current:
                raise WorkflowLibraryError("conflict", detail={"current": current})
        # a snapshot is written once (REQ-WFM-061): the Storage refuses a second version
        # with `conflict`, atomically, also when two writers passed the name check
        # together (F-01)
        saved = _storage_call(
            self._storage.put,
            kind,
            record_id,
            doc,
            author,
            expected_version=0 if kind == SNAPSHOTS else None,
        )
        self._move(kind, record_id, saved["version"], author, "save")
        return saved

    def set_current_version(
        self, kind: str, record_id: str, version: int, author: str
    ) -> dict[str, int]:
        """Move the pointer of a record to one of its versions."""
        self._kind(kind)
        self._count_restore_move()
        newest = self._newest(kind, record_id)
        if not newest:
            raise WorkflowLibraryError("not_found", detail=record_id)
        if type(version) is not int or not 1 <= version <= newest:
            raise WorkflowLibraryError("invalid", rule="schema", detail="version")
        _storage_call(
            self._move, kind, record_id, version, author, "set_current_version"
        )
        return {"version": version}

    def _count_restore_move(self) -> None:
        """The test seam: fail the chosen pointer move of a snapshot restore."""
        if self._restore_moves is None:
            return
        self._restore_moves += 1
        if self._restore_moves == self.fail_set_current_version_at:
            # once: the way back of the restore must not fail again
            self.fail_set_current_version_at = None
            raise WorkflowLibraryError("unavailable", detail="injected")

    def history(self, kind: str, record_id: str) -> list[Json]:
        """The version, author and time of every version of a record."""
        self._kind(kind)
        return _storage_call(self._storage.history, kind, record_id)

    # --- snapshots (IF-203 v2, A-121, A-161; REQ-WFM-061 to 066): the work is the
    # SnapshotStore's, this maps its errors to the codes of the contract ---

    def pins(self) -> Json:
        """The model pins in force."""
        return self._pins()

    def _snapshots(self) -> snapshot_store.SnapshotStore:
        return snapshot_store.SnapshotStore(self, _Accounts(self._is_owner))

    def _snapshot_call(self, call: Callable[..., Any], *args: Any) -> Any:
        try:
            return call(*args)
        except snapshot_store.Conflict as err:
            raise WorkflowLibraryError("conflict", detail=str(err)) from err
        except snapshot_store.Refused as err:
            raise WorkflowLibraryError("forbidden", detail=str(err)) from err
        except snapshot_store.NotFound as err:
            raise WorkflowLibraryError("not_found", detail=str(err)) from err
        except snapshot_store.InvalidName as err:
            raise WorkflowLibraryError("invalid", rule="schema", detail="name") from err
        except snapshot_store.Malformed as err:
            raise WorkflowLibraryError(
                "invalid", rule="schema", detail="snapshot"
            ) from err
        except snapshot_store.ItemNotFound as err:
            raise WorkflowLibraryError("not_found", detail=err.item) from err

    # --- stored graphs in snapshots (IF-203 v4, A-240; REQ-WFM-222 to 225): the header
    # table `graphs`, no pointer ---

    def graph_ids(self) -> list[str]:
        """The IDs of the stored graphs."""
        return _storage_call(self._graphs.ids, "graphs")

    def newest_graph_version(self, graph_id: str) -> int:
        """The newest version of a stored graph."""
        return len(_storage_call(self._graphs.history, "graphs", graph_id))

    def has_record(self, kind: str, record_id: str) -> bool:
        """Whether an item of a library kind still has a record.

        The old kinds lose theirs when the owner retires them (REQ-WFM-225).
        """
        self._kind(kind)
        return self._newest(kind, record_id) > 0

    def migrated_versions(self, table: str, record_id: str) -> dict[int, int]:
        """The stored version of each old version that a `migrate` record names.

        {old version: stored version} of the `migrate` records of the stored graph
        `record_id` that name that old table and ID (IF-302 v16).
        """
        try:
            stored = self.newest_graph_version(record_id)
        except WorkflowLibraryError as err:
            if err.code == "not_found":
                return {}
            raise
        found: dict[int, int] = {}
        for number in range(1, stored + 1):
            entry = _migrated_entry(self._change_record(record_id, number))
            source = (entry.get("source_table"), entry.get("source_id"))
            if source == (table, record_id):
                found[entry["source_version"]] = number
        return found

    def _change_record(self, graph_id: str, number: int) -> Json:
        """The record of changes of a stored version, {} when it has none."""
        try:
            return self._graphs.get("graph_changes", f"{graph_id}/{number}")["doc"]
        except StorageError as err:
            if err.code == "not_found":
                return {}
            raise

    def restore_graph(
        self, graph_id: str, version: int, author: str, reason: str
    ) -> Json:
        """The content of a stored version as a new version with one `restore` entry.

        Through the restore route's own path (REQ-WFM-223).

        Raises:
            WorkflowLibraryError: `not_found`, or `invalid` naming the first rule of
                today the version breaks, with detail {graph, version} (REQ-WFM-224).
        """
        try:
            return graph_edit.restore_version(
                self._graphs, graph_id, version, author, reason
            )
        except graph_edit.NotFoundError as err:
            missing = {"kind": "graphs", "id": graph_id, "version": version}
            raise WorkflowLibraryError("not_found", detail=missing) from err
        except graph_edit.RefusedError as err:
            rule = (
                err.fields["rules"][0]["rule"]
                if err.code == "rules_broken"
                else err.fields.get("rule")
            )
            broken = {"graph": graph_id, "version": version}
            raise WorkflowLibraryError("invalid", rule=rule, detail=broken) from err

    def snapshot(self, name: str, account: str) -> Json:
        """Store the state under `name` (REQ-WFM-061, 066)."""
        return self._snapshot_call(self._snapshots().snapshot, name, account)

    def read_snapshot(self, name: str) -> Json:
        """The stored snapshot of this name."""
        return self._snapshot_call(self._snapshots().read_snapshot, name)

    def list_snapshots(self, account: str) -> list[Json]:
        """The stored snapshots."""
        return self._snapshot_call(self._snapshots().list_snapshots, account)

    def restore_snapshot(self, name: str, account: str) -> Json:
        """Restore the state of a snapshot; its pointer moves are counted (seam)."""
        self._restore_moves = 0
        try:
            return self._snapshot_call(
                self._snapshots().restore_snapshot, name, account
            )
        finally:
            self._restore_moves = None

    def diff(self, kind: str, record_id: str, a: int, b: int) -> dict[str, list[str]]:
        """The nodes and edges added, removed and changed from version a to b."""
        old = self.read(kind, record_id, a)["doc"]
        new = self.read(kind, record_id, b)["doc"]
        old_nodes, old_edges = _parts_of(old)
        new_nodes, new_edges = _parts_of(new)
        common = set(old_nodes) & set(new_nodes)
        return {
            "nodes_added": sorted(set(new_nodes) - set(old_nodes)),
            "nodes_removed": sorted(set(old_nodes) - set(new_nodes)),
            "nodes_changed": sorted(i for i in common if old_nodes[i] != new_nodes[i]),
            "edges_added": sorted(new_edges - old_edges),
            "edges_removed": sorted(old_edges - new_edges),
        }

    def restore(
        self, kind: str, record_id: str, version: int, author: str
    ) -> dict[str, int]:
        """Save the content of an old version as a new version."""
        doc = self.read(kind, record_id, version)["doc"]
        return self.save(kind, record_id, doc, author)

    def attach(
        self, record_id: str, part: str, doc: Any, author: str = "library"
    ) -> None:
        """Keep the specification or benchmark of a workflow."""
        if part not in NEEDS:
            raise WorkflowLibraryError("not_found", detail=part)
        self.read("workflows", record_id)
        meta = self._meta.get(record_id)
        meta[part] = doc
        self._meta.put(record_id, meta, author)

    def set_status(self, record_id: str, status: str, author: str) -> dict[str, str]:
        """Set the status of a workflow; a promotion needs both of NEEDS."""
        if status not in STATUSES:
            raise WorkflowLibraryError("invalid", rule="status")
        self.read("workflows", record_id)
        meta = self._meta.get(record_id)
        missing = [part for part in NEEDS if part not in meta]
        if status in PROMOTED and missing:
            raise WorkflowLibraryError("not_promotable", detail=missing)
        meta["status"] = status
        self._meta.put(record_id, meta, author)
        return {"status": status}

    def promotion_record(self, record_id: str) -> Json:
        """The two time stamps of a skill (REQ-WFM-007).

        `idea` is the time of its first version, `promoted` the time of the first step
        out of draft (tested or trusted), None while it is a draft. Both come from the
        history the Storage keeps, so nothing extra is written.
        """
        idea = self.history("workflows", record_id)[0]["time"]
        return {"idea": idea, "promoted": self._promoted_time(record_id)}

    def _promoted_time(self, record_id: str) -> Any:
        if not self._has_meta(record_id):
            return None
        for entry in _storage_call(self._storage.history, TableMeta.TABLE, record_id):
            record = self._storage.get(TableMeta.TABLE, record_id, entry["version"])
            if record["doc"]["status"] in PROMOTED:
                return entry["time"]
        return None

    def _has_meta(self, record_id: str) -> bool:
        return record_id in self._storage.ids(TableMeta.TABLE)

    def step_view(
        self, record_id: str, events: Sequence[Json], step: str | None = None
    ) -> Json:
        """The view of the run `events` that fits the token budget of `step`.

        REQ-WFM-008. The stored context graph with the id of the workflow (or `chat`) is
        the design-time template: its process node `step` may carry `budget_tokens`; the
        graph itself is rebuilt from the events (context_graph.replay) and never stored.

        Returns:
            {"text", "budget_tokens", "expanded"}; `expanded` are the groups shown in
            detail.
        """
        template = self.read("context_graphs", record_id)["doc"]
        budget = DEFAULT_STEP_BUDGET
        if step is not None:
            matching = (
                n
                for n in template["nodes"]
                if n["id"] == step and n["kind"] == "process"
            )
            node = next(matching, None)
            if node is None:
                raise WorkflowLibraryError("not_found", detail=step)
            budget = node.get("budget_tokens", budget)
        view = context_graph.default_view(context_graph.replay(events))
        text, expanded = context_graph.render(view, budget_tokens=budget)
        return {"text": text, "budget_tokens": budget, "expanded": expanded}

    def variant_of(self, record_id: str, version: int | None = None) -> str | None:
        """The character variant the workflow names, or None (REQ-WFM-010).

        The key `variant` of its document; the chat service sends it to the frontend
        while the workflow runs.
        """
        return self.read("workflows", record_id, version)["doc"].get("variant")

    def check_budget(
        self, record_id: str, budget: Mapping[str, float], version: int | None = None
    ) -> Json:
        """The estimate and the budgets it exceeds (REQ-WFM-009).

        Seconds, calls, tokens; a key that is absent is unlimited. The run itself is
        refused by the Workflow execution (IF-202 `refused`).
        """
        estimate = self.estimate(record_id, version)
        exceeded = [
            key for key in COST_KEYS if key in budget and estimate[key] > budget[key]
        ]
        return {"estimate": estimate, "exceeded": exceeded}

    def estimate(self, record_id: str, version: int | None = None) -> Json:
        """The order, the critical path and the sums of the costs of a workflow.

        order: a topological order of the process nodes; critical path: the longest
        chain by seconds; sums over all nodes, a session node counts its maximum cycles
        times the cost of one cycle. The stored version was checked on save (no cycle),
        so the order always exists.
        """
        doc = self.read("workflows", record_id, version)["doc"]
        nodes = {n["id"]: n for n in doc["nodes"]}
        costs = self._costs()
        cost = {i: _cost_of(node, costs) for i, node in nodes.items()}
        order, best, via = _longest_chains(nodes, doc["edges"], cost)
        critical = _critical_path(best, via)

        def process(ids: Sequence[str]) -> list[str]:
            return [i for i in ids if nodes[i]["kind"] == "process"]

        sums = {key: sum(c[key] for c in cost.values()) for key in COST_KEYS}
        return {
            "order": process(order),
            "critical_path": process(critical[::-1]),
            **sums,
        }

    # --- the kind `transforms` (IF-203 v1, A-111, G-V2.TOOLBOX): the code in the table
    # `transforms`, trust and lifecycle in `transform_meta` (A-110, A-112) ---
    # A new version of the code leaves the meta record as it is (REQ-WFM-092); who may
    # set a value is the rule of the toolbox, not of the library.

    def _read_transform(self, record_id: str, version: int | None) -> Json:
        wanted = version or self._current("transforms", record_id) or None
        entry = _storage_call(self._storage.get, "transforms", record_id, wanted)
        meta = self.get_meta(record_id)
        entry.update(trust=meta["trust"], lifecycle=meta["lifecycle"])
        return entry

    def _save_transform(
        self,
        record_id: str,
        doc: Json,
        author: str,
        expected_version: int | None,
    ) -> dict[str, int]:
        saved = self._put("transforms", record_id, doc, author, expected_version)
        # the first save of an id: untrusted and draft
        if record_id not in self._storage.ids(TRANSFORM_META):
            meta = {"trust": "untrusted", "lifecycle": "draft", "changed_by": author}
            _storage_call(self._storage.put, TRANSFORM_META, record_id, meta, author)
        return saved

    def get_meta(self, record_id: str) -> Json:
        """The meta record of a transform."""
        self._known_transform(record_id)
        return _storage_call(self._storage.get, TRANSFORM_META, record_id)["doc"]

    def get_trust(self, record_id: str) -> str:
        """The trust of a transform."""
        return self.get_meta(record_id)["trust"]

    def get_lifecycle(self, record_id: str) -> str:
        """The lifecycle of a transform."""
        return self.get_meta(record_id)["lifecycle"]

    def set_meta(self, record_id: str, author: str, **fields: Any) -> Json:
        """One new version of the meta record with these fields.

        `changed_by` is the author. A value outside the lists, a field of the wrong type
        or an unknown field is invalid/schema with the field as detail, and nothing
        changes.
        """
        meta = dict(self.get_meta(record_id))
        for name, value in fields.items():
            self._check_field(name, value)
        meta.update(fields, changed_by=author)
        # trust and lifecycle values are checked by the table
        _storage_call(self._storage.put, TRANSFORM_META, record_id, meta, author)
        return meta

    @staticmethod
    def _check_field(name: str, value: object) -> None:
        wanted = TRANSFORM_FIELDS.get(name)
        if name not in TRANSFORM_FIELDS or (
            wanted is not None and type(value) is not wanted
        ):
            raise WorkflowLibraryError("invalid", rule="schema", detail=name)

    def set_trust(self, record_id: str, trust: str, author: str) -> dict[str, str]:
        """Set the trust of a transform."""
        return {"trust": self.set_meta(record_id, author, trust=trust)["trust"]}

    def set_lifecycle(
        self,
        record_id: str,
        lifecycle: str,
        author: str,
        evidence: str | None = None,
    ) -> dict[str, str]:
        """Set the lifecycle of a transform, with the evidence when given."""
        fields = {"lifecycle": lifecycle}
        if evidence is not None:
            fields["evidence"] = evidence
        meta = self.set_meta(record_id, author, **fields)
        return {"lifecycle": meta["lifecycle"]}

    def _known_transform(self, record_id: str) -> None:
        if record_id not in self._storage.ids("transforms"):
            raise WorkflowLibraryError("not_found", detail=record_id)


# the signature that the harness of IF-203 reads: it asks for `is_owner` and `pins`
vars(WorkflowLibrary.__init__)["__signature__"] = LIBRARY_SIGNATURE
