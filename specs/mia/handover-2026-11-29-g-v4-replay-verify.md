# Handover: G-V4.REPLAY Verify (2026-11-29, written ahead)

For the session that verifies G-V4.REPLAY after T-07. It must be a **fresh, independent** session that never saw the implementation chats (verify-phase). Read `CLAUDE.md`; use this file only as a pointer: the evidence comes from the plan package and your own runs. Written while T-03 is still running: check every fact against the repository.

## Precondition (stop if not met)
Implement recorded done in `specs/mia/goals/G-V4.REPLAY/goal.md` (Phases table); T-01 to T-07 logged in `implementation-log.md`.

## What to read
- Plan package in `specs/mia/goals/G-V4.REPLAY/`: `goal.md`, `high-level-spec.md` (HR-001 to HR-012), `requirements.md` (REQ-GA-091 to 134), `test-spec.md` (TC-GA-076 to 111, TC-GA-033 unchanged, SMOKE-REPLAY-001, VAL-REPLAY-01), `test-requirements.md` (TR-REPLAY-001 to 014; TR-REPLAY-013 changed by D-718), `page-interface-note.md` (approved by D-718), `plan.md`, `implementation-log.md`, the defect files `defects/T-01.json` to `T-07.json`.
- Amendment A-250 (`specs/mia/amendments/A-250-note.md`), the tag `plan-baseline-replay`.
- Decisions D-690 to D-719 and D-840 onward in `specs/mia/review-log.md`, especially D-691 (no backend part, no interface change), D-696, D-697, D-699 and D-713 (20 seeds, minimum counts), D-710 (golden store), D-714 (REPLAY's own fault wrapper), D-718, D-719 (the planted-defect baseline; checks that passed early shown to fail), D-841.

## What to check (verify-phase)
1. **Protected material** against `plan-baseline-replay`: changed only by approved amendments after A-250 (none expected); TR-REPLAY-014's list. Against `goal/v4`: no file of VIEW's, EDIT's or the backend's checks changed. No frozen requirement changed (`goal_check.py --parent-ref goal/v4`).
2. **Every check as its test requirements demand** (venv `/home/maldun/prog/Python/venvs/mia312/bin/python`, node 22.22.0, Firefox headless 1280 × 800): REPLAY's page checks (`tests/acceptance/graph_replay_page.test.mjs`), browser checks (`test_graph_replay_browser.py`), the contract check (`test_replay_contract.py`: zero differences to `apply_change` and `derive` on the golden store and the 20 seeded graphs, the generator's counts at least the minimums, seed 1 run twice), the move (`test_replay_move.py`, postgres:16 local, never pulled); VIEW's and EDIT's page and browser checks; the IF-104 v1 to v3 suites; the node suite; the unit suite alone; `bash tools/regress.sh`. Known reds, not REPLAY's: `tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py`.
3. **Planted defects:** re-run every task's defect file with `tools/plant_defects.py` (with its baseline, D-719) and confirm each defect caught; add one defect of your own per group where cheap. Check that `plant_defects.py`'s Node runner and baseline (tool changes of this goal, T-01, T-02) have their unit tests (`tests/test_plant_defects.py`) and do not hide a failure (a defect that only fails a check already red at baseline must not count as caught).
4. **Verification matrix** requirement by requirement; the code against the SysML model (`changeList`, `playback`, `comparison` in N-5; the behaviours `ReplayPartStates`, `PlaybackStep`) and against the spec **in both directions** (behaviour only in the code is a finding: e.g. the interim "span ends at the first misfit" of T-02 must be gone after T-03).
5. **Read only and trust:** no control alters an entry, the replay part sends only GET requests, entries and reasons are text only (TC-GA-079 with the hostile text).
6. **Shared page modules:** what REPLAY changed in `viewer.js`, `drawing.js`, `app.js`, `api.js`, `history.js` and how it will meet CONTEXT's (`goal/v4.context`: legend, look) and EDITPLUS's (Save arrangement, read-only notice) changes at the merges: list the overlaps for the Commit phase (whoever merges second resolves, D-693).
7. **The implementer's open questions** in the log (unspecified wording, the early greens, D-841, the mark colours of T-04 against CONTEXT's category colours).
8. **SMOKE-REPLAY-001** belongs to Deploy on the live store (D-712); on the branch it ran once on a local server: check the record, do not run it on the live store or the living MVP.

## Output
`specs/mia/goals/G-V4.REPLAY/verification-report.md` with the proposal, the matrix, the runs with counts, the defect runs, findings numbered V-1 and up with severity and file:line, checks that did not run as required, open questions for the owner (decision numbers from REPLAY's block D-840 to D-854, next free as the log says), and an empty sign-off box `[ ]`. Commit only the report (and the Verify row of `goal.md` "in review"). No fixes, no push, no model runs, no merge into `goal/v4`, nothing on the living MVP.

## Start prompt
```
Verify G-V4.REPLAY in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay (branch goal/v4.replay)
as a fresh, independent reviewer. Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-replay-verify.md, then the
plan package in specs/mia/goals/G-V4.REPLAY/ and A-250. Load dev-workflow and verify-phase. Check that Implement is
recorded done; stop if not. Draft verification-report.md with an empty sign-off box. No model runs. Do not push.
```
