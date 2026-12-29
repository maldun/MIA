#!/usr/bin/env bash
# Merge of G-V4.CONTEXT (Commit phase, 2026-11-30, plan.md "At the merge"; handover-2026-11-29-g-v4-context-commit.md step 4), two protected parts:
# 1. the test requirements TR-CONTEXT-001 to 010 move, in form only changed, from specs/mia/goals/G-V4.CONTEXT/test-requirements.md (A-227, A-230 installed)
#    into the protected specs/mia/test-requirements.md (new section at the end; groups EX, DA, EP, CR as rows of the one `## Groups` table), next to the
#    checks that moved into the test specs of N-3.2, N-2.3, N-2.1 and N-5. Not an amendment: check IDs of `Applies to` written out (as D-687), a History
#    line per item (TR-CONTEXT-007's names the reading of D-862), no Text, Kind or Rationale changed.
# 2. TD-120 in the protected specs/mia/deferred.md: Status done with a Closed line naming its target checks (TC-IF-104-35, TC-API-070, TC-GA-043; D-656).
# Drafts in specs/mia/amendments/merge-g-v4-context/specs/mia/.
#   bash tools/apply_merge_g_v4_context.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_merge_g_v4_context.sh --do      install and run the traceability check; commit afterwards as
#                                                    "plan: CONTEXT test requirements installed, TD-120 done"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
copy specs/mia/amendments/merge-g-v4-context/specs/mia/test-requirements.md specs/mia/test-requirements.md
copy specs/mia/amendments/merge-g-v4-context/specs/mia/deferred.md specs/mia/deferred.md
finish

echo
echo "== traceability: errors that name a CONTEXT check, test requirement or TD-120 (expected after --do: 0)"
python3 ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests 2>&1 | grep "| ERROR |" \
    | grep -cE "TC-IF-301-4[1-6]|TC-IF-104-35|TC-GTB-0(5[5-9]|6[0-9])|TC-WFM-(174|189|19[01])|TC-API-0(69|70)|TC-GA-0(4[2-9]|5[01])|SMOKE-CONTEXT-001|TR-CONTEXT-|TD-120" || true
