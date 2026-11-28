# Handover: G-V4.GRAPHAPI.RUN, re-verified (2026-11-28)

Replaces `handover-2026-11-28-g-v4-run-v3-fixed.md` (kept as history). Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run`, branch `goal/v4.graphapi.run`.

## State
- Re-verify of e5aa388a, 60499e18, 9d8f75eb, 6895ad44 done by a fresh reviewer; report `specs/mia/goals/G-V4.GRAPHAPI.RUN/verification-report.md`, section "Re-verify". **Proposal: verified.** The owner's box for the re-verify verdict is empty.
- Checks: unit suite 2672 OK (skipped 5, expected failures 2; F-8's stack test skipped, Ollama was down); acceptance 78 of 80 (the two known F-3 reds); PostgreSQL 45 OK; IF-102 contract 12 OK; JS 233 pass; trace 588 ERROR lines (+1, TD-99, predicted); goal check 129 as before; SysML and model OK.
- TC-RUN-050 fails with `and not pipeline` removed from `core.py` (both subtests, scratch worktree); the three new `TheStoreFolder` tests fail against the old `tools/eval.py`. V-2 and V-3 closed.
- V-6 (info): `agent_check.py` has 2 A8 errors on THR-011 (G-V2's), also before RUN; the first report said 0. Not blocking.
- No eval run, no model run (no eval path changed).

## Next steps
| Step | Who | What |
|---|---|---|
| 1 | owner | read the report's "Re-verify" section, decide V-6 (accept as known), tick the re-verify box |
| 2 | Commit session (fresh) | Commit with `commit-phase` + `agent-app-commit`: merge RUN into `goal/v4`, with the steps in the report's "Notes for Commit" (run files, new baselines with `split:dev` tags, requirements and TRs into the node files) |
| 3 | owner | push (`git push -4`), merge |

Next free numbers: decisions D-494; amendments A-193; deferrals TD-100; findings F-9; verify findings V-7.

## Start prompt for step 2
> Commit G-V4.GRAPHAPI.RUN into `goal/v4`. Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run` (branch `goal/v4.graphapi.run`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-28-g-v4-run-reverified.md`, the goal's `plan.md` ("At the merge") and `verification-report.md` ("Notes for Commit"); load `dev-workflow`, `commit-phase`, `agent-app`, `agent-app-commit`. Start Ollama before the check run, so that `tests/test_delivery_on_stack.py` runs. Do not push; hand the owner `git push -4`.
