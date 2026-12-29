# Handover: G-V4.GRAPHSTORE.MIGRATION, Plan steps 0 to 3 done, next step 4, the red tests (2026-11-28)

Replaces `handover-2026-11-28-g-v4-migration-plan-next.md` for MIGRATION (kept as history). Line of work `goal/v4.graphstore.migration`, worktree `.claude/worktrees/goal-v4-migration`, cut from `goal/v4` at `d3d449bb`. Plan and Implement run by delegation (D-560).

## Done
| Step | Record | Commit |
|---|---|---|
| 0 goal update, scope, split check | `goals/G-V4.GRAPHSTORE.MIGRATION/goal.md`; owner points D-561, delegated D-562 | `cd16c95f` |
| 1a high-level spec (HR-001 to HR-010, no hard bounds, no new dependency) | `high-level-spec.md`; D-563 | `62442fb7` |
| 1b requirements (36 in groups MV, TR, RM, IM, SW, SN, DW, IF; lint 0 errors, 0 warnings) | `requirements.md`; D-564 | `276c0dcb` |
| 2 model parts `graphMigration`, `graphImport` and planned notes; A-240 (IF-203 v4) and A-241 (IF-302 v16) drafted | `specs/mia/architecture.sysml`, `specs/mia/amendments/A-240*`, `A-241*`; D-565 | `6c5ce43e` |
| 3 test spec (29 checks with scenarios, SMOKE-MIGRATION-001; no statistical check, no eval) and TR-MIGRATION-001 to 012 | `test-spec.md`, `test-requirements.md`; D-566 | `0d76bfe3` |

Owner's decisions (D-561): snapshots of stored graphs restore as a new version (IF-203 v4, joint amendment A-240); old snapshots restore after the removal through a `migrate` entry in `graph_changes` (IF-302 v16, A-241); `review`'s notes go into the graph's description with `toolbox_id` `review_chat.run_review`; TD-96, TD-97 and TD-99 are all settled in MIGRATION (REQ-RUN-062, 064, 063).

Owner's boxes still open: the goal update (Agreement row), the high-level spec, the requirements' signatures, and the deferral records at the plan gate.

## Next
| Step | Who | What |
|---|---|---|
| 4 | agent (own session, not the implementing one) | Red tests from the scenarios, staged in `specs/mia/amendments/A-240/tests/` (or a `red-tests/` folder of the goal, as TRANSFER did): acceptance files for TC-WFM-200 to 216, TC-SLY-042, TC-RTB-040, TC-RUN-060 to 064; the IF-203 v4 suite rows TC-IF-203-13 to 16 and their mock; TC-IF-302-15 and its mock; the `FailingBackend` extension (removals, plain file writes; TR-MIGRATION-006); `tests/smoke/smoke_migration.py`; stubs `graph_migration.py`, `graph_import.py` with the names fixed by the tests; the changed records TD-96, TD-97, TD-99 in a staged `deferred.md` (closed by REQ-RUN-062, 064, 063; sign-off boxes empty). One owner script `tools/apply_amendment_a240.sh` (diff, then `--do`) installs contract texts, suites, mocks, helper, acceptance files, smoke script and `deferred.md`. Each test fails by assertion, not by import; recompute the fingerprint of TR-MIGRATION-004 by hand and show it. `test_doc_check.py` before the red commit |
| 5 | agent | `plan.md` (about seven tasks: move and report; trial and commands; removal; import and skill record; app switch with TD-96, 97, 99; snapshots; writers of the document form), interface fixed by the red tests, the owner's list before the first task; then the plan gate |
| gate | owner | sign the goal update, high-level spec, requirements, test spec, test requirements, TD records; run the apply script; tag `plan-baseline-migration`; tick the plan gate |

## Things to know
- Numbers: decisions D-565 to D-599, amendments A-240 and up, deferrals TD-100 and up. Requirement blocks (D-564): REQ-WFM-200+, REQ-SLY-040+, REQ-RTB-040+, REQ-RUN-060+, checks with the same numbers. EDIT and CONTEXT number in parallel; check their branches before you use a number.
- Joint amendment A-240: VIEW's agreement taken by delegation (VIEW uses no snapshot operation). CONTEXT answered on 2026-11-28 (D-567); the CONTEXT session reports the owner's confirmation of CONTEXT's agreement (D-568, to be confirmed by the owner's box). EDIT had no running session: ask it when one runs. The owner's install waits for both.
- The survey found no `data/` folder in the worktree. The host's `data/db` holds `workflows/review.json` (one version) only; the volume `mia-data` and any database were not visible. The trial on a copy of the owner's real data is the owner's step.
- Tests that will change (not protected): `tests/test_review_wiring.py` (review in `workflows`), `tests/test_run_workflow.py` (`sync_skills`), the TD-99 pin in `tests/test_core_stored_graph.py`.

## Start prompt
> Continue Plan of G-V4.GRAPHSTORE.MIGRATION in the worktree `.claude/worktrees/goal-v4-migration` (branch `goal/v4.graphstore.migration`). Read `CLAUDE.md` and `specs/mia/handover-2026-11-28-g-v4-migration-requirements-drafted.md`; load `dev-workflow`, `plan-phase`, `agent-app`, `agent-app-plan`, `local-coder`. Do step 4 (red tests, staged with one owner script) and step 5 (`plan.md`) by delegation (D-560), recording each choice; search `review-log.md` before each decision. Stop for the owner only where D-560 or a stop rule of `CLAUDE.md` says so. Do not push; hand the owner `git push -4`.
