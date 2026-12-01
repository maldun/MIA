#!/usr/bin/env bash
# Merge of G-V4.TINY (Commit phase, 2026-11-29; handover-2026-11-29-tiny-commit-next.md step 3), one protected part:
# the test requirements TR-TINY-001 to 004 move, in form only changed (D-815), from specs/mia/goals/G-V4.TINY/test-requirements.md (A-280) into the protected
# specs/mia/test-requirements.md (new section at the end), next to the checks TC-RUN-052 to 060, SMOKE-RUN-002 (and INFO-MEM-TINY) that moved
# into the test spec of N-2.4.1. Not an amendment: check IDs written out, Requirement lines and groups added (D-815), no Text changes;
# a History line records the move. TR-TINY-005 stays in the goal record (D-815 (2)).
# Draft in specs/mia/amendments/merge-g-v4-tiny/specs/mia/test-requirements.md.
#   bash tools/apply_merge_g_v4_tiny.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_merge_g_v4_tiny.sh --do      install and run the traceability check; commit afterwards as
#                                                 "plan: TINY test requirements installed"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
copy specs/mia/amendments/merge-g-v4-tiny/specs/mia/test-requirements.md specs/mia/test-requirements.md
finish

echo
echo "== traceability: errors that name a TINY check or test requirement (expected after --do: 0)"
python3 ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests 2>&1 | grep "| ERROR |" \
    | grep -cE "TC-RUN-05[2-9]|TC-RUN-060|SMOKE-RUN-002|INFO-MEM-TINY|TR-TINY-|REQ-RUN-0(5[0-9]|60)" || true
