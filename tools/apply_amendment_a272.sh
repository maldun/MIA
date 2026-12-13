#!/usr/bin/env bash
# Amendment A-272 (G-V4.EDITPLUS; specs/mia/amendments/A-272-note.md): after Keep the page also saves the arrangement (REQ-GA-143), so two checks of
# other goals that list every write after Keep now expect the version save and then one arrangement save:
#   tests/acceptance/test_context_browser.py       TC-GA-051 (CONTEXT)
#   tests/acceptance/builder_edit_page.test.mjs    TC-GA-201 (BUILDER)
# Every other assertion of both files stays as it is. Staged copies: specs/mia/amendments/A-272/<path>.
#   bash tools/apply_amendment_a272.sh             look: show the diff of each file (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a272.sh --checks    run the checks on a scratch copy of HEAD with the drafts installed (changes nothing here)
#   bash tools/apply_amendment_a272.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-272
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
FILES="tests/acceptance/test_context_browser.py
       tests/acceptance/builder_edit_page.test.mjs"

if [ "${1:-}" = "--checks" ]; then
    scratch=$(mktemp -d "${TMPDIR:-/tmp}/a272-checks-XXXXXX")
    trap 'rm -rf "$scratch"' EXIT
    git archive HEAD | tar -x -C "$scratch"
    for f in $FILES; do cp "$A/$f" "$scratch/$f"; done
    echo "scratch copy of HEAD with the drafts installed: $scratch (removed at the end)"
    cd "$scratch"
    for f in tests/acceptance/test_context_browser.py tests/acceptance/test_graph_edit_browser.py; do
        echo "-- $f"
        "$PY" "$f" 2>&1 | grep -E "^(FAIL|ERROR):|^(OK|FAILED|Ran )" | cut -c1-110 || true
    done
    echo "-- node"
    node --test tests/acceptance/builder_edit_page.test.mjs tests/acceptance/graph_editplus_page.test.mjs tests/acceptance/graph_edit_page.test.mjs 2>&1 \
        | grep -E "^not ok|^# (pass|fail|skipped)|TC-GA-201" || true
    exit 0
fi

. tools/amendment_lib.sh
amendment_args "$@"
for f in $FILES; do copy "$A/$f" "$f"; done
finish
