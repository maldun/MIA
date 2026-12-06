"""The move of the old graph documents into the stored form (N-2.3, G-V4.GRAPHSTORE.MIGRATION; REQ-WFM-200 to 215, REQ-WFM-228).

An old graph is a record of `workflows` or `context_graphs` in the document form {nodes, edges, title, implemented_by}. The move saves every
version of every old graph that is not a derived document (written by run_workflow.sync_skills, a `skill` key) as the next version of the stored
graph with the same ID, through CORE's save path, and writes one `migrate` record of changes per saved version (IF-302 v16). The names are those of
specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/interface.md.

- to_stored(graph_id, doc, kind="workflow") -> {"graph": <stored form>} | {"refused": {"rule", "detail"}}
- move_documents(storage, author="migration", kind="real", graphs=None) -> report; real_move(storage, graphs=None) -> report (kind `real`)
- trial(library_backend, folder=None, graph_backend=None) -> (report, folder) (kind `trial`, on a copy of both stores in a new files store)
The library store (`storage`) holds the old rows; the graph store (`graphs`, the library store when left out) the stored graphs and their records
of changes (A-243, REQ-WFM-229 to 231): an installation with "store": "database" keeps the library on files and the graphs in the database.
- fingerprint(backend) -> SHA-256 hex of the old rows of `workflows` and `context_graphs`
- write_report(report, folder) -> (json_path, txt_path)
- remove_old_rows(storage, report_path, archive_folder) -> {"removed", "archive"}; refuses with MigrationRefused
"""
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone

try:
    from . import graph_rule_set, record_tables
    from .graph_model import GraphModel
    from .storage import Storage, StorageError, table_definitions
    from .storage_files import FileBackend
except ImportError:  # used as plain script / in tests
    import graph_rule_set
    import record_tables
    from graph_model import GraphModel
    from storage import Storage, StorageError, table_definitions
    from storage_files import FileBackend

OLD_TABLES = {"workflows": "workflow", "context_graphs": "context"}      # the old table and the kind of the stored graph it becomes
STEP_TYPES = {"process": "transform", "data": "data"}
CARRIED = {"step": ("id", "kind", "note"), "connection": ("id", "from", "to", "data"), "graph": ("id", "nodes", "edges", "title", "implemented_by")}
NOT_IMPORTED = "not imported yet"


class MigrationRefused(Exception):
    """a removal of the old rows that is refused; the text starts with `not a real-move report` or `the old rows changed since the report`"""


def to_stored(graph_id, doc, kind="workflow"):
    """One old version in the stored form (REQ-WFM-201 to 203): a process step becomes a transform with the document's `implemented_by`, the title
    and the notes go into `description`, a connection without ID gets `e<n>` by its position."""
    steps = []
    for node in doc["nodes"]:
        step_type = STEP_TYPES.get(node.get("kind"))
        if step_type is None:
            return {"refused": {"rule": "node_identity", "detail": node.get("id")}}
        data = {"type": step_type}
        if step_type == "transform":
            if not doc.get("implemented_by"):
                return {"refused": {"rule": "schema_break", "detail": "toolbox_id"}}
            data["toolbox_id"] = doc["implemented_by"]
        steps.append({"id": node["id"], "data": data})
    connections = [{"id": e.get("id", "e%d" % n), "from": e["from"], "to": e["to"], "data": e.get("data", {})} for n, e in enumerate(doc["edges"], start=1)]
    lines = ([doc["title"]] if doc.get("title") else []) + ["%s: %s" % (n["id"], n["note"]) for n in doc["nodes"] if n.get("note")]
    graph = {"id": graph_id, **({"kind": "context"} if kind == "context" else {}), "context_graph_id": "", "testbench_id": "",
             "description": "\n".join(lines), "nodes": steps, "edges": connections}
    return {"graph": graph}


def _old_graphs(backend):
    """[(table, id, [entries])] of every old graph, by table and ID"""
    return [(table, record_id, backend.versions(table, record_id)) for table in OLD_TABLES for record_id in sorted(backend.ids(table))]


def fingerprint(backend):
    """The SHA-256 of the canonical JSON of the sorted [table, id, version, data, author, time] of every old row (REQ-WFM-212)."""
    rows = sorted(_old_rows(backend), key=lambda row: json.dumps(row, sort_keys=True))
    return hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()


def _old_rows(backend):
    return [[table, record_id, n, entry["doc"], entry["author"], entry["time"]]
            for table, record_id, found in _old_graphs(backend) for n, entry in enumerate(found, start=1)]


