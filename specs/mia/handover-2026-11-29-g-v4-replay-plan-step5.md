# Handover: G-V4.REPLAY Plan step 5, the task plan (2026-11-29, written ahead)

For the session after REPLAY's step 4 (the red tests, A-250). Branch `goal/v4.replay`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`. Written while step 4 is still running: check every fact against the repository.

## Preconditions (stop if one fails)
1. Step 4 done: `goal/v4` merged in (`87d2e6db`), the red tests staged under `specs/mia/amendments/A-250/` with `tools/apply_amendment_a250.sh` and `specs/mia/amendments/A-250-note.md` (the red state per check).
2. **A-250 installed by the owner** (commit "plan: A-250 installed (owner)") and the owner's answers to step 4's questions recorded. If A-250 is not installed yet, `plan.md` can be drafted, but its "State at the red commit" is filled only after the install.

## What step 5 writes: `specs/mia/goals/G-V4.REPLAY/plan.md`
Form as CONTEXT's and EDIT's plans (`specs/mia/goals/G-V4.CONTEXT/plan.md`, `git show goal/v4:specs/mia/goals/G-V4.EDIT/plan.md`), plan-phase step 5:
- **Header:** goal, requirements (REQ-GA-091 to 134, D-707, D-708), checks (TC-GA-076 to 111, TC-GA-033, SMOKE-REPLAY-001, VAL-REPLAY-01, D-715, D-716), test requirements (TR-REPLAY-001 to 014), amendment A-250, Status Draft for the owner's gate.
- **Order of the lines:** D-693 (Implement after EDIT's merge, done; beside EDITPLUS, whichever merges second merges `goal/v4` first); CONTEXT (`goal/v4.context`, T-04 to T-07 open) changes the same page modules (`edit-model.js`, `editor.js`, `drawing.js`, `step-marks.js`): name the shared files and who resolves.
- **Deployment and feedback (M51):** the current-state deployment is the living MVP (G-V4 T-LIVE-01, D-750 to D-755): it follows `goal/v4` on http://127.0.0.1:8686 and https://localhost:8687 and is refreshed by the post-merge hook; REPLAY shows there only after its merge into `goal/v4`. Feedback slices: none of its own unless the owner wants one (round 02 is the reference, D-694). SMOKE-REPLAY-001 at Deploy (D-712).
- **Tasks** (the proposal of `handover-2026-11-29-g-v4-replay-implement.md`, to be checked against A-250's tests and the owner's answers; at most 8):

  | Task | Requirements | Checks | Depends on |
  |---|---|---|---|
  | T-01 The change list | REQ-GA-091 to 096 | TC-GA-076 to 079 | A-250 |
  | T-02 Playback step by step | REQ-GA-097 to 102 | TC-GA-080 to 084 | T-01 |
  | T-03 Span, jumps, boundary check | REQ-GA-103 to 112 | TC-GA-085 to 092 | T-02 |
  | T-04 The comparison | REQ-GA-113 to 117 | TC-GA-093 to 096 | T-02 |
  | T-05 Layout, keyboard, read only | REQ-GA-118 to 127 | TC-GA-097 to 104, TC-GA-033 | T-03, T-04 |
  | T-06 Contract check, seeded measure, move | REQ-GA-128 to 131 | TC-GA-105 to 108 | T-03, T-04 |
  | T-07 AC-1 to AC-3, smoke check written | REQ-GA-132 to 134 | TC-GA-109 to 111, SMOKE-REPLAY-001 | T-05, T-06 |

  Per task: Implements, Tests to turn green, Touches (the three new modules `changeList`, `playback`, `comparison` of the model, D-717; which shared files), Reuses (round 02 at `4e9b9777`: `change-log.js`, `replay.js`, `compare.js`, behaviour only, rewritten test-first), Must not touch (protected material, the backend, IF-104, EDIT's and VIEW's behaviour), Demonstrator, Done when (incl. the TR-REPLAY-013 planted-defect run per check).
- **State at the red commit:** from A-250's note: which checks are red and why, which already pass (none expected), the recorded counts of the seeded generator (seeds 1 to 20, D-713).
- **At the merge (Commit phase, not a task):** requirements into N-5's node file (REQ-GA-091 to 134), checks and scenarios into N-5's test spec, TR-REPLAY-001 to 014 into `specs/mia/test-requirements.md` by an owner-run script, the model block regenerated; notes for EDITPLUS (REQ-GA and TC-GA from 140, D-706) and BUILDER.
- **Plan gate:** `- [ ] Plan package approved by maldun (owner): … Date:` (empty; the owner ticks), then the owner sets the tag `plan-baseline-replay` on the install commit of A-250.

## Checks after writing
`python ~/.claude/skills/dev-workflow/scripts/goal_check.py --spec-dir specs/mia` and `trace_check.py` (new findings only); update `goal.md`'s Phases/Plan row (step 5 drafted, gate open).

## Numbers
REPLAY's decision block ends at **D-719** (D-718, D-719 may be taken by step 4): **ask the owner for a new block** before the next decision (D-780 to D-809 is proposed for EDITPLUS and D-810 onward is already in use on some branch; D-840 to D-869 was free on every branch on 2026-11-29, check again). Amendments A-251 to A-259; REQ-GA and TC-GA up to 139 (D-706).

## Start prompt
```
Do Plan step 5 of G-V4.REPLAY in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay (branch goal/v4.replay).
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-replay-plan-step5.md, specs/mia/amendments/A-250-note.md,
specs/mia/goals/G-V4.REPLAY/ (goal, high-level spec, requirements, test spec, test requirements) and D-690 onward
in specs/mia/review-log.md; load dev-workflow and plan-phase. Check that A-250 is staged (and installed, for the
red state); write plan.md, stop at the plan gate with a questionnaire for anything open. Do not push.
```
