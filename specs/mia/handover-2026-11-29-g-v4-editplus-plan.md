# Handover: G-V4.EDITPLUS, Plan (2026-11-29, updated after EDIT's merge)

For the session that starts EDITPLUS's Plan. **EDIT is merged into `goal/v4`** (`25bf33b6`, 2026-11-29), so the Plan can start now. Read `CLAUDE.md` and this file. EDITPLUS was split from EDIT by the owner (D-608, 2026-11-28); its goal record is on `goal/v4`: `specs/mia/goals/G-V4.EDITPLUS/goal.md` (Status Proposed, agreement ticked by the owner 2026-11-28, Explore `empty`: EDIT's top-level spec covers its items).

Ways of working: decisions as a questionnaire, recommended option first, then the steps per answer; grep the review logs of all branches before asking (`git grep … $(git for-each-ref --format='%(refname:short)' refs/heads) -- specs/mia/review-log.md`); full absolute paths; the owner signs and ticks; only the owner pushes (`git push -4`, `-u` for a new branch).

## Preconditions (stop if one fails)
1. Met 2026-11-29: EDIT merged into `goal/v4` (`25bf33b6`); `specs/mia/goals/G-V4.EDITPLUS/goal.md` on `goal/v4`. Check that `git status` of the `goal/v4` worktree is clean before adding the worktree.
2. Create the line: `git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4 worktree add /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus -b goal/v4.editplus goal/v4`; work only there.

## What EDITPLUS is (goal.md)
- Statement: on EDIT's editor core, the owner keeps the arrangement of a graph's steps (FR-74), copies a step into another graph of the same kind (FR-94, route `copy-step` of IF-104 v3, written by A-210, not built yet), and edits the live store while MIA runs on a copy (FR-95); the four viewer defects deferred from VIEW are fixed (TD-91 to TD-94, REQ-GA-045, 027, 037, 021).
- OC-1 to OC-4; parts N-5 (page), N-2.1 (`copy-step`), N-3.1 (writes to the live store); no new dependency; no model step (no `agent-app`).
- Source: EDIT's `top-level-spec.md` (FR-74, FR-94, FR-95) and the Targets of TD-91 to TD-94 in `specs/mia/deferred.md`.

## What happened since the split that the Plan must take in
- **EDIT's final state** (Verify `0f1e202e`, re-verify `c86523ba`, signed `b28ce4e5`): A-213 (REQ-GA-090 one check at Edit; REQ-GA-017 changed, the edit state `editing` / `editable` / `read-only`; IF-104 v3's `change_header` interpretation, mocks changed); D-685 ("Not checked yet.", hooks `showEditState`, `[data-rules-unchecked]`). EDITPLUS's page work builds on these.
- **TD-120 is CONTEXT's now** (D-656, 2026-11-29): CONTEXT builds route 8's record check in its T-04 (checks in A-230: TC-IF-104-35 golden 17, TC-API-070, TC-GA-043); TD-120 closes at CONTEXT's merge. EDITPLUS's copy of a step and live-store writes use the same save path: plan against route 8 **with** the record check once CONTEXT is merged, and name it as a dependency.
- **CONTEXT's A-230 changes EDIT's checks** (D-655, staged on `goal/v4.context`, not yet in `goal/v4`): EDIT's fixture `ctx.one` gets a context header and source notes; golden 13 gives way to golden 16 (context graphs editable); TC-API-073, 075, TC-GA-065, 075 and SMOKE-EDIT-001 use `demo.one` (a kind without a profile) where they need a non-editable graph; VIEW's REQ-GA-028 and TC-GA-025 are narrowed (A-230's answers, D-657 to D-662 on `goal/v4.context`). Whichever of CONTEXT and EDITPLUS merges second resolves; write EDITPLUS's tests so they do not depend on `ctx.one` being non-editable.
- **Contract case numbers of IF-104 v3:** TC-IF-104-33 and 34 are kept for EDITPLUS's golden 11 and 12 corrections (D-673; A-230's answers); CONTEXT took TC-IF-104-35.
- **D-673:** IF-104 v3 golden 11 and 12 copy "step `a` of `cp2.multi`", which does not exist (its steps: `var.in`, `step.write`, `var.out`); EDITPLUS corrects both by **joint amendment** when it writes the `copy-step` cases (contract `contracts/IF-104-graph-api.md`, both v3 mocks and suites; consumers VIEW, EDIT, CONTEXT, REPLAY agree).
- **The living MVP (D-750 to D-755, G-V4 T-LIVE-01, merged `612695fc`):** it runs the head of `goal/v4` on a **copy of the whole data folder** at https://localhost:8687 (login) and http://127.0.0.1:8686, refreshed after each local merge of a `goal/v4.*` branch by the post-merge hook, so unreleased code never writes the owner's data. FR-95 / OC-3 says the editor writes **to the live store** while MIA runs on a copy. Both hold for different instances (the release instance edits the live store; the living MVP edits its own copy), but the Plan must state it explicitly: which store the editor writes in the living MVP, and that its "live store" is its copy. Put this to the owner as a question at step 0 or 1b.
- **TRANSFER's gate** "live store to the database" (D-460 (1)) is still open: FR-95's writes go to whatever the live store is (files today).

