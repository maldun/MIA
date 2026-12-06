#!/usr/bin/env bash
# Amendment A-230 (G-V4.CONTEXT Plan step 4 part 2, D-655, D-656; note specs/mia/amendments/A-230-note.md): the page and API red tests of CONTEXT
# (TC-API-069, 070, TC-GA-042 to 051, SMOKE-CONTEXT-001) with their helper tests/helpers/context_edit_page.mjs; EDIT's 12 checks red since the merge
# of goal/v4 fixed (ctx.one with an IF-301 v6 header and source notes; golden 13 gives way to golden 16; golden 9 gives CONTEXT's context entry;
# TC-API-073, 075, TC-GA-065, 075 and SMOKE-EDIT-001 follow editable context graphs; VIEW's TC-GA-025 leaves ctx.small to REQ-GA-052, Q-2); TD-120's target (route 8 names the record check's refusal:
# golden 17 / TC-IF-104-35, parts of TC-API-070 and TC-GA-043) and the TD-120 record; TR-CONTEXT-001 and 008 widened.
# Reworked after the owner's answers D-657 to D-659: TC-GA-049 checks a workflow legend too, TC-GA-043 and 050 multi-line text fields.
# Drafts in specs/mia/amendments/A-230/. INSTALL IT ON THE LINE OF WORK goal/v4.context, with the note's boxes ticked.
#   bash tools/apply_amendment_a230.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a230.sh --report   install on a scratch copy of this checkout (tracked and new files, in a temporary folder),
#                                                 run the staged checks there, print the summary, remove the copy; this checkout is not changed
#   bash tools/apply_amendment_a230.sh --do       install, then run the same checks; commit afterwards as "plan: CONTEXT red tests, page (A-230 installed)"
set -eu
cd "$(dirname "$0")/.."
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}

checks() {
    echo
    echo "== EDIT's checks fixed by A-230 (expected: green on the mock; on files and PostgreSQL red until T-04 only golden 9, 16, 17)"
    "$PY" tests/acceptance/contract/test_if_104_v3_graph_api.py 2>&1 | grep -E '^(FAIL|ERROR):|^(OK|FAILED)|^Ran ' | sed -E 's/ \(__main__[^)]*\)//' || true
    node --test tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs 2>&1 | grep -E '^not ok|^# (pass|fail)' || true
    "$PY" tests/acceptance/test_edit_backend.py 2>&1 | grep -E '^(FAIL|ERROR):|^(OK|FAILED)|^Ran ' | sed -E 's/ \(__main__[^)]*\)//' || true
    node --test tests/acceptance/graph_edit_page.test.mjs 2>&1 | grep -E '^not ok|^# (pass|fail)' || true
    echo
    echo "== CONTEXT's page and API red tests (expected: red by assertion or a missing hook named until T-04 to T-07; TC-API-070's first part green)"
    "$PY" tests/acceptance/test_context_api.py 2>&1 | grep -E '^(FAIL|ERROR):|^(OK|FAILED)|^Ran |^AssertionError' | sed -E 's/ \(__main__[^)]*\)//' || true
    node --test tests/acceptance/context_edit_page.test.mjs 2>&1 | grep -E '^not ok|^# (pass|fail)|^ +error: ' || true
    "$PY" tests/acceptance/test_context_browser.py 2>&1 | grep -E '^(FAIL|ERROR):|^(OK|FAILED)|^Ran |^AssertionError|skipped' | sed -E 's/ \(__main__[^)]*\)//' || true
    echo
    echo "== SMOKE-CONTEXT-001 on a throw-away files store with VIEW's fixture graphs (expected: green, nothing found)"
    store=$(mktemp -d)
    "$PY" -c "import sys; sys.path[:0] = ['.', 'tests/helpers']; import graph_view_data; from storage_files import FileBackend; graph_view_data.seed(FileBackend('$store'))"
    "$PY" tests/smoke/smoke_context.py --files "$store" | tail -1 || true
    rm -rf "$store"
    echo
    echo "== unchanged neighbours (expected: as before A-230)"
    for f in tests/acceptance/contract/test_if_104_v2_graph_api.py tests/acceptance/contract/test_if_104_graph_api.py; do
        printf '%-62s ' "$f"; "$PY" "$f" 2>&1 | grep -E '^(OK|FAILED)' | tail -1
    done
    for f in tests/acceptance/contract/test_if_104_v2_graph_api.test.mjs tests/acceptance/contract/test_if_104_graph_api.test.mjs tests/acceptance/graph_view_page.test.mjs "tests/js/*.test.mjs"; do
        printf '%-62s ' "$f"; node --test "$f" 2>&1 | grep -E '^# (pass|fail)' | tr '\n' ' '; echo
    done
}

