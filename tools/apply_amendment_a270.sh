#!/usr/bin/env bash
# Amendment A-270 (G-V4.EDITPLUS Plan step 4; specs/mia/amendments/A-270-note.md): EDITPLUS's red tests and the joint amendment of IF-104 v3
# (golden 11 and 12, the answer key `copy`, route 14's refusal order; D-673, D-794, D-800, D-803, D-804), the changed checks of EDIT and TRANSFER
# (TC-GA-057, 072, 075, TC-API-066) and the Trigger lines of TD-91 to TD-94 (D-783). Written outside the implementing session.
# Installs from specs/mia/amendments/A-270/:
#   new:     tests/helpers/editplus_page.mjs editplus_stores.py editplus_server.py
#            tests/acceptance/graph_editplus_page.test.mjs test_editplus_backend.py test_editplus_browser.py
#            tests/smoke/smoke_editplus.py smoke_editplus_mvp.py
#   changed: contracts/IF-104-graph-api.md, tests/helpers/mocks/if_104_v3_graph_api.py and .mjs,
#            tests/acceptance/contract/test_if_104_v3_graph_api.py and .test.mjs, tests/acceptance/graph_edit_page.test.mjs,
#            tests/acceptance/test_graph_edit_browser.py, tests/acceptance/test_transfer_backend.py, specs/mia/deferred.md,
#            specs/mia/test-requirements.md (staged flat as specs/mia/amendments/A-270/specs-mia-test-requirements.md: the deny rule also
#            blocks the mirrored path; only TR-EDIT-007's and TR-TRANSFER-007's History lines),
#            specs/mia/goals/G-V4.EDITPLUS/test-requirements.md (staged flat as specs/mia/amendments/A-270/G-V4.EDITPLUS-test-requirements.md:
#            TR-EDITPLUS-002, 003 (D-904) and 004 (D-905) changed, back to Draft)
# INSTALL IT ON THE LINE OF WORK goal/v4.editplus.
#   bash tools/apply_amendment_a270.sh             look: show what would be created or changed (changes nothing); --readable, --full as A-213
#   bash tools/apply_amendment_a270.sh --report    run the staged checks on a scratch copy of HEAD with the drafts installed (changes nothing here)
#   bash tools/apply_amendment_a270.sh --do        install, then run the checks; commit afterwards as
#                                                  "plan: A-270 installed (red tests of EDITPLUS, joint amendment of IF-104 v3)" and tag plan-baseline-editplus
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-270
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
FILES="tests/helpers/editplus_page.mjs tests/helpers/editplus_stores.py tests/helpers/editplus_server.py
       tests/acceptance/graph_editplus_page.test.mjs tests/acceptance/test_editplus_backend.py tests/acceptance/test_editplus_browser.py
       tests/smoke/smoke_editplus.py tests/smoke/smoke_editplus_mvp.py
       contracts/IF-104-graph-api.md tests/helpers/mocks/if_104_v3_graph_api.py tests/helpers/mocks/if_104_v3_graph_api.mjs
       tests/acceptance/contract/test_if_104_v3_graph_api.py tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs
       tests/acceptance/graph_edit_page.test.mjs tests/acceptance/test_graph_edit_browser.py tests/acceptance/test_transfer_backend.py
       specs/mia/deferred.md"

run_checks() {   # in the current folder: EDITPLUS's checks, then the checks that must stay as they were
    echo "== EDITPLUS's page checks (red until Implement: each names its first missing hook or behaviour; TC-GA-145 skipped until REPLAY)"
    node --test tests/acceptance/graph_editplus_page.test.mjs 2>&1 | grep -E "^not ok|^# (pass|fail|skipped)|# SKIP" | cut -c1-110 || true
    echo "== EDIT's page checks (expected: TC-GA-057 and TC-GA-075 red, the other 11 green)"
    node --test tests/acceptance/graph_edit_page.test.mjs 2>&1 | grep -E "^not ok|^# (pass|fail)" | cut -c1-110 || true
    echo "== IF-104 v3 JS suite (expected: all mock cases green, real cases skipped)"
    node --test tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs 2>&1 | grep -E "^not ok|^# (pass|fail|skipped)" || true
    echo "== the rest of the node suite (expected: green)"
    node --test tests/js/*.test.mjs $(ls tests/acceptance/*.test.mjs | grep -v -e graph_editplus_page -e graph_edit_page) \
        $(ls tests/acceptance/contract/*.test.mjs | grep -v if_104_v3) 2>&1 | grep -E "^not ok|^# (pass|fail|skipped)" || true
    echo "== Python checks (EDITPLUS's red; the v3 suite red only in TC-IF-104-33/34 on files and PostgreSQL; EDIT's browser red only in TC-GA-072;"
    echo "   TRANSFER's backend red only in TC-API-066; PostgreSQL variants skip with the reason without podman, postgres:16 or psycopg 3)"
    for f in tests/acceptance/test_editplus_backend.py tests/acceptance/test_editplus_browser.py tests/acceptance/contract/test_if_104_v3_graph_api.py \
             tests/acceptance/test_graph_edit_browser.py tests/acceptance/test_transfer_backend.py tests/acceptance/test_edit_backend.py \
             tests/acceptance/test_graph_view_browser.py tests/acceptance/contract/test_if_104_graph_api.py tests/acceptance/contract/test_if_104_v2_graph_api.py; do
        echo "-- $f"
        "$PY" "$f" 2>&1 | grep -E "^(FAIL|ERROR):|^(OK|FAILED|Ran )" | cut -c1-110 || true
    done
    echo "== SMOKE-EDITPLUS-001 and 002 without a target (expected: cannot run, exit 2)"
    "$PY" tests/smoke/smoke_editplus.py --database not_mia_smoke || true
    env -u MIA_SMOKE_OWNER_COOKIE "$PY" tests/smoke/smoke_editplus_mvp.py --image none --live-volume none || true
}

if [ "${1:-}" = "--report" ]; then
    scratch=$(mktemp -d "${TMPDIR:-/tmp}/a270-report-XXXXXX")
    trap 'rm -rf "$scratch"' EXIT
    git archive HEAD | tar -x -C "$scratch"
    for f in $FILES; do mkdir -p "$scratch/$(dirname "$f")"; cp "$A/$f" "$scratch/$f"; done
    cp "$A/specs-mia-test-requirements.md" "$scratch/specs/mia/test-requirements.md"
    cp "$A/G-V4.EDITPLUS-test-requirements.md" "$scratch/specs/mia/goals/G-V4.EDITPLUS/test-requirements.md"
    echo "scratch copy of HEAD with the drafts installed: $scratch (removed at the end)"
    (cd "$scratch" && run_checks)
    exit 0
fi

args=()
for arg in "$@"; do [ "$arg" = "--readable" ] && args+=(--report) || args+=("$arg"); done
. tools/amendment_lib.sh
amendment_args "${args[@]+"${args[@]}"}"
for f in $FILES; do copy "$A/$f" "$f"; done
copy "$A/specs-mia-test-requirements.md" specs/mia/test-requirements.md
copy "$A/G-V4.EDITPLUS-test-requirements.md" specs/mia/goals/G-V4.EDITPLUS/test-requirements.md
finish

echo
run_checks
