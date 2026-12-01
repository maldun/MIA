#!/usr/bin/env bash
# Merge of G-V4.EDIT (Commit phase, 2026-11-29, plan.md "At the merge"), one protected part:
# The test requirements TR-EDIT-001 to 010 move, unchanged, from specs/mia/goals/G-V4.EDIT/test-requirements.md (A-211 to A-213 installed)
# into the protected specs/mia/test-requirements.md (new section at the end; groups EX, DA, EP, CR as rows of the one `## Groups` table),
# next to the checks that moved into the node test specs (N-2.1, N-2.3, N-5). Not an amendment: no text of a test requirement changes;
# a History line records the move. Draft in specs/mia/amendments/merge-g-v4-edit/specs/mia/test-requirements.md.
#   bash tools/apply_merge_g_v4_edit.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_merge_g_v4_edit.sh --do      install and run the traceability check; commit afterwards as
#                                                 "plan: EDIT test requirements installed"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
copy specs/mia/amendments/merge-g-v4-edit/specs/mia/test-requirements.md specs/mia/test-requirements.md
finish

echo
echo "== traceability: errors that name an EDIT check or test requirement (after --do: 1, HR-008's test marker in the protected"
echo "   tests/acceptance/test_edit_backend.py; HR-008 lives in the goal's high-level spec, not in a requirements.md)"
python3 ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests 2>&1 | grep "| ERROR |" \
    | grep -cE "TC-IF-104-(2[89]|3[0-2])|TC-API-0(7[1-9]|80)|TC-WFM-192|TC-GA-0(39|5[2-9]|6[0-9]|7[0-5])|SMOKE-EDIT-001|TR-EDIT-|HR-008" || true
