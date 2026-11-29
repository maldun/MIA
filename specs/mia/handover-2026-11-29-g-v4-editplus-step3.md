# Handover: G-V4.EDITPLUS Plan step 3, checks, scenarios and test requirements (2026-11-29, written ahead)

For the session after EDITPLUS's step 2 (or the same session, if step 2 went through). Branch `goal/v4.editplus`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus`. Written before steps 1a to 2 exist: check every fact against the repository. Earlier handovers on `goal/v4`: `handover-2026-11-29-g-v4-editplus-plan.md`, `-step1a.md`, `-step1b.md`, `-step2.md`.

## Preconditions (stop if one fails)
1. Requirements approved (step 1b), the model written and committed (step 2; the owner reviews the model links with step 3's batches, as REPLAY did, D-717).
2. No merge of `goal/v4` in this step (step 4 does it).

## What step 3 writes
Form as REPLAY's step 3 (`git show goal/v4.replay:specs/mia/goals/G-V4.REPLAY/test-spec.md` and `.../test-requirements.md`; approved by the owner, D-715, D-716) and EDIT's:

1. **`specs/mia/goals/G-V4.EDITPLUS/test-spec.md`** (Status Draft): one check per requirement or small group, IDs **TC-GA-140 and up** for page and browser checks (D-706), **TC-API-…** (next free on every branch) for `copy-step` if the backend is EDITPLUS's, and **TC-IF-104-33, 34** for the corrected golden 11 and 12 (D-673; CONTEXT took 35); each with stage, setup, expected result, tolerance, and a plain-language **Given/When/Then scenario**; edge inputs; smoke rows (a SMOKE-EDITPLUS-… for FR-95's "live store, then copy" path on a throw-away database, D-781: as SMOKE-TRANSFER-001 on `mia_smoke`); validation criteria; no statistical checks unless a requirement is noisy.
   - Checks of the four viewer fixes change VIEW's protected checks where those encode the old behaviour (TD-91 to TD-94): name each changed check and the reason; the changes go into step 4's amendment.
   - Tests must not rely on `ctx.one` being non-editable (`demo.one` is the non-editable graph since CONTEXT's A-230; D-785).
2. **`specs/mia/goals/G-V4.EDITPLUS/test-requirements.md`** (TR-EDITPLUS-001 and up: exact values, the page on the IF-104 v3 mock, the real page in Firefox (viewport as VIEW's checks, 1280 × 800, unless the owner says otherwise), the throw-away stores, the live-store/copy path, each check can fail (planted defects per task, with the Node runner that REPLAY's T-01 adds to `tools/plant_defects.py`), protected material and the changed VIEW/EDIT checks). **This file is protected for agents** (`.claude/settings.json` denies `specs/mia/goals/*/test-requirements.md`): draft it in the scratchpad and hand the owner the copy command, as REPLAY's step 3 did (`7885ec9e`).
3. **The joint amendment for golden 11 and 12 (D-673)** drafted: the contract text of IF-104 v3, both v3 mocks and both suites, with the consumers VIEW, EDIT, CONTEXT, REPLAY named for their agreement (REPLAY's golden store does not use golden 11, D-710). Staged in step 4 under EDITPLUS's amendment number (A-270 and up).
4. **`Verified by:`** of every requirement filled with its check IDs (History note "Verified by filled in step 3"; Status unchanged).
5. **The TD-91 to TD-94 Trigger lines** (D-783): their new text ("met: the Plan of G-V4.EDIT (D-600 (2)); carried by G-V4.EDITPLUS (D-608), closes at its merge") prepared for step 4's amendment (`deferred.md` is protected).

## Checks
`trace_check.py` (goal folder and `specs/mia`), `req_graph.py` (no requirement without verification), `goal_check.py`; report only new findings.

## Then
Stop before the owner's review with: the checks per group with IDs, the test requirements, the review batches (one check at a time with its scenario beside its test requirements; the model links of step 2 last), and a questionnaire (recommended option first) for what the requirements leave open; grep the review logs of all branches first. Commit `docs: G-V4.EDITPLUS Plan step 3, test spec and test requirements drafted` naming paths, with the Co-Authored-By line. No Approved status, no box, no push.

**Mind in the review:** a header Status set to Approved in `test-spec.md` stands for the whole file (REPLAY's owner approved all checks that way, D-716): ask once before recording it as approval of all batches.

## Numbers
EDITPLUS: D-780 to D-809, A-270 to A-279, TD-130 to TD-139, REQ-GA and TC-GA from 140, TC-IF-104-33 and 34, TR-EDITPLUS-nnn.

## Start prompt
```
Continue Phase 2 (Plan) of G-V4.EDITPLUS with step 3 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus
(branch goal/v4.editplus). Read CLAUDE.md, /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-11-29-g-v4-editplus-step3.md,
specs/mia/goals/G-V4.EDITPLUS/ (goal, high-level spec, requirements) and the step-2 model commit; load dev-workflow and plan-phase.
Check that the requirements are approved and step 2 is committed; stop if not. Draft the test spec and the test requirements
(the latter in the scratchpad, protected), the D-673 joint amendment, and stop before the owner's review. Do not push.
```
