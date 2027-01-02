#!/bin/bash
# Amendment A-401 (see specs/mia/amendments/A-401-note.md). Without --do: show the change. With --do --approved-by "<name>": apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-401.patch
NOTE=specs/mia/amendments/A-401-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do --approved-by \"<name>\""; exit 0
fi
if [ "${2:-}" != "--approved-by" ] || [ -z "${3:-}" ]; then echo "an amendment needs a named approver: --do --approved-by \"<name>\""; exit 2; fi
APPROVER="$3"
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
# the files that must stay green
node --test tests/js/graph-viewer-editor.test.mjs tests/acceptance/graph_edit_page.test.mjs tests/acceptance/context_edit_page.test.mjs tests/acceptance/graph_editplus_page.test.mjs
"$PY" -m py_compile tests/acceptance/test_graph_edit_browser.py
# the changed case is red until the drawing is built (Shift test of graph_app/drawing.js): shown, not fatal
node --test tests/js/graph-drawing-edit.test.mjs || echo "(expected: the Shift-drag case of graph-drawing-edit.test.mjs is red until the Implement phase)"
sed -i "s/^Status: proposed (the owner installs it; nothing is installed)\./Status: installed, approved by $APPROVER./" "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a401.sh
git commit -q -m "plan: amend A-401, plain drag moves, Shift-drag connects (approved by $APPROVER)"
echo OK
