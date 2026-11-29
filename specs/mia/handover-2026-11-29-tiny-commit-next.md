# Handover: G-V4.TINY, Commit next (2026-11-29)

Replaces `handover-2026-11-29-tiny-verify-next.md` (kept as history). Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-tiny`, branch `goal/v4.tiny`, merges into `goal/v4` (subgoal: no version, no tag). **Unsupervised** goal: the owner accepts it once, at the merge (D-810 (1)).

## State
- Verify done by an independent session: `goals/G-V4.TINY/verification-report.md`. Proposal **verified**: 11 of 11 checks green (TC-RUN-052 to 060). Protected material changed only by A-281. The REQ-RUN-058 inspection passes. Regression set (`tools/regress.sh --base dfe44005`): unit suite 2690 OK; acceptance red only for the known `test_decide_guard.py` and `test_judge_calibration.py`; nothing worse than dfe44005.
- **The owner's tick of the Verify box is still open.** It is the verdict and the acceptance of the unsupervised goal. Commit starts only after it.
- Verify notes decided in D-814:
  - N-1: FB-12, a later goal. It stays an accepted deviation in this merge.
  - N-2: amendment A-282 to REQ-RUN-050 at the merge.
  - N-3: done by the move below.
  - N-4: the preflight stays strict. Deploy notes it.
  - N-5: nothing to do.
- Commits since the Implement handover:
  - 742d564c: A-281, installed by the owner.
  - 352660ec: verification report.
  - ea05e085: D-814 and FB-12.
- Not pushed yet.

## Before Commit starts (the owner)
1. In Emacs, revert the buffer of `verification-report.md`, then tick `[X] Verified by the owner …` with the date. Commit it: `git add specs/mia/goals/G-V4.TINY/verification-report.md && git commit -m "docs: G-V4.TINY verified by the owner"`.
2. Push: `git push -4 origin goal/v4.tiny`.

## For the Commit session (`commit-phase`, `agent-app-commit`)
1. **Bring `goal/v4` in.** `goal/v4` is 117 commits ahead of the branch point b285b081, at 7be6874f when this was written. A trial merge (`git merge-tree`) gives **one conflict**, in `specs/mia/goals/G-V4/goal.md`, on the `Subgoals:` line. Each side added text: `goal/v4` added EDIT (D-608) and EDITPLUS, and TINY added "G-V4.TINY (`/tiny!`, FB-10, D-810, on its own)". Keep both. `web_app.py` and `review-log.md` merge without conflict. Look at `web_app.py` afterwards anyway, because TINY touches `run_memory_skill` and the `pipeline_model` lookup.
2. **Re-run the checks after the merge**, alone on the machine (check with `ListAgents`):
   - `tests/acceptance/test_tiny_profile.py` (11 OK)
   - the TINY unit tests: `test_tiny_profile_edges`, `test_tiny_memory_mode`, `test_install_lama`, `test_preflight`, `test_memory_dev_run`, `test_chat_backend`
   - `node --test "tests/js/*.test.mjs"`
   - `bash tools/regress.sh --out <scratch> --base <goal/v4 head>`
   - trace and goal checks, compared with `goal/v4`
3. **Move requirements and checks into N-2.4.1**, as RUN and RULES did:
   - REQ-RUN-050 to 060 from `goals/G-V4.TINY/requirements.md` into `specs/mia/nodes/N-2-backend/nodes/N-2.4-workflow-execution/nodes/N-2.4.1-pipeline-runner/requirements.md`.
   - TC-RUN-052 to 060, SMOKE-RUN-002 and INFO-MEM-TINY into that node's `test-spec.md`.
   - Then `python tools/gen_node_requirements_model.py`, `python3 -I tools/check_sysml_model.py .` and `bash tools/check_sysml.sh`.
   - After the move, `trace_check.py` must no longer name REQ-RUN-050 to 060 (N-3).
   - TR-TINY-001 to 005 are protected (`test-requirements.md`). If they have to move into a protected file, stage them in an owner script, as `tools/apply_merge_g_v4_run.sh` did. Do not edit them yourself.
4. **A-282 (tighten, approved by D-814 (2)).** Add to REQ-RUN-050 one sentence and one acceptance line: 'tiny' is a valid `default_profile`, like 'light'; MIA then starts on the tiny model without unloading anything. Add the check `tests/test_tiny_profile_edges.py::test_tiny_can_be_the_default_profile` to `Verified by`. Write the record in `specs/mia/amendments/A-282/` and a line in the requirement's History. A test of the agent is not protected, so no owner script is needed for the test itself.
5. **Merge request** `goals/G-V4.TINY/merge-request.md`. It holds:
   - the commits, one per task, T-01 to T-04
   - the accepted deviation N-1 (FB-12)
   - the decisions D-810 to D-814 and the amendments A-280 to A-282
   - eval changes: none, no suite or baseline touched, no criterion decided on MP-tiny
   - model pins: MP-tiny `llama3.2:latest` `sha256:a80c4f17…`, already in `eval-spec.md`
   - "What the owner runs": `git merge --no-ff goal/v4.tiny` in the `goal-v4` worktree, then `git push -4`
6. **After the owner's merge:**
   - TINY `goal.md`: Commit `done` with the merge commit, Verify `done`.
   - Deploy: SMOKE-RUN-002 on the owner's host (TR-TINY-004), with the next deployable G-V4 build. Note the strict preflight (N-4) in the Deploy record and in `README.md`.
   - Validate: with G-V4. FB-11 workaround: `structured_memory` off while gaming.

## Numbers
- TINY block: D-810 to 819 (used up to D-814), A-280 to 289 (up to A-282 reserved by D-814), TD-140 to 149 (none used).
- Feedback: FB-12 is the newest.

## Rules
- Do not push. Hand the owner `git push -4`.
- Before a merge, `git status` must show no changes of another session. Name the paths in every `git add`.

## Start prompt
> Commit G-V4.TINY. Read `CLAUDE.md`, `specs/mia/handover-2026-11-29-tiny-commit-next.md` and `specs/mia/goals/G-V4.TINY/verification-report.md`; load `dev-workflow`, `commit-phase`, `agent-app`, `agent-app-commit`. Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-tiny` on `goal/v4.tiny`. Check that the owner ticked the Verify box; then merge `goal/v4` in (one known conflict in `G-V4/goal.md`), re-run the checks, move REQ-RUN-050 to 060 and the checks into N-2.4.1 with A-282, and draft `goals/G-V4.TINY/merge-request.md`.
