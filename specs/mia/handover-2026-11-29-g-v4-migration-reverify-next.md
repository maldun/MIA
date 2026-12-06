# Handover: G-V4.GRAPHSTORE.MIGRATION, fix round done, re-verify next (2026-11-29)

Replaces `handover-2026-11-29-g-v4-migration-fix-round-next.md` (kept as history). Line of work `goal/v4.graphstore.migration`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration`. Plan and Implement by delegation (D-560).

## State
| Item | Record |
|---|---|
| Amendment A-244 | drafted `0f97bc1c` (D-579: the exact rules), installed by the owner `a6846ed9`; Status lines of REQ-WFM-206, 207, 211, 225, 234, REQ-RUN-063, REQ-RTB-040, TR-MIGRATION-001, 009, 010 and the A-244 box of `test-spec.md` still to be set by the owner |
| Fix commits | `b4a89111` (V-1, V-2, V-4), `e4b48926` (V-3), `18d02bc9` (V-6), `50d03186` (V-7b, V-8, V-9); V-5 runbook sentence in `0f97bc1c` |
| Evidence | `goals/G-V4.GRAPHSTORE.MIGRATION/implementation-log.md`, section "Fix round of the Verify findings"; planted defects `goals/G-V4.GRAPHSTORE.MIGRATION/fix-round/defects.json` (ten, each caught by its new case) |
| Regression set | after each group: unit suite green; acceptance scripts not OK only `test_decide_guard.py`, `test_judge_calibration.py` (`behaviour.FUNCTIONS` missing, red on every base, outside this goal) |
| Open | V-7a (fingerprint sort order vs. interface text) was not in D-578's fix list and is untouched: the re-verify proposes interface text or code |
| Test stack for the owner | project `mia-migtest` (http 8595, https 8596), image `localhost/mia:g-v4-migration` id 6485cae38ebd built from `50d03186`, volume `mia-migtest_mia-data` (copy of `mia_mia-data`, real move run twice on it: `review` version 1, one record; old rows kept); stack folder `/home/maldun/.claude-work/jobs/0c1f13f9/tmp/migtest/src/deploy` (scratch: `bash up.sh down` there, then `podman volume rm mia-migtest_mia-data`) |
| Feedback candidate | `specs/mia/feedback/FB-candidate-graph-description.md` (the graph page shows no description); number at the merge into `goal/v4` |

## Re-verify (fresh session, Phase 4)
1. Re-verify the fix commits only (`git diff a6846ed9..50d03186` for code, `360b5589..a6846ed9` for the amendment): every A-244 case red on f7b792a3 and green now; protected material changed only by `a6846ed9`; the rules of D-579 against REQ-WFM-206, 207, 211, 225, 234, REQ-RUN-063, REQ-RTB-040 and IF-203 v4 / IF-302 v16 in `contracts/`.
2. Run `python tools/plant_defects.py specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/fix-round/defects.json` and `verify-repro/repro_findings.py <checkout>` (V-1 to V-4, V-7b should print `not found`; V-5 and V-7a still FOUND by decision).
3. Findings R-1 and up; update `verification-report.md` (verdict) and hand the owner the questionnaire.

## Numbers
MIGRATION's block: decisions D-561 to D-599 (next D-580), amendments next A-245, deferrals TD-100 and up (none used). Re-verify findings R-1 and up.

## Start prompt
> Re-verify of the fix round of G-V4.GRAPHSTORE.MIGRATION (Phase 4, fresh and independent). Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration` (branch `goal/v4.graphstore.migration`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-29-g-v4-migration-reverify-next.md`, the findings in `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/verification-report.md`, D-578 and D-579 in `specs/mia/review-log.md`; load `dev-workflow`, `verify-phase`, `agent-app`, `agent-app-verify`. Verify only the A-244 amendment and the fix commits; do not run the real-data steps (owner's, Deploy). Do not push; hand the owner `git push -4`.
