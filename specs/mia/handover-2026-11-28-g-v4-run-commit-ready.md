# Handover: G-V4.GRAPHAPI.RUN, Commit prepared, the owner merges (2026-11-28)

Replaces `handover-2026-11-28-g-v4-run-reverified.md` (kept as history). Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run`, branch `goal/v4.graphapi.run`.

## State
- `goal/v4` merged in (`15b28210`, documents only). Checks re-run green: unit suite 2676 OK, with `test_delivery_on_stack.py` run; acceptance 78 of 80 (the known F-3 reds); PostgreSQL, IF-102 and JS green; SysML and model OK.
- Requirements and checks moved into the node files (`2b9141a4`). TR-RUN-001 to 012 and the stored-graph baselines (D-495) are staged with the owner script `tools/apply_merge_g_v4_run.sh` (`11a423e9`). Merge request: `specs/mia/goals/G-V4.GRAPHAPI.RUN/merge-request.md` (`f2a2f16b`).
- Decisions: D-494 (V-6 accepted as known), D-495 (new baselines `<suite>__stored__baseline.jsonl`, the old ones stay).
- Trace now 610; after the owner script 585 (simulated). One line stays: TD-99 on REQ-RUN-042 (`trace_check.py` takes one TD per requirement; TD-96 is on the Relaxed line).
- Ollama stopped again.

## Next steps
| Step | Who | What |
|---|---|---|
| 1 | owner | "What the owner runs" in `merge-request.md`: the script with `--do`, two commits, `git merge --no-ff goal/v4.graphapi.run` in the `goal-v4` worktree, `git push -4` |
| 2 | agent (short session) | after the merge: RUN `goal.md` Commit `done` with the merge commit; Deploy `deferred` (SMOKE-RUN-001 with the next deployable G-V4 build, as RULES); set Verified on the moved requirements when the owner says so |

Next free numbers: decisions D-496 (goal/v4 already uses D-600 to D-606); amendments A-193; deferrals TD-100; findings F-9.
