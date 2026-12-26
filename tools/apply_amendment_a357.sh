#!/usr/bin/env bash
# Amendment A-357 (G-V4.KOKORO.SEAMS, T-03/T-04): (1) six protected files import apply_change, content, derive, restore_version from graph_edit instead of graph_api_v2
# (D-975: the web layer no longer re-exports the core's names); (2) TC-IF-409-02 frees the turn for ANOTHER thread (a holder does not wait for itself, so the same thread
# passed even with a turn that a failed call kept). Notes: specs/mia/amendments/A-357-note.md.
#   bash tools/apply_amendment_a357.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a357.sh --do       install and run the checks; commit afterwards as "test: protected importers use graph_edit; TC-IF-409-02 second thread (A-357)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-357
for f in \
    tests/helpers/replay_sequences.py tests/helpers/replay_contract.py tests/helpers/replay_generator.py \
    tests/acceptance/test_replay_move.py tests/acceptance/test_replay_contract.py tests/acceptance/test_reviewctx_editor.py \
    tests/acceptance/contract/test_if_409_model_access.py; do
    copy $A/$f $f
done
finish
if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    for f in tests/acceptance/contract/test_if_409_model_access.py tests/acceptance/test_replay_move.py tests/acceptance/test_replay_contract.py tests/acceptance/test_reviewctx_editor.py; do
        echo "== $f (expected: OK)"; "$PY" "$f" 2>&1 | grep -E "^(Ran|OK|FAILED)"
    done
fi
