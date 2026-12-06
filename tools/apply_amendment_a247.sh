#!/usr/bin/env bash
# Amendment A-247 of G-V4.GRAPHSTORE.MIGRATION (2026-12-05, D-583, Verify finding V-13): an old context graph is refused by design, never moved.
#   Six checks of the MIGRATION files are red on goal/v4 since the merge of goal/v4 into the MIGRATION branch: their fixture `ctx` is an old context
#   graph, whose document form cannot meet the rules of its kind (`category`, `source_note`), so the move refuses ALL (REQ-WFM-206) and moves nothing.
#   No code change: graph_migration.py already refuses `ctx` with `category` and `source_note` and writes nothing.
#   tests/helpers/migration_stores.py              three_versions_store without `ctx`; new context_store(); CTX_DOC stays
#   tests/acceptance/test_migration_move.py        TC-WFM-200, 204 (interrupted), 208, 217 without `ctx` (208 uses a second workflow `scratch`); NEW TC-WFM-221
#   tests/acceptance/test_migration_two_stores.py  TC-WFM-218 without `ctx`
#   N-2.3 requirements.md                          REQ-WFM-200, 206, 228, 229, 230, 231 (History lines; the Status lines are the owner's)
#   N-2.3 test-spec.md                             TC-WFM-200, 208, 217, 218 changed, TC-WFM-221 new (table row and scenario)
#   specs/mia/test-requirements.md                 TC-WFM-221 added to Applies to of TR-MIGRATION-001 and 009 (no Text changed)
# Drafts in specs/mia/amendments/A-247/ (full-file copies of today's files). INSTALL IT ON THE LINE OF WORK goal/v4.graphstore.migration, at once
# (the drafts are copies of the files at 5b5496d6; a later change of those files on this branch would be overwritten: look at the diff first).
#   bash tools/apply_amendment_a247.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a247.sh --do      install and run every MIGRATION test file; commit afterwards as "test: MIGRATION A-247 installed"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-247
N=specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management
copy "$A/tests/helpers/migration_stores.py" tests/helpers/migration_stores.py
copy "$A/tests/acceptance/test_migration_move.py" tests/acceptance/test_migration_move.py
copy "$A/tests/acceptance/test_migration_two_stores.py" tests/acceptance/test_migration_two_stores.py
copy "$A/$N/requirements.md" "$N/requirements.md"
copy "$A/$N/test-spec.md" "$N/test-spec.md"
copy "$A/specs/mia/test-requirements.md" specs/mia/test-requirements.md
finish

[ "$do_it" = 1 ] || exit 0
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo
echo "== the MIGRATION test files (expected: every one OK; the PostgreSQL checks skip visibly where podman or psycopg 3 is missing)"
for f in tests/acceptance/test_migration_*.py tests/test_graph_migration.py tests/test_migrate_documents.py tests/test_snapshot_graphs.py; do
    printf '%s: ' "$f"
    PYTHONDONTWRITEBYTECODE=1 "$PY" "$f" 2>&1 | grep -E "^(OK|FAILED)|^Ran" | tr '\n' ' ' || true
    echo
done
echo
echo "== traceability (TC-WFM-221 expected in the test spec and in test_migration_move.py)"
python3 ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests 2>&1 | grep -E "WFM-221|WFM-206" || true
