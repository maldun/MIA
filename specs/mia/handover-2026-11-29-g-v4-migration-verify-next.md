# Handover: G-V4.GRAPHSTORE.MIGRATION, Implement done, Verify next (2026-11-29)

Replaces `handover-2026-11-29-g-v4-migration-implement-partial.md` (kept as history). Line of work `goal/v4.graphstore.migration`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration`, at `4190e499` plus this docs commit. Plan and Implement by delegation (D-560). Verify runs in a **fresh session** that never saw the implementation chat.

## State
| Item | Record |
|---|---|
| Tasks | all six done: T-01 `9eaed472`, T-02 `f0ac320b`, T-05 `f7163166`, T-06 `1736ea32`, T-03 `483754ef`, A-243 code `84e8f6ed`, T-04 `4190e499` (`goal.md` Phases, `implementation-log.md`) |
| Amendments | A-242 (fixtures with the skill's budget, `45260553`; guard at that commit) and A-243 (library store and graph store, REQ-WFM-229 to 233, TC-WFM-218, 219), installed by the owner `c7b89a25`; decisions D-574 to D-577 in `specs/mia/review-log.md` |
| Regression set on `4190e499` | unit suite 2702 OK (skipped 4, expected failures 2); every acceptance script green except the known `test_decide_guard.py` and `test_judge_calibration.py` |
| Planted defects | T-03 (3), A-243 (5), T-04 (4): all fail their checks; table in the log (scripts were outside the repo, not kept) |
| Deployable artifact | not built: `deploy/build.sh TAG` also tags `localhost/mia:latest`, which must not be overwritten on this host; build under another tag in Verify or Deploy |

## Waiting for the owner
- [ ] Set the Status lines of the approved A-242/A-243 items (approved in the session of 2026-11-29, the files still say Draft): REQ-WFM-229 to 233 (`requirements.md`), TR-MIGRATION-001, 003, 005, 009, 011 (`test-requirements.md`), the TC-WFM-218/219 box (`test-spec.md`).
- [ ] Deploy steps of `plan.md` line 8 (after Verify and Commit): SMOKE-MIGRATION-001 on a copy of the live data, real move, comparison, import of the six skills, `retire` (`deploy/RUNBOOK.md`, "Move of the old graph documents").

## Open questions for Verify
In `implementation-log.md`, section "Open questions for Phase 4", and the table "Unspecified behavior". TD-96, TD-97, TD-99 are settled by T-04; `specs/mia/deferred.md` (protected) is updated at Commit.

## Numbers
MIGRATION's block: decisions D-561 to D-599 (next D-578), amendments A-240 and up (next A-244), deferrals TD-100 and up (none used; CONTEXT shares the block: check `goal/v4` first). Findings F-4 and up; Verify findings V-1 and up.

## Start prompt
> Verify G-V4.GRAPHSTORE.MIGRATION. Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration` (branch `goal/v4.graphstore.migration`). Read `CLAUDE.md` and `specs/mia/handover-2026-11-29-g-v4-migration-verify-next.md`; load `dev-workflow`, `verify-phase`, `agent-app`, `agent-app-verify`. You are a fresh reviewer: verify against the plan package in `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/` (plan baseline tag `plan-baseline-migration`, amendments A-242 and A-243 installed at `c7b89a25`), not against the implementation log's claims. Re-run the checks in a clean environment with the venv mia312, confirm the protected material is unchanged except for the approved amendments, build the verification matrix and draft the verification report. Do not run the real-data steps (owner's, Deploy). Do not push; hand the owner `git push -4`.