def _now():
    return datetime.now(timezone.utc)


def _derived_row(graphs, record_id, newest):
    """REQ-WFM-204: a derived document names its skill's stored graph (in the graph store), the pipeline `<name>@<version>` the import saves it as"""
    pipeline = newest.get("pipeline")
    imported = isinstance(pipeline, str) and bool(graphs.backend.versions("graphs", pipeline))
    return {"document": record_id, "skill": newest["skill"], "graph": pipeline if imported else NOT_IMPORTED}


def _check(model, graph):
    """The refused rows of one converted version: the rule report of its kind, else the save path's first refusal (REQ-WFM-206)"""
    report = graph_rule_set.rule_report(graph)
    if report:
        return [{"rule": item["rule"], "detail": ", ".join(item["parts"])} for item in report]
    nodes, edges = model._scoped(graph)      # the save path's own checks, run before anything is written
    refused = model._first_refusal(graph, graph.get("kind", "workflow"), nodes, edges)
    return [{"rule": refused.rule, "detail": refused.detail}] if refused else []


def _moved_sources(storage, graph_id, table):
    """({old version: stored version} named by the `migrate` records of the graph, or None when a stored version has no such record (REQ-WFM-208),
    the pending record of the next version or None). A record whose version was not saved is pending: an interrupted move wrote it first."""
    stored = len(storage.backend.versions("graphs", graph_id))
    moved, pending = {}, None
    for version in range(1, stored + 2):
        found = storage.backend.versions("graph_changes", "%s/%d" % (graph_id, version))
        entry = found[-1]["doc"]["entries"][0] if found and found[-1]["doc"].get("kind") == "migrate" else None
        if entry is not None and (entry["source_table"], entry["source_id"]) != (table, graph_id):
            entry = None
        if version > stored:
            pending = entry
        elif entry is None:
            return None, None
        else:
            moved[entry["source_version"]] = version
    return moved, pending


def _migrate_record(graph_id, version, table, n, entry):
    """the `migrate` record of changes of stored version `version`, made from old version `n` (REQ-WFM-205, IF-302 v16)"""
    return {"graph": graph_id, "version": version, "from_version": version - 1, "kind": "migrate",
            "entries": [{"n": 1, "op": "migrate", "source_table": table, "source_id": graph_id, "source_version": n,
                         "source_author": entry["author"], "source_time": entry["time"]}]}


def _problems(model, table, record_id, n, entry):
    """the refused rows of one old version: conversion, the rules and the save path, then its `migrate` record (REQ-WFM-206, A-244)"""
    converted = to_stored(record_id, entry["doc"], OLD_TABLES[table])
    if "refused" in converted:
        return None, [converted["refused"]]
    problems = _check(model, converted["graph"])
    if not problems:
        refused = record_tables.validate("graph_changes", _migrate_record(record_id, n, table, n, entry))
        problems = [refused] if refused else []
    return converted["graph"], problems


def _plan(storage, graph_store, model):
    """Every old graph of the library store converted and checked against the graph store before the first write (REQ-WFM-206, 229):
    (work, derived rows, refused rows)"""
    work, derived, refused = [], [], []
    tables_of = {}
    for table, record_id, found in _old_graphs(storage.backend):
        tables_of.setdefault(record_id, []).append(table)
    for table, record_id, found in _old_graphs(storage.backend):
        if not found:
            continue
        if "skill" in found[-1]["doc"]:
            derived.append(_derived_row(graph_store, record_id, found[-1]["doc"]))
            continue
        if len(tables_of[record_id]) > 1:
            refused.append({"graph": record_id, "rule": "conflict", "detail": "in %s" % " and ".join(tables_of[record_id])})
            continue
        moved, pending = _moved_sources(graph_store, record_id, table)
        if moved is None:
            refused.append({"graph": record_id, "rule": "conflict", "detail": "a stored version without a migrate entry"})
            continue
        graphs, problems = [], []
        for n, entry in enumerate(found, start=1):
            graph, problems = _problems(model, table, record_id, n, entry)
            if problems:
                break
            graphs.append(graph)
        refused += [dict({"graph": record_id}, **p) for p in problems]
        work.append({"table": table, "id": record_id, "entries": found, "graphs": graphs, "moved": moved, "pending": pending})
    return work, derived, refused


def _content(graph):
    return {k: v for k, v in graph.items() if k != "id"}


