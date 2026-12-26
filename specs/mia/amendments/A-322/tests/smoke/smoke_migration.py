"""
Smoke check SMOKE-MIGRATION-001 of G-V4.GRAPHSTORE.MIGRATION (REQ-WFM-209, REQ-WFM-210; TR-MIGRATION-012): the trial of the move on a copy of
the owner's live data, with the installed build, run by the owner (D-560).

The owner copies his live data folder just before (for example `cp -a data/db /tmp/mia-copy`) and names the copy. The script fingerprints every
record of that folder (SHA-256 of the canonical JSON of every entry of every table, author and time included), runs
`python -m MIA.migrate move-documents --trial --data <copy>` from the folder that holds the package, and fingerprints the folder again. Green when
the command exits 0, the two fingerprints are equal, the report has one row per old graph (every `workflows` record that is not a derived
document, every `context_graphs` record) and the row of `review` says `differences none`. The time of the trial is printed for the record.
A folder inside the checkout's data/ folder is refused: the trial runs on a copy only. Protected: change only through a plan amendment. Run:
  python tests/smoke/smoke_migration.py --copy DIR [--package MIA]        (exit 0 = green, 1 = red, 2 = cannot run)
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
if REPO not in sys.path:
    sys.path.insert(0, REPO)


def fingerprint(folder):
    """(SHA-256 of every record of every table with all entries, the old graphs [(table, id)]) of a files store"""
    from mia_agent import table_definitions
    from storage_files import FileBackend
    backend = FileBackend(folder)
    rows, old = [], []
    for table in sorted(table_definitions()):
        for record_id in sorted(backend.ids(table)):
            versions = backend.versions(table, record_id)
            rows.append([table, record_id, versions])
            derived = table == "workflows" and isinstance(versions[-1].get("doc"), dict) and "skill" in versions[-1]["doc"]
            if table in ("workflows", "context_graphs") and not derived:
                old.append((table, record_id))
    text = json.dumps(rows, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest(), old


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--copy", required=True, help="the copy of the owner's live data folder, made just before")
    parser.add_argument("--package", default="MIA", help="the name of the installed package (the folder that holds storage.py)")
    args = parser.parse_args(argv)
    copy = os.path.realpath(args.copy)
    data = os.path.realpath(os.path.join(REPO, "data"))
    if not os.path.isdir(copy):
        print("cannot run: no such folder %s" % copy)
        return 2
    if copy == data or copy.startswith(data + os.sep):
        print("cannot run: %s lies inside the checkout's data folder; copy the live data first (TR-MIGRATION-012)" % copy)
        return 2
    before, old = fingerprint(copy)
    command = [sys.executable, "-m", args.package + ".migrate", "move-documents", "--trial", "--data", copy]
    started = time.monotonic()
    done = subprocess.run(command, cwd=os.path.dirname(REPO), capture_output=True, text=True)
    seconds = time.monotonic() - started
    after, _ = fingerprint(copy)
    lines = done.stdout.splitlines()
    rows = {line.split(":", 1)[0]: line for line in lines if ": steps " in line}
    results = [("the trial exits 0 (exit %d)" % done.returncode, done.returncode == 0),
               ("the copy is unchanged: fingerprint %s before, %s after" % (before[:12], after[:12]), before == after),
               ("the report has a row for every old graph (%d)" % len(old), sorted(rows) == sorted(record_id for _, record_id in old)),
               ("review: differences none", rows.get("review", "").endswith("differences none"))]
    print("$ " + " ".join(command))
    print(done.stdout.rstrip())
    if done.stderr.strip():
        print(done.stderr.rstrip()[-800:])
    for name, ok in results:
        print("%s  %s" % ("PASS" if ok else "FAIL", name))
    print("time of the trial: %.1f s" % seconds)
    return 0 if all(ok for _, ok in results) else 1


if __name__ == "__main__":
    sys.exit(main())
