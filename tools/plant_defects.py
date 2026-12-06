"""
Deliberate defects (implement-phase "Done when", verify-phase): plant each defect in the code, run the checks, restore the file, and report
which checks failed. A defect no check catches is named NOT CAUGHT (exit 1).

  python tools/plant_defects.py DEFECTS.json [--root DIR] [--python PY] [--timeout S]

DEFECTS.json is a list of {"name", "file", "old", "new", "checks": [test files]}: `old` must occur exactly once in `file` (relative to the root),
else nothing is planted and the tool stops (exit 2). Each check runs as `PY <check>` from the root; the failing tests are read from its
"FAIL: <name>" and "ERROR: <name>" lines (unittest), or the check is named when it fails without such a line. A check ending in `.mjs` runs
as `node --test <check>` and its failing tests are read from node's "not ok <n> - <name>" lines (G-V4.REPLAY T-01, D-718 Q-5).

The file is restored byte for byte after every defect, also when a check hangs or the tool is stopped, and its bytecode is removed before and
after each run: a restore of the same size within the same second left stale bytecode once, so a defect ran on in the next checks (TRANSFER
T-06). The checks run with PYTHONDONTWRITEBYTECODE, so no bytecode of a planted defect is ever written.

Baseline (G-V4.REPLAY T-02, D-719): before any defect is planted, each check file named in DEFECTS.json runs once as it is, and a defect
counts only the failures beyond that run. A check file that still holds red checks of later tasks thus gives a clean caught or NOT CAUGHT;
the baseline is printed above the table.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

FAILED = re.compile(r"^(?:FAIL|ERROR): (\S+)", re.M)
NODE_FAILED = re.compile(r"^\s*not ok \d+ - (.+?)\s*$", re.M)


def drop_bytecode(path):
    folder, name = os.path.split(path)
    stem = os.path.splitext(name)[0]
    for pyc in glob.glob(os.path.join(folder, "__pycache__", stem + ".*.pyc")):
        os.remove(pyc)


def run_checks(root, checks, python, timeout):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    failed = []
    for check in checks:
        node = check.endswith(".mjs")
        command = ["node", "--test", check] if node else [python, check]
        try:
            done = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            failed.append("%s (timeout)" % check)
            continue
        names = (NODE_FAILED if node else FAILED).findall(done.stdout + done.stderr)
        if names:
            failed += names
        elif done.returncode != 0:
            failed.append("%s (exit %d)" % (check, done.returncode))
    return failed


def baseline(root, defects, python, timeout):
    """{check file: its failing tests without any defect}, each file run once"""
    checks = dict.fromkeys(check for defect in defects for check in defect["checks"])
    return {check: run_checks(root, [check], python, timeout) for check in checks}


def plant(root, defect, python, timeout, red=None):
    """the failing tests of one defect beyond the baseline `red` ({check: failing}); the file is restored in every case"""
    path = os.path.join(root, defect["file"])
    with open(path, "rb") as f:
        original = f.read()
    text = original.decode("utf-8")
    drop_bytecode(path)
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace(defect["old"], defect["new"], 1))
        failed = []
        for check in defect["checks"]:
            already = set((red or {}).get(check, []))
            failed += [name for name in run_checks(root, [check], python, timeout) if name not in already]
        return failed
    finally:
        with open(path, "wb") as f:
            f.write(original)
        drop_bytecode(path)


def refusals(root, defects):
    out = []
    for defect in defects:
        with open(os.path.join(root, defect["file"]), encoding="utf-8") as f:
            found = f.read().count(defect["old"])
        if found != 1:
            out.append("%s: old text found %d times in %s" % (defect["name"], found, defect["file"]))
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("defects")
    parser.add_argument("--root", default=".")
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--timeout", type=int, default=1200)
    args = parser.parse_args(argv)
    with open(args.defects, encoding="utf-8") as f:
        defects = json.load(f)
    refused = refusals(args.root, defects)
    if refused:
        print("nothing planted:\n  " + "\n  ".join(refused))
        return 2
    red = baseline(args.root, defects, args.python, args.timeout)
    for check, failing in red.items():
        print("baseline (no defect): %s: %d failing%s" % (check, len(failing), " (%s)" % ", ".join(failing) if failing else ""), flush=True)
    print("| Defect | Failing checks (beyond the baseline) |\n|---|---|")
    missed = 0
    for defect in defects:
        failed = plant(args.root, defect, args.python, args.timeout, red)
        missed += not failed
        print("| %s | %s |" % (defect["name"], ", ".join(failed) if failed else "NOT CAUGHT"), flush=True)
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
