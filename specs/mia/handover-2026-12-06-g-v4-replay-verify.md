# Handover: G-V4.REPLAY, Phase 4 (Verify), update of 2026-12-06 (second merge of `goal/v4` done)

For the verifying session (fresh Sonnet; never the session that fixed or merged). This **adds to** `specs/mia/handover-2026-12-02-g-v4-replay-verify.md` (its "To do" list, traps and start prompt stand; where this file differs, this file wins). Read `CLAUDE.md`, load `dev-workflow` and `verify-phase`. Do not push. The verdict boxes are the owner's.

## What changed since the 2026-12-02 handover
- `goal/v4` was merged in **again** on 2026-12-06: commit `c9919d06` on `goal/v4.replay` (`git merge-base --is-ancestor goal/v4 HEAD` is true; `goal/v4` head at the merge was `b6a28905`, with BUILDER and the MIGRATION fix V-13 in it). The merge of 2026-12-02 (`12078ad3`) predates BUILDER, so the branch was 156 commits behind.
- Conflicts resolved as the union, nothing dropped:
  - `specs/mia/architecture.sysml`: REPLAY's REQ-GA-091 to 134 (definitions, `r_` requirements, satisfy, allocate, dependency lines) and BUILDER's REQ-CGB-, REQ-API- additions side by side. `bash tools/check_sysml.sh specs/mia/architecture.sysml` ok; `python3 -I tools/check_sysml_model.py .` OK.
  - `graph_app/drawing.js` `visNode`: removed steps dashed in the mark colour (REPLAY) **and** proposed items dashed in their category colour (BUILDER, REQ-GA-200). Look at the combined line: a step that is both proposed and changed in a comparison, a removed step, a missing step.
  - `graph_app/viewer.js`: BUILDER's source passage (`sourceParts`, A-314 and A-315) now sits in a new helper `showSourceParts`, called from `showStep`, from `showSelected` (connection branch) and from `selectConnection`, so the passage also shows when the selection is redrawn during a playback or comparison (REPLAY's REQ-GA-120). `selectStep` keeps REPLAY's `showStep` and `selected = { step }`, then BUILDER's confirmed-line code. **Close look** here: the order of `selected` and the redraw, `selectSteps` (BUILDER's several-steps selection) against REPLAY's `selected` memory (it does not set `selected`: check what a playback does after a multi-selection), `records` and `confirmedLine` during a playback.
- Checks run by the merging session on `c9919d06` (feedback, not verification): node `tests/js` and acceptance `*.test.mjs`: 513 run, 483 pass, 0 fail, 30 skipped; `test_graph_edit_browser` 11, `test_graph_replay_browser` 9, `test_graph_view_browser` 8 (TC-GA-037 green), `test_graph_view_files` 2, `test_replay_contract` 4, `test_replay_move` 1, all OK. **Not run:** the full Python unit suite and the acceptance loop over all files; that is yours.
- No test of the combination "playback or comparison with a source passage or a proposed item" exists. If you find a difference there, write a failing test first (in the report as a finding; you do not fix).
- Untracked `specs/mia/brief-replay-t06.md` in the worktree is stale (T-06 and T-07 are done); leave it out of commits, tell the owner it can go.
- The goal record `specs/mia/goals/G-V4.REPLAY/goal.md` rows Implement and Verify lag (Implement still "in progress", T-01 to T-07 are done); note it in the report, the owner or the coordinating session fixes it.

## Owner's open items on REPLAY
1. The three acceptance walks (`specs/mia/goals/G-V4.REPLAY/acceptance-walks.md`); the ticks on that sheet and the verdict boxes are theirs. Run the Verify only after the walks if the owner wants the walk evidence in the report; otherwise record the walks as open.
2. The Status lines of the requirements changed by A-250 and A-252 (REQ-GA-102 is Approved, `2d79f4bf`; check the others), Verified only after the Verify and on the owner's word.
3. The push (`git push -4`).

## Start prompt
```
Verify G-V4.REPLAY (Phase 4) as a fresh reviewer. Read CLAUDE.md,
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay/specs/mia/handover-2026-12-06-g-v4-replay-verify.md and then
specs/mia/handover-2026-12-02-g-v4-replay-verify.md in the same worktree. Work in
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay. Load dev-workflow and verify-phase. Do not fix anything; findings
go in the report. Do not push; the verdict boxes are the owner's.
```
