#!/usr/bin/env bash
# Amendment A-363 (G-V4.KOKORO.FOLDER): new protected check TC-KOK-013 (REQ-KOK-043, 049): the developer description mia_kokoro/README.md.
# Notes: specs/mia/amendments/A-363-note.md.
#   bash tools/apply_amendment_a363.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a363.sh --do       install and run the check; commit afterwards as "test: TC-KOK-013, the description states the trust property and its examples run (A-363)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-363
copy $A/tests/acceptance/kokoro/test_kokoro_description.py tests/acceptance/kokoro/test_kokoro_description.py
finish
if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    echo "== tests/acceptance/kokoro/test_kokoro_description.py (expected: 3 tests, FAILED (failures=2) until FOLDER T-18 writes the description)"; "$PY" tests/acceptance/kokoro/test_kokoro_description.py 2>&1 | grep -E "^(Ran|OK|FAILED)"
fi
