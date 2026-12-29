#!/usr/bin/env bash
# Amendment A-245 of G-V4.GRAPHSTORE.MIGRATION (2026-11-30, D-580, D-581): acceptance cases for the A-244 rules no check tied down (re-verify R-1).
#   TC-WFM-203 (d): a `migrate` record refused only in version 2 of a graph (empty author there): nothing saved, the graph named (REQ-WFM-206)
#   TC-WFM-204 (A, B, A): old versions A, B, A moved twice give stored A, B, A; "not kept" compares with the version before only (REQ-WFM-207)
#   TC-WFM-214 (c): moved old versions 1 and 2, a snapshot item for old version 3 (not kept) restores the stored version made from old 2 (REQ-WFM-225)
#   TC-RUN-063 (library error): an error of the library's lookup is not taken for `store_error`, the run raises it (REQ-RUN-063)
#   TR-MIGRATION-009: the defect list names the four wrong variants (Draft until the owner re-approves).
# No golden and no contract changes: IF-203 v4 stays as A-244 left it, so A-245 is no joint decision.
# The four cases are GREEN on the current code (R-1 is a gap of the checks, not of the code). They are shown able to fail by the planted
# defects in specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/fix-round/defects-a245.json, each caught by its new case only.
# The requirement, test-spec and interface texts are committed with the drafts (requirements.md, test-spec.md, interface.md; not protected).
# Drafts in specs/mia/amendments/A-245/ and specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/red-tests/.
# INSTALL IT ON THE LINE OF WORK goal/v4.graphstore.migration.
#   bash tools/apply_amendment_a245.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a245.sh --do      install, run the changed acceptance files and the planted defects; commit afterwards as
#                                                "test: MIGRATION A-245 installed"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-245
G=specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION
R=$G/red-tests
copy "$R/acceptance/test_migration_move.py" tests/acceptance/test_migration_move.py
copy "$R/acceptance/test_migration_run.py" tests/acceptance/test_migration_run.py
copy "$R/acceptance/test_migration_snapshots.py" tests/acceptance/test_migration_snapshots.py
copy "$A/test-requirements.md" "$G/test-requirements.md"
finish

[ "$do_it" = 1 ] || exit 0
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo
echo "== the changed acceptance files (expected: OK, the A-245 cases green on the current code)"
for t in test_migration_move test_migration_run test_migration_snapshots; do
    echo "-- $t"
    PYTHONDONTWRITEBYTECODE=1 "$PY" "tests/acceptance/$t.py" 2>&1 | grep -E "^(FAIL|ERROR):|^(OK|FAILED)" | sed 's/ (__main__.*//' || true
done
echo
echo "== the planted defects of A-245 (expected: the four R-1 defects each caught by its new case, the R-2 defect by its unit case; none NOT CAUGHT; every file restored)"
"$PY" tools/plant_defects.py "$G/fix-round/defects-a245.json" --python "$PY" || true
