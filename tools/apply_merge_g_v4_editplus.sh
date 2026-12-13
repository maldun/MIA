#!/usr/bin/env bash
# Merge of G-V4.EDITPLUS (Commit phase, 2026-12-13, plan.md "At the merge"), two protected parts and the lines that follow from them:
# 1. the test requirements TR-EDITPLUS-001 to 013 move, in form only changed (a History line each), from specs/mia/goals/G-V4.EDITPLUS/test-requirements.md
#    (A-270 and A-273 installed) into the protected specs/mia/test-requirements.md (new section at the end; groups EX, DA, EP, CR as rows of the one
#    `## Groups` table), next to the checks that moved into the node test specs of N-2.1 and N-5. Not an amendment: no Text, Kind or Rationale changes.
# 2. TD-91 to TD-94 in the protected specs/mia/deferred.md: Status done with a Closed line naming the target check (TC-GA-160, 162 and 163, 164, 161;
#    REQ-GA-045, 027, 037, 021). Their `Closing sign-off: [ ]` stays empty for the owner to tick.
# 3. the carried `Relaxed: TD-nn` and `Target:` lines of REQ-GA-045, 027, 037, 021 in specs/mia/nodes/N-5-graph-app/requirements.md are removed
#    (History line added), as their records are closed.
# Drafts in specs/mia/amendments/merge-g-v4-editplus/specs/mia/ (made from the files as installed on goal/v4 at 811c1f99; if goal/v4 changed one of them
# since, ask for the drafts to be made again).
#   bash tools/apply_merge_g_v4_editplus.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_merge_g_v4_editplus.sh --do      install and run the traceability check; commit afterwards as
#                                                     "plan: EDITPLUS test requirements installed, TD-91 to 94 done"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
copy specs/mia/amendments/merge-g-v4-editplus/specs/mia/test-requirements.md specs/mia/test-requirements.md
copy specs/mia/amendments/merge-g-v4-editplus/specs/mia/deferred.md specs/mia/deferred.md
copy specs/mia/amendments/merge-g-v4-editplus/specs/mia/nodes/N-5-graph-app/requirements.md specs/mia/nodes/N-5-graph-app/requirements.md
finish

echo
echo "== traceability: errors that name an EDITPLUS test requirement, SMOKE-EDITPLUS or TD-91 to 94 (expected after --do: 0)"
python3 ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests 2>&1 | grep "| ERROR |" \
    | grep -cE "TR-EDITPLUS-|SMOKE-EDITPLUS-|TD-(91|92|93|94)\b" || true
