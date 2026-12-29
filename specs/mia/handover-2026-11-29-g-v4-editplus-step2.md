# Handover: G-V4.EDITPLUS Plan step 2, the model (2026-11-29, written ahead)

For the session after EDITPLUS's step 1b. Branch `goal/v4.editplus`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus`. Written before steps 1a and 1b exist: check every fact against the repository. Earlier handovers on `goal/v4`: `handover-2026-11-29-g-v4-editplus-plan.md`, `-step1a.md`, `-step1b.md`.

## Preconditions (stop if one fails)
1. `specs/mia/goals/G-V4.EDITPLUS/requirements.md` approved by the owner, group by group, verdicts recorded as D-rows in `specs/mia/review-log.md`; the History lines of the approved items name the approval (the requirement-mode defect: `requirement-approve-drafts` writes none).
2. Changed approved items of other goals (VIEW's REQ-GA-017, 021, 027, 037, 045 as step 1b proposes them) either approved by the owner or still Draft with the in-force pattern; the model reflects only what is approved (the generator drops non-Approved items; say which are missing).

## What step 2 writes
Form as REPLAY's step 2 (`git show goal/v4.replay:specs/mia/architecture.sysml`, its parts `changeList`, `playback`, `comparison` in N-5, and `specs/mia/model/MIA_Behavior.sysml` with `ReplayPartStates`, `PlaybackStep`; accepted by the owner, D-717):
- **Parts** in `specs/mia/architecture.sysml`, Status proposed, each naming the requirements it satisfies:
  - N-5 GraphApp: the arrangement save on the page side, the copy form and the read-only notice (as step 1a placed them; reuse map R6, R8);
  - N-2.1 API and accounts: route `copy-step` (if step 1a put the backend here; R5);
  - N-3.1 Storage layer: the writes to the live store (FR-95), only if step 1a needs a part there; TRANSFER's move and sync stay as they are.
- **Allocations:** FR-74, FR-94, FR-95 (EDIT's top-level items) to the new parts; the four viewer fixes to VIEW's existing parts (`drawing.js`, `step-marks.js`, the status band).
- **Behaviour** in `specs/mia/model/MIA_Behavior.sysml` where the flow has branches: the save path of a copy (refused 409 / 422, kept), the read-only switch (live store reachable or not, owner or not), the arrangement save around an editing session. Every branch with its else path.
- **Interface links:** IF-104 v3 (route `copy-step`, with golden 11 and 12 to be corrected by the joint amendment in step 3, D-673), IF-302 `arrangements` (VIEW's, unchanged), route 8 with the record check (CONTEXT's T-04, D-656, not in `goal/v4` until CONTEXT's merge).
- **The generated block:** `python3 -I tools/gen_node_requirements_model.py .` after the hand-written parts.

## Checks
`bash tools/check_sysml.sh` (all models, about 15 s), `python3 -I tools/check_sysml_model.py .`; `trace_check.py` (the "not in architecture.sysml" errors of step 1b must be gone for the approved items) and `req_graph.py` on the goal folder; report only new findings.

## Shared model areas
CONTEXT (`goal/v4.context`: part `contextEditing`, the context look) and REPLAY (`goal/v4.replay`: `changeList`, `playback`, `comparison`) change N-5 in `architecture.sysml` too. Hand-written blocks merge with both sides kept; the generated block is regenerated after any merge (as REPLAY's step 4 did, `87d2e6db`).

## Then
Commit `docs: G-V4.EDITPLUS Plan step 2, the model` (naming paths, with the Co-Authored-By line), then step 3 (test spec, test requirements, the D-673 joint amendment drafted) in the same or the next session; stop before the owner's review with the review batches (the model links come last, as for REPLAY) and a questionnaire. No Approved status, no box, no push.

## Numbers
EDITPLUS's block D-780 to D-809 (next free after step 1b's), A-270 to A-279, TD-130 to TD-139; REQ-GA and TC-GA from 140; TR-EDITPLUS-nnn.

## Start prompt
```
Continue Phase 2 (Plan) of G-V4.EDITPLUS with step 2 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus
(branch goal/v4.editplus). Read CLAUDE.md, /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-11-29-g-v4-editplus-step2.md,
specs/mia/goals/G-V4.EDITPLUS/ (goal, high-level spec, requirements) and EDITPLUS's decisions in specs/mia/review-log.md;
load dev-workflow and plan-phase. Check that the requirements are approved; stop if not. Write the model, run the
SysML checks, commit, and stop before the owner's review. Do not push.
```
