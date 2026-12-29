"""Reproductions of the Verify findings of G-V4.GRAPHSTORE.MIGRATION (verification-report.md, V-1 to V-5, V-7).

    python repro_findings.py CHECKOUT

CHECKOUT is a checkout of goal/v4.graphstore.migration (run with the venv mia312 and PYTHONDONTWRITEBYTECODE=1). Every store is a new
FileBackend in a temporary folder; nothing touches a data/ folder or a database. Each block prints FOUND (the finding is present) or
not found. Written by the AI reviewer from the experiments of the two read-only review agents of this Verify, re-run by the reviewer.
"""
import hashlib
import json
import os
import shutil
import sys
import tempfile

REPO = os.path.abspath(sys.argv[1])
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
import graph_migration as gm      # noqa: E402
import graph_model                # noqa: E402
import record_tables              # noqa: E402
from storage import Storage       # noqa: E402
from storage_files import FileBackend  # noqa: E402

TMP = tempfile.mkdtemp(prefix="mig-verify-")


def store():
    return Storage(FileBackend(tempfile.mkdtemp(dir=TMP)))


def doc(note="n", extra=None, edge_label=None):
    d = {"nodes": [{"id": "a", "kind": "data", "note": note}, {"id": "p", "kind": "process"}, {"id": "b", "kind": "data"}],
         "edges": [{"from": "a", "to": "p"}, {"from": "p", "to": "b"}], "title": "T", "implemented_by": "x.y"}
    if extra:
        d["nodes"][0].update(extra)
    if edge_label:
        d["edges"][1]["label"] = edge_label
    return d


def say(name, found, detail):
    print("%-58s %s  %s" % (name, "FOUND" if found else "not found", detail))


# V-1 (REQ-WFM-207): old versions A, A, B; the second run adds a version
s = store()
for note in ("A", "A", "B"):
    s.put("workflows", "g", doc(note), "owner")
gm.real_move(s)
first = len(s.backend.versions("graphs", "g"))
gm.real_move(s)
second = len(s.backend.versions("graphs", "g"))
newest = s.backend.versions("graphs", "g")[-1]["doc"]
say("V-1 a second move adds a version", second != first, "versions after run 1: %d, after run 2: %d; newest description %r"
    % (first, second, newest.get("description")))

# V-2 (REQ-WFM-206): an old row with an empty author; the move stops after the first graph
s = store()
s.put("workflows", "a1", doc(), "owner")
s.put("workflows", "z9", doc(), "")
try:
    report = gm.real_move(s)
    say("V-2 a move stops half done", False, "moved %s, refused %s" % (report["moved"], report["refused"]))
except Exception as err:      # noqa: BLE001
    say("V-2 a move stops half done", bool(s.backend.ids("graphs")), "%r; stored graphs now %s" % (err, sorted(s.backend.ids("graphs"))))

# V-3 (REQ-RUN-063): a store that fails with an error other than StorageError (psycopg.OperationalError, OSError) stops the skill
try:
    from call_recording import Recording, RecordingModel, ScriptedModel
    from run_store import INPUTS, LIBRARY, SKILLS, scripted_tools
    from library import Library
    from core import Core

    class Down:
        def __getattr__(self, name):
            raise ConnectionError("connection refused")

    rec = Recording()
    runs = tempfile.mkdtemp(dir=TMP)
    core = Core(SKILLS, Library(LIBRARY), runs, model=RecordingModel(ScriptedModel(), rec), tools=scripted_tools(rec),
                graph_store=graph_model.live_store(Down()))
    try:
        result = core.run("verify_claim", INPUTS.get("verify_claim"), started_by="command")
        say("V-3 a store outage stops the skill", False, "status %s" % result.status)
    except Exception as err:      # noqa: BLE001
        say("V-3 a store outage stops the skill", True, "raised %s: %s" % (type(err).__name__, err))
except ImportError as err:
    say("V-3 a store outage stops the skill", False, "not run: %s" % err)

# V-4 (REQ-WFM-211): fields the conversion drops are not reported
s = store()
s.put("workflows", "g", doc(extra={"label": "Question", "inputs": ["q"]}, edge_label="L"), "owner")
row = gm.real_move(s)["rows"][0]
say("V-4 dropped fields not reported", row["differences"] == [], "differences %s" % row["differences"])

# V-5 (REQ-WFM-230): both stores hold workflows/review (as after files-to-db); the trial counts it twice
lib, graphs = FileBackend(tempfile.mkdtemp(dir=TMP)), FileBackend(tempfile.mkdtemp(dir=TMP))
Storage(lib).put("workflows", "review", doc("x"), "owner")
Storage(graphs).put("workflows", "review", doc("x"), "owner")
report, _ = gm.trial(lib, folder=tempfile.mkdtemp(dir=TMP), graph_backend=graphs)
say("V-5 the two-store trial counts old rows twice", report["fingerprint"] != gm.fingerprint(lib),
    "versions %s; trial fingerprint equals the library's: %s" % (report["rows"][0]["versions"], report["fingerprint"] == gm.fingerprint(lib)))

# V-7a (REQ-WFM-212, interface): sorted by the JSON text, not by [table, id, version]
s = store()
for i in range(11):
    s.put("workflows", "h", doc("n%d" % i), "owner")
rows = gm._old_rows(s.backend)
natural = hashlib.sha256(json.dumps(sorted(rows, key=lambda r: r[:3]), sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=False).encode("utf-8")).hexdigest()
say("V-7a fingerprint order differs from [table, id, version]", natural != gm.fingerprint(s.backend), "11 versions of one record")

# V-7b (REQ-RTB-040): a migrate entry without `n` is accepted
record = {"graph": "g", "version": 1, "from_version": 0, "kind": "migrate", "author": "migration", "time": "2026-11-29T00:00:00Z",
          "entries": [{"op": "migrate", "source_table": "workflows", "source_id": "g", "source_version": 1, "source_author": "owner",
                       "source_time": "2026-11-29T00:00:00Z"}]}
try:
    answer = record_tables.validate("graph_changes", record)
except Exception as err:      # noqa: BLE001
    answer = "raised %r" % err
say("V-7b a migrate entry without n accepted", answer is None, "validate answered %r" % (answer,))

shutil.rmtree(TMP, True)
