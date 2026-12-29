#!/usr/bin/env bash
# Amendment A-270 (G-V4.EDITPLUS; specs/mia/amendments/A-270-note.md): the joint amendment of IF-104 v3, re-based on A-230 (2026-12-06):
# golden 11 and 12 copy `step.write` (TC-IF-104-33, 34), the answer key `copy` and the 503 `store_unreachable` while a copy is set, route 14's
# refusal order (D-804), `plan.b` with the one data step `var.b` (D-803), and the changed checks TC-GA-057 and TC-GA-075 of EDIT's page file.
# Changes six installed files from specs/mia/amendments/A-270/ (each = the file of goal/v4 with A-230 installed, plus A-270's additions):
#   contracts/IF-104-graph-api.md
#   tests/helpers/mocks/if_104_v3_graph_api.py and .mjs
#   tests/acceptance/contract/test_if_104_v3_graph_api.py and .test.mjs
#   tests/acceptance/graph_edit_page.test.mjs
# Everything else A-270 first staged (EDITPLUS's own checks and helpers, TC-GA-072, TC-API-066, deferred.md, the test requirements) is installed
# already on this line and no longer staged. INSTALL IT ON THE LINE OF WORK goal/v4.editplus (the merge of goal/v4).
#   bash tools/apply_amendment_a270.sh             look: show the diff of each file (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a270.sh --checks    run the checks on a scratch copy of HEAD with the drafts installed (changes nothing here)
#   bash tools/apply_amendment_a270.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-270
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
FILES="contracts/IF-104-graph-api.md
       tests/helpers/mocks/if_104_v3_graph_api.py tests/helpers/mocks/if_104_v3_graph_api.mjs
       tests/acceptance/contract/test_if_104_v3_graph_api.py tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs
       tests/acceptance/graph_edit_page.test.mjs"

if [ "${1:-}" = "--checks" ]; then
    scratch=$(mktemp -d "${TMPDIR:-/tmp}/a270-checks-XXXXXX")
    trap 'rm -rf "$scratch"' EXIT
    git archive HEAD | tar -x -C "$scratch"
    for f in $FILES; do cp "$A/$f" "$scratch/$f"; done
    echo "scratch copy of HEAD with the drafts installed: $scratch (removed at the end)"
    cd "$scratch"
    for f in tests/acceptance/contract/test_if_104_v3_graph_api.py tests/test_graph_api_v2.py tests/acceptance/test_editplus_backend.py \
             tests/acceptance/test_transfer_backend.py tests/test_web_app_live_store.py tests/acceptance/test_graph_edit_browser.py \
             tests/acceptance/test_editplus_browser.py; do
        echo "-- $f"
        "$PY" "$f" 2>&1 | grep -E "^(FAIL|ERROR):|^(OK|FAILED|Ran )" | cut -c1-110 || true
    done
    echo "-- node"
    node --test tests/acceptance/contract/*.test.mjs tests/acceptance/*.test.mjs "tests/js/*.test.mjs" 2>&1 | grep -E "^not ok|^# (pass|fail|skipped)" || true
    exit 0
fi

. tools/amendment_lib.sh
amendment_args "$@"
for f in $FILES; do copy "$A/$f" "$f"; done
finish
