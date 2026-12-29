# Handover: G-V4.TINY, Verify next (2026-11-29)

Implement of G-V4.TINY is done: T-01 to T-04 on `goal/v4.tiny`, one commit each (e60b1bd1, 3591d224, 96aef8e0, bc0298dc); T-04 was added by the owner's D-813. Record: `goals/G-V4.TINY/implementation-log.md` (tasks, regression set, eval runs, findings F-1 to F-4, open questions). Number blocks of TINY: D-810 to 819 (used up to D-813), A-280 to 289 (used up to A-281), TD-140 to 149 (none used).

## Before Verify starts (the owner)
1. Install A-281 (approved, D-813 (1)): `bash tools/apply_amendment_a281.sh --do`, expected last line `OK` (11 tests); commit `git add tests/acceptance/test_tiny_profile.py` and `git commit -m "plan: amend A-281, TC-RUN-060 passes the input sentences" -m "Approved by Stefan Reiterer (D-813 (1))"`.
2. Move the plan baseline to the approved red tests (D-813 (4), F-3): `git tag -f plan-baseline-tiny dfe44005`, then `git push -4 -f origin plan-baseline-tiny`.
3. Push the branch: `git push -4 origin goal/v4.tiny`.

## For the verifying session
- Fresh, independent context; line of work `goal/v4.tiny`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-tiny`. **Unsupervised** goal: accepted once by the owner at the merge (D-810 (1)).
- Inputs: `goals/G-V4.TINY/goal.md`, `requirements.md` (REQ-RUN-050 to 060), `test-spec.md` (TC-RUN-052 to 060, SMOKE-RUN-002, INFO-MEM-TINY), `test-requirements.md` (TR-TINY-001 to 005), `plan.md` (T-01 to T-04), the implementation log.
- Protected files: `git diff plan-baseline-tiny -- tests/acceptance tests/helpers tests/smoke benchmarks contracts specs/mia/goals/G-V4.TINY/test-requirements.md` should show only A-281 (one line in `test_tiny_profile.py`, committed by the owner).
- What the plan asks of Verify (`plan.md`, "After the tasks"): the matrix of TC-RUN-052 to 060; the inspection of REQ-RUN-058 (expression lines and time update read `comm.version` / `comm.llm_options`, `web_app.py` around line 204 and the time update); protected files unchanged since the baseline.
- Places worth a close look:
  - REQ-RUN-059/060: memory_write is redirected by a context variable `_profile_instead` in the profile lookup of `pipeline_model` (`web_app.py`), set and reset in `run_memory_skill`. It covers the old runner, converted and stored graphs; the implementer's unit tests are `tests/test_tiny_memory_mode.py` (no leak into the next run, also after an error). Check that no other skill can reach the tiny profile, and that the runner's worker threads see the variable (`pipeline.py` copies the context).
  - REQ-RUN-056: both start paths, `ollama_remote.prepare` (compose, TC-RUN-057) and `install_lama.start_ollama` (managed, T-04, `tests/test_install_lama.py`).
  - Config: `setup_cfg.example.json` has `version_tiny: null` (no tiny profile on a fresh install), the compose config `llama3.2`; the preflight now requires MP-tiny on every host (D-813 (2)).
- Known state from Implement (my runs, feedback only): regression set after T-02 with no acceptance script worse than dfe44005; red unit tests then were the 5 of `test_preflight.py` (fixed in T-04) and 5 shutdown tests that pass alone (another session ran its regression set in parallel). The full set was not re-run after T-03 and T-04: run it (`bash tools/regress.sh --out <scratch> --base dfe44005`, alone on the machine if possible). Known red outside TINY: `test_decide_guard.py`, `test_judge_calibration.py` (G-V3.REPORT F-3).
- Open questions for Verify (implementation log): the run record of memory_write in tiny mode names the profile `light` in its model_call events (the model is only in the run environment); `default_profile: "tiny"` works but no requirement names it; `trace_check.py` reports REQ-RUN-050 to 060 as unknown until they move into N-2.4.1 at the merge.
- Model work: none needed for the matrix (fake clients, TR-TINY-001). SMOKE-RUN-002 is a Deploy step on the owner's host (TR-TINY-004). The informative memory run is done and recorded as FB-11 (below); it decides nothing and needs no re-run.
- Do not push; hand the owner `git push -4`.

## For later (not Verify)
- FB-11 (`specs/mia/feedback/FB-11.md`, raw runs in `feedback/FB-11-runs/`): memory_write on MP-tiny is poor (11 of 21 dev cases right against 21 of 21 on MP-light; invented facts, third-party preferences, no replacements). The owner keeps it for another goal. Until then, in Validate: `structured_memory` off while gaming is the workaround.

## Start prompt
> Verify G-V4.TINY. Read `CLAUDE.md`, `specs/mia/handover-2026-11-29-tiny-verify-next.md` and `specs/mia/goals/G-V4.TINY/implementation-log.md`; load `dev-workflow`, `verify-phase`, `agent-app`, `agent-app-verify`. Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-tiny` on `goal/v4.tiny`. Check that A-281 is committed and `plan-baseline-tiny` points at dfe44005; then the matrix of TC-RUN-052 to 060, the inspection of REQ-RUN-058, the protected-file diff and the regression set; report in `goals/G-V4.TINY/verification-report.md`.
