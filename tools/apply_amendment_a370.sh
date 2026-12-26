#!/usr/bin/env bash
# Amendment A-370 (G-V4.KOKORO): OC-3 (parent and FOLDER), REQ-KOK-046 with its SysML mirror and TC-KOK-015 name the run of a trusted transform's
# code as a listed exception of the quality gate. No code and no configuration changes. Notes: specs/mia/amendments/A-370-note.md.
#   bash tools/apply_amendment_a370.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a370.sh --do       install and run the checks; commit afterwards as
#                                                 "plan: A-370 the trusted transform run is a listed gate exception (REQ-KOK-046)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-370
G=specs/mia/goals/G-V4.KOKORO
copy $A/$G/goal.md $G/goal.md
copy $A/$G.FOLDER/goal.md $G.FOLDER/goal.md
copy $A/$G/requirements.md $G/requirements.md
copy $A/$G/test-spec.md $G/test-spec.md
copy $A/specs/mia/architecture.sysml specs/mia/architecture.sysml
finish
if [ "$do_it" = 1 ]; then
    echo "== model ids (expected: only the CON-1 problem, unless its fix is in)"; python3 -I tools/check_sysml_model.py . | tail -3
    echo "== SysML syntax and semantics (expected: clean)"; bash tools/check_sysml.sh specs/mia/architecture.sysml | tail -5
    echo "== goal check (expected: the findings of before)"; python3 -I ~/.claude/skills/dev-workflow/scripts/goal_check.py --spec-dir specs/mia | tail -10
fi