if [ "${1:-}" = "--report" ]; then
    scratch=$(mktemp -d)
    trap 'rm -rf "$scratch"' EXIT
    # tracked and new files of this checkout, as tools/smoke_in_stack.sh exports them (no .env)
    git ls-files -z -co --exclude-standard | while IFS= read -r -d '' f; do
        [ -f "$f" ] && [ "${f##*/}" != .env ] && printf '%s\0' "$f"
    done | tar --null -T - -cf - | tar -xf - -C "$scratch"
    echo "scratch copy: $scratch (removed at the end)"
    (cd "$scratch" && bash tools/apply_amendment_a230.sh --do >/dev/null && echo "installed on the scratch copy" && checks)
    exit 0
fi

. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-230

# EDIT's checks, fixture and mocks (D-655), TD-120's target (D-656)
copy "$A/contracts/IF-104-graph-api.md" contracts/IF-104-graph-api.md
copy "$A/tests/helpers/edit_fixtures.py" tests/helpers/edit_fixtures.py
copy "$A/tests/helpers/graph_edit_page.mjs" tests/helpers/graph_edit_page.mjs
copy "$A/tests/helpers/mocks/if_104_v3_graph_api.py" tests/helpers/mocks/if_104_v3_graph_api.py
copy "$A/tests/helpers/mocks/if_104_v3_graph_api.mjs" tests/helpers/mocks/if_104_v3_graph_api.mjs
copy "$A/tests/acceptance/contract/test_if_104_v3_graph_api.py" tests/acceptance/contract/test_if_104_v3_graph_api.py
copy "$A/tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs" tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs
copy "$A/tests/acceptance/test_edit_backend.py" tests/acceptance/test_edit_backend.py
copy "$A/tests/acceptance/graph_edit_page.test.mjs" tests/acceptance/graph_edit_page.test.mjs
copy "$A/tests/smoke/smoke_edit.py" tests/smoke/smoke_edit.py
copy "$A/tests/acceptance/graph_view_page.test.mjs" tests/acceptance/graph_view_page.test.mjs
copy "$A/specs/mia/deferred.md" specs/mia/deferred.md
copy "$A/specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/test-spec.md" specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/test-spec.md
copy "$A/specs/mia/nodes/N-5-graph-app/test-spec.md" specs/mia/nodes/N-5-graph-app/test-spec.md
# CONTEXT's page and API red tests
copy "$A/tests/helpers/context_edit_page.mjs" tests/helpers/context_edit_page.mjs
copy "$A/tests/acceptance/test_context_api.py" tests/acceptance/test_context_api.py
copy "$A/tests/acceptance/context_edit_page.test.mjs" tests/acceptance/context_edit_page.test.mjs
copy "$A/tests/acceptance/test_context_browser.py" tests/acceptance/test_context_browser.py
copy "$A/tests/smoke/smoke_context.py" tests/smoke/smoke_context.py
copy "$A/specs/mia/goals/G-V4.CONTEXT/test-requirements.md" specs/mia/goals/G-V4.CONTEXT/test-requirements.md
finish

[ "$do_it" = 1 ] && checks
exit 0
