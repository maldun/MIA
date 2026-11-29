# Handover: the owner merges G-V4.EDIT into `goal/v4` (2026-11-29)

For the owner, and for the session that records the merge afterwards. EDIT is a subgoal: the merge into `goal/v4` is its acceptance step of Commit; no version, no tag (G-V4 is versioned when it reaches `master`). Model: RUN's merge `1392e5ff` and its record `4af3f050`.

## Preconditions (the Commit session reports them; check before merging)
1. EDIT's Commit session is finished on `goal/v4.edit` (worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit`): merge of `goal/v4` into `goal/v4.edit` committed (with `deferred.md` = `goal/v4`'s file plus TD-120, resolved by the owner), checks re-run green except the known reds (`tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py`), requirements moved into the node files, `specs/mia/goals/G-V4.EDIT/merge-request.md` drafted.
2. The owner has read `merge-request.md` and done its hand-edits (the approval lines of D-683 and D-685: A-212 and A-213 notes "drafted", the History lines of REQ-GA-017, REQ-GA-067, TR-EDIT-007, the interface note's History, the header Status lines of `plan.md`, `requirements.md`, `test-spec.md`, `test-requirements.md`, the plan gate's date; and the changed REQ-GA-090 text and the interface note additions of D-685, Status Draft, for approval).
3. The staged protected files are installed and committed, in the EDIT worktree:
   ```
   cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit
   bash tools/apply_merge_g_v4_edit.sh            # look: the paths it writes and the diffs
   bash tools/apply_merge_g_v4_edit.sh --do
   git add <every path the script names>          # at least specs/mia/test-requirements.md
   git commit -m "plan: EDIT test requirements installed (owner)"
   git status --short                             # must be empty
   git push -4 origin goal/v4.edit
   ```
   (Name every path the script writes; lesson of 2026-11-29: an install that writes `contracts/` or a note as well leaves them uncommitted otherwise.)

## The merge (the owner, in the `goal/v4` worktree)
```
cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4
git status --short                                 # must be empty: no other session's changes
git fetch -4 origin
git merge --no-ff goal/v4.edit -m "Merge branch 'goal/v4.edit' into goal/v4"
git push -4 origin goal/v4
```
- Before it: look at `ListAgents`/running sessions; other sessions commit on `goal/v4` too (FB-10, `7e20cfbb`, 2026-11-29). Merge only when none is in the middle of a commit there.
- Expected: no conflict. Since EDIT's merge of `goal/v4`, `goal/v4` changed only `specs/mia/feedback/FB-10.md` and `specs/mia/handover-2026-11-29-tiny-model-plan-next.md` (checked 2026-11-29); if more has landed by then, `git merge-tree --write-tree --name-only goal/v4 goal/v4.edit` first, and stop on a conflict in a protected file.

## After the merge (a session, on `goal/v4`)
1. Quick check on the merged `goal/v4` (venv `/home/maldun/prog/Python/venvs/mia312/bin/python`): the traceability check (`python ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests`: no error about EDIT's IDs), `python3 -I tools/check_sysml_model.py .`, the node suite, IF-104 v1 to v3; the full set ran on `goal/v4.edit` after its update, so only a smoke of the merge result here.
2. Record in `specs/mia/goals/G-V4.EDIT/goal.md`: Commit done (the merge commit); Deploy: with the next G-V4 build, as RUN (`4af3f050`), or empty with a reason; Validate: the first test run of G-V5 (parked, D-386). In `specs/mia/goals/G-V4/goal.md`: A-210, A-211, A-213 applied (if the Commit session has not done it).
3. Tell the other lines (they wait for this merge):
   - CONTEXT: merge `goal/v4` (`handover-2026-11-29-g-v4-context-merge-v4.md` on `goal/v4.context`; start prompt there), then Plan step 4 part 2 (`handover-2026-11-29-g-v4-context-red-tests-page.md`; it holds TD-120's trigger), then T-04.
   - REPLAY: its Plan (steps 1a to 3 run now, D-693) needs EDIT on `goal/v4` for its red tests (step 4); Implement after its plan gate. EDITPLUS: Plan may start (corrects golden 11, 12, D-673).
   Coordination: `handover-2026-11-29-g-v4-lines-edit-context-replay-code.md` on `goal/v4.edit`.

## Numbers after the merge
EDIT: D-686 to D-689 left; no amendment number; TD-121 to TD-129. CONTEXT: D-655 to D-659, amendment by the owner (A-230 free). MIGRATION: TD-100 and up.
