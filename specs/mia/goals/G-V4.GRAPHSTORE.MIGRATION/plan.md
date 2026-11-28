# Plan: G-V4.GRAPHSTORE.MIGRATION (today's graphs moved, skills imported and run from their stored graph, snapshots of stored graphs)

**Goal:** `goal.md` of this folder   **Requirements:** `requirements.md` (35: REQ-WFM-200 to 219, 221 to 228, REQ-SLY-040, REQ-RTB-040, REQ-RUN-060 to 064; reviewed by group by delegation, D-564; changed D-569, D-571)   **Test spec:** `test-spec.md`, `test-requirements.md` (D-566)   **Interface:** `interface.md` (D-570); IF-203 v4 (A-240), IF-302 v16 (A-241)   **Status:** Draft (2026-11-28, agent by delegation, D-560)

Line of work `goal/v4.graphstore.migration` (worktree `.claude/worktrees/goal-v4-migration`), merges into `goal/v4`; supervised, Plan and Implement by delegation (D-560). Six tasks. No new dependency, no new part (two new modules in N-2.3), no model step, no prompt, no eval suite: the six skills' stored-graph path was decided in RUN (D-495), and TC-WFM-209 shows the import gives those graphs.

## Deployment and feedback (M51)
- Deploy (owner's steps, D-560; not tasks): SMOKE-MIGRATION-001 (the trial on a copy of the owner's live data), then the real move, the owner's comparison of the real-move report, the import of the six skills into the live store, and, after his confirmation, the removal of the old rows (`retire`). Each step goes into `deployment-record.md`. Before the real move, a backup (`tools/backup.sh`).
- The live store is still files (`data/db`, D-460); the volume `mia-data` of the container is migrated by the same commands with `--data` on its folder.
- Feedback slices: none beyond the trial; MIGRATION's Validate is the first test run of G-V5.
- Source of each fact (P26): `requirements.md` of this folder; the generated block of `specs/mia/architecture.sysml` after the owner signs (`python tools/gen_node_requirements_model.py`).

## Before the first task (the owner)
1. Sign: the goal update (Agreement row), `high-level-spec.md`, the 35 requirements, `test-spec.md`, `test-requirements.md`; then `python tools/gen_node_requirements_model.py`, `python3 -I tools/check_sysml_model.py .`, `bash tools/check_sysml.sh`.
2. A-240 is a joint amendment: CONTEXT agreed (D-568, reported by its session); **EDIT's agreement is still open** (ask in the EDIT session, or the owner decides for EDIT).
3. `bash tools/apply_amendment_a240.sh` (diff), then `--do` (IF-203 v4, IF-302 v16, MIGRATION's red tests, mocks, helper, smoke script, `deferred.md` with TD-96, 97, 99 closed); commit as "test: MIGRATION acceptance tests (red), A-240 and A-241 installed"; tag `plan-baseline-migration`.
4. Tick the closing sign-offs of TD-96, TD-97, TD-99 in `specs/mia/deferred.md` and the plan gate below. Then Implement starts in a fresh session on this branch.

## Interface fixed by the red tests
`interface.md` of this folder, in short:
- `graph_migration`: `to_stored`, `move_documents`, `trial`, `real_move`, `fingerprint`, `write_report`, `remove_old_rows`, `MigrationRefused`; the report dict and its text lines; the `migrate` record of changes.
- `graph_import`: `import_skill(core, skill_name, store, agree=False, author="import")` → `saved | unchanged | differs | refused`; `UI_SKILLS`.
- `WorkflowLibrary.snapshot` / `restore_snapshot` with graph items (IF-203 v4).
- `graph_model.live_store(backend, author="mia")`, called by `web_app.py` for its Core; the run record field `graph_unused`; a stored graph without its answer step refused.
- `review_entry.ensure_review_graph(storage)`; `migrate.py move-documents | retire | import`.

## State at the red commit
Scratch install of 2026-11-28 (venv mia312, PostgreSQL ran): every check red by assertion or by the stubs' `NotImplementedError`, none by an import error (D-570). Green from the start and to be kept green: TC-SLY-042 (the backends' existing `remove`), the mock sides of TC-IF-203-18 to 20 and TC-IF-302-15, TC-IF-302-01 to 14, the v2 snapshot suite. Skipped until CONTEXT's IF-301 v6 is merged into `goal/v4`: TC-IF-203-21.

Regression set: after every task the unit suite (`discover -s tests`, 2676 tests at the red commit) and every acceptance script one by one are green, except the MIGRATION checks of later tasks and the known reds of `goal/v4` (`test_decide_guard.py`, `test_judge_calibration.py`); in particular the IF-203 v0 to v3 and IF-302 v15 suites, `test_core_stored_graph.py`, `test_stored_graph_run.py`, the TRANSFER checks (`test_transfer_*.py`), `test_skill_snapshots.py`, `test_workflow_library.py`, `test_view_backend.py`.

