#!/usr/bin/env bash
# Amendment A-246 of G-V4.GRAPHSTORE.MIGRATION (2026-12-01, D-582): MIGRATION's REQ-RUN-060 and TC-RUN-060 are renumbered REQ-RUN-065 and TC-RUN-065,
# because G-V4.TINY holds REQ-RUN-060 and TC-RUN-060 in N-2.4.1 (found at the merge, before the move into the node files). Kind: none; no text changed.
#   tests/acceptance/test_migration_run.py   markers REQ-RUN-065, docstrings TC-RUN-065
#   the goal's test-requirements.md          every Applies to that named TC-RUN-060 names TC-RUN-065; History line at TR-MIGRATION-008
# Drafts in specs/mia/amendments/A-246/ (the goal's requirements, test-spec, interface, plan and red-tests are committed with them; not protected).
# INSTALL IT ON THE LINE OF WORK goal/v4.graphstore.migration, before the move into the node files.
#   bash tools/apply_amendment_a246.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a246.sh --do      install and run the changed acceptance file; commit afterwards as "test: MIGRATION A-246 installed"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-246
G=specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION
copy "$A/test_migration_run.py" tests/acceptance/test_migration_run.py
copy "$A/test-requirements.md" "$G/test-requirements.md"
finish

[ "$do_it" = 1 ] || exit 0
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo
echo "== the changed acceptance file (expected: OK)"
PYTHONDONTWRITEBYTECODE=1 "$PY" tests/acceptance/test_migration_run.py 2>&1 | grep -E "^(FAIL|ERROR):|^(OK|FAILED)|^Ran" | sed 's/ (__main__.*//' || true
echo
echo "== traceability: REQ-RUN-060 / TC-RUN-060 lines (expected: TINY's only)"
python3 ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests 2>&1 | grep -E "RUN-06[05]" || true
