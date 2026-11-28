# Handover: G-V4.GRAPHSTORE.MIGRATION, Plan drafted through step 5, waiting for the plan gate (2026-11-28)

Replaces `handover-2026-11-28-g-v4-migration-requirements-drafted.md` (kept as history). Line of work `goal/v4.graphstore.migration`, worktree `.claude/worktrees/goal-v4-migration`, cut from `goal/v4` at `d3d449bb`. Plan and Implement by delegation (D-560).

## State
- Plan package complete in `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/`: `goal.md`, `high-level-spec.md` (HR-001 to 010), `requirements.md` (35), `test-spec.md` (30 checks with scenarios, SMOKE-MIGRATION-001), `test-requirements.md` (TR-MIGRATION-001 to 012), `interface.md`, `plan.md` (T-01 to T-06), `red-tests/` (staged).
- Decisions: D-561 (owner: snapshots, old snapshots, review, deferrals), D-562 to D-572 (by delegation). D-569: the removal's limit to the old tables lives in the removal (REQ-WFM-228), not the backends. D-571: no skill record (REQ-WFM-220 withdrawn, FR-36 out), v4 suite rows TC-IF-203-18 to 21.
- Amendments drafted: A-240 (IF-203 v4, joint at G-V4; CONTEXT agreed, D-568; **EDIT open**), A-241 (IF-302 v16).
- Stubs in the branch (`graph_migration.py`, `graph_import.py`, `graph_model.live_store`, `review_entry.ensure_review_graph`, three `migrate.py` commands); unit suite green (2676).

## Next
| Step | Who | What |
|---|---|---|
| 1 | owner | the list "Before the first task" in `plan.md`: sign the documents, EDIT's agreement to A-240, `bash tools/apply_amendment_a240.sh --do`, commit, tag `plan-baseline-migration`, TD closing sign-offs, plan gate box |
| 2 | agent (fresh session) | Implement T-01 to T-06 by delegation (`implement-phase`, `agent-app-implement`), one commit per task |
| 3 | owner | Deploy: backup, SMOKE-MIGRATION-001 (trial on a copy), real move, comparison, import of the six, then `retire` |
| 4 | agent (fresh session) | Verify; owner verdict, merge, push |

## Start prompt for Implement
> Implement G-V4.GRAPHSTORE.MIGRATION in the worktree `.claude/worktrees/goal-v4-migration` (branch `goal/v4.graphstore.migration`), task by task from `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/plan.md`. Read `CLAUDE.md` and `specs/mia/handover-2026-11-28-g-v4-migration-plan-gate.md`; load `dev-workflow`, `implement-phase`, `agent-app`, `agent-app-implement`. Start only after the plan gate is ticked and `plan-baseline-migration` exists. Decide by delegation (D-560), log findings in `implementation-log.md` (F-1 and up). Do not push; hand the owner `git push -4`.
