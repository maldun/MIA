"""
Smoke check SMOKE-EDITPLUS-001 of G-V4.EDITPLUS (REQ-API-102, REQ-API-104, HR-017 measured; TR-EDITPLUS-008): FR-95's path "live store, then the
copy" on the owner's running PostgreSQL server, throw-away stores only (D-781). Staged by amendment A-270.

On the owner's host (Deploy), inside the release image where the stack network is needed (`bash tools/smoke_in_stack.sh --image <MIA image>
tests/smoke/smoke_editplus.py`): a new database `mia_smoke` on the owner's RUNNING PostgreSQL server (started only with his yes) is filled with
the sample store (as transfer_stores builds it) plus plan.b and is the live store; a new folder, synced from it, is the copy; the release's
backend (graph_api_v2.create_app with `live=`, the blueprint web_app uses with `copy` set, no AutoSync) reads the copy and writes `mia_smoke`.
A save, a restore, an arrangement save and a copy of step.write into plan.b are each sent five times; each must answer 200 with `copy: "moved"`
and be in `mia_smoke` and in the copy when it answers. The time from request to answer is measured: median and spread per write are printed
for the deployment record (a number for ASM-EDITPLUS-1, no bound, D-792). Then the database address is changed to a port where nothing listens
and each write is sent once more: every one must answer 503 `store_unreachable`, the copy unchanged. Afterwards the folders are removed and
`mia_smoke` is dropped by name; any other target name is refused; MIA's own database and data folder are never written (TR-TRANSFER-007).
The server URL is found as SMOKE-CORE-001 finds it (smoke_core_graphs.server_url). Protected: change only through a plan amendment. Run:
  python tests/smoke/smoke_editplus.py [--server URL]        (exit 0 = green, 1 = red, 2 = cannot run)
"""
import argparse
import os
import shutil
import socket
import statistics
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
for path in (REPO, os.path.join(REPO, "tests", "helpers"), os.path.join(REPO, "tests", "smoke"), HERE):
    if path not in sys.path:
        sys.path.insert(0, path)

from smoke_core_graphs import MAINTENANCE, TARGET, server_url, with_database      # noqa: E402

