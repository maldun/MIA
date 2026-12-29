# Handover 2026-11-29: G-V4.REPLAY, Plan steps 1a to 3 (after the owner's answers to step 0)

Follows `handover-2026-11-29-g-v4-replay-plan-step0.md` (its questions are answered; read it for the sources). Branch `goal/v4.replay`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`. Supervised; the owner reviews each step at its gate.

## The owner's answers (`specs/mia/review-log.md`, `e4a30d6e`)
- **D-690 (Q-0):** goal and scope approved as drafted (`goal.md` at `57dd3c76`); the owner ticks the step-0 gate in `goal.md`, never the agent.
- **D-691 (Q-1):** playback and comparison are computed **in the page**, from routes 4 and 7 as they are, **no interface change** (no IF-104 v4, A-250 stays unused); the page checks the end of every playback against the kept version and says so if they differ; one contract check shows that the page's playback and difference agree with the backend's (`apply_change`, `derive`) on the golden store.
- **D-692 (Q-2):** **any span** from an earlier version to a later one, the records in between chained, each version boundary marked; a version kept before the record existed, or a restore, inside the span is shown as a named jump. Adjust OC-1 and OC-4 of `goal.md` to this wording (the owner approves the change).
- **D-693 (Q-3):** Implement after EDIT's merge into `goal/v4`, beside EDITPLUS; whichever merges second first merges `goal/v4` into its branch. **Steps 1a to 3 now**; step 4 (red tests) needs EDIT's page and its v3 JS mock on `goal/v4`.
- **D-694 (Q-4):** no prototype round; round 02 (CP11, CP12, `prototype/g-v4` at `4e9b9777`; reuse map R4, R6) is the reference; the layout follows the owner's sketch (D-425) and VIEW's history row.
- **D-695 (Q-5):** the `[data-later=REPLAY]` line stays beside the replay controls, as D-677 for EDIT; REQ-GA-013 and the protected TC-GA-033 do not change.

## State of the neighbours (2026-11-29)
- EDIT: verified and signed; its Commit (merge of `goal/v4`, node files) runs; then the owner merges it into `goal/v4`. Until then read EDIT's requirements and IF-104 v3 with `git show goal/v4.edit:<path>` (A-213 added REQ-GA-090, changed REQ-GA-017 and the `change_header` interpretation; D-685 adds "Not checked yet." and the hooks `showEditState`, `[data-rules-unchecked]` at the merge).
- `goal/v4` is 12 commits ahead of this branch (RUN docs, FB-10, the living MVP plan of G-V4, D-750, D-751); merge it in at the start (docs only, no conflict expected; check with `git merge-tree --write-tree --name-only HEAD goal/v4`).
- The living MVP (G-V4 T-LIVE-01, D-750) will show `goal/v4` on http://127.0.0.1:8686 once merged; useful to look at VIEW's history row before writing the page requirements (read only).

## What to do now, step by step, each ending at the owner's gate
1. **Step 1a, `specs/mia/goals/G-V4.REPLAY/high-level-spec.md`:** parts (the page modules for the change list, playback, comparison; the contract check against `apply_change` and `derive`; no backend part, D-691), technology (as VIEW's and EDIT's page: plain ES modules, vendored vis-network), dependencies (none new), hard bounds only where the TLS needs one (NFR-20: every version explained without a gap), the split check (stay one goal, as the step-0 draft says). Run `python ~/.claude/skills/dev-workflow/scripts/spec_check.py --spec-dir specs/mia/goals/G-V4.REPLAY`. **Stop** for the owner's review of the high-level spec (questionnaire for anything open).
2. **Step 1b, `requirements.md`:** atomic EARS requirements grouped (change list, playback, span and jumps (D-692), comparison, the end check, the contract check, the `data-later` line (D-695)), each with a Parent in REPLAY's TLS or HR items, an acceptance criterion and Status Draft; lint with `plan-phase/scripts/req_lint.py`; review **group by group in batches of 5 to 7** with `req_review.py`, the owner deciding each batch.
3. **Step 2:** refine `specs/mia/architecture.sysml` for REPLAY's parts (`bash tools/check_sysml.sh`, `python3 -I tools/check_sysml_model.py .`); the generated requirement block after the approval (`python3 -I tools/gen_node_requirements_model.py .`).
4. **Step 3:** `test-spec.md` with scenarios (Given/When/Then) and `test-requirements.md` (TR-REPLAY-…; page checks on the IF-104 v3 mock, browser checks in Firefox, the contract check on the golden store), reviewed by group.
5. **Step 5 draft** (`plan.md`) may follow; **step 4** (red tests) waits for EDIT's merge (D-693).

## Rules
- Decisions as a questionnaire, recommended option first, then the steps per answer; grep `specs/mia/review-log.md` (all branches with `git grep`) before asking. REPLAY's numbers: D-696 to D-719 (D-690 to D-695 used), A-250 to A-259 (A-250 not needed now, D-691), TD numbers: none reserved; ask before taking one (EDIT has TD-120 to 129, MIGRATION TD-100 and up).
- The owner signs and ticks; no Approved status set by the agent; no protected material; no push.
- No model step in REPLAY: `agent-app` is not needed.

## Start prompt
```
Continue Phase 2 (Plan) of G-V4.REPLAY in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay (branch goal/v4.replay).
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-replay-plan-step1a.md, specs/mia/goals/G-V4.REPLAY/goal.md and top-level-spec.md,
and D-690 to D-695 in specs/mia/review-log.md. Load dev-workflow and plan-phase. Merge goal/v4 in first (docs only), then do step 1a
and stop at its gate with a questionnaire. Next free decision D-696. Do not push.
```
