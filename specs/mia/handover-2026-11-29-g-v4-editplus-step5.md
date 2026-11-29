# Handover: G-V4.EDITPLUS Plan step 5, the task plan (2026-11-29, written ahead)

For the session after EDITPLUS's step 4 (A-270). Branch `goal/v4.editplus`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus`. Written while step 4 is still running: check every fact against the repository. Earlier handovers on `goal/v4`: `handover-2026-11-29-g-v4-editplus-plan.md`, `-step1a.md` to `-step4.md`.

## Preconditions (stop if one fails)
1. A-270 staged (`specs/mia/amendments/A-270/`, `tools/apply_amendment_a270.sh`, `specs/mia/amendments/A-270-note.md`) and **installed by the owner**, with the owner's re-evaluation of the checks accepted "for now" (D-812) done at the install; the tag `plan-baseline-editplus` set on the install commit. If A-270 is staged but not installed, `plan.md` can be drafted, but its "State at the red commit" is filled only after the install.
2. The joint amendment parts of A-270 (golden 11 and 12 with `step.write`, the suites' `plan.b`, the mocks' refusal order, the `copy` key, TRANSFER's REQ-API-066 and TC-API-066) agreed as the note's agreement table asks (VIEW, EDIT, CONTEXT, REPLAY, TRANSFER; the owner for all of them), and the row in `specs/mia/goals/G-V4/goal.md` (Joint amendments) prepared.

## What step 5 writes: `specs/mia/goals/G-V4.EDITPLUS/plan.md`
Form as REPLAY's (`git show goal/v4.replay:specs/mia/goals/G-V4.REPLAY/plan.md`) and CONTEXT's plans; plan-phase step 5:
- **Header:** goal, requirements (37, D-802), checks (49, D-812), test requirements (TR-EDITPLUS-001 to 013), amendment A-270, Status Draft for the owner's gate.
- **Order of the lines:**
  - **REPLAY first for the `.mjs` planted defects (D-808):** tasks whose planted-defect runs use `.mjs` checks (TC-GA-141, 143, 144, 147, 153, 155, 156, 159 to 162, 164) are not closed before REPLAY's merge into `goal/v4` brings the Node runner and the baseline of `tools/plant_defects.py`; EDITPLUS writes no runner of its own. Order the tasks so the backend and the Python-checked parts come first.
  - **CONTEXT** (`goal/v4.context`, in Verify): route 8's record check (D-656) and `demo.one` / an editable `ctx.one` (A-230, D-785); the IF-104 v3 suites carry CONTEXT's TC-IF-104-35 beside EDITPLUS's 33 and 34; shared page modules (`edit-model.js`, `editor.js`, `edit-panel.js`, `drawing.js`, `step-marks.js`, `viewer.js`). Whichever goal merges into `goal/v4` second resolves.
  - **REPLAY** (`goal/v4.replay`, Implement): shared `viewer.js`, `drawing.js`, `app.js`, `api.js`; REQ-GA-145 (no arrangement save during a playback or comparison) reads REPLAY's `state()` (REPLAY's T-05 names how).
- **Deployment and feedback (M51):** the current-state deployment is the living MVP (G-V4 T-LIVE-01, D-750 to D-755): it follows `goal/v4`, refreshed by the post-merge hook; EDITPLUS shows there after its merge. The living MVP's store has one graph today (D-859); the owner's graphs come with MIGRATION's import. SMOKE-EDITPLUS-001 (live store, then copy, on `mia_smoke`) and 002 (the living MVP) belong to Deploy.
- **Tasks** (about 6, D-786; the viewer fixes as one early task; check against A-270's files):

  | Task | Requirements | Checks | Depends on |
  |---|---|---|---|
  | T-01 The viewer fixes (TD-91 to TD-94) | REQ-GA-045, 021, 027, 037 (changed), 158 | TC-GA-160 to 164 (VIEW's TC-GA-017, 021, 024, 029 stay green); the owner sees REQ-GA-158's look in the real page (D-797) | A-270; `.mjs` defects after REPLAY's merge |
  | T-02 Route 14 `copy-step` and the write path | REQ-API-096 to 101 | TC-API-096 to 100, TC-IF-104-33, 34 | A-270 |
  | T-03 Writes to the live store, the move into the copy, the `copy` key | REQ-API-066 (changed), 102 to 104, REQ-OPR-013 | TC-API-066 (changed), 101 to 103, SMOKE-EDITPLUS-001, 002 (written) | T-02 |
  | T-04 Saving the arrangement | REQ-GA-140 to 145 | TC-GA-140 to 145 | A-270; REQ-GA-145 needs REPLAY's `state()` |
  | T-05 The copy form | REQ-GA-146 to 152 | TC-GA-146 to 152 | T-02 |
  | T-06 Read-only, "Try again", the edit state | REQ-GA-153 to 157, 159, REQ-GA-017, 043 (changed) | TC-GA-153 to 159, 167, TC-GA-057, 072, 075 (changed), 039 | T-03 |
  | T-07 AC walks in Firefox (1500 × 900) | HR-015 to HR-018 | TC-GA-165, 166 (request rewriting, D-809), 167 | T-04 to T-06 |

  Per task: Implements, Tests to turn green, Touches, Reuses (reuse map R5 copy-step, R6 arrangement, R8 `copy-panel.js`, behaviour only), Must not touch (protected material; EDIT's core behaviour; CONTEXT's and REPLAY's modules beyond the named shared lines), Demonstrator, Done when (incl. its TR-EDITPLUS-011 planted-defect file `specs/mia/goals/G-V4.EDITPLUS/defects/T-0n.json`).
- **State at the red commit:** from A-270's note.
- **At the merge (Commit phase, not a task):** requirements into the node files: the new ones and the **seven changed items of other goals in place** (REQ-GA-017, 021, 027, 037, 043, 045, REQ-API-066; D-811), checks and scenarios into the node test specs, TR-EDITPLUS into `specs/mia/test-requirements.md` by an owner-run script; TD-91 to TD-94 closed (their Trigger lines were changed by A-270, D-783); the joint amendment marked applied in G-V4's `goal.md`.
- **Open points:** the owner's re-evaluation of D-812's "for now"; REQ-GA-158's look shown in the real page at T-01 (D-797).
- **Plan gate:** `- [ ] Plan package approved by maldun (owner): … Date:` (empty).

## Checks after writing
`goal_check.py --spec-dir specs/mia` and `trace_check.py` (new findings only); `goal.md`'s Phases/Plan row (step 5 drafted, gate open).

## Numbers
EDITPLUS: D-780 to D-809 and, by the owner's decision of 2026-11-29, **D-900 to D-929** (EDITPLUS's D-810 to D-812 collided with TINY's and are renumbered D-900 to D-902 by step 4, D-903 records it; next free D-904 unless step 4 took more). Never D-810 and up (TINY), D-840 to D-869 (REPLAY, CONTEXT), D-870 to D-889 (BUILDER, its D-881). A-270 to A-279; TD-130 to TD-139.

## Start prompt
```
Do Plan step 5 of G-V4.EDITPLUS in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus (branch goal/v4.editplus).
Read CLAUDE.md, /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-11-29-g-v4-editplus-step5.md,
specs/mia/amendments/A-270-note.md and specs/mia/goals/G-V4.EDITPLUS/ (all files) and EDITPLUS's decisions in
specs/mia/review-log.md; load dev-workflow and plan-phase. Check that A-270 is staged (and installed, for the red state)
and that EDITPLUS's D-810 to D-812 are renumbered (D-900 to D-903); write plan.md, stop at the plan gate with a questionnaire. Do not push.
```