def _save_versions(storage, model, item, author):
    """Saves each old version that no `migrate` record names, oldest first (REQ-WFM-200, 205, 207); the record is written first, so an interrupted
    move finds it as pending and saves the version it names. Returns {old version: stored version or None for not kept}.
    A version whose converted content equals the one before it is not kept, on every run: it has no record, so the comparison must not depend
    on what is stored (REQ-WFM-207, A-244)."""
    graph_id, kept = item["id"], dict(item["moved"])
    graphs = item["graphs"]
    for n, (entry, graph) in enumerate(zip(item["entries"], graphs), start=1):
        if n > 1 and _content(graphs[n - 2]) == _content(graph):
            kept[n] = None                    # the save path keeps no version of the same content (REQ-WFM-211)
            continue
        if n in kept:
            continue
        version = len(storage.backend.versions("graphs", graph_id)) + 1
        if item["pending"] is None or item["pending"]["source_version"] != n:
            storage.put("graph_changes", "%s/%d" % (graph_id, version), _migrate_record(graph_id, version, item["table"], n, entry), author,
                        expected_version=0)
        item["pending"] = None
        saved = model.save_graph(graph)
        if not saved.saved:
            raise StorageError("invalid", rule=saved.rule, detail=saved.detail)
        kept[n] = saved.version
    return kept


def _differences(expected, actual):
    """REQ-WFM-211: every step, connection or field of the converted old version that the stored version does not hold"""
    found = []
    have = actual["description"].split("\n")
    lines = expected["description"].split("\n") if expected["description"] else []
    for step in expected["nodes"]:
        line = next((l for l in lines if l.startswith(step["id"] + ": ")), None)
        if line is not None and line not in have:
            found.append("description: note of %s missing" % step["id"])
    if lines and not lines[0].startswith(tuple(s["id"] + ": " for s in expected["nodes"])) and lines[0] != have[0]:
        found.append("description: title differs")
    for what, key in (("step", "nodes"), ("connection", "edges")):
        stored = {part["id"]: part for part in actual[key]}
        for part in expected[key]:
            other = stored.get(part["id"])
            if other is None:
                found.append("%s %s missing" % (what, part["id"]))
                continue
            for field in sorted(set(part) | set(other)):
                if field != "id" and part.get(field) != other.get(field):
                    found.append("%s %s: %s differs" % (what, part["id"], field))
        found += ["%s %s added" % (what, i) for i in stored if i not in {p["id"] for p in expected[key]}]
    return found


def _not_moved(doc, graph):
    """REQ-WFM-211 (A-244): the fields of an old version the conversion does not carry, steps, then connections (by their stored ID), then the
    document, each in sorted order"""
    found = []
    for node in doc["nodes"]:
        found += ["step %s: %s not moved" % (node["id"], f) for f in sorted(set(node) - set(CARRIED["step"]))]
    for edge, stored in zip(doc["edges"], graph["edges"]):
        found += ["connection %s: %s not moved" % (stored["id"], f) for f in sorted(set(edge) - set(CARRIED["connection"]))]
    return found + ["graph: %s not moved" % f for f in sorted(set(doc) - set(CARRIED["graph"]))]


def _row(model, item, kept):
    """the report row of one old graph (REQ-WFM-210)"""
    differences = []
    for n, graph in enumerate(item["graphs"], start=1):
        if kept[n] is None:
            differences.append("version %d: not kept, same content as version %d" % (n, n - 1))
            continue
        found = _not_moved(item["entries"][n - 1]["doc"], graph) + _differences(graph, model.read_graph(item["id"], kept[n]))
        differences += ["version %d: %s" % (n, d) if len(item["graphs"]) > 1 else d for d in found]
    newest_old = item["entries"][-1]["doc"]
    newest = model.read_graph(item["id"])
    versions = len({v for v in kept.values() if v is not None})
    return {"graph": item["id"], "table": item["table"], "steps": [len(newest_old["nodes"]), len(newest["nodes"])],
            "connections": [len(newest_old["edges"]), len(newest["edges"])], "versions": [len(item["entries"]), versions], "differences": differences}


def move_documents(storage, author="migration", kind="real", graphs=None):
    """The move of the old rows of `storage` into the graph store `graphs` (the same Storage when left out; REQ-WFM-200, 204 to 208, 210, 211,
    229): all or nothing, every old graph checked before the first write."""
    graphs = graphs or storage
    model = GraphModel(graphs, author=author)
    report = {"kind": kind, "time": _now().isoformat(timespec="seconds"), "fingerprint": fingerprint(storage.backend), "moved": False,
              "rows": [], "derived": [], "refused": []}
    work, report["derived"], report["refused"] = _plan(storage, graphs, model)
    if report["refused"]:
        return report
    kept = [_save_versions(graphs, model, item, author) for item in work]
    report["rows"] = [_row(model, item, done) for item, done in zip(work, kept)]
    report["moved"] = True
    return report


