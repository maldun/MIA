# Handover: G-V4.CONTEXT Verify (2026-11-29)

For the session that verifies G-V4.CONTEXT after T-07. It must be a **fresh, independent** session that never saw the implementation chats (verify-phase). Read `CLAUDE.md`; use this file only as a pointer: the evidence comes from the plan package and your own runs. Written ahead, before T-04 to T-07 and A-230: check every fact here against the repository.

## Precondition (stop if not met)
Implement recorded done in `specs/mia/goals/G-V4.CONTEXT/goal.md` (Phases table) and T-01 to T-07 logged in `implementation-log.md`.

## What to read
- Plan package in `specs/mia/goals/G-V4.CONTEXT/`: `goal.md`, `high-level-spec.md`, `requirements.md` (REQ-GTB-061 to 072, REQ-WFM-169 to 171, REQ-API-067, 068, REQ-GA-046 to 055; changed REQ-GTB-035, REQ-WFM-156), `test-spec.md` (37 checks and SMOKE-CONTEXT-001, plus what A-230 added), `test-requirements.md` (TR-CONTEXT-001 to 010), `plan.md`, `implementation-log.md`.
- Contracts: IF-301 v6 (`contracts/IF-301-graph-tables.md`, A-225); IF-104 v3 with CONTEXT's part (A-226 inside EDIT's A-210; A-213's `change_header` interpretation; A-230's changes).
- Decisions D-630 to D-656 in `specs/mia/review-log.md` (CONTEXT's block D-630 to D-659), especially D-651 (read-backs red until T-03), D-652 (stricter field language, A-228), D-653 (RUN's module boundary, A-229), D-654, D-655 (EDIT's 12 checks red until A-230), D-656 (TD-120's target built in CONTEXT).

## What to check (verify-phase)
1. **Protected material** against the tag `plan-baseline-context`: changed only by the approved amendments **A-227, A-228, A-229, A-230** (and A-225's install, which the tag follows), each installed file byte-identical to its draft under `specs/mia/amendments/A-xxx/`; TR-CONTEXT-008's list of changed files. Against `goal/v4`: EDIT's files changed only by A-230 (its fixture `ctx.one`, the IF-104 v3 suite, TC-IF-104-30, TC-API-075; D-655). No frozen requirement changed (`goal_check.py --parent-ref goal/v4`).
2. **Every check as its test requirement demands** (venv `/home/maldun/prog/Python/venvs/mia312/bin/python`, node 22, Firefox headless): unit suite alone; CONTEXT's acceptance scripts; IF-301 v1 to v6 and IF-104 v1 to v3 contract suites on files, mock and PostgreSQL (nothing skipped); EDIT's and VIEW's page and browser checks; TC-GTB-062 (0 differences on all generated steps, TR-CONTEXT-003); `bash tools/regress.sh`. Known reds, not CONTEXT's: `tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py`.
3. **Planted defects:** re-run TR-CONTEXT-007 (`tools/plant_defects.py specs/mia/goals/G-V4.CONTEXT/tr-context-007-defects.json`: ten runs, none NOT CAUGHT) and TR-CONTEXT-009 (TC-GA-050 fails on a page that sets `innerHTML` from one field); add one defect of your own per task where cheap (e.g. route 8 without the record check: TD-120's check must fail).
4. **Verification matrix** requirement by requirement, and the code against the SysML model (`contextEditing` and the graph parts) and against the spec **in both directions** (behaviour only in the code is a finding).
5. **The implementer's open questions** (in the log): T-01 Q-1 (the field language stricter than the v6 mock, D-652/A-228); T-02 (the reading of TR-CONTEXT-007 for `budget` and `source_note`); T-03 (REQ-WFM-171's check reachable only directly, and through route 8 since D-656); whatever T-04 to T-07 logged.
6. **TD-120** (EDIT's deferral): its target is met by T-04 (D-656); the record is closed at CONTEXT's merge (the owner edits the protected `deferred.md`, or A-230 staged it).
7. **SMOKE-CONTEXT-001** belongs to Deploy on the target; on the branch it ran on a copy only (T-07's log): check the record, do not run it on the live volume.

## Output
`specs/mia/goals/G-V4.CONTEXT/verification-report.md` with the proposal, the matrix, the runs with counts, the defect runs, findings numbered V-1 and up with severity and file:line, checks that did not run as required, open questions for the owner (decision numbers from the next free one, CONTEXT stays below D-660), and an empty sign-off box `[ ]`. Commit only the report (and the Verify row of `goal.md` "in review"). No fixes, no push, no model runs.

## Start prompt
```
Verify G-V4.CONTEXT in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context (branch goal/v4.context)
as a fresh, independent reviewer. Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-context-verify.md, then the
plan package in specs/mia/goals/G-V4.CONTEXT/ and the amendments A-225 to A-230. Load dev-workflow and verify-phase.
Check that Implement is recorded done; stop if not. Draft verification-report.md with an empty sign-off box.
No model runs. Do not push.
```
