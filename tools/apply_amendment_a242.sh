#!/usr/bin/env bash
# Amendments A-242 and A-243 of G-V4.GRAPHSTORE.MIGRATION (2026-11-29, D-574, D-575), installed together.
# A-242 (F-1): the graph fixtures are converted with the skill's own budget (commit 45260553, ordinary commit); the fixture guard of
#   TR-MIGRATION-003 moves from d3d449bb to that commit (FIXTURE_COMMIT in migration_stores.py, two docstrings, TR-MIGRATION-003).
# A-243 (F-2): library on the files store, stored graphs in the database: REQ-WFM-229 to 233 and TC-WFM-218, 219 (requirements.md,
#   test-spec.md, interface.md, committed with the drafts in 66c1b6e1); the new acceptance file test_migration_two_stores.py and
#   TR-MIGRATION-001, 005, 009, 011 changed. The changed test requirements are Draft until the owner re-approves them.
# Drafts in specs/mia/amendments/A-242-243/ and specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/red-tests/.
# INSTALL IT ON THE LINE OF WORK goal/v4.graphstore.migration.
#   bash tools/apply_amendment_a242.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a242.sh --do      install and run the three acceptance files; commit afterwards as
#                                                "test: MIGRATION A-242 and A-243 installed"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-242-243
G=specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION
R=$G/red-tests
copy "$R/helpers/migration_stores.py" tests/helpers/migration_stores.py
copy "$R/acceptance/test_migration_import.py" tests/acceptance/test_migration_import.py
copy "$R/acceptance/test_migration_run.py" tests/acceptance/test_migration_run.py
copy "$R/acceptance/test_migration_two_stores.py" tests/acceptance/test_migration_two_stores.py
copy "$A/test-requirements.md" "$G/test-requirements.md"
finish

[ "$do_it" = 1 ] || exit 0
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo
echo "== the import checks (no fixture guard failure any more; green with the T-03 draft graph_import.py of the working tree, red with the committed stub)"
"$PY" tests/acceptance/test_migration_import.py 2>&1 | grep -E "differs from|^(OK|FAILED)" | tail -3
echo "== the app checks (red until T-04)"
"$PY" tests/acceptance/test_migration_run.py 2>&1 | tail -1
echo "== the two-store checks (red until the A-243 code: TypeError on graphs / graph_backend, no ImportError)"
"$PY" tests/acceptance/test_migration_two_stores.py 2>&1 | grep -E "ImportError|^(OK|FAILED)" | tail -2
