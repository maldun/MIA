#!/bin/bash
# Amendment A-402 (see specs/mia/amendments/A-402-note.md). Without --do: show the change. With --do --approved-by "<name>": apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-402.patch
NOTE=specs/mia/amendments/A-402-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do --approved-by \"<name>\""; exit 0
fi
if [ "${2:-}" != "--approved-by" ] || [ -z "${3:-}" ]; then echo "an amendment needs a named approver: --do --approved-by \"<name>\""; exit 2; fi
APPROVER="$3"
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
"$PY" -m py_compile tests/acceptance/test_graph_view_browser.py tests/acceptance/test_graph_replay_browser.py
# red until the page drops the EDIT and REPLAY lines (graph_app/viewer.js): shown, not fatal
node --test tests/js/graph-viewer-frame.test.mjs tests/js/graph-replay-list.test.mjs || echo "(expected: the later-line cases are red until the Implement phase)"
sed -i "s/^Status: proposed (the owner installs it; nothing is installed)\./Status: installed, approved by $APPROVER./" "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a402.sh
git commit -q -m "plan: amend A-402, a later line only where an area is empty (approved by $APPROVER)"
echo OK
