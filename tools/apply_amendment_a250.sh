#!/usr/bin/env bash
# Amendment A-250 (G-V4.REPLAY Plan step 4, D-709 to D-717; specs/mia/amendments/A-250-note.md): REPLAY's red tests, written outside the
# implementing session. Installs 13 new protected files and one changed spec from specs/mia/amendments/A-250/ (no installed file changes; the IF-104 v3 mocks, VIEW's and
# EDIT's checks and TC-GA-033 stay byte-identical, D-695, D-714):
#   tests/helpers/   replay_sequences.json replay_sequences.py replay_page.mjs replay_faults.mjs replay_faults.py replay_contract.py
#                    replay_contract_runner.mjs replay_generator.py
#   tests/acceptance/ graph_replay_page.test.mjs test_replay_contract.py test_replay_move.py test_graph_replay_browser.py
#   tests/smoke/     smoke_replay.py
# and changes one protected spec (D-718, Q-3 and Q-5): specs/mia/goals/G-V4.REPLAY/test-requirements.md (TR-REPLAY-013, back to Draft), staged as
# specs/mia/amendments/A-250/G-V4.REPLAY-test-requirements.md
# INSTALL IT ON THE LINE OF WORK goal/v4.replay.
#   bash tools/apply_amendment_a250.sh             look: show what would be created (changes nothing); --readable for the readable form, --full uncut
#   bash tools/apply_amendment_a250.sh --report    run the staged checks on a scratch copy of HEAD with the drafts installed (changes nothing here)
#   bash tools/apply_amendment_a250.sh --do        install, then run the new checks; commit afterwards as
#                                                  "plan: A-250 installed (red tests of REPLAY, TR-REPLAY-013 by D-718)" and tag plan-baseline-replay (TR-REPLAY-014)
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-250
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
FILES="tests/helpers/replay_sequences.json tests/helpers/replay_sequences.py tests/helpers/replay_page.mjs tests/helpers/replay_faults.mjs
       tests/helpers/replay_faults.py tests/helpers/replay_contract.py tests/helpers/replay_contract_runner.mjs tests/helpers/replay_generator.py
       tests/acceptance/graph_replay_page.test.mjs tests/acceptance/test_replay_contract.py tests/acceptance/test_replay_move.py
       tests/acceptance/test_graph_replay_browser.py tests/smoke/smoke_replay.py"

run_checks() {   # in the current folder: REPLAY's checks, then the checks that must stay as they were
    echo "== REPLAY's page checks (red until REPLAY's Implement: each fails naming graph_app/replay.js or playback.js)"
    node --test tests/acceptance/graph_replay_page.test.mjs 2>&1 | grep -E "^not ok|^# (pass|fail)" | cut -c1-110 || true
    echo "== REPLAY's contract and browser checks (red: the runner names graph_app/playback.js, the browser checks their first missing hook;"
    echo "   the move skips with its reason without podman, postgres:16 or psycopg 3)"
    for f in tests/acceptance/test_replay_contract.py tests/acceptance/test_replay_move.py tests/acceptance/test_graph_replay_browser.py; do
        echo "-- $f"
        "$PY" "$f" 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED|Ran )|skipped" | cut -c1-110 || true
    done
    echo "== SMOKE-REPLAY-001 without a target (expected: cannot run, exit 2)"
    "$PY" tests/smoke/smoke_replay.py || true
    echo "== must stay green: the node suite without REPLAY's file, VIEW's and EDIT's browser checks, the IF-104 suites"
    node --test tests/js/*.test.mjs $(ls tests/acceptance/*.test.mjs | grep -v graph_replay_page) tests/acceptance/contract/*.test.mjs 2>&1 | grep -E "^not ok|^# (pass|fail|skipped)" || true
    for f in tests/acceptance/test_graph_view_browser.py tests/acceptance/test_graph_edit_browser.py tests/acceptance/contract/test_if_104_graph_api.py \
             tests/acceptance/contract/test_if_104_v2_graph_api.py tests/acceptance/contract/test_if_104_v3_graph_api.py; do
        printf '%-60s ' "$f"; "$PY" "$f" 2>&1 | grep -E "^(OK|FAILED)" | tail -1
    done
}

if [ "${1:-}" = "--report" ]; then
    scratch=$(mktemp -d "${TMPDIR:-/tmp}/a250-report-XXXXXX")
    trap 'rm -rf "$scratch"' EXIT
    git archive HEAD | tar -x -C "$scratch"
    for f in $FILES; do mkdir -p "$scratch/$(dirname "$f")"; cp "$A/$f" "$scratch/$f"; done
    cp "$A/G-V4.REPLAY-test-requirements.md" "$scratch/specs/mia/goals/G-V4.REPLAY/test-requirements.md"
    echo "scratch copy of HEAD with the drafts installed: $scratch (removed at the end)"
    (cd "$scratch" && run_checks)
    exit 0
fi

args=()
for arg in "$@"; do [ "$arg" = "--readable" ] && args+=(--report) || args+=("$arg"); done
. tools/amendment_lib.sh
amendment_args "${args[@]+"${args[@]}"}"
for f in $FILES; do copy "$A/$f" "$f"; done
copy "$A/G-V4.REPLAY-test-requirements.md" specs/mia/goals/G-V4.REPLAY/test-requirements.md
finish

echo
run_checks
