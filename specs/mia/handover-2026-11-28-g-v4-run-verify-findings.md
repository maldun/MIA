# Handover: G-V4.GRAPHAPI.RUN, Verify findings back to Plan and Implement (2026-11-28)

Replaces `handover-2026-11-28-g-v4-run-verify-ready.md` (kept as history). Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run`, branch `goal/v4.graphapi.run`.

## State
First Verify done (D-490, `specs/mia/goals/G-V4.GRAPHAPI.RUN/verification-report.md`):
- All five eval criteria PASS on MP-light. The runs are in `eval/runs/*__stored__20261128-*.jsonl`: 0 cases differ from the implementer's runs and from `1fb0c35`.
- Unit suite 2673 OK; acceptance scripts 78 of 80 (the known two red); SMOKE-RUN-001 green.

Owner's answers: D-491 to D-493.

## Next steps
| Step | Who | What |
|---|---|---|
| 1 | owner | `git tag plan-baseline-run 3f040f41` (V-1); approve REQ-RUN-048; sign off TD-96 to TD-98 |
| 2 | Plan session (fresh) | Draft A-192 (D-491, D-492, D-493): (a) TC-RUN-050 also saves the variant's own graph (`verify.jury@1`, `research.baseline@1`) into the store and counts `graph_versions` as a read; the test spec and a TR-RUN-007 row follow. (b) TR-RUN-009: for TC-WFM-110 to 114 the run header (`stored_graph`) and the `converted` guard are the evidence of the read. (c) TD-99 in `deferred.md`: a storage error other than `not_found` in `Core._stored_graph` ends the run with that error; target decided in SWITCH, beside TD-96. Staged as `specs/mia/amendments/A-192/` with an apply script; the owner installs it |
| 3 | Implement session (fresh) | V-3 fix (D-492): `tools/eval.py --stored` removes its `mia-eval-store-*` folder at the end; unit test first in `tests/test_eval_cli_stored.py`; log it in `implementation-log.md` |
| 4 | Verify session (fresh) | Re-verify of the A-192 and V-3 commits only: the automated checks in full, and the review of the fix commits. A-192's TC-RUN-050 must fail with the guard `and not pipeline` removed from `core.py`. No new eval runs: no eval path changed |
| 5 | owner | sign the report; then Commit (`commit-phase` + `agent-app-commit`) |

Next free numbers: decisions D-494; amendments A-193; deferrals TD-100; findings F-9; verify findings V-6.

## Start prompt for step 2
> Draft amendment A-192 for G-V4.GRAPHAPI.RUN. Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run` (branch `goal/v4.graphapi.run`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-28-g-v4-run-verify-findings.md` and the report `specs/mia/goals/G-V4.GRAPHAPI.RUN/verification-report.md` (V-2 to V-4, D-491 to D-493); load `dev-workflow`, `plan-phase`, `agent-app`, `agent-app-plan`. Stage the drafts under `specs/mia/amendments/A-192/` with an apply script for the owner; do not edit protected files yourself. Do not push; hand the owner `git push -4`.
