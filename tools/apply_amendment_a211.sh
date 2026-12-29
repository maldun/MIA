#!/usr/bin/env bash
# Amendment A-211 (G-V4.EDIT Plan step 4, D-670; specs/mia/amendments/A-211-note.md): VIEW's protected browser check TC-GA-039 changes with
# REQ-GA-043 (changed): its walk gets Edit, ten changes, Undo, Redo and Discard, and the check route's POST is allowed beside GET. Nothing else
# of tests/acceptance/test_graph_view_browser.py changes (TR-EDIT-007). Installs the draft from specs/mia/amendments/A-211/.
# TC-GA-039 stays red until EDIT builds the editor (#edit-start missing); every other check of the file behaves as before.
#   bash tools/apply_amendment_a211.sh            show the diff (changes nothing); --report for the readable form
#   bash tools/apply_amendment_a211.sh --do       install, then run the file; commit afterwards as "plan: A-211 installed (owner)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
D=specs/mia/amendments/A-211
copy $D/tests/acceptance/test_graph_view_browser.py tests/acceptance/test_graph_view_browser.py
finish

echo
echo "== VIEW's browser checks (expected: TC-GA-039 fails with '#edit-start not found' until EDIT is built; every other check as before the amendment;"
echo "   all skipped with the reason where Playwright's Firefox cannot start)"
/home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_graph_view_browser.py 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|OK|FAILED|Ran |browser:)|skipped" || true
