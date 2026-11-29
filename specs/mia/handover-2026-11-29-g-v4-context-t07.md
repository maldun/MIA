# Handover: G-V4.CONTEXT T-07, AC-1 end to end and the smoke check (2026-11-29)

For the session after T-06; the last task of CONTEXT. Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`. Supervised. Written ahead, while A-230 (Plan step 4 part 2) is still being drafted: check the preconditions against the repository.

## Preconditions (stop if one fails)
1. A-230 installed: TC-GA-051 (Firefox) and `tests/smoke/smoke_context.py` (SMOKE-CONTEXT-001) exist; TC-GA-051 is red for the right reason.
2. T-04 to T-06 done (`implementation-log.md`): the API's context entries and TD-120's record check in route 8 (D-656), editing in the page, the look per category and content as text.

## T-07 (plan.md)
- **Implements** REQ-GA-055 (and HR-007): the owner's AC-1 walk on `ctx.lookup` in Firefox (as in `specs/mia/goals/G-V4/prototype/rounds/06/validation.md`: add a `claim`, see the rules, fill it and its source note, connect it by `about`, keep, restore version 1) ends with versions 2 and 3; for **one graph per context rule** the rule report while editing, the refused keep and the refused restore name the same rules (0 differences).
- **Tests to turn green:** TC-GA-051 (the real page in Firefox on a throw-away store with `ctx.lookup` and `ctx.other`); all of CONTEXT's checks (TC-GTB-055 to 069, TC-WFM-174, 189 to 191, TC-API-069, 070, TC-GA-042 to 050, the IF-301 v6 suite), EDIT's (incl. the 12 of D-655) and VIEW's checks stay green.
- **Touches:** nothing of the product unless TC-GA-051 finds a difference; then the finding gets a failing test first (CLAUDE.md), and a fix outside the page or route modules of T-04 to T-06 is a stop-and-report.
- **SMOKE-CONTEXT-001, run once on the branch, on a copy of a store only** (TR-CONTEXT-010: read only, every stored graph through the Storage layer, lists each graph with what it breaks: no categories, a step without a source note, a `transform`/`master` step with an empty `toolbox_id`). Two runs:
  1. on a **test store that breaks it** (one graph per broken case): it lists exactly those;
  2. on a **clean copy**: it reports nothing.
  A copy of the owner's data exists already: the living MVP's volume (`podman volume ls | grep mia-live-data`, the newest; it is a copy of the live store, D-750, D-754). Run the smoke check against it **read only** (mount `:ro`), or make a fresh copy with `graph_store_transfer.move_store` into a scratch folder. Never run it against the live volume `mia_mia-data` on the branch: that is the Deploy phase's run (on the target, before the release). A finding on the owner's real data (a stored context graph the rules refuse) is reported to the owner, not fixed here.
- **Done when:** TC-GA-051 green; both smoke runs as above, logged; the whole regression set `bash tools/regress.sh --out <scratch> --base goal/v4` with only the known reds (`tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py`); `implementation-log.md` complete (every task, findings with their tests, open questions for Verify); Implement recorded done in `goal.md`'s Phases table.

## After T-07: Verify
A fresh, independent session runs Verify (verify-phase): the protected material against `plan-baseline-context` with the approved amendments (A-225, A-227, A-228, A-229, A-230; TR-CONTEXT-008), all checks as their test requirements demand, the TR-CONTEXT-007 planted-defect runs, the verification matrix, the code against the SysML model and the spec both ways, the open questions of the log (T-01 Q-1 on the field language, T-03's REQ-WFM-171 path, T-02's TR-CONTEXT-007 reading). Then Commit: requirements into the node files (plan.md "At the merge"), TD-120 closed, the owner merges into `goal/v4`, and the post-merge hook refreshes the living MVP with CONTEXT in it.

## Notes
- Firefox checks headless through Playwright, as EDIT's browser checks do. No model step; the shared Ollama is not needed.
- Another session may run `tools/regress.sh` in the MIGRATION worktree: run the regression set when it is not running (`ps -ef | grep regress.sh`), or re-run a PostgreSQL clash alone once.
- Numbers: next decision as left by T-06 (CONTEXT stays below D-660).

## Start prompt
```
Implement G-V4.CONTEXT T-07 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-context-t07.md, specs/mia/goals/G-V4.CONTEXT/plan.md (T-07),
test-requirements.md (TR-CONTEXT-006, 010) and implementation-log.md; load dev-workflow and implement-phase.
Check first that A-230 is installed and T-04 to T-06 are done; stop if not. Never run the smoke check on the
live volume. Do not push.
```
