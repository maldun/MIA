# Handover: G-V4.EDIT T-01 done, T-02 next (T-03 running in parallel) (2026-11-28)

For the session that implements G-V4.EDIT T-02. Read `CLAUDE.md` and this file. It replaces `handover-2026-11-28-g-v4-edit-plan-done-implement-next.md` for the state; the ways of working, protected material and "things the implementing session must know" of that file stay valid (read its sections "Implement: the tasks" and "Things the implementing session must know").

Ways of working: decisions as a questionnaire, recommended option first; full absolute paths; the owner signs and ticks, the agent never sets Approved; only the owner pushes (`git push -4`); grep the review log before asking (D-429 case). One task per session, test first, one commit per task.

## State
| Line | Branch, worktree | State |
|---|---|---|
| EDIT T-01 | `goal/v4.edit`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` | done, commit `c3c676ba` ("feat: T-01 kinds and toolbox"); not pushed yet |
| EDIT T-03 | `goal/v4.edit.t03`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit-t03` | started in a background session from `c3c676ba` (plan: T-03 needs nothing before it, different files: `graph_app/viewer.js`, `graph_app/drawing.js`, `tests/js/`); merged into `goal/v4.edit` after T-02 (plan order) |
| EDIT T-02 | `goal/v4.edit` | next, this handover |
| CONTEXT | `goal/v4.context` | backend part (step 4 part 1, T-01 to T-03) may start after `goal/v4` is merged into that branch; T-04 on after EDIT's core is merged (CONTEXT `plan.md` line 7) |

What T-01 left for T-02 (see `specs/mia/goals/G-V4.EDIT/implementation-log.md`, T-01):
- `graph_profiles.kinds_answer()` is the one source of the kinds answer; the guard of T-02 reads it (ASM-12: the same answer as route 12), not `graph_rule_set.kinds()` directly.
- `graph_api_v2.py` imports `graph_profiles`; route 13 is `GraphReader.toolbox_entries()`.
- Red on purpose until T-02: TC-IF-104-30 to 32 (mock side passes, files and postgres fail), TC-API-075 to 078, TC-WFM-192 (golden 14 shows `ERROR in app: Exception on /api/v2/graphs/odd.plan [GET]`: the read path of an unknown kind, `graph_model.py`, round 05 finding 7).
- Environment: a `podman build` of another project can hold podman's image lock; then PostgreSQL cases error in `core_stores._server_url` (`podman image exists` timeout 120 s). Check `pgrep -af "podman build"` before blaming the code; re-run when it is gone.
- `trace_check.py` reports EDIT's REQ IDs as unknown in test markers until the merge moves them into the node files (expected).

## T-02 in short
`specs/mia/goals/G-V4.EDIT/plan.md` section T-02: REQ-API-074 to 078, REQ-WFM-172; green when TC-IF-104-30 to 32 (real side), TC-API-075 to 078, TC-WFM-192 (files and PostgreSQL); touches `graph_api_v2.py`, `graph_model.py`, unit tests; must not touch `graph_rule_set.py`, IF-302, protected material. TR-EDIT-006 runs for TC-API-075 (guard removed), TC-API-078 (header entries not compared) and TC-API-080 (rules of another kind) each fail at least one check: log them. CORE's and VIEW's suites stay green (`test_view_backend.py`, IF-104 v1 and v2 suites, `tests/test_graph_api_v2.py`, `tests/test_graph_model*.py`).

T-02 must not touch the files of T-03 (`graph_app/`, `tests/js/`) so the merge of `goal/v4.edit.t03` stays clean.

## Next free numbers
EDIT: D-676 (range D-660 to D-689), A-212. CONTEXT: D-649, A-227, TD-99 (shared).

## Start prompt (T-02)
> Implement G-V4.EDIT task T-02 in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` (branch `goal/v4.edit`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-28-g-v4-edit-t01-done-t02-next.md` (and the sections it names of `handover-2026-11-28-g-v4-edit-plan-done-implement-next.md`), `specs/mia/goals/G-V4.EDIT/plan.md` (T-02), `requirements.md` (REQ-API-074 to 078, REQ-WFM-172), `test-spec.md` (TC-IF-104-30 to 32, TC-API-075 to 078, TC-WFM-192), `test-requirements.md` (TR-EDIT-006), `implementation-log.md` (T-01) and `contracts/IF-104-graph-api.md` (v3, sections "Kinds the editor cannot change", "Entries", "Errors"). Load dev-workflow and implement-phase. Check `ListAgents` (T-03 may be running in `goal-v4-edit-t03`; do not touch `graph_app/` or `tests/js/`). Test first; the protected tests are fixed at `plan-baseline-edit`. No model runs. One commit for the task; log the TR-EDIT-006 runs; do not push, hand the owner `git push -4`.
