#!/usr/bin/env bash
# Merge of G-V4.GRAPHSTORE.MIGRATION (Commit phase, 2026-12-01, plan.md "At the merge"), two protected parts:
# 1. the test requirements TR-MIGRATION-001 to 012 move, in form only changed, from specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/test-requirements.md
#    (A-242 to A-246 installed) into the protected specs/mia/test-requirements.md (new section at the end; groups EX, DA, EP, CR, SM as rows of the one
#    `## Groups` table), next to the checks that moved into the test specs of N-2.3, N-3.1, N-3.3 and N-2.4.1. Not an amendment: a History line per item,
#    no Text, Kind or Rationale changed.
# 2. TD-96, TD-97 and TD-99 in the protected specs/mia/deferred.md: Status done with a Closed line naming the target check (TC-RUN-062, TC-RUN-064,
#    TC-RUN-063; REQ-RUN-062, 064, 063).
# Drafts in specs/mia/amendments/merge-g-v4-migration/specs/mia/ (made from the files as installed on goal/v4.graphstore.migration; if goal/v4 changed
# either file since, merge goal/v4 into this branch first and ask for the drafts to be made again).
#   bash tools/apply_merge_g_v4_migration.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_merge_g_v4_migration.sh --do      install and run the traceability check; commit afterwards as
#                                                      "plan: MIGRATION test requirements installed, TD-96, 97, 99 done"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
copy specs/mia/amendments/merge-g-v4-migration/specs/mia/test-requirements.md specs/mia/test-requirements.md
copy specs/mia/amendments/merge-g-v4-migration/specs/mia/deferred.md specs/mia/deferred.md
finish

echo
echo "== traceability: errors that name a MIGRATION check, test requirement or TD-96, 97, 99 (expected after --do: 0)"
python3 ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests 2>&1 | grep "| ERROR |" \
    | grep -cE "TC-WFM-2(0[0-9]|1[0-9]|20)|TC-SLY-042|TC-RTB-040|TC-RUN-06[1-5]|TC-IF-203-(1[89]|2[0-2])|TC-IF-302-15|SMOKE-MIGRATION-001|TR-MIGRATION-|TD-(96|97|99)\b" || true
