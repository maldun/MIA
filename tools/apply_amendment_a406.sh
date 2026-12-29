#!/bin/bash
# Amendment A-406 (see specs/mia/amendments/A-406-note.md). Without --do: show the change. With --do --approved-by "<name>": apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-406.patch
NOTE=specs/mia/amendments/A-406-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do --approved-by \"<name>\""; exit 0
fi
if [ "${2:-}" != "--approved-by" ] || [ -z "${3:-}" ]; then echo "an amendment needs a named approver: --do --approved-by \"<name>\""; exit 2; fi
APPROVER="$3"
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
"$PY" -m py_compile tests/acceptance/test_create_backend.py tests/acceptance/test_graph_ctxquality_browser.py
# the new cases are red until S1b is built: shown, not fatal
node --test tests/acceptance/graph_ctxquality_page.test.mjs || echo "(expected: TC-GA-213 and TC-GA-214 are red until the Implement phase)"
sed -i "s/^Status: proposed (the owner installs it; nothing is installed)\./Status: installed, approved by $APPROVER./" "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a406.sh
git commit -q -m "plan: amend A-406, red tests of slice S1b (approved by $APPROVER)"
echo OK
