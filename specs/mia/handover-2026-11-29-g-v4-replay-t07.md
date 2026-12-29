# Handover: G-V4.REPLAY T-07, AC-1 to AC-3 end to end, the smoke check once, packaging (2026-11-29, written ahead)

For the session after REPLAY's T-05 and T-06; REPLAY's last task. Branch `goal/v4.replay`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`. Supervised. Written while T-03 is still running: check the state in `specs/mia/goals/G-V4.REPLAY/implementation-log.md`.

## Preconditions (stop if one fails)
1. T-01 to T-06 done; the contract check (T-06) at zero differences on the golden store and the 20 seeded graphs.
2. TC-GA-109 to 111 (Firefox) run first and logged: which pass already (TC-GA-079 and 097 passed early since T-01; 109 to 111 may too once T-05 is done). Any check of this group that passes before T-07 changes anything is shown able to fail (D-719).

## T-07 (plan.md)
- **Implements** REQ-GA-132 to REQ-GA-134 (group AC): the owner's three acceptance walks in Firefox (1280 × 800, D-711): **AC-1** three changes with reasons kept in the editor and played back to the kept version; **AC-2** two versions compared; **AC-3** no way to alter or delete a change.
- **Tests to turn green:** TC-GA-109, 110, 111 (`tests/acceptance/test_graph_replay_browser.py`); **SMOKE-REPLAY-001** run **once** against a throw-away local server with sequence B, read only, its number logged (a measured number for ASM-REPLAY-3, no bound; the measure that counts is at Deploy on the live store, D-712).
- **Touches:** nothing of the product unless an end-to-end check finds a difference; then the finding gets a failing test first (CLAUDE.md), and a fix outside REPLAY's page modules is a stop-and-report. Packaging: `deploy/Containerfile` copies the whole tree (`COPY . MIA/`), so the release image holds `playback.js`, `comparison.js`, `replay.js`, `change-list.js` without a change: check by listing `graph_app/` in `deploy/build.sh`'s context or a built image (no push, no `deploy/deploy-current.sh` run: that refreshes the living MVP).
- **Must not touch:** protected material (incl. `tests/smoke/smoke_replay.py`); the backend.
- **Done when:** TC-GA-109 to 111 green; all of REPLAY's checks (TC-GA-076 to 111), VIEW's (TC-GA-033 incl.) and EDIT's page and browser checks, the node suite and the IF-104 v1 to v3 suites green; **TR-REPLAY-013:** `defects/T-07.json` with "a delete control on an entry" → TC-GA-111 caught, run with the baseline and logged; the `@Implementation` status of `changeList`, `playback`, `comparison` in `specs/mia/architecture.sysml` set (`bash tools/check_sysml.sh`, `python3 -I tools/check_sysml_model.py .`); `bash tools/regress.sh --out <scratch dir> --base goal/v4` with only the known reds (`tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py`), run when no other `regress.sh` runs; `implementation-log.md` complete with every open question for Verify (T-01's unspecified wording; T-02's interim colours closed by T-04; D-841; the early greens and their defect runs; `plant_defects.py`'s Node runner and baseline as tool changes of this goal); Implement recorded done in `goal.md`'s Phases table.

## Optional for the owner
After T-07 the owner may walk AC-1 to AC-3 on a local server started from this worktree (read only, a throw-away store with sequence B). The living MVP shows REPLAY only after REPLAY's merge into `goal/v4`.

## After T-07
Verify by a fresh, independent session (verify-phase): protected material against `plan-baseline-replay` with A-250 (TR-REPLAY-014), every check as its test requirements demand (TR-REPLAY-001 to 014), the contract check's zero differences and counts, the planted-defect runs per task, the verification matrix, code against the model and the spec both ways, the page interface (D-718). Then Commit: requirements and checks into N-5's node files (plan.md "At the merge"), TR-REPLAY into `specs/mia/test-requirements.md` by an owner-run script; the merge into `goal/v4` (with CONTEXT's and EDITPLUS's shared page modules: whichever merges second resolves, D-693; ask running sessions before the merge: the hook refreshes the living MVP).

## Notes
- Other sessions use podman and may run `regress.sh`; on a clash or a cache error re-run alone once and log it. No model step. Do not merge into `goal/v4`.
- **Numbers:** REPLAY's block D-840 to D-854; record none yourself, questions to the owner.

## Start prompt
```
Implement G-V4.REPLAY T-07 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-replay-t07.md, specs/mia/goals/G-V4.REPLAY/plan.md (T-07),
test-requirements.md (TR-REPLAY-010, 012, 013), the test-spec rows and scenarios of TC-GA-109 to 111 and SMOKE-REPLAY-001,
and implementation-log.md; load dev-workflow and implement-phase. Check first that T-01 to T-06 are done; stop if not.
Never run deploy-current.sh or touch the living MVP. Take no decision number. Do not push.
```
