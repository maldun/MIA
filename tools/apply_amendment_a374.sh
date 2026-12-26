#!/usr/bin/env bash
# Amendment A-374 (G-V4.KOKORO.REPO): protected tests find the core where Python imports it. Notes: specs/mia/amendments/A-374-note.md.
#   bash tools/apply_amendment_a374.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a374.sh --do       install; commit afterwards as "plan: amend A-374, protected tests find the core where Python imports it"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-374
copy $A/tests/helpers/kokoro_core.py tests/helpers/kokoro_core.py
copy $A/tests/acceptance/test_graph_loader.py tests/acceptance/test_graph_loader.py
copy $A/tests/acceptance/test_run_graph_order.py tests/acceptance/test_run_graph_order.py
copy $A/tests/acceptance/test_eval_platform.py tests/acceptance/test_eval_platform.py
copy $A/tests/acceptance/test_graph_records.py tests/acceptance/test_graph_records.py
copy $A/tests/acceptance/test_migration_writers.py tests/acceptance/test_migration_writers.py
finish
