# Handover: G-V4.EDIT Commit (2026-11-29)

Follows `handover-2026-11-29-g-v4-edit-t08.md`. Branch `goal/v4.edit`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit`. G-V4.EDIT is a subgoal: Commit merges it into `goal/v4`, no version, no tag. Model to follow: RUN's Commit on `goal/v4` (`15b28210` merge of `goal/v4`, `2b9141a4` node files, `11a423e9` staged protected files with `tools/apply_merge_g_v4_run.sh`, `f2a2f16b` merge request, `1392e5ff` the owner's merge).

## State
- Implement: T-01 to T-08 done (`c3c676ba` .. `f3e022ec`, T-08 `029ac34e`).
- Verify: `specs/mia/goals/G-V4.EDIT/verification-report.md` (first verification `0f1e202e`, V-1 to V-9); owner's decisions D-680 to D-684. A-213 installed by the owner (`20974169`).
- Re-verify of T-08 and A-213: `c86523ba`, proposal "verified with accepted deviations"; V-3, V-5 (status bar), V-9 closed; V-1, V-2 deferred as TD-120 (signed off `e98798a5`); new V-10, V-11 (Low), V-12 (Info), decided by D-685. A-213 approved by the owner (`6cab4776`).

## Before Commit starts (the owner)
1. Done: A-213 approved (`6cab4776`), TD-120 signed off (`e98798a5`), the re-verify's questions answered (D-685).
2. Sign the verification report: both boxes, `- [ ] Verified by the owner. Date:` (line 20) and `- [ ] Re-verify accepted by the owner. Date:` (line 208) of `specs/mia/goals/G-V4.EDIT/verification-report.md`.
3. Push: `git push -4 origin goal/v4.edit`.

## Commit steps (the Commit session; load dev-workflow and commit-phase)
1. **Update the branch with its target.** `git status` clean, then `git merge goal/v4` (80 commits behind on 2026-11-29: RUN's merge, MIGRATION/TRANSFER docs). The preview (`git merge-tree`) shows two conflicts:
   - `specs/mia/architecture.sysml`, two doc blocks (about lines 521 and 780 of the merged file): both sides add text; keep both. The generated requirement block at the end is regenerated anyway (`python3 -I tools/gen_node_requirements_model.py .`), then `bash tools/check_sysml.sh` and `python3 -I tools/check_sysml_model.py .`.
   - `specs/mia/deferred.md` (protected): `goal/v4` added TD-96 to TD-99, this branch TD-120. Resolution: `goal/v4`'s file with TD-120 appended. The agent may not write it; the owner runs, during the open merge:
     ```
     cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit
     { git show goal/v4:specs/mia/deferred.md; echo; git show HEAD:specs/mia/deferred.md | sed -n '/^## TD-120/,$p'; } > specs/mia/deferred.md
     git add specs/mia/deferred.md
     ```
     (Check: `grep '^## TD' specs/mia/deferred.md | tail -5` ends TD-96, 97, 98, 99, 120.) The session then finishes the merge commit.
   - `graph_model.py` merges cleanly here (EDIT's unknown-kind read). CONTEXT's T-03 is not in `goal/v4` yet; that conflict comes at CONTEXT's merge.
2. **Re-run the automated checks on the merged branch** (venv `/home/maldun/prog/Python/venvs/mia312/bin/python`): unit suite alone (`-m unittest discover -s tests`); node suite (`node --test "tests/js/*.test.mjs"` plus acceptance and contract `.mjs`); IF-104 v1 to v3; IF-301 contract suites and RUN's acceptance scripts (new from `goal/v4`); `test_graph_edit_browser.py` and `test_graph_view_browser.py` in Firefox; `bash tools/regress.sh --out <scratch dir>`. Known red on `goal/v4` too, not EDIT's: `tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py`.
3. **Move the requirements into the node files** (plan.md "At the merge"): REQ-API-069 to 078 into N-2.1, REQ-WFM-172 into N-2.3, REQ-GA-056 to 090 into N-5; replace the texts of REQ-GA-043 and REQ-GA-017 (VIEW's, in N-5) with the approved changes; add `Relaxed: TD-120` to HR-008 and REQ-GA-073 (D-684, as D-502 did for TD-91 to 95); checks, scenarios and the smoke row into the node test specs (TC-GA-074, 075, the extended TC-IF-104-32 included); regenerate the model block. Then the traceability check (`python ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests`): no error about EDIT's IDs left (the first Verify counted the goal-file errors that clear here).
4. **Stage the protected merge files** like RUN: TR-EDIT-001 to 010 into `specs/mia/test-requirements.md` under `specs/mia/amendments/merge-g-v4-edit/`, with `tools/apply_merge_g_v4_edit.sh` (look first, `--do` installs); simulate on a copy and report the traceability count before and after. The owner installs.
5. **D-685:** write "Not checked yet." (hook `[data-rules-unchecked]`, while the start check runs or after it fails) into REQ-GA-090 in N-5's file (changed text, Status Draft with a History line, for the owner's approval); add `showEditState` and `[data-rules-unchecked]` to section 2 of `specs/mia/goals/G-V4.EDIT/page-interface-note.md` with a History line (for the owner's approval). List in the merge request, for the owner to edit by hand (they record approvals; `requirement-sign` does not find these status lines yet): `specs/mia/amendments/A-213-note.md:3` and A-212-note.md:3 ("drafted"), the interface note's History "drafted", the History lines of REQ-GA-017 (changed), REQ-GA-067 and TR-EDIT-007, the header Status lines of `plan.md`, `requirements.md`, `test-spec.md`, `test-requirements.md`, the plan gate's date (`plan.md:116`).
6. **Records:** A-210, A-211 and A-213 marked applied in `specs/mia/goals/G-V4/goal.md` (Joint amendments; A-213 changes IF-104 v3, which CONTEXT's T-04 builds on); EDIT's `goal.md`: Verify done, Commit in progress.
7. **History:** one commit per task already (T-01 to T-08), plus plan and docs commits and the merge of T-03 (`b1a3c1d2`); squash nothing unless the owner asks.
8. **Merge request:** `specs/mia/goals/G-V4.EDIT/merge-request.md` like RUN's: what EDIT delivers, requirements and checks, amendments (A-210 to A-213), decisions, deferrals (TD-120), the checks run after the update, the known reds, notes for the other lines (below). No eval subset: EDIT changes no prompt, skill, pipeline or model pin.
9. **The owner merges** on `goal/v4` (`git merge --no-ff goal/v4.edit` in the `goal/v4` worktree, after `git status` there shows nothing of another session), then pushes. Afterwards the session records Commit done in EDIT's `goal.md` with the merge commit; Deploy: empty with a reason or the next G-V4 build, as RUN did (`4af3f050`).

## After the merge (notes for the other lines)
- CONTEXT (`goal/v4.context`): merge `goal/v4` (conflict expected in `read_graph` of `graph_model.py`: EDIT's `_member_tables` and unknown-kind read vs. T-03's `_header`; keep both), then Plan step 4 part 2 (TC-API-069, 070, TC-GA-042 to 051 on EDIT's modules and IF-104 v3 with A-213), then T-04. TD-120's trigger is CONTEXT's T-04 Plan.
- REPLAY's Implement and EDITPLUS's Plan may start (coordination handover `handover-2026-11-29-g-v4-lines-edit-context-replay-code.md`).

## Numbers
EDIT: next decision D-686 (range ends D-689); no amendment number left (A-210 to A-213 used); deferrals TD-121 (block TD-120 to TD-129). MIGRATION holds TD-100 and up (D-560).

## Start prompt (Commit, after the owner's steps above)
```
Run G-V4.EDIT's Commit phase in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit (branch goal/v4.edit).
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-edit-commit.md, specs/mia/goals/G-V4.EDIT/verification-report.md
and plan.md ("At the merge"); load dev-workflow and commit-phase. Check first that both boxes of the verification report are signed
(lines 20 and 208); stop if not. Next free decision D-686; no amendment number. Do not push, do not merge into goal/v4.
```
