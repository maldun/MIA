#!/usr/bin/env bash
# Amendment A-365 (G-V4.KOKORO.FOLDER): protected checks that read the root stand-ins or old module names follow the core into mia_kokoro.
# Notes: specs/mia/amendments/A-365-note.md.
#   bash tools/apply_amendment_a365.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a365.sh --do       install and run the check; commit afterwards as "test: protected checks follow the modules into mia_kokoro (A-365)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-365
copy $A/tests/acceptance/test_run_graph_order.py tests/acceptance/test_run_graph_order.py
copy $A/tests/acceptance/test_graph_loader.py tests/acceptance/test_graph_loader.py
copy $A/tests/acceptance/test_graph_records.py tests/acceptance/test_graph_records.py
copy $A/tests/acceptance/test_eval_platform.py tests/acceptance/test_eval_platform.py
copy $A/tests/acceptance/test_migration_writers.py tests/acceptance/test_migration_writers.py
copy $A/tests/acceptance/kokoro/test_kokoro_edit.py tests/acceptance/kokoro/test_kokoro_edit.py
copy $A/tests/acceptance/kokoro/test_kokoro_web_part.py tests/acceptance/kokoro/test_kokoro_web_part.py
copy $A/tests/acceptance/kokoro/test_kokoro_scan.py tests/acceptance/kokoro/test_kokoro_scan.py
copy $A/tests/helpers/kokoro_core.py tests/helpers/kokoro_core.py
finish
if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    for f in tests/acceptance/test_run_graph_order.py \
             tests/acceptance/test_graph_loader.py \
             tests/acceptance/test_graph_records.py \
             tests/acceptance/test_eval_platform.py \
             tests/acceptance/test_migration_writers.py \
             tests/acceptance/kokoro/test_kokoro_edit.py \
             tests/acceptance/kokoro/test_kokoro_web_part.py \
             tests/acceptance/kokoro/test_kokoro_scan.py; do
        echo "== $f (expected: OK)"; "$PY" "$f" 2>&1 | grep -E "^(Ran|OK|FAILED)"
    done
fi
