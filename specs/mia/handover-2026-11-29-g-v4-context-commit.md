# Handover: G-V4.CONTEXT Commit (2026-11-29, written ahead)

For the session that runs CONTEXT's Commit after its Verify. Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`. G-V4.CONTEXT is a subgoal: Commit merges it into `goal/v4`, no version, no tag. Model: EDIT's Commit (`9207abb6` merge of `goal/v4`, `5a3b0b0c` node files, `923c6617` staged protected files with `tools/apply_merge_g_v4_edit.sh`, `2b701909` merge request, the owner's merge `25bf33b6`). Written while T-07 is still running: check every fact against the repository.

## Before Commit starts (the owner)
1. Verify done (`handover-2026-11-29-g-v4-context-verify.md`): `specs/mia/goals/G-V4.CONTEXT/verification-report.md` signed by the owner; its questions answered (decisions from CONTEXT's block D-855 to D-869, next free after T-07's).
2. Pushed: `git push -4 origin goal/v4.context`.

## Commit steps (the Commit session; load dev-workflow and commit-phase)
1. **Update the branch with its target.** `git status` clean, then `git merge goal/v4` (on 2026-11-29 `goal/v4` was 50 commits ahead: TINY's merge with code, the living MVP, docs; `git merge-tree` showed no conflict then: preview again). Expected now or later: the generated block of `specs/mia/architecture.sysml` (regenerate), appended rows of `specs/mia/review-log.md` (keep both), and, if REPLAY or EDITPLUS are merged first, the shared page modules (`viewer.js`, `drawing.js`, `app.js`, `api.js`, `edit-model.js`, `editor.js`) and the IF-104 v3 suites (CONTEXT's TC-IF-104-35 beside EDITPLUS's 33, 34): keep both sides' behaviour, run their checks; whichever goal merges second resolves (D-693, D-785). A conflict in a protected file: leave the merge open, stop, hand the owner the exact command.
2. **Re-run the automated checks on the merged branch** (venv `/home/maldun/prog/Python/venvs/mia312/bin/python`, node 22.22.0, Firefox headless): unit suite alone; CONTEXT's acceptance scripts and page/browser checks (TC-GTB-055 to 069, TC-WFM-174, 189 to 191, TC-API-069, 070, TC-GA-042 to 051); IF-301 v1 to v6 and IF-104 v1 to v3 (golden 9, 16, 17); EDIT's, VIEW's (and REPLAY's or EDITPLUS's if merged) page and browser checks; node suite; `bash tools/regress.sh --out <scratch> --base goal/v4` when no other `regress.sh` runs. Known reds, not CONTEXT's: `tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py`.
3. **Move the requirements into the node files** (plan.md "At the merge"): REQ-GTB-061 to 072 into N-3.2; REQ-WFM-169 to 171 into N-2.3; REQ-API-067, 068 into N-2.1; REQ-GA-046 to 055 into N-5 (with the approved changes of 047, 053, 054, D-657 to D-659); replace the text of REQ-GTB-035 and the criterion of REQ-WFM-156; **VIEW's REQ-GA-028** in N-5 replaced by its approved narrowing (D-657, Q-2); checks, scenarios and SMOKE-CONTEXT-001 into the node test specs; regenerate the model block (`python3 -I tools/gen_node_requirements_model.py .`), `bash tools/check_sysml.sh`, `python3 -I tools/check_sysml_model.py .`; `trace_check.py`: no error about CONTEXT's IDs left. The model: add `GraphModel.record_refusal` if Verify asked for it (T-04's finding 1).
4. **Stage the protected merge files** like EDIT: TR-CONTEXT-001 to 010 into `specs/mia/test-requirements.md` under `specs/mia/amendments/merge-g-v4-context/` (a path the deny rule also blocks is staged flat with its target named, as A-250 did), and **TD-120's record** in `specs/mia/deferred.md` set to done with its checks (TC-IF-104-35, TC-API-070, TC-GA-043; D-656), with `tools/apply_merge_g_v4_context.sh` (look by default, `--do` installs); simulate on a copy and report the traceability count before and after. The owner installs.
5. **Records:** A-225 (IF-301 v6) and A-230's IF-104 v3 changes marked applied in `specs/mia/goals/G-V4/goal.md` (Joint amendments; A-226 is part of EDIT's A-210, already applied); CONTEXT's `goal.md`: Verify done, Commit in progress.
6. **History:** one commit per task (T-01 to T-07) plus plan and docs commits and the merges of `goal/v4`; squash nothing unless the owner asks.
7. **Merge request:** `specs/mia/goals/G-V4.CONTEXT/merge-request.md` like EDIT's: what CONTEXT delivers, requirements and checks, amendments (A-225, A-227 to A-230), decisions (D-630 to D-659, D-855 onward), TD-120 closed, the checks after the update, the known reds, everything the owner edits by hand (approval records, History lines: `requirement-approve-drafts` writes them for Draft items only), notes for the other lines (BUILDER: FR-104 uses the header's `budget`; EDITPLUS: `demo.one`, route 8's record check; REPLAY: shared page modules). No eval subset: CONTEXT changes no prompt, skill, pipeline or model pin.
8. **The owner merges** on `goal/v4` (`git merge --no-ff goal/v4.context` in the `goal/v4` worktree, `git status` clean there first). **Before the merge:** ask the running sessions (`ListAgents`): no `/review` or smoke check may run on the living MVP, because the post-merge hook refreshes it (new data copy, one full-model call at its start) and commits `current-state.md` on `goal/v4` by itself. Then push. After the merge a session records Commit done in CONTEXT's `goal.md` (merge commit) and Deploy: SMOKE-CONTEXT-001 on the live store at the next G-V4 build (D-639 F2, F4; the release's preflight), or recorded otherwise.

## After the merge
- The living MVP shows CONTEXT (context graphs editable, the look per category, both legends) after the hook's refresh: the owner's look at Q-7 to Q-9 of T-06 (D-858) in real use.
- BUILDER's Implement may start once CONTEXT is in `goal/v4` (FR-104).

## Numbers
CONTEXT: D-855 to D-869 (next free after T-07 and Verify); amendments: ask the owner for a number if one is needed (A-230 was CONTEXT's last). TD: none of CONTEXT's own; TD-120 (EDIT's) closes here.

## Start prompt
```
Run G-V4.CONTEXT's Commit phase in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context (branch goal/v4.context).
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-context-commit.md, specs/mia/goals/G-V4.CONTEXT/verification-report.md
and plan.md ("At the merge"); load dev-workflow and commit-phase. Check first that the verification report is signed;
stop if not. Do not push, do not merge into goal/v4, do not touch the living MVP.
```