## Steps of the Plan
0. **Step 0, goal and scope:** read `goal.md`; propose any change caused by the points above (OC-3 wording for the living MVP; the TD-91 to TD-94 trigger text "the Plan of G-V4.EDIT", met there by D-600 (2)); the split check (keep together, as proposed); offer a prototype round only if something cannot be judged on paper (round 05 CP21 to CP23 covered the editor; the arrangement and the copy were in round 02/03 of `prototype/g-v4`: check the reuse map `specs/mia/goals/G-V4/prototype/reuse-map.md`). Stop at the owner's step-0 gate (goal Status Agreed by the owner).
1. **Step 1a** `high-level-spec.md` (parts, technology as EDIT's, dependencies, hard bounds only, split proposal), the owner's gate.
2. **Step 1b** `requirements.md`: EARS, grouped (arrangement, copy of a step, live-store writes and read-only, the four viewer fixes), reviewed in batches of 5 to 7 (`req_review.py`); the requirements of TD-91 to TD-94 are VIEW's (REQ-GA-045, 027, 037, 021): changed by EDITPLUS with History lines, Status Draft for the owner.
3. **Step 2** the SysML model; **step 3** `test-spec.md` with scenarios and `test-requirements.md` (TR-EDITPLUS-…); the joint amendment for golden 11 and 12 (D-673) drafted with the `copy-step` cases.
4. **Step 4** red tests, staged under `specs/mia/amendments/<A-number>/` with an apply script for the owner (protected folders are denied to agents); **step 5** `plan.md` with tasks (the four viewer defects as one early task, as the split check proposes), deployment section (M51: the living MVP on 8686 is the current-state deployment).

## Numbers (ask the owner to confirm the block at step 0; free on every branch on 2026-11-29)
Proposed for EDITPLUS (still free on every branch, rechecked 2026-11-29 after TINY and BUILDER took blocks): decisions **D-780 to D-809**, amendments **A-270 to A-279**, deferrals **TD-130 to TD-139**. Page requirement and check IDs: **REQ-GA-140 and up, TC-GA-140 and up** (REPLAY holds REQ-GA-091 to 139 and TC-GA-076 to 139, D-706 on `goal/v4.replay`, 2026-11-29). Taken elsewhere: TINY D-810 and up, A-280 to A-289 (`goal/v4.tiny`); BUILDER D-522 to D-539, A-290 to A-299, TD-150 to TD-159 (its D-522); G-V4 D-750 to 779; REPLAY D-690 to 719, A-250 to 259; CODE D-720 to 749, A-260 to 269; EDIT D-660 to 689, A-210 to 213, TD-120 to 129; MIGRATION D-561 to 599, A-240 and up, TD-100 and up; CONTEXT D-649 to 659, A-225 to 230.

## Start prompt
```
Start Phase 2 (Plan) of G-V4.EDITPLUS. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-11-29-g-v4-editplus-plan.md;
check its preconditions (EDIT merged into goal/v4), create the worktree goal-v4-editplus on branch goal/v4.editplus
as it says, and work only there. Load dev-workflow and plan-phase. Do step 0 and stop at its gate with a questionnaire
(including the number block and the living-MVP question). Do not push.
```
