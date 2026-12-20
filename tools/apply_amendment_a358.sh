#!/usr/bin/env bash
# Amendment A-358 (G-V4.KOKORO.SEAMS, T-05): TC-RUN-065's source check (tests/acceptance/test_migration_run.py, core_store_call) also accepts `make_services(..., graphs=live_store(...))`
# as the place where web_app.py gives its Core the graph store (the app builds its Core through the set-up now). Notes: specs/mia/amendments/A-358-note.md.
#   bash tools/apply_amendment_a358.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a358.sh --do       install and run the check; commit afterwards as "test: TC-RUN-065 follows the Core into make_services (A-358)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-358
copy $A/tests/acceptance/test_migration_run.py tests/acceptance/test_migration_run.py
finish
if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    echo "== tests/acceptance/test_migration_run.py (expected: 8 tests, OK)"; "$PY" tests/acceptance/test_migration_run.py 2>&1 | grep -E "^(Ran|OK|FAILED)"
fi
