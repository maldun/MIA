#!/usr/bin/env bash
# Amendment A-212 (G-V4.EDIT, D-679; specs/mia/amendments/A-212-note.md): in EDIT's protected browser checks TC-GA-067 (Tab part) and TC-GA-069, a Tab
# that leaves the focus on the same element (not the body, not cancelled by the page) counts as reaching the address bar, and the focus goes to the
# body, so the next Tab starts at the top of the page, as headed Firefox does through its toolbar. Nothing else of
# tests/acceptance/test_graph_edit_browser.py changes (TR-EDIT-007). Installs the draft from specs/mia/amendments/A-212/.
#   bash tools/apply_amendment_a212.sh            show the diff (changes nothing); --report for the readable form
#   bash tools/apply_amendment_a212.sh --do       install, then run the file; commit afterwards as "plan: A-212 installed (owner)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
D=specs/mia/amendments/A-212
copy $D/tests/acceptance/test_graph_edit_browser.py tests/acceptance/test_graph_edit_browser.py
finish

echo
echo "== EDIT's browser checks (expected with T-06's page: all 11 green, TC-GA-067 and 069 included;"
echo "   all skipped with the reason where Playwright's Firefox cannot start)"
/home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_graph_edit_browser.py 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|OK|FAILED|Ran |browser:)|skipped" || true
