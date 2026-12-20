#!/usr/bin/env bash
# Amendment A-354 (G-V4.KOKORO.SEAMS, T-03): tests/helpers/contract.py gets the real side of IF-408 (context graphs as a service of the core): an adapter on
# kokoro_setup.build's real BuilderRuns and read_context, the stored context.build skill under a scripted model. Notes: specs/mia/amendments/A-354-note.md.
#   bash tools/apply_amendment_a354.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a354.sh --do       install and run the check; commit afterwards as "test: real side of IF-408 (A-354)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-354
copy $A/tests/helpers/contract.py tests/helpers/contract.py
finish
if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    f=tests/acceptance/contract/test_if_408_context_graphs.py
    echo "== $f (expected: 8 tests, OK, nothing skipped)"; "$PY" "$f" 2>&1 | grep -E "^(Ran|OK|FAILED)"
fi