## Tasks
| Task | Implements | Green when | Depends on |
|---|---|---|---|
| T-01 The move and its report | REQ-WFM-200 to 208, 210 to 212; REQ-RTB-040 | TC-WFM-200 to 204, 206; TC-RTB-040; TC-IF-302-15 (real side) | red tests installed |
| T-02 Trial, removal and the commands | REQ-WFM-209, 213 to 215, 228; REQ-SLY-040 | TC-WFM-205, 207, 208, 217; TC-SLY-042 (kept); SMOKE-MIGRATION-001 on a test copy | T-01 |
| T-03 The import | REQ-WFM-216 to 219, 221 | TC-WFM-209 to 211 | red tests installed |
| T-04 Skills run from their stored graph in the app | REQ-RUN-060 to 064 | TC-RUN-060 to 064 | T-03 |
| T-05 Snapshots of stored graphs | REQ-WFM-222 to 225 | TC-WFM-212 to 214; TC-IF-203-18 to 20 (real side); TC-IF-203-21 once IF-301 v6 is merged | T-01 |
| T-06 The document form gets no new rows | REQ-WFM-226, 227 | TC-WFM-215, 216 | T-01 |

### T-01: The move and its report
- Implements: REQ-WFM-200 to 208, REQ-WFM-210 to 212, REQ-RTB-040
- Tests to turn green: TC-WFM-200 to 204, TC-WFM-206 (`tests/acceptance/test_migration_move.py`), TC-RTB-040 (`test_record_changes_migrate.py`), the real side of TC-IF-302-15
- Touches: `graph_migration.py` (`to_stored`, `move_documents`, `fingerprint`, `write_report`, the report and its differences, the `migrate` records); `record_tables.py` (kind `migrate`, its entry, `from_version` 0 for version 1); unit tests
- Must not touch: protected material; `graph_model.py`'s save path, `graph_rule_set.py`, `storage*.py`
- Demonstrator: `move_documents` on a store with `review` prints `review: steps 17/17, connections 16/16, versions 1/1, differences none`
- Done when: the listed tests green on both backends, the regression set holds; the defects of TR-MIGRATION-009 for these checks each make their check fail (logged)
- Note: all or nothing means every old graph is converted and checked (`rule_report` and the save path's first refusal) before the first write; a late storage error leaves a re-runnable state (REQ-WFM-207)

### T-02: Trial, removal and the commands
- Implements: REQ-WFM-209, REQ-WFM-213 to 215, REQ-WFM-228, REQ-SLY-040
- Tests to turn green: TC-WFM-205, 207, 208, 217 (`test_migration_move.py`); TC-SLY-042 stays green; SMOKE-MIGRATION-001 (`python tests/smoke/smoke_migration.py --copy <a test copy>`) on a copy made from a test store
- Touches: `graph_migration.py` (`trial`, `real_move`, `remove_old_rows` with the archive first, through a durable write); `migrate.py` (`move-documents`, `retire`); `ui/README.md` or `deploy/RUNBOOK.md` (the owner's commands, in order: backup, trial, real move, compare, import, retire); unit tests
- Must not touch: protected material; the backends' `remove` (used as it is, D-569)
- Depends on: T-01
- Demonstrator: `python -m MIA.migrate move-documents --trial --data <copy>` prints the report and leaves the copy's source unchanged
- Done when: the listed tests green on both backends; the defects "trial writes to the live store", "fingerprint of other rows accepted", "removal before the archive", "a remove of `graphs`" each make their check fail (logged)

### T-03: The import
- Implements: REQ-WFM-216 to 219, REQ-WFM-221
- Tests to turn green: TC-WFM-209 to 211 (`test_migration_import.py`)
- Touches: `graph_import.py`; `tools/eval.py` (`store_skill_graph` saves through `import_skill`); `migrate.py` (`import`); unit tests
- Must not touch: protected material; `pipeline_graph.py`, `skill_converter.py` beyond reading `_latest_nodes` and the user-interface list; skills, pipelines, library nodes
- Demonstrator: `python -m MIA.migrate import verify_claim --data <test store>` answers `saved verify.single@1 version 1`, again `unchanged`
- Done when: the listed tests green; the defects "an import that always adds a version", "a changed import saved without the yes", "chat imported" each make their check fail (logged)

### T-04: Skills run from their stored graph in the app
- Implements: REQ-RUN-060 to 064 (settles TD-96, TD-97, TD-99)
- Tests to turn green: TC-RUN-060 to 064 (`test_migration_run.py`)
- Touches: `graph_model.py` (`live_store`); `web_app.py` (its Core gets `graph_store=live_store(<the live graph backend>)`, the only place); `core.py` (`graph_unused` for none_stored, variant, ask_user, not_convertible, store_error; the store error runs the skill as without a stored graph); `skill_converter.py` (the answer step of a stored graph checked before the run, refused with step, graph and version); `run_log.py` only if the record needs the field in its shape; `tests/test_core_stored_graph.py` (RUN's TD-99 pin replaced by the new behaviour; not protected); `run_explain.py` (`show` prints `graph_unused`); unit tests
- Must not touch: protected material; the old runner `pipeline.py`; RUN's REQ-RUN-042 lookup by `<pipeline>@<version>`
- Depends on: T-03 (the check stores the graph through the import)
- Demonstrator: on scripted replies, a run of chat shows `graph_unused: none_stored` in `run_explain.py show`; verify_claim with its imported graph shows `graph verify.single@1 version 1`
- Done when: the listed tests green, RUN's checks (`test_stored_graph_run.py`, `test_core_stored_graph.py`) green; the defects "a Core without store in the app", "no `graph_unused`", "a store error raised", "a run without its answer step started" each make their check fail (logged)
- Stop and report: wiring the live store changes the answer of any skill without a stored graph (the regression set says so)

### T-05: Snapshots of stored graphs
- Implements: REQ-WFM-222 to 225 (IF-203 v4)
- Tests to turn green: TC-WFM-212 to 214 (`test_migration_snapshots.py`), the real side of TC-IF-203-18 to 20 (`contract/test_if_203_v4_graph_snapshots.py`); TC-IF-203-21 once CONTEXT's IF-301 v6 is in `goal/v4`
- Touches: `snapshot_store.py` (graph items beside the four library kinds; restore of a graph item as a new version; put back on a broken rule; old-kind items through the `migrate` entry); `workflow_library.py` (the error mapping); `graph_api_v2.py` (its keep path offered as one function used by the restore route and by the snapshot restore; the route's answers unchanged); unit tests
- Must not touch: protected material; the v2 behaviour for the library kinds (TC-WFM-061 to 066, TC-IF-203-08 to 17 stay green unchanged)
- Depends on: T-01 (the `migrate` records)
- Demonstrator: take a snapshot, change `review` twice, restore: `review` gets a new version with the old content and one `restore` entry
- Done when: the listed tests green; the defects "a snapshot without graph items", "a restore by pointer", "a half restore", "an old item not mapped" each make their check fail (logged)

### T-06: The document form gets no new rows
- Implements: REQ-WFM-226, REQ-WFM-227
- Tests to turn green: TC-WFM-215 (`test_migration_snapshots.py`), TC-WFM-216 (`test_migration_writers.py`)
- Touches: `extensions/review/review_entry.py` (`ensure_review_graph`; `ensure_review_workflow` no longer writes `workflows`), `extensions/review/entry.py` (calls `ensure_review_graph` with the storage); `run_workflow.py` (`sync_skills` writes no `workflows` row: removed, or a report of the skills and their stored graphs); `tools/sync_workflows.py` (removed or turned into that report); `tools/eval.py` (no document row); `tests/test_review_wiring.py`, `tests/test_run_workflow.py` (follow the change; not protected); unit tests
- Must not touch: protected material; `workflow_library.py`'s kinds and `graph_api.py` (the v1 routes, retired by their own amendment, D-368 (2))
- Depends on: T-01 (`to_stored`)
- Demonstrator: a fresh store gets stored `review` at start and no `workflows` row
- Done when: the listed tests green; the defects "review seeded over an old row", "a `workflows` write left in `sync_skills`" make their checks fail (logged)

## Open points before the gate
- EDIT's agreement to A-240 (joint amendment).
- The generated requirement block of the model waits for the owner's signatures.
- Numbers: decisions D-572 to D-599, amendments A-242 and up, deferrals TD-100 and up; requirement blocks of D-564.

## At the merge (Commit phase, not a task)
- Move the requirements into the node files: REQ-WFM-200 to 228 (without 220) into N-2.3, REQ-SLY-040 into N-3.1, REQ-RTB-040 into N-3.3, REQ-RUN-060 to 064 into N-2.4.1; checks, scenarios and the smoke row into the node test specs; TR-MIGRATION-001 to 012 into `specs/mia/test-requirements.md` through an owner-run script; regenerate the model.
- Notes for other subgoals: SWITCH finds TD-96, 97, 99 closed and the import's refusal of the nine user-interface skills to lift (REQ-WFM-221); the retirement of the document form (IF-104 v1, `graph_rules.py`, the library kinds `workflows`, `context_graphs`) is its own amendment after the owner confirms the real move (D-368 (2)).

## Plan gate
- [ ] Plan package approved by maldun (owner): goal, high-level spec, requirements, checks and test code (red tests staged in `red-tests/`, A-240 and A-241 staged). Date:
