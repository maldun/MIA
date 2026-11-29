"""Snapshots of the skill set (part snapshotStore, FR-47, G-V2.SNAPSHOT, task T-SN-01; REQ-WFM-061 to 066).

A snapshot is a named record that is written once: every item of the kinds skills, workflows, context_graphs and transforms with its current version (a transform also
with trust and lifecycle) and the model pins in force. A restore never deletes a version: it first keeps the current state as a snapshot of its own, then moves the
pointer of every item to the stored version (`set_current_version`, A-121, D-241; `restore` of IF-203 keeps its v0 meaning and is not used here).

`library` offers IF-203 v2 as far as snapshots need it: list_ids(kind), read(kind, id, version=None), save(kind, id, doc, author), set_current_version(kind, id, version, author),
get_trust(id), set_trust(id, trust, author), get_lifecycle(id), set_lifecycle(id, lifecycle, author, evidence=None), pins(); the snapshots themselves are records of the kind
`snapshots`. IF-203 v4 (A-240) adds the stored graphs: graph_ids(), newest_graph_version(id), restore_graph(id, version, author, reason), has_record(kind, id),
migrated_versions(table, id); a graph item is restored as a new version, and an item of an old kind whose record is gone through its `migrate` entry (an item no
entry names is skipped and listed in the answer, A-244). `accounts.is_owner(account)` says whether an account is the owner (the account that creates accounts, REQ-WFM-066).
"""
import logging
import time

log = logging.getLogger("snapshot_store")

KINDS = ("skills", "workflows", "context_graphs", "transforms")
GRAPHS = "graphs"       # IF-203 v4 (A-240): one item per stored graph beside the four kinds, restored as a new version, never by a pointer
OLD_KINDS = ("workflows", "context_graphs")     # their records may be gone after the move: then the stored version their `migrate` entry names
FORMAT = 1          # raised when the meaning of the stored record changes (A-121: the record is open, a reader ignores what it does not know)


class Conflict(Exception):
    """a snapshot name that exists (A-121: `conflict`, D-240 O3)"""


class InvalidName(ValueError):
    """an empty or missing snapshot name; a class of its own so that no other ValueError is taken for it (F-04)"""


class Malformed(Exception):
    """a stored snapshot whose items cannot be restored (a missing field, a kind that does not exist); nothing was changed (F-04)"""


class ItemNotFound(Exception):
    """an item of an old kind whose record is gone and that no `migrate` entry names (IF-203 v4); nothing was changed"""

    def __init__(self, item):
        super().__init__(item)
        self.item = item


class Refused(Exception):
    """a request of an account that is not the owner (REQ-WFM-066)"""


class NotFound(Exception):
    """a snapshot name that does not exist (A-121: `not_found`)"""


class SnapshotStore:
    def __init__(self, library, accounts, clock=time.time):
        self.library, self.accounts, self.clock = library, accounts, clock
        self.graphs = hasattr(library, "graph_ids")      # a library of IF-203 v4; one of v2 (such as the snapshot lab of the tests) has no stored graphs

    def _owner_only(self, account):
        if not self.accounts.is_owner(account):
            raise Refused(account)

    def _items(self):
        """every item of the four kinds with its current version; a transform also with trust and lifecycle (REQ-WFM-061)"""
        items = []
        for kind in KINDS:
            for record_id in self.library.list_ids(kind):
                item = {"kind": kind, "id": record_id, "version": self.library.read(kind, record_id)["version"]}
                if kind == "transforms":
                    item.update(trust=self.library.get_trust(record_id), lifecycle=self.library.get_lifecycle(record_id))
                items.append(item)
        items += [{"kind": GRAPHS, "id": graph_id, "version": self.library.newest_graph_version(graph_id)} for graph_id in self._graph_ids()]
        return items

    def _graph_ids(self):
        return self.library.graph_ids() if self.graphs else []

    @staticmethod
    def _check_items(name, stored):
        """a snapshot is data from the database: look at every item before the first write, so a broken one changes nothing and costs no automatic snapshot"""
        items = stored.get("items") if isinstance(stored, dict) else None
        if not isinstance(items, list):
            raise Malformed(name)
        for item in items:
            ok = isinstance(item, dict) and item.get("kind") in KINDS + (GRAPHS,) and isinstance(item.get("id"), str) and type(item.get("version")) is int
            if ok and item["kind"] == "transforms":
                ok = "trust" in item and "lifecycle" in item
            if not ok:
                raise Malformed(name)

    def _write(self, name, account):
        if not isinstance(name, str) or not name:
            raise InvalidName("a snapshot needs a name")
        if name in self.library.list_ids("snapshots"):
            raise Conflict(name)
        doc = {"name": name, "time": self.clock(), "author": account, "items": self._items(), "pins": self.library.pins(), "format": FORMAT}
        self.library.save("snapshots", name, doc, account)      # written once: the name was free above and nothing else changes a snapshot
        return {"name": name, "time": doc["time"], "author": account}

    def snapshot(self, name, account):
        """REQ-WFM-061, 066: stores the state under `name`; a non-owner is refused with Refused, a name that exists with Conflict"""
        self._owner_only(account)
        return self._write(name, account)

    def read_snapshot(self, name):
        """the record as stored: {"name", "time", "author", "items": [{"kind", "id", "version", ("trust", "lifecycle" for a transform)}], "pins": {...}, ...}"""
        if name not in self.library.list_ids("snapshots"):
            raise NotFound(name)
        return self.library.read("snapshots", name)["doc"]

    def list_snapshots(self, account):
        """REQ-WFM-062: [{"name", "time", "author"}], oldest first, exactly these three fields; owner only"""
        self._owner_only(account)
        docs = [self.read_snapshot(name) for name in self.library.list_ids("snapshots")]
        return [{"name": d["name"], "time": d["time"], "author": d["author"]} for d in sorted(docs, key=lambda d: (d["time"], d["name"]))]

    def restore_snapshot(self, name, account):
        """REQ-WFM-063 to 066: keeps the current state as "before restore of <name>" (` (2)`, ` (3)` ... when that name exists; author: the owner), then gives every item the
        version, trust and lifecycle of the snapshot and deletes no version. If a step fails, the items already changed are changed back, the kept snapshot stays and the
        error is raised. A non-owner is refused and nothing changes."""
        self._owner_only(account)
        stored = self.read_snapshot(name)
        self._check_items(name, stored)
        resolved = [(item, self._resolved(item)) for item in stored["items"]]
        items = [target for _, target in resolved if target is not None]
        skipped = [dict(item) for item, target in resolved if target is None]
        kept = "before restore of %s" % name
        taken, count = set(self.library.list_ids("snapshots")), 1
        while kept in taken:
            count += 1
            kept = "before restore of %s (%d)" % (name, count)
        self._write(kept, account)
        undo = []          # what each item was before, in the order changed: the way back
        try:
            for item in items:
                kind, record_id = item["kind"], item["id"]
                state = self._state_of(kind, record_id)
                if kind == GRAPHS:      # a refused graph is not changed, so it has no way back
                    self.library.restore_graph(record_id, item["version"], account, "restore of %s" % name)
                    undo.append(state)
                    continue
                undo.append(state)
                self.library.set_current_version(kind, record_id, item["version"], account)
                if kind == "transforms":
                    self.library.set_trust(record_id, item["trust"], account)
                    self.library.set_lifecycle(record_id, item["lifecycle"], account, evidence="restore of %s" % name)
        except Exception:
            for before in reversed(undo):
                try:
                    self._put_back(before, account, name)
                except Exception:          # the caller must see the error that started the restore, not one of the way back
                    log.exception("snapshot restore: could not change %s/%s back", before["kind"], before["id"])
            raise
        return {"kept_as": kept, **({"skipped": skipped} if skipped else {})}

    def _resolved(self, item):
        """the item itself, or for an old-kind item whose record is gone the stored graph version made from the greatest old version up to its
        own (a version the move did not keep had the content of the one before it), or None when no `migrate` entry names its table and ID: after
        the move that is a derived document, which is skipped (REQ-WFM-225, A-244)"""
        if not self.graphs or item["kind"] not in OLD_KINDS or self.library.has_record(item["kind"], item["id"]):
            return item
        moved = self.library.migrated_versions(item["kind"], item["id"])
        if not moved:
            return None
        earlier = [n for n in moved if n <= item["version"]]
        if not earlier:
            raise ItemNotFound(dict(item))
        return {"kind": GRAPHS, "id": item["id"], "version": moved[max(earlier)]}

    def _state_of(self, kind, record_id):
        if kind == GRAPHS:
            return {"kind": kind, "id": record_id, "version": self.library.newest_graph_version(record_id)}
        state = {"kind": kind, "id": record_id, "version": self.library.read(kind, record_id)["version"]}
        if kind == "transforms":
            state.update(trust=self.library.get_trust(record_id), lifecycle=self.library.get_lifecycle(record_id))
        return state

    def _put_back(self, state, account, name):
        if state["kind"] == GRAPHS:      # a graph goes back by saving its content from before the call as a new version (REQ-WFM-224)
            self.library.restore_graph(state["id"], state["version"], account, "put back after the failed restore of %s" % name)
            return
        self.library.set_current_version(state["kind"], state["id"], state["version"], account)
        if state["kind"] == "transforms":
            self.library.set_trust(state["id"], state["trust"], account)
            self.library.set_lifecycle(state["id"], state["lifecycle"], account)
