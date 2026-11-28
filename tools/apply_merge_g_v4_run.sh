#!/usr/bin/env bash
# Merge of G-V4.GRAPHAPI.RUN (Commit phase, 2026-11-28, plan.md "At the merge"; D-495), two protected parts:
# 1. The test requirements TR-RUN-001 to 012 move, unchanged, from specs/mia/goals/G-V4.GRAPHAPI.RUN/test-requirements.md (A-188 to A-192 installed)
#    into the protected specs/mia/test-requirements.md (new section at the end; groups EX, DA, EP, CR as rows of the one `## Groups` table,
#    EV a new row), next to the checks that moved into the node test specs (N-3.2, N-2.3, N-2.4.1). Not an amendment: no text of a test
#    requirement changes; a History line records the move. Draft in specs/mia/amendments/merge-g-v4-run/specs/mia/test-requirements.md.
# 2. New baselines (D-495, from D-489): the five deciding dev runs of the RUN Verify, copied unchanged from eval/runs/ to
#    eval/baselines/<suite>__stored__baseline.jsonl, with the summary eval/baselines/stored-graph-run.md. The old-runner baselines stay.
#   bash tools/apply_merge_g_v4_run.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_merge_g_v4_run.sh --do      install and run the traceability check; commit afterwards as
#                                                "plan: RUN test requirements installed" and "test: stored-graph baselines (G-V4.GRAPHAPI.RUN, D-495)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
copy specs/mia/amendments/merge-g-v4-run/specs/mia/test-requirements.md specs/mia/test-requirements.md
copy specs/mia/amendments/merge-g-v4-run/eval/baselines/stored-graph-run.md eval/baselines/stored-graph-run.md
copy eval/runs/research__stored__20261128-184313.jsonl eval/baselines/research__stored__baseline.jsonl
copy eval/runs/plans__stored__20261128-184751.jsonl eval/baselines/plans__stored__baseline.jsonl
copy eval/runs/verdicts__stored__20261128-185048.jsonl eval/baselines/verdicts__stored__baseline.jsonl
copy eval/runs/computable__stored__20261128-185418.jsonl eval/baselines/computable__stored__baseline.jsonl
copy eval/runs/extraction__stored__20261128-190951.jsonl eval/baselines/extraction__stored__baseline.jsonl
finish

echo
echo "== traceability: errors that name a RUN check or test requirement (expected after --do: 0)"
python3 ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests 2>&1 | grep "| ERROR |" \
    | grep -cE "TC-GTB-0(4[89]|5[0-3])|TC-IF-301-(3[5-9])|TC-WFM-(18[5-7]|11[0-5])|TC-RUN-0(4[1-9]|50)|SMOKE-RUN-001|TR-RUN-" || true
