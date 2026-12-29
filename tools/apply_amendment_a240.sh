#!/usr/bin/env bash
# Amendments A-240 (IF-203 v4: stored graphs in snapshots) and A-241 (IF-302 v16: the `migrate` record of changes), installed together with the
# red tests of G-V4.GRAPHSTORE.MIGRATION (Plan step 4, D-570): the checks of specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/test-spec.md TC-WFM-200 to
# 217, TC-SLY-042, TC-RTB-040, TC-RUN-060 to 064, the suite rows TC-IF-203-18 to 21 (v4, a new suite file beside the v2 one) and TC-IF-302-15,
# SMOKE-MIGRATION-001, the helper migration_stores.py, the new mock if_203_graph_snapshots.py, the IF-302 mock with the kind `migrate`, and
# specs/mia/deferred.md with TD-96, TD-97, TD-99 moved to MIGRATION (closing sign-off empty). Drafts in specs/mia/amendments/A-240/, A-241/ and
# specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/red-tests/. The stubs graph_migration.py, graph_import.py, graph_model.live_store,
# review_entry.ensure_review_graph and the stub commands move-documents, retire, import of migrate.py are in the branch, so every check fails
# by assertion or by the stubs' NotImplementedError; green from the start: TC-SLY-042 (it guards the backends' existing remove), the mock side of
# TC-IF-203-18 to 20 and of TC-IF-302-15, and the old rows of both suites; skipped until IF-301 v6 of G-V4.CONTEXT: TC-IF-203-21.
# INSTALL IT ON THE LINE OF WORK goal/v4.graphstore.migration.
#   bash tools/apply_amendment_a240.sh           show what would be created or changed (changes nothing)
#   bash tools/apply_amendment_a240.sh --do      install, then run each new acceptance file and the two contract suites; commit afterwards as
#                                                "test: MIGRATION acceptance tests (red), A-240 and A-241 installed" and tag plan-baseline-migration
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
R=specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/red-tests

copy specs/mia/amendments/A-240/IF-203-workflow-library.md contracts/IF-203-workflow-library.md
copy specs/mia/amendments/A-241/IF-302-record-tables.md contracts/IF-302-record-tables.md
copy "$R/helpers/migration_stores.py" tests/helpers/migration_stores.py
copy "$R/helpers/mocks/if_203_graph_snapshots.py" tests/helpers/mocks/if_203_graph_snapshots.py
copy "$R/helpers/mocks/if_302_record_tables.py" tests/helpers/mocks/if_302_record_tables.py
copy "$R/acceptance/test_migration_move.py" tests/acceptance/test_migration_move.py
copy "$R/acceptance/test_migration_import.py" tests/acceptance/test_migration_import.py
copy "$R/acceptance/test_migration_run.py" tests/acceptance/test_migration_run.py
copy "$R/acceptance/test_migration_snapshots.py" tests/acceptance/test_migration_snapshots.py
copy "$R/acceptance/test_migration_writers.py" tests/acceptance/test_migration_writers.py
copy "$R/acceptance/test_record_changes_migrate.py" tests/acceptance/test_record_changes_migrate.py
copy "$R/acceptance/contract/test_if_203_v4_graph_snapshots.py" tests/acceptance/contract/test_if_203_v4_graph_snapshots.py
copy "$R/acceptance/contract/test_if_302_record_tables.py" tests/acceptance/contract/test_if_302_record_tables.py
copy "$R/smoke/smoke_migration.py" tests/smoke/smoke_migration.py
copy "$R/deferred.md" specs/mia/deferred.md
finish

[ "$do_it" = 1 ] || exit 0
echo
echo "== the new acceptance files (red expected: failures or NotImplementedError, no ImportError) and the contract suites (old rows and mock sides green)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for f in tests/acceptance/test_migration_move.py tests/acceptance/test_migration_import.py tests/acceptance/test_migration_run.py \
         tests/acceptance/test_migration_snapshots.py tests/acceptance/test_migration_writers.py tests/acceptance/test_record_changes_migrate.py \
         tests/acceptance/contract/test_if_203_v4_graph_snapshots.py tests/acceptance/contract/test_if_302_record_tables.py \
         tests/acceptance/contract/test_if_203_v2_snapshots.py; do
    printf '%-62s ' "$f"; "$PY" "$f" 2>&1 | tail -1 || true
done
