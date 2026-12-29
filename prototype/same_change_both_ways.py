"""
FR-116 at prototype level: one change of one graph made twice, once through MIA's HTTP route (graph_api_v2 on Flask, a logged-in owner) and once by an agent
through the core's services, each on its own store. The new version, the refusal of a broken rule with the rule named, and the record of changes must be the same.
Run: /home/maldun/prog/Python/venvs/mia312/bin/python prototype/same_change_both_ways.py
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import kokoro_setup                       # noqa: E402
import accounts                           # noqa: E402
import graph_api_v2                       # noqa: E402
import graph_import                       # noqa: E402
from graph_edit import Refused            # noqa: E402
import record_tables                  # noqa: E402
from storage import Storage, TableSet     # noqa: E402
from storage_files import FileBackend     # noqa: E402

ORIGIN = "http://localhost"


def seeded(work):
    s = kokoro_setup.build({"data_dir": work, "root": work, "skills_dir": os.path.join(ROOT, "skills"), "library_dir": os.path.join(ROOT, "library")}, model=object())
    graph_import.import_skill(s.core, "verify_claim", s.graphs, author="seed")
    return s


def comparable(read, changes):
    return {"graph": read["graph"], "current": read["current"], "changes": [{k: c[k] for k in ("version", "kind", "from_version", "entries")} for c in changes if c["kind"] != "before_the_record"]}


def main():
    work_a, work_b = tempfile.mkdtemp(prefix="both-a-"), tempfile.mkdtemp(prefix="both-b-")
    via_core, via_route = seeded(work_a), seeded(work_b)
    gid = "verify.single@1"
    base = via_core.reader.read_graph(gid)["graph"]
    good = dict(base, description="changed the same way")
    bad = dict(good, edges=good["edges"] + [{"id": "bad", "from": "nowhere", "to": good["nodes"][0]["id"], "data": {}}])

    # the agent, through the core
    saved_core = via_core.writer.save(gid, {"graph": good, "expected_version": 1}, "anna")
    try:
        via_core.writer.save(gid, {"graph": bad, "expected_version": 2}, "anna")
        refused_core = None
    except Refused as err:
        refused_core = (err.status, err.code, err.fields)

    # MIA's route, on the other store, as the first account (the owner)
    people = Storage(FileBackend(tempfile.mkdtemp(prefix="both-accounts-")), tables=[record_tables.table_set(TableSet)])      # MIA hands in her own tables
    accounts.create(people, "anna", "pw-anna-xx", "test")
    web = graph_api_v2.create_app(via_route.backend, people, "files", (ORIGIN,)).test_client()
    assert web.post("/api/login", json={"user": "anna", "password": "pw-anna-xx"}, headers={"Origin": ORIGIN}).status_code == 200
    answer = web.put("/api/v2/graphs/" + gid, json={"graph": good, "expected_version": 1}, headers={"Origin": ORIGIN})
    saved_route = answer.get_json()
    answer = web.put("/api/v2/graphs/" + gid, json={"graph": bad, "expected_version": 2}, headers={"Origin": ORIGIN})
    refused_route = (answer.status_code, answer.get_json()["error"], {k: v for k, v in answer.get_json().items() if k != "error"})

    same_save = saved_core == saved_route
    same_refusal = refused_core == refused_route
    same_store = comparable(via_core.reader.read_graph(gid), via_core.reader.changes(gid)) == comparable(via_route.reader.read_graph(gid), via_route.reader.changes(gid))
    print("save:     core %s | route %s | same: %s" % (saved_core, saved_route, same_save))
    print("refusal:  core %s %s rules %s | route %s %s | same: %s" % (refused_core[0], refused_core[1], [r["rule"] for r in refused_core[2]["rules"]], refused_route[0], refused_route[1], same_refusal))
    print("stores:   graph, version and record of changes equal: %s" % same_store)
    print("RESULT:   %s" % ("identical" if same_save and same_refusal and same_store else "DIFFERENT"))
    return 0 if same_save and same_refusal and same_store else 1


if __name__ == "__main__":
    sys.exit(main())
