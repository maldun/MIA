#!/bin/bash
# Amendment A-407 (see specs/mia/amendments/A-407-note.md). Without --do: show the change. With --do --approved-by "<name>": apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-407.patch
NOTE=specs/mia/amendments/A-407-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do --approved-by \"<name>\""; exit 0
fi
if [ "${2:-}" != "--approved-by" ] || [ -z "${3:-}" ]; then echo "an amendment needs a named approver: --do --approved-by \"<name>\""; exit 2; fi
APPROVER="$3"
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
# the file is red until the option and the check of its value are built (T-S1b-02): shown, not fatal
"$PY" -m py_compile tests/acceptance/test_read_step.py
"$PY" tests/acceptance/test_read_step.py || echo "(expected: the two new cases (d), (e) of test_read_step.py are red until the Implement phase)"
sed -i "s/^Status: proposed (the owner installs it; nothing is installed)\./Status: installed, approved by $APPROVER./" "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a407.sh
git commit -q -m "plan: amend A-407, Docling time limit is the option reader_docling_seconds (approved by $APPROVER)"
echo OK
