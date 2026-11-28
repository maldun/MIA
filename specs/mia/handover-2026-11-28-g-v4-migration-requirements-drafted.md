# Handover: G-V4.GRAPHSTORE.MIGRATION, Plan steps 0 to 1b done, next steps 2 and 3 (2026-11-28)

Replaces `handover-2026-11-28-g-v4-migration-plan-next.md` for MIGRATION (kept as history). Line of work `goal/v4.graphstore.migration`, worktree `.claude/worktrees/goal-v4-migration`, cut from `goal/v4` at `d3d449bb`. Plan and Implement run by delegation (D-560).

## Done
| Step | Record | Commit |
|---|---|---|
| 0 goal update, scope, split check | `goals/G-V4.GRAPHSTORE.MIGRATION/goal.md`; owner points D-561, delegated D-562 | `cd16c95f` |
| 1a high-level spec (HR-001 to HR-010, no hard bounds, no new dependency) | `high-level-spec.md`; D-563 | `62442fb7` |
| 1b requirements (36 in groups MV, TR, RM, IM, SW, SN, DW, IF; lint 0 errors, 0 warnings) | `requirements.md`; D-564 | `276c0dcb` |

Owner's decisions (D-561): snapshots of stored graphs restore as a new version (IF-203 v4, joint amendment A-240); old snapshots restore after the removal through a `migrate` entry in `graph_changes` (IF-302 v16, A-241); `review`'s notes go into the graph's description with `toolbox_id` `review_chat.run_review`; TD-96, TD-97 and TD-99 are all settled in MIGRATION (REQ-RUN-062, 064, 063).

Owner's boxes still open: the goal update (Agreement row), the high-level spec, the requirements' signatures, and the deferral records at the plan gate.

## Next
| Step | Who | What |
|---|---|---|
| 2 | agent (fresh session) | Architecture: place the two new modules `graph_migration.py`, `graph_import.py` (N-2.3), the removal operation (N-3.1), the `migrate` entry (N-3.3) and the run field (N-2.4.1/N-2.4.3) in `specs/mia/architecture.sysml`. The generated block follows the approved requirements (`python tools/gen_node_requirements_model.py` after the owner signs). Then `python3 -I tools/check_sysml_model.py .`, `bash tools/check_sysml.sh`. Draft the texts of A-240 (IF-203 v4) and A-241 (IF-302 v16) in `specs/mia/amendments/A-240/`, `A-241/` with their notes |
| 3 | agent | `test-spec.md` (a scenario per check: TC-WFM-200 to 216, TC-SLY-042, TC-RTB-040, TC-RUN-060 to 064, a SMOKE-MIGRATION-001 for Deploy: trial on a copy of the owner's data) and `test-requirements.md` (TR-MIGRATION-001 and up: fakes and failing backends, PostgreSQL throw-away container, the hand-computed fingerprint, the six fixture graphs, no model). Review by group by delegation, recorded |
| 4 | agent (own session) | red tests, the IF-203 v4 and IF-302 v16 suites and mocks, the changed TD-96, 97, 99 records, the owner's apply script |
| 5 | agent | `plan.md` (about seven tasks: move and report; trial and commands; removal; import and skill record; app switch with TD-96, 97, 99; snapshots; writers of the document form); then the plan gate for the owner |

## Things to know
- Numbers: decisions D-565 to D-599, amendments A-240 and up, deferrals TD-100 and up. Requirement blocks (D-564): REQ-WFM-200+, REQ-SLY-040+, REQ-RTB-040+, REQ-RUN-060+, checks with the same numbers. EDIT and CONTEXT number in parallel; check their branches before you use a number.
- Joint amendment A-240: VIEW's agreement taken by delegation (VIEW uses no snapshot operation); ask EDIT and CONTEXT in their sessions (`ListAgents`, then a short message).
- The survey found no `data/` folder in the worktree. The host's `data/db` holds `workflows/review.json` (one version) only; the volume `mia-data` and any database were not visible. The trial on a copy of the owner's real data is the owner's step.
- Tests that will change (not protected): `tests/test_review_wiring.py` (review in `workflows`), `tests/test_run_workflow.py` (`sync_skills`), the TD-99 pin in `tests/test_core_stored_graph.py`.

## Start prompt
> Continue Plan of G-V4.GRAPHSTORE.MIGRATION in the worktree `.claude/worktrees/goal-v4-migration` (branch `goal/v4.graphstore.migration`). Read `CLAUDE.md` and `specs/mia/handover-2026-11-28-g-v4-migration-requirements-drafted.md`; load `dev-workflow`, `plan-phase`, `agent-app`, `agent-app-plan`. Do steps 2 and 3 by delegation (D-560), recording each choice; search `review-log.md` before each decision. Stop for the owner only where D-560 or a stop rule of `CLAUDE.md` says so. Do not push; hand the owner `git push -4`.
