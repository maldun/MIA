#!/usr/bin/env bash
# Red tests of G-V4.EDIT (Plan step 4, 2026-11-28): the checks of specs/mia/goals/G-V4.EDIT/test-spec.md that are new in EDIT (TC-API-071 to 080,
# TC-WFM-192, TC-GA-052 to 073, SMOKE-EDIT-001) with their helpers (TR-EDIT-002, 009). Drafts in specs/mia/goals/G-V4.EDIT/red-tests/; the files
# are new and go into protected folders, so the owner installs them. Install A-210b (v3 mocks and contract suite) first: the page checks
# import the v3 JS mock. A-211 (TC-GA-039) is its own script. The stubs graph_profiles.py, the 501 routes in graph_api_v2.py, graph_app/editor.js
# and the new methods of graph_app/api.js are in the branch, so the checks fail by assertion or 'not written', never by import.
#   bash tools/apply_edit_red_tests.sh           show what would be created (changes nothing)
#   bash tools/apply_edit_red_tests.sh --do      install and run each file; commit afterwards as "test: EDIT acceptance tests (red)"
#                                                and tag plan-baseline-edit
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
R=specs/mia/goals/G-V4.EDIT/red-tests
if [ ! -e tests/helpers/mocks/if_104_v3_graph_api.mjs ]; then echo "STOP: install A-210b first (bash tools/apply_amendment_a210b.sh --do)"; exit 1; fi

copy "$R/helpers/edit_fixtures.py" tests/helpers/edit_fixtures.py
copy "$R/helpers/edit_demo_kind.mjs" tests/helpers/edit_demo_kind.mjs
copy "$R/helpers/graph_edit_page.mjs" tests/helpers/graph_edit_page.mjs
copy "$R/acceptance/test_edit_backend.py" tests/acceptance/test_edit_backend.py
copy "$R/acceptance/graph_edit_page.test.mjs" tests/acceptance/graph_edit_page.test.mjs
copy "$R/acceptance/test_graph_edit_browser.py" tests/acceptance/test_graph_edit_browser.py
copy "$R/smoke/smoke_edit.py" tests/smoke/smoke_edit.py
finish

if [ "$do_it" = 1 ]; then
    PY=/home/maldun/prog/Python/venvs/mia312/bin/python
    echo
    echo "== backend (expected: 14 failures by assertion; TC-API-079 and 080 pass, VIEW built them)"
    $PY tests/acceptance/test_edit_backend.py 2>&1 | tail -1 || true
    echo "== page (expected: 11 fail with 'not written')"
    node --test tests/acceptance/graph_edit_page.test.mjs 2>&1 | grep -E "^# (pass|fail)" || true
    echo "== browser (expected: 11 fail by assertion within seconds; skipped with a reason without Firefox)"
    $PY tests/acceptance/test_graph_edit_browser.py 2>&1 | tail -1 || true
    echo
    echo "next: git add tests/helpers/edit_fixtures.py tests/helpers/edit_demo_kind.mjs tests/helpers/graph_edit_page.mjs tests/acceptance/test_edit_backend.py tests/acceptance/graph_edit_page.test.mjs tests/acceptance/test_graph_edit_browser.py tests/smoke/smoke_edit.py"
    echo "      git commit -m \"test: EDIT acceptance tests (red)\" && git tag plan-baseline-edit"
fi
