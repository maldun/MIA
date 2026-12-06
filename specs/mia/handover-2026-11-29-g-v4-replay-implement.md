# Handover: G-V4.REPLAY Implement (2026-11-29, written ahead)

For the first Implement session of G-V4.REPLAY. Branch `goal/v4.replay`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`. Supervised; one task per session. **Written while Plan step 4 (the red tests, A-250) is still running and before step 5 (`plan.md`)**: the task list below is a proposal for step 5, not the plan. Check every fact against the repository.

## Preconditions (stop if one fails)
1. **A-250 installed** by the owner (`tools/apply_amendment_a250.sh --do`, commit "plan: A-250 installed (owner)"): REPLAY's red tests are in the protected folders and red for the right reason.
2. **Step 5 done:** `specs/mia/goals/G-V4.REPLAY/plan.md` with the tasks, the deployment section (M51: the living MVP on 8686/8687 follows `goal/v4`; REPLAY shows there only after its merge) and the State at the red commit; **the plan gate ticked by the owner**; the tag `plan-baseline-replay` set on the red commit.
3. `goal/v4` (with EDIT) is merged into this branch (step 4 did it); D-693: Implement after EDIT's merge, beside EDITPLUS.

## What REPLAY builds (approved: D-690 to D-717)
- Three page modules in N-5 (`graph_app/`), rewritten test-first from prototype round 02 (`prototype/g-v4` at `4e9b9777`: `graph_app_v2/change-log.js`, `replay.js`, `compare.js`; behaviour only, not code): the **change list** (REQ-GA-091 to 096), **playback** with span and jumps and the boundary check (REQ-GA-097 to 112), the **comparison** (REQ-GA-113 to 117); the layout in the replay part of the history row with the `data-later=REPLAY` line kept (REQ-GA-118 to 124, D-695, D-698); nothing alters the record (REQ-GA-125 to 127); no backend part, no interface change (D-691).
- Checks: TC-GA-076 to TC-GA-111 (page, browser, contract), TC-GA-033 unchanged, SMOKE-REPLAY-001 at Deploy (D-712), the seeded measure (20 graphs, seeds 1 to 20, minimum counts, D-699, D-713), the contract check against `apply_change` and `derive` (D-710), REPLAY's own fault wrapper (D-714).

## Proposed task cut (for step 5; the plan decides)
| Task | Requirements | Checks | Depends on |
|---|---|---|---|
| T-01 The change list | REQ-GA-091 to 096 | TC-GA-076 to 079 | A-250 |
| T-02 Playback step by step | REQ-GA-097 to 102 | TC-GA-080 to 084 | T-01 |
| T-03 Span, jumps and the boundary check | REQ-GA-103 to 112 | TC-GA-085 to 092 | T-02 |
| T-04 The comparison | REQ-GA-113 to 117 | TC-GA-093 to 096 | T-02 |
| T-05 Layout, keyboard, read only | REQ-GA-118 to 127 | TC-GA-097 to 104, TC-GA-033 | T-03, T-04 |
| T-06 Contract check, seeded measure, move | REQ-GA-128 to 131 | TC-GA-105 to 108 | T-03, T-04 |
| T-07 AC-1 to AC-3 in Firefox, the smoke check | REQ-GA-132 to 134 | TC-GA-109 to 111, SMOKE-REPLAY-001 (written, run at Deploy) | T-05, T-06 |
Seven tasks, within the split rule (at most 8 per leaf).

## Rules for every task
- Test-first, small steps; the task's protected checks turn green; EDIT's and VIEW's page and browser checks, the IF-104 suites and the node suite stay green; the unit suite before each commit (venv `/home/maldun/prog/Python/venvs/mia312/bin/python`, node 22.22.0, Firefox headless). One commit per task with `Task:` and `Requirements:` lines; log in `implementation-log.md`.
- Untrusted text: entries, reasons and step fields as text only (TC-GA-079, REQ-GA-096).
- Shared page modules with CONTEXT (`goal/v4.context`, T-05/T-06 edit `edit-model.js`, `editor.js`, `drawing.js`) and later EDITPLUS: keep changes to `app.js`, `viewer.js`, `drawing.js` small; whichever merges second resolves.
- No model step; the shared Ollama is not needed.
- Numbers: REPLAY's decisions end at D-719 (ask the owner for a new block before you need it); amendments A-251 to A-259; REQ-GA up to 139 and TC-GA up to 139 (D-706).

## Start prompt (after the preconditions)
```
Implement G-V4.REPLAY T-01 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-replay-implement.md, specs/mia/goals/G-V4.REPLAY/plan.md (T-01),
specs/mia/amendments/A-250-note.md and the test spec rows of T-01; load dev-workflow and implement-phase.
Check first that A-250 is installed, the plan gate is ticked and T-01's checks are red; stop if not. Do not push.
```