ORIGIN = "http://localhost"
TIMES = 5


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--server", help="URL of the owner's running PostgreSQL server (its database part is replaced by mia_smoke)")
    parser.add_argument("--database", default=TARGET, help="the target database; anything but mia_smoke is refused")
    args = parser.parse_args(argv)
    if args.database != TARGET:
        print("cannot run: the target database must be exactly %s, not %r (TR-EDITPLUS-008)" % (TARGET, args.database))
        return 2
    url, source = server_url(args.server)
    if url is None:
        print("cannot run:", source)
        return 2
    try:
        import psycopg
    except ImportError:
        print("cannot run: psycopg 3 is not installed")
        return 2
    import accounts
    import edit_fixtures as fx
    import graph_api_v2
    import graph_store_transfer as transfer
    import transfer_stores as ts
    from mia_agent import Storage
    from storage_files import FileBackend
    from storage_postgres import PostgresBackend

    admin = with_database(url, MAINTENANCE)
    try:
        with psycopg.connect(admin, autocommit=True, connect_timeout=5) as conn:
            if conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (TARGET,)).fetchone():
                print("cannot run: the database %s exists already (an earlier run?); drop it by hand first" % TARGET)
                return 2
            conn.execute("CREATE DATABASE " + TARGET)
    except psycopg.OperationalError as err:
        print("cannot run: the server (%s) does not answer: %s" % (source, str(err).strip()[:160]))
        return 2

    results, timings = [], {}
    copy_folder, people = tempfile.mkdtemp(prefix="mia-smoke-copy-"), tempfile.mkdtemp(prefix="mia-smoke-accounts-")
    database = None
    real_url = with_database(url, TARGET)
    address = {"url": real_url}
    try:
        database = PostgresBackend(address["url"])
        ts.sample_store(database)
        fx.save_graph(database, fx.plan_b())
        copy = FileBackend(copy_folder)
        transfer.sync_store(database, copy)
        accounts_store = Storage(FileBackend(people))
        accounts.create(accounts_store, "owner", "pw-smoke-owner", "smoke")

        def live():
            # one backend while the database answers, as web_app's _LiveStore keeps one (D-544); a new backend per call left a connection open per
            # write and mia_smoke could not be dropped (A-274). With the address away a new one is made, as before: it cannot connect.
            return database if address["url"] == real_url else PostgresBackend(address["url"])
        app = graph_api_v2.create_app(copy, accounts_store, "database", allowed_origins=(ORIGIN,), live=live)
        web = app.test_client()
        web.post("/api/login", json={"user": "owner", "password": "pw-smoke-owner"}, headers={"Origin": ORIGIN})

        def send(method, path, body):
            started = time.perf_counter()
            answer = web.open(path, method=method, json=body, headers={"Origin": ORIGIN})
            return answer.status_code, answer.get_json(silent=True), time.perf_counter() - started

        def multi_body(value):
            graph = web.get("/api/v2/graphs/cp2.multi").get_json()["graph"]
            next(n for n in graph["nodes"] if n["id"] == "var.in")["data"]["value"] = value
            return {"graph": {k: graph[k] for k in ("description", "nodes", "edges")}}

        writes = {
            "save": lambda i: ("cp2.multi", "PUT", "/api/v2/graphs/cp2.multi", multi_body("smoke %d" % i)),
            "restore": lambda i: ("cp2.multi", "POST", "/api/v2/graphs/cp2.multi/restore", {"version": 2}),
            "arrangement": lambda i: ("cp2.multi", "PUT", "/api/v2/graphs/cp2.multi/arrangement", {"positions": {"var.in": {"x": 10 * i, "y": 5}}}),
            "copy": lambda i: ("plan.b", "POST", "/api/v2/graphs/cp2.multi/copy-step", {"step": "step.write", "target": "plan.b", "name": "smoke.%d" % i}),
        }
        for name, make in writes.items():
            for i in range(1, TIMES + 1):
                gid, method, path, body = make(i)
                status, answer, seconds = send(method, path, body)
                timings.setdefault(name, []).append(seconds)
                in_copy = len(copy.versions("graphs", gid)) == len(database.versions("graphs", gid))
                same = (ts.entries(copy, ["arrangements"]) == ts.entries(database, ["arrangements"])) if name == "arrangement" else in_copy
                results.append(("%s %d: 200, copy moved, in mia_smoke and in the copy" % (name, i),
                                status == 200 and (answer or {}).get("copy") == "moved" and same))
        before = ts.graph_group(copy)
        address["url"] = "postgresql://mia@127.0.0.1:%d/mia?connect_timeout=3" % free_port()      # the live store does not answer now
        for name, make in writes.items():
            gid, method, path, body = make(TIMES + 1)
            status, answer, _ = send(method, path, body)
            results.append(("%s with the database away: 503 store_unreachable" % name, status == 503 and (answer or {}).get("error") == "store_unreachable"))
        results.append(("the copy is unchanged while the database is away", ts.graph_group(copy) == before))
    except Exception as err:                    # a crash is red, with its reason
        results.append(("the smoke run finished: %s: %s" % (type(err).__name__, str(err)[:160]), False))
    finally:
        if database is not None:
            database.close()
        shutil.rmtree(copy_folder, True)
        shutil.rmtree(people, True)
        with psycopg.connect(admin, autocommit=True, connect_timeout=5) as conn:
            conn.execute("DROP DATABASE IF EXISTS " + TARGET + " WITH (FORCE)")     # FORCE: a session left open must not keep the throw-away database
    for name, ok in results:
        print("%s  %s" % ("PASS" if ok else "FAIL", name))
    for name, seconds in timings.items():         # for the deployment record (ASM-EDITPLUS-1): median and spread of five, in ms
        print("TIME  %s: median %.1f ms, min %.1f ms, max %.1f ms (n=%d)" % (name, 1000 * statistics.median(seconds), 1000 * min(seconds),
                                                                          1000 * max(seconds), len(seconds)))
    return 0 if results and all(ok for _, ok in results) else 1


if __name__ == "__main__":
    sys.exit(main())
