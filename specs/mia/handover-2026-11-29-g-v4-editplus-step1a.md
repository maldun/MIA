# Handover: G-V4.EDITPLUS Plan step 1a, the high-level spec (2026-11-29, written ahead)

For the session after EDITPLUS's step 0. Branch `goal/v4.editplus`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus`. Written while step 0 is still running: check every fact against the repository. The Plan's overall handover is `handover-2026-11-29-g-v4-editplus-plan.md` (on `goal/v4`).

## Preconditions (stop if one fails)
1. Step 0 passed the owner's gate: `specs/mia/goals/G-V4.EDITPLUS/goal.md` Status Agreed by the owner, the answers to step 0's questionnaire recorded as decisions (EDITPLUS's block, proposed D-780 to D-809, confirmed by the owner), in particular the living-MVP/FR-95 question and whether a prototype round runs before step 1b.
2. The worktree is clean; `goal/v4` merged in if it moved (docs only expected; check with `git merge-tree --write-tree --name-only HEAD goal/v4`).

## What step 1a writes: `specs/mia/goals/G-V4.EDITPLUS/high-level-spec.md`
Form as EDIT's and REPLAY's (`specs/mia/goals/G-V4.EDIT/high-level-spec.md` on `goal/v4`; `git show goal/v4.replay:specs/mia/goals/G-V4.REPLAY/high-level-spec.md`): status line Draft, key decisions, parts and technology, dependencies (DEP-n, pinned), high-level requirements HR-001 and up with Parent, kind and a measure, hard bounds only (with reference and `Detail in:`), split proposal, integration with the existing system, risks and open questions, an empty approval box for the owner.

Parts and the questions step 1a has to settle (each a technology choice or a hard bound, never a low-level detail):
- **Arrangement save (FR-74, OC-1):** the page side of VIEW's route (REQ-API-044, 050, IF-302 `arrangements`, Verified in VIEW, used unchanged): when the page saves (on Keep, on a drag, on leaving), that the same arrangement is seen by everyone and is no new version of the graph; how it interacts with EDIT's editing session and with REPLAY's kept places (D-696: REPLAY keeps places during a playback and saves nothing).
- **Copy of a step (FR-94, OC-2):** route `copy-step` of IF-104 v3 as A-210 wrote it (N-2.1, a backend part: refusals 409 `name_taken`, 422 `same_graph`, kind mismatch), its page side, and the joint amendment for golden 11 and 12 (D-673; TC-IF-104-33, 34 kept for it). The copy is an independent step with its own history.
- **Live-store writes (FR-95, OC-3):** writes go to the live store while MIA runs on a copy; read-only from `store.live_reachable` and `me.owner` (D-471 (3)); the answer of step 0 for the living MVP (its "live store" is its copy, D-750); TRANSFER's sync carries the change to the copy; TRANSFER's gate D-460 (1) stays untouched (files today).
- **The four viewer fixes (OC-4; TD-91 to TD-94, REQ-GA-045, 027, 037, 021, VIEW's):** one line in the status band for any other failure with the picture kept; untrusted vs missing step at a glance; trust fields of every processing or loop-controlling step; only the graph chosen last drawn. Their records' Targets are the measures.
- **Dependencies:** EDIT's editor core (merged), CONTEXT's route 8 with the record check (D-656, after CONTEXT's merge), VIEW's arrangement route, TRANSFER's `move_graph` and sync; vis-network 10.1.2 (vendored), Playwright with Firefox, node 22.22.0; no new dependency, no model step.
- **Shared page modules:** EDIT's core (`editor.js`, `edit-model.js`, `edit-panel.js`), VIEW's `drawing.js`, `app.js`; CONTEXT (T-05, T-06) and REPLAY (its Implement) change some of them; name who resolves at which merge.

## Checks and gate
`python ~/.claude/skills/dev-workflow/scripts/spec_check.py --spec-dir specs/mia/goals/G-V4.EDITPLUS` and `goal_check.py --spec-dir specs/mia` (new findings only). Then **stop** at the owner's step-1a gate with a questionnaire (recommended option first) for everything the spec leaves open, and the list of groups the owner reviews (key decisions, dependencies, bounds, HR items by group, split).

## Numbers
EDITPLUS's block as confirmed at step 0 (proposed D-780 to D-809, A-270 to A-279, TD-130 to TD-139; REQ-GA and TC-GA from 140, D-706). Taken elsewhere: TINY D-810 and up, A-280 to A-289; BUILDER D-522 to D-539, A-290 to A-299, TD-150 to TD-159; REPLAY up to D-719, A-250 to A-259; CONTEXT below D-660, A-230.

## Start prompt
```
Continue Phase 2 (Plan) of G-V4.EDITPLUS with step 1a in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus
(branch goal/v4.editplus). Read CLAUDE.md, /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-11-29-g-v4-editplus-step1a.md,
specs/mia/goals/G-V4.EDITPLUS/goal.md and the step-0 decisions in specs/mia/review-log.md; load dev-workflow and plan-phase.
Check that step 0 passed the owner's gate; stop if not. Write high-level-spec.md and stop at its gate with a questionnaire.
Do not push.
```
