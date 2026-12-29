# Handover: G-V4.REVIEWCTX, Implement T-01 to T-06 done, waits for A-333 and the owner's gates (2026-12-13)

For a fresh session (Sonnet; load `dev-workflow`, `agent-app`, then `verify-phase` + `agent-app-verify` once A-333 is installed). Read `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/CLAUDE.md` first (the shell starts in `goal-v4`; this goal lives in its own worktree).

## State
| Item | Value |
|---|---|
| Worktree / branch | `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-reviewctx`, `goal/v4.reviewctx` from `goal/v4` at `81f49212`; not pushed (the owner runs `git push -4 -u origin goal/v4.reviewctx`) |
| Goal | independent subgoal: first context graphs for the review skills and research, **no program code** (REQ-RCX-029); requirements REQ-RCX-001 to 034, decisions D-980 to D-987, test requirements TR-RCX-001 to 010 (approved by the owner) |
| Tests | A-331 installed (`601043b9`): 27 tests green (`tests/acceptance/test_reviewctx_routes.py` 22, `test_reviewctx_editor.py` 5); A-332 installed (`d6efeb49`): `test_graph_loader.py` and `test_migration_import.py` green |
| Planted defects | `specs/mia/goals/G-V4.REVIEWCTX/defects.json`, 11 defects, 0 NOT CAUGHT (`python tools/plant_defects.py <file> --python /home/maldun/prog/Python/venvs/mia312/bin/python`) |
| No-code check | `bash tools/check_reviewctx_nocode.sh` exit 0 |

## What was built (data only)
- Four review skills: node versions `view.review_full@3`, `view.review_abstract@2`, `view.review_section@2`, `view.review_keywords@3`; pipelines `review.full@3`, `review.abstract@2`, `review.section@2`, `review.keywords@3` (reads `rev` = `ctx.review` 800, `reg` = `ctx.fields` 400, `fld` = `$registry.items.0.graph` 800, each `on_error: default`); skills at version + 1 with `steps` + 3.
- research: new pipeline `research.escalate@4` (reads at the head of the `escalate` branch) and the **new node id** `view.research_plan_ctx@1` (finding S-6, D-987: a new version of a shared node would change plan.free, plan.checked and research.decompose); skill `research` v4, steps 153.
- Records in the goal folder: `implementation-log.md`, `test-protocol-1.md` (graphs, the owner), `test-protocol-2.md` (review skills), `test-protocol-3.md` (research), `research.md` (spike S-5), `plan.md`.
- Commits since the base: eb3c08f5 (T-01), 4fee18b9 (T-02), 02ecffc8 (T-03), c00bd03a (T-04), 20e690b4 (T-05), 1bbc3456 (T-06), 7c268d20 (A-333 staged).

## Open, in this order
1. **A-333 (staged, not installed).** Three more protected scripts fail only because of the new skill versions (found by `tools/regress.sh --base 81f49212`, none failed at the base): `tests/acceptance/contract/test_if_301_v5_load.py`, `test_run_graph_order.py`, `test_stored_graph_run.py`. The owner ticks `specs/mia/amendments/A-333-note.md`, runs `bash tools/apply_amendment_a333.sh --report` then `--do` in the worktree, and commits (command in the note).
2. **Re-run the regression** after A-333: `bash tools/regress.sh --out $CLAUDE_JOB_DIR/tmp/regress --base 81f49212` (about 6 minutes; one run per worktree). Expected differences to the base: none from this goal. Known and not ours: `test_decide_guard.py` and `test_judge_calibration.py` fail at the base too (`behaviour` has no `FUNCTIONS`); the unit suite showed `test_shutdown*` errors in the first run that were **not** compared with the base (check them: run `tests/test_shutdown.py` in a detached worktree at `81f49212`).
3. **Owner's gates:** tick the plan gate in `plan.md` (the tasks ran before it, on his "go on"); confirm D-987; tick the NFR-035 amendment box and the OC-5 re-agreement in `goal.md`; re-approve the changed HR items; review `test-spec.md`.
4. **Slice 1 (the owner):** name the documents per field and for the review's own graph (open question 1 in `goal.md`), build the graphs and the registry `ctx.fields` (`other` first, no keywords, graph `ctx.none`), then check with `python tests/smoke/smoke_reviewctx.py --files <copy of the store>` (SMOKE-REVIEWCTX-001). Real reviews read the graphs only after that and a refresh of the living MVP (`deploy/deploy-current.sh`).
5. **Verify** in a fresh session (verify-phase + agent-app-verify): matrix of TC-RCX-002 to 014, protected files unchanged since the A-331/A-332/A-333 installs, `check_reviewctx_nocode.sh`, `plant_defects.py`, trace check (`python ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests`; REQ-RCX-* "not in requirements.md" is the usual project-root warning class), `check_sysml_model.py` and `check_sysml.sh`. No eval suite is touched.
6. **Deploy / Validate:** SMOKE-REVIEWCTX-002 (`--host`, a real model: first `ListAgents` and message running sessions), VAL-017 to 019 and INFO-RCX-001 with the owner.

## Things to know
- IDs only through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py` (blocks D-980 to 999, A-330 to 339, TD-170 to 179; used: D-980 to D-987, A-330 to A-333, TR-RCX-001 to 010; spare: D-988, A-334 to A-339). A stray `INFO-001` is in the registry, harmless; the registry text of A-331 is stale ("test requirements ... (A-330)") and cannot be edited.
- The A-33x install scripts must be run from the worktree `goal-v4-reviewctx`, not from `goal-v4`.
- An earlier probe of `smoke_reviewctx.py --host` called the real Ollama twice (about 3 s) without messaging the other sessions; harmless, but do it right next time.
- Never edit protected folders (`tests/acceptance`, `tests/helpers`, `tests/smoke`, `specs/mia/goals/*/test-requirements.md`); never edit Status lines or sign-off boxes; never `git push`.
- The `other` item first in the registry (REQ-RCX-006) cannot be planted as a defect in a data file; it is checked by TC-RCX-004 with the fixture and by SMOKE-REVIEWCTX-001 on the owner's store.

## Update (2026-12-13, after Verify)
- Verify is signed off by the owner (`verification-report.md`, commit 07b5a126); A-333 is approved and installed.
- Owner's decision: **F-4** (`research.escalate@4` lacks the `parent` key) and **F-5** (graph text can shape the web queries through the plan output of research) are **left for the next iteration**; F-2, F-3 and F-6 stay as the report says. Pick them up at the start of the next review-context iteration.
- Next: the owner names the documents and builds the graphs (slice 1), pushes the branch; then Commit (merge into `goal/v4`; clears GL1 on the parent goal), Deploy (SMOKE-REVIEWCTX-001 on a copy of the store, then -002 on the host), Validate (VAL-017 to 019).
