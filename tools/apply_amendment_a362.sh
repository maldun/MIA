#!/usr/bin/env bash
# Amendment A-362 (G-V4.KOKORO.FOLDER): new protected check TC-KOK-009 (REQ-KOK-039): the core's own tests run without MIA.
# Notes: specs/mia/amendments/A-362-note.md.
#   bash tools/apply_amendment_a362.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a362.sh --do       install and run the check; commit afterwards as "test: TC-KOK-009, the core's own tests run without MIA (A-362)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-362
copy $A/tests/acceptance/kokoro/test_kokoro_own_tests.py tests/acceptance/kokoro/test_kokoro_own_tests.py
finish
if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    echo "== tests/acceptance/kokoro/test_kokoro_own_tests.py (expected: 1 test, FAILED until FOLDER T-18: three listed tests borrow MIA's registrations; about 1 minute)"; "$PY" tests/acceptance/kokoro/test_kokoro_own_tests.py 2>&1 | grep -E "^(Ran|OK|FAILED)"
fi
