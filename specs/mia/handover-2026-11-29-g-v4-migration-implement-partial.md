# Handover: G-V4.GRAPHSTORE.MIGRATION, Implement partly done, three owner decisions to apply (2026-11-29)

Replaces `handover-2026-11-28-g-v4-migration-plan-gate.md` (kept as history). Line of work `goal/v4.graphstore.migration`, worktree `.claude/worktrees/goal-v4-migration`. Plan and Implement by delegation (D-560). Log: `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/implementation-log.md` (tasks, planted defects of TR-MIGRATION-009, findings F-1 to F-2, unspecified behaviour, decisions).

## State
| Task | State |
|---|---|
| T-01 the move and its report | committed `9eaed472` |
| T-02 trial, removal, `migrate.py move-documents / retire`, runbook section | committed `f0ac320b`; SMOKE-MIGRATION-001 green on a test copy |
| T-05 stored graphs in snapshots (IF-203 v4) | committed `f7163166` |
| T-06 no new rows of the document form | **done, NOT committed** (working tree: `extensions/review/entry.py`, `extensions/review/review_entry.py`, `run_workflow.py`, `tools/sync_workflows.py`, `workflow_library.py` (`storage` property), `tests/test_review_entry.py`, `tests/test_review_wiring.py`, `tests/test_run_workflow.py`, log). Unit suite green (2691) with it; the acceptance sweep of that run was interrupted, so run it once before committing |
| T-03 the import | **stopped on F-1**; draft `graph_import.py` in the working tree (not committed): TC-WFM-210, 211 green, TC-WFM-209 red for research and verify_computable |
| T-04 skills from their stored graph in the app | not started (needs T-03) |

Uncommitted besides T-06: `graph_import.py` (T-03 draft), `red-tests/acceptance/test_migration_two_stores.py` (A-243 draft red test, see below). Commit T-06 with only its own paths (`git add` by name).

## Owner decisions taken 2026-11-29 (questionnaire), not yet written into `specs/mia/review-log.md`
Record them as D-574 to D-576 (the block is D-561 to D-599; D-573 is the last used):
- **D-574 (F-1, the import's fixtures): amend the fixtures (A-242).** `tools/make_core_fixtures.py` converts with a fixed 300 s; the app path, `store_skill_graph` and RUN's `--stored` runs (D-495) use the skill's budget. Only `research.escalate@1` (`step.read`, `step.escalate`: 600) and `verify.computable@2` (`step.repair`: 240) differ, in `stop.max_seconds`. Steps: change `make_core_fixtures.py` to `(skill.get("budget") or {}).get("seconds", 300)`; regenerate; check that only those two files change and the unit suite and every acceptance script stay green (CORE, RUN, TRANSFER use the fixtures); commit as an ordinary commit (fixtures are not deny-protected); then stage for the owner's script: `tests/helpers/migration_stores.py` with `FIXTURE_COMMIT` = that commit, and TR-MIGRATION-003 in `goals/G-V4.GRAPHSTORE.MIGRATION/test-requirements.md` naming that commit instead of `d3d449bb`. After the install, finish T-03 (`import_skill` keeps the skill budget), `tools/eval.py store_skill_graph` saves through `import_skill`, `migrate.py import`, then T-04.
- **D-575 (F-2, database installations): amend now (A-243).** With `"store": "database"` the library (old rows, snapshots, seeded review) stays on `data/db` (`web_app._votes_store`) while the stored graphs are in PostgreSQL (`_live_store`). Drafted so far: the red test `red-tests/acceptance/test_migration_two_stores.py` (TC-WFM-218: move, trial, removal across stores; TC-WFM-219: snapshots and the review seed across stores), which fixes this interface: `trial(library_backend, folder=None, graph_backend=None)`, `real_move(storage, graphs=None)` and `move_documents(..., graphs=None)` (old rows and fingerprint from `storage`, stored graphs and `migrate` records into `graphs`), `remove_old_rows` on the library store only, `WorkflowLibrary(storage, ..., graphs=None)` (graph items and restores in the graph store; give it a `graph_storage` property), `review_entry.ensure_review_graph(storage, author="library", graphs=None)`. Still to write: requirements REQ-WFM-229 to 233 (229 move reads library store, saves into graph store; 230 trial copies both stores into one throw-away files store; 231 removal on the library store only; 232 snapshots use the graph store; 233 the seed goes into the graph store) in `requirements.md`, scenarios and the two checks in `test-spec.md`, the checks added to TR-MIGRATION-001, 005, 009, 011 (protected file: staged copy), `interface.md`, the A-243 record in the log, `migrate.py` (`--data` and `--database-url` together = library on files, graphs in the database), the app wiring (`web_app`: library gets `graphs=Storage(_live_store)`; T-04 touches `web_app.py` anyway). Review the draft test once more before staging.
- **D-576 (F-3, when review is seeded): at the first `/review` run.** Seeding at app start broke TRANSFER's protected TC-API-062, 064 (the start must write no graph into the live store). Built: `entry.make`'s `run` calls `ensure_review_graph` before `run_review`; no `register` hook any more. Add F-3 to the log's Findings and the decision row (the log has the decision text for T-06 but not F-3 yet).

## Next
| Step | Who | What |
|---|---|---|
| 1 | agent | run the acceptance sweep once (each `tests/acceptance/*.py` and `contract/*.py`; known reds: `test_decide_guard.py`, `test_judge_calibration.py`, the MIGRATION checks of T-03/T-04); commit T-06; set its hash in the log |
| 2 | agent | record D-574 to D-576 and F-3; do A-242's ordinary part (make_core_fixtures, regenerated fixtures, commit); draft A-243 completely; write `tools/apply_amendment_a242.sh` (A-242 and A-243 together, with `tools/amendment_lib.sh`: the helper, the goal's `test-requirements.md`, `tests/acceptance/test_migration_two_stores.py`) |
| 3 | owner | `bash tools/apply_amendment_a242.sh`, then `--do`; commit as "test: MIGRATION A-242 and A-243 installed" |
| 4 | agent | finish T-03 (commit `graph_import.py` with the import command and `store_skill_graph`), A-243 code (T-01/T-02/T-05/T-06 paths, own commit), T-04; planted defects of TR-MIGRATION-009 for each; regression set after each task |
| 5 | agent | hand-over: Implement row in `goal.md` Phases, open questions for Verify (see the log) |

## Useful
- Regression: unit suite `<venv> -m unittest discover -s tests` (~10 min, run in the background), then every acceptance script one by one (~5 min). Planted-defect scripts used so far are outside the repo (monkeypatching); the log lists each defect and its result.
- SMOKE-MIGRATION-001 runs from a symlink named `MIA` to the worktree (the smoke script runs `python -m MIA.migrate` from the parent folder).
- `tests/helpers/` and `tests/acceptance/` are deny-protected: e.g. `tests/helpers/snapshot_lab.py` has no graph operations, so `SnapshotStore` treats such a library as IF-203 v2 (logged).

## Start prompt
> Continue Implement of G-V4.GRAPHSTORE.MIGRATION in the worktree `.claude/worktrees/goal-v4-migration` (branch `goal/v4.graphstore.migration`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-29-g-v4-migration-implement-partial.md` and the goal's `implementation-log.md`; load `dev-workflow`, `implement-phase`, `agent-app`, `agent-app-implement` (and `plan-phase` for the amendments). Start with step 1 of the handover's Next table. Decide by delegation (D-560); the owner decisions D-574 to D-576 are taken. Do not push; hand the owner `git push -4`.
