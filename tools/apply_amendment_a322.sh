#!/usr/bin/env bash
# Amendment A-322 (G-V4.KOKORO, D-973, Plan step 5): the protected tests and helpers hand MIA's tables, functions and evaluation targets to the core explicitly,
# so the core can drop its module-level default for MIA (no AgentParts in a module variable, no fallback to MIA by module name).
# 1. new helper tests/helpers/mia_agent.py: `Storage` (the layer with MIA's tables), `table_definitions`, `functions`, `Harness` (with MIA's targets), `tables`, `parts`;
# 2. 43 protected files change by import lines and call names only: `from storage import Storage` becomes `from mia_agent import Storage` (also `table_definitions`),
#    `H.Harness(` becomes `mia_agent.Harness(` in three eval tests, `ops.FUNCTIONS` becomes `mia_agent.functions()` in two, contract.py's adapter builds its layer with MIA's tables.
#    The core tests (test_core_*, smoke_core_graphs.py, context_graphs.py) are left alone: they run on the core's tables only.
# Drafts made from the files as installed on goal/v4.kokoro after A-321 (7d726505 and the install of A-321); if one changed since, ask for the drafts again.
# The helper does what the code does today where the core has no TableSet or AgentParts yet, and passes MIA's parts explicitly where it has: it can be installed before SEAMS.
#   bash tools/apply_amendment_a322.sh            show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a322.sh --do       install and run the checks below; commit afterwards as "plan: A-322 protected tests pass MIA's parts explicitly (D-973)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-322
for f in \
    tests/acceptance/contract/test_if_104_v2_graph_api.py \
    tests/acceptance/contract/test_if_104_v3_graph_api.py \
    tests/acceptance/contract/test_if_203_v4_graph_snapshots.py \
    tests/acceptance/test_builder_end_to_end.py \
    tests/acceptance/test_builder_read_stage.py \
    tests/acceptance/test_builder_route.py \
    tests/acceptance/test_common_operations.py \
    tests/acceptance/test_context_api.py \
    tests/acceptance/test_context_browser.py \
    tests/acceptance/test_digest_score.py \
    tests/acceptance/test_edit_backend.py \
    tests/acceptance/test_editplus_backend.py \
    tests/acceptance/test_eval_digest_production.py \
    tests/acceptance/test_eval_platform.py \
    tests/acceptance/test_graph_loader.py \
    tests/acceptance/test_migration_import.py \
    tests/acceptance/test_migration_move.py \
    tests/acceptance/test_migration_snapshots.py \
    tests/acceptance/test_migration_two_stores.py \
    tests/acceptance/test_migration_writers.py \
    tests/acceptance/test_rules_measures.py \
    tests/acceptance/test_rules_save.py \
    tests/acceptance/test_skill_binding.py \
    tests/acceptance/test_skill_run_view_restart.py \
    tests/acceptance/test_transfer_backend.py \
    tests/acceptance/test_transfer_move.py \
    tests/acceptance/test_transfer_sync.py \
    tests/acceptance/test_view_backend.py \
    tests/acceptance/test_workflow_library.py \
    tests/helpers/contract.py \
    tests/helpers/edit_fixtures.py \
    tests/helpers/editplus_server.py \
    tests/helpers/graph_view_data.py \
    tests/helpers/graph_view_server.py \
    tests/helpers/mia_agent.py \
    tests/helpers/migration_stores.py \
    tests/helpers/replay_contract.py \
    tests/helpers/replay_generator.py \
    tests/helpers/run_store.py \
    tests/helpers/transfer_stores.py \
    tests/smoke/smoke_builder.py \
    tests/smoke/smoke_context.py \
    tests/smoke/smoke_editplus.py \
    tests/smoke/smoke_migration.py \
    ; do
    copy $A/$f $f
done
finish

echo
PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo "== the amended tests that need no server still pass with the old default in the code (each file as a script; expected: no FAILED line)"
for f in tests/acceptance/test_common_operations.py tests/acceptance/test_skill_binding.py tests/acceptance/test_digest_score.py tests/acceptance/test_eval_digest_production.py tests/acceptance/test_eval_platform.py tests/acceptance/test_workflow_library.py tests/acceptance/test_context_api.py tests/acceptance/test_edit_backend.py tests/acceptance/contract/test_if_102_storage.py tests/acceptance/contract/test_if_203_v4_graph_snapshots.py; do
    printf "%s: " "$f"; "$PY" "$f" 2>&1 | tail -1
done
echo
echo "== the six interface suites of A-321 still pass (contract.py changed)"
for n in 406 407 408 409 410 411; do printf "IF-$n: "; "$PY" tests/acceptance/contract/test_if_${n}_*.py 2>&1 | tail -1; done
