#!/usr/bin/env bash
# Amendment A-369 (G-V4.KOKORO): REQ-WFM-093 and its SysML mirror say where the event of a replaced trusted transform is recorded (the agent's run log,
# or the event receiver that the set-up gives instead). No announcement. Notes: specs/mia/amendments/A-369-note.md.
#   bash tools/apply_amendment_a369.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a369.sh --do       install and run the checks; commit afterwards as
#                                                 "plan: A-369 where the replacement of a trusted transform is recorded (REQ-WFM-093)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-369
W=specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management
copy $A/$W/requirements.md $W/requirements.md
copy $A/specs/mia/architecture.sysml specs/mia/architecture.sysml
finish
if [ "$do_it" = 1 ]; then
    echo "== model ids (expected: only the CON-1 problem, there before this amendment)"; python3 -I tools/check_sysml_model.py . | tail -3
    echo "== SysML syntax and semantics (expected: clean)"; bash tools/check_sysml.sh specs/mia/architecture.sysml | tail -5
    echo "== trace check (expected: the findings of before; the warnings and errors are not from this amendment)"; python3 -I ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests | tail -15
fi
