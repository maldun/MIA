#!/usr/bin/env bash
# Amendment A-364 (G-V4.KOKORO.FOLDER): tests/helpers/contract.py gives the IF-410 suite its real side, MIA's AccessCheck.
# Notes: specs/mia/amendments/A-364-note.md.
#   bash tools/apply_amendment_a364.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a364.sh --do       install and run the check; commit afterwards as "test: the IF-410 suite runs on MIA's access check (A-364)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-364
copy $A/tests/helpers/contract.py tests/helpers/contract.py
finish
if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    echo "== tests/acceptance/contract/test_if_410_access_check.py (expected: 6 tests, OK, nothing skipped)"; "$PY" tests/acceptance/contract/test_if_410_access_check.py 2>&1 | grep -E "^(Ran|OK|FAILED)"
fi
