# Handover: G-V4.GRAPHAPI.RUN, A-192 drafted (2026-11-28)

Replaces `handover-2026-11-28-g-v4-run-verify-findings.md` (kept as history). Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run`, branch `goal/v4.graphapi.run`.

## State
- Step 1 of the previous handover is done: tag `plan-baseline-run` on 3f040f41, REQ-RUN-048 approved, TD-96 to TD-98 signed off (708c5f1c).
- Step 2 is done: A-192 drafted in `specs/mia/amendments/A-192/`, note `specs/mia/amendments/A-192-note.md`, script `tools/apply_amendment_a192.sh`. TC-RUN-050 green on the current code, red with `and not pipeline` removed from `core.py` (scratch copy).
- The working copy has an uncommitted edit of `specs/mia/deferred.md` line 7 not made by the agent sessions ("has to decided."); the install of A-192 puts the committed wording back (see the note).

## Next steps
| Step | Who | What |
|---|---|---|
| 1 | owner | `bash tools/apply_amendment_a192.sh`, then `--do`; commit "plan: A-192 installed"; re-approve TR-RUN-009; tick TD-99's sign-off |
| 2 | Implement session (fresh) | V-3 fix (D-492): `tools/eval.py --stored` removes its `mia-eval-store-*` folder at the end; unit test first in `tests/test_eval_cli_stored.py`; log it in `implementation-log.md` |
| 3 | Verify session (fresh) | Re-verify of the A-192 and V-3 commits only: the automated checks in full, and the review of the fix commits. TC-RUN-050 must fail with the guard `and not pipeline` removed from `core.py`. No new eval runs: no eval path changed |
| 4 | owner | sign the report; then Commit (`commit-phase` + `agent-app-commit`) |

Next free numbers: decisions D-494; amendments A-193; deferrals TD-100; findings F-9; verify findings V-6.

## Start prompt for step 2
> Implement the V-3 fix of G-V4.GRAPHAPI.RUN (D-492). Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run` (branch `goal/v4.graphapi.run`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-28-g-v4-run-a192-drafted.md` and V-3 in `specs/mia/goals/G-V4.GRAPHAPI.RUN/verification-report.md`; load `dev-workflow`, `implement-phase`, `agent-app`, `agent-app-implement`. `tools/eval.py --stored` removes the `mia-eval-store-*` folder it made, also when the run fails; a red unit test first in `tests/test_eval_cli_stored.py`; no eval run (no eval path changes). Log it in `implementation-log.md`, commit once. Do not push; hand the owner `git push -4`.
