#!/usr/bin/env bash
# Amendment A-244 of G-V4.GRAPHSTORE.MIGRATION (2026-11-29, D-578, D-579): the fix round of the Verify findings V-1 to V-4, V-6, V-7b.
#   V-1 TC-WFM-204: old versions A, A, B moved twice give the same versions and records as once (REQ-WFM-207)
#   V-2 TC-WFM-203 (c): an old row whose `migrate` record would be refused (empty author): nothing saved, the graph named (REQ-WFM-206)
#   V-3 TC-RUN-063: a lookup error that is no StorageError (driver error): the run ends done, `store_error` `unavailable` (REQ-RUN-063)
#   V-4 TC-WFM-206 (d): fields the conversion does not carry are reported as `not moved` (REQ-WFM-211)
#   V-6 TC-WFM-214 (b), TC-IF-203-22 (golden 17 of IF-203 v4, real and mock): a version the move did not keep restores through the version
#       before it, an old item no `migrate` entry names is skipped and listed under `skipped` (REQ-WFM-225; the `gone` item is skipped now)
#   V-7b TC-RTB-040, TC-IF-302-15: a `migrate` entry without `n` is {schema, n} (IF-302 v16 golden 6, real and mock)
#   TR-MIGRATION-001, 009, 010: Applies to extended (Draft until the owner re-approves).
# The requirement, test-spec and interface texts are committed with the drafts (requirements.md, test-spec.md, interface.md; not protected).
# Drafts in specs/mia/amendments/A-244/ and specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/red-tests/.
# INSTALL IT ON THE LINE OF WORK goal/v4.graphstore.migration.
#   bash tools/apply_amendment_a244.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a244.sh --do      install and run the changed acceptance files; commit afterwards as
#                                                "test: MIGRATION A-244 installed"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-244
G=specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION
R=$G/red-tests
copy "$R/helpers/migration_stores.py" tests/helpers/migration_stores.py
copy "$R/helpers/mocks/if_203_graph_snapshots.py" tests/helpers/mocks/if_203_graph_snapshots.py
copy "$R/acceptance/test_migration_move.py" tests/acceptance/test_migration_move.py
copy "$R/acceptance/test_migration_run.py" tests/acceptance/test_migration_run.py
copy "$R/acceptance/test_migration_snapshots.py" tests/acceptance/test_migration_snapshots.py
copy "$R/acceptance/test_record_changes_migrate.py" tests/acceptance/test_record_changes_migrate.py
copy "$R/acceptance/contract/test_if_203_v4_graph_snapshots.py" tests/acceptance/contract/test_if_203_v4_graph_snapshots.py
copy "$R/acceptance/contract/test_if_302_record_tables.py" tests/acceptance/contract/test_if_302_record_tables.py
copy "$A/IF-203-workflow-library.md" contracts/IF-203-workflow-library.md
copy "$A/IF-302-record-tables.md" contracts/IF-302-record-tables.md
copy "$A/test-requirements.md" "$G/test-requirements.md"
finish

[ "$do_it" = 1 ] || exit 0
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo
echo "== the new cases, red until the fix commits (expected: the A-244 cases FAIL or ERROR on the real side, every mock side and every older case green)"
for t in test_migration_move test_migration_run test_migration_snapshots test_record_changes_migrate \
         contract/test_if_302_record_tables contract/test_if_203_v4_graph_snapshots; do
    echo "-- $t"
    PYTHONDONTWRITEBYTECODE=1 "$PY" "tests/acceptance/$t.py" 2>&1 | grep -E "^(FAIL|ERROR):|^(OK|FAILED)" | sed 's/ (__main__.*//' || true
done
