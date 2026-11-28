# Handover: G-V4.GRAPHAPI.RUN, V-3 fixed (2026-11-28)

Replaces `handover-2026-11-28-g-v4-run-a192-drafted.md` (kept as history). Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run`, branch `goal/v4.graphapi.run`.

## State
- A-192 installed (60499e18); TR-RUN-009 re-approved, TD-99 signed off (9d8f75eb).
- V-3 fix done (6895ad44): `tools/eval.py run --stored` removes its `mia-eval-store-*` folder in a `finally` around the store step, the run and the save. Three new tests in `tests/test_eval_cli_stored.py` (normal end, a run that raises, a store step that exits), red before the fix. Unit suite 2672 tests OK (skipped 5, expected failures 2). No eval run. Logged in `implementation-log.md` (its row says "(this commit)" for the hash).

## Next steps
| Step | Who | What |
|---|---|---|
| 1 | Verify session (fresh) | Re-verify of the A-192 commits (e5aa388a, 60499e18, 9d8f75eb) and the V-3 fix (6895ad44) only: the automated checks in full, and the review of the fix commits. TC-RUN-050 must fail with the guard `and not pipeline` removed from `core.py`. No new eval runs: no eval path changed |
| 2 | owner | sign the report; then Commit (`commit-phase` + `agent-app-commit`) |

Next free numbers: decisions D-494; amendments A-193; deferrals TD-100; findings F-9; verify findings V-6.

## Start prompt for step 1
> Re-verify G-V4.GRAPHAPI.RUN after A-192 and the V-3 fix. Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run` (branch `goal/v4.graphapi.run`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-28-g-v4-run-v3-fixed.md` and `specs/mia/goals/G-V4.GRAPHAPI.RUN/verification-report.md`; load `dev-workflow`, `verify-phase`, `agent-app`, `agent-app-verify`. Scope: commits e5aa388a, 60499e18, 9d8f75eb, 6895ad44 only; the automated checks in full; TC-RUN-050 must fail with `and not pipeline` removed from `core.py` (scratch copy); no eval runs. Update the report's verdict; the owner signs. Do not push; hand the owner `git push -4`.
