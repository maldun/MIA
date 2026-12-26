#!/usr/bin/env bash
# Amendment A-355 (G-V4.KOKORO.SEAMS, T-04): tests/helpers/contract.py gets the real side of IF-409 (the model access of the core): an adapter on the core's own
# pipeline_model objects (ModelProfiles, ModelTurns, OllamaModel behind a TurnClient) over a scripted client. Notes: specs/mia/amendments/A-355-note.md.
#   bash tools/apply_amendment_a355.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a355.sh --do       install and run the check; commit afterwards as "test: real side of IF-409 (A-355)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-355
copy $A/tests/helpers/contract.py tests/helpers/contract.py
finish
if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    f=tests/acceptance/contract/test_if_409_model_access.py
    echo "== $f (expected: 8 tests, OK, nothing skipped)"; "$PY" "$f" 2>&1 | grep -E "^(Ran|OK|FAILED)"
fi