def real_move(storage, graphs=None):
    """The move on the live stores, report kind `real`."""
    return move_documents(storage, kind="real", graphs=graphs)


def trial(library_backend, folder=None, graph_backend=None):
    """The move on a copy of every record of the library store and then of the graph store in one new files store (REQ-WFM-209, 230); both
    stores are only read. Returns (report, folder)."""
    folder = folder or tempfile.mkdtemp(prefix="mia-migration-trial-")
    copy = FileBackend(folder)
    sources = [library_backend] + ([graph_backend] if graph_backend is not None and graph_backend is not library_backend else [])
    for source in sources:
        for table in sorted(table_definitions()):
            for record_id in source.ids(table):
                for entry in source.versions(table, record_id):
                    copy.append(table, record_id, entry)
    return move_documents(Storage(copy), kind="trial"), folder


def report_lines(report):
    """the readable text of a report (REQ-WFM-210)"""
    lines = ["%s move, %s, fingerprint %s, %s" % (report["kind"], report["time"], report["fingerprint"], "moved" if report["moved"] else "nothing moved")]
    lines += ["%s: steps %d/%d, connections %d/%d, versions %d/%d, differences %s"
              % (r["graph"], *r["steps"], *r["connections"], *r["versions"], "; ".join(r["differences"]) or "none") for r in report["rows"]]
    lines += ["%s → %s" % (r["document"], r["graph"]) for r in report["derived"]]
    lines += ["refused %s: %s %s" % (r["graph"], r["rule"], r["detail"]) for r in report["refused"]]
    return lines


def write_report(report, folder):
    """`<folder>/<time>-<kind>.json` and `.txt` of the same content (REQ-WFM-210); returns both paths"""
    os.makedirs(folder, exist_ok=True)
    base = os.path.join(folder, "%s-%s" % (_now().strftime("%Y%m%dT%H%M%S%fZ"), report["kind"]))
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    with open(base + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines(report)) + "\n")
    return base + ".json", base + ".txt"


def _sorted_rows(backend):
    return sorted(_old_rows(backend), key=lambda row: json.dumps(row, sort_keys=True))


def _archive_of(archive_folder, fingerprint_hex):
    """the path of an archive in the folder written for these rows, or None"""
    if not os.path.isdir(archive_folder):
        return None
    for name in sorted(os.listdir(archive_folder)):
        if name.endswith("-archive.json"):
            path = os.path.join(archive_folder, name)
            with open(path, encoding="utf-8") as f:
                if json.load(f).get("fingerprint") == fingerprint_hex:
                    return path
    return None


def remove_old_rows(storage, report_path, archive_folder):
    """Removes every record of `workflows` and `context_graphs` (REQ-WFM-213 to 215, 228): only with a real-move report of the current rows,
    after a durable archive of every old row. A removal interrupted after its archive accepts the same report again while every row left is in
    that archive. Returns {"removed": [[table, id]], "archive": path}."""
    with open(report_path, encoding="utf-8") as f:
        report = json.load(f)
    if report.get("kind") != "real" or not report.get("moved"):
        raise MigrationRefused("not a real-move report: %s (kind %s, %s)" % (report_path, report.get("kind"), "moved" if report.get("moved") else "nothing moved"))
    backend = storage.backend
    rows = _sorted_rows(backend)
    archive = _archive_of(archive_folder, report["fingerprint"])
    if fingerprint(backend) != report["fingerprint"]:
        kept = None
        if archive is not None:
            with open(archive, encoding="utf-8") as f:
                kept = json.load(f)["rows"]
        if kept is None or any(row not in kept for row in rows):
            raise MigrationRefused("the old rows changed since the report %s: run the real move again and use its report" % report_path)
    if archive is None:
        os.makedirs(archive_folder, exist_ok=True)
        archive = os.path.join(archive_folder, "%s-archive.json" % _now().strftime("%Y%m%dT%H%M%S%fZ"))
        FileBackend._replace(archive, json.dumps({"fingerprint": report["fingerprint"], "rows": rows}, ensure_ascii=False))     # fsync, rename, fsync of the folder
    removed = []
    for table, record_id, _ in _old_graphs(backend):
        backend.remove(table, record_id)      # the old tables only (REQ-WFM-228); the Storage layer refuses a delete there, they are not deletable
        removed.append([table, record_id])
    return {"removed": removed, "archive": archive}
