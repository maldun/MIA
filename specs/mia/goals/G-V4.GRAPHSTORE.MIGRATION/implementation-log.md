# Implementation log: G-V4.GRAPHSTORE.MIGRATION

Goal: G-V4.GRAPHSTORE.MIGRATION   Line of work: goal/v4.graphstore.migration   Supervision: supervised, Plan and Implement by delegation (D-560); accepted by Stefan Reiterer (owner)

Started 2026-11-29 from `plan-baseline-migration` (plan gate ticked 2026-11-28). Test runs with the venv mia312 (Python 3.12, psycopg 3); the PostgreSQL checks ran on a throw-away postgres:16 under podman. These runs are feedback, not verification.

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 The move and its report | done | 9eaed472 | TC-WFM-200 (files, PostgreSQL), 201 to 204, 206; TC-RTB-040; TC-IF-302-15 (real side); new unit tests `test_record_tables_migrate.py` (3), `test_graph_migration.py` (5) | defects of TR-MIGRATION-009 below |
| T-02 Trial, removal and the commands | done | f0ac320b | TC-WFM-205 (files, PostgreSQL), 207, 208, 217; TC-SLY-042 kept green (files, PostgreSQL); SMOKE-MIGRATION-001 green on a copy of a test store (review in three versions, ctx, a derived chat document; run through a symlink `MIA` to the worktree); new unit tests `test_migrate_documents.py` (3) | runbook section "Move of the old graph documents" |
| T-03 The import | done | 483754ef | TC-WFM-209 to 211 (after A-242, D-574); `test_eval_cli_stored.py`, `test_eval_cli.py`, `test_eval_cli_converted.py`; new unit tests `test_migrate_import.py` (4); demonstrator `python -m MIA.migrate import verify_claim --data <store>`: `saved verify.single@1 version 1`, again `unchanged` | `tools/eval.py store_skill_graph` saves through `import_skill` (a user-interface skill now has no `--stored` run: it is refused as in the app) |
| T-04 Skills run from their stored graph in the app | done | 4190e499 | TC-RUN-060 to 064; RUN's `test_stored_graph_run.py`, `test_core_stored_graph.py` (TD-99 pin replaced by REQ-RUN-063, `run_explain show` names `graph not used: none_stored`); new unit tests `test_run_log_fields.py` (3) | settles TD-96, TD-97, TD-99; `web_app.py`'s live-store block moved before its Core (no change in it) |
| T-05 Snapshots of stored graphs | done | f7163166 | TC-WFM-212 to 214; TC-IF-203-18 to 20 (mock and real side); TC-IF-203-21 skipped on both sides until IF-301 v6; v2 snapshot suite, `test_snapshot_store.py`, `test_library_snapshots.py`, IF-104 v1 and v2 suites, `test_view_backend.py` green; new unit tests `test_snapshot_graphs.py` (4) | |
| T-06 The document form gets no new rows | done | 1736ea32 | TC-WFM-215, 216; `test_review_entry.py`, `test_review_wiring.py`, `test_run_workflow.py` changed with the behaviour | `tools/eval.py` needed no change: it writes no document row (its `store_skill_graph` saves the stored form) |


## Fix round of the Verify findings (A-244, D-578, D-579, 2026-11-29)
Amendment A-244 drafted in `0f97bc1c`, installed by the owner in `a6846ed9`. One commit per finding group, the regression set (`tools/regress.sh --base <commit before>`) after each: unit suite green every time (2702, 2702, 2704, 2706 tests); acceptance scripts not OK only `test_decide_guard.py` and `test_judge_calibration.py` (`behaviour.FUNCTIONS` missing; red on every base as well, not touched by this goal), and on the base exports of `git archive` five more scripts (`test_graph_loader`, `test_migration_import`, `test_rules_rule_set`, `test_run_graph_order`, `test_stored_graph_run`) that are green on the branch every time (presumably files the export leaves out; not looked into).

| Group | Finding | Commit | Tests green (reported) | Change |
|---|---|---|---|---|
| move | V-1, V-2, V-4 | b4a89111 | TC-WFM-203 (c), 204 (equal versions), 206 (d) and the rest of `test_migration_move.py`; `test_graph_migration.py`, `test_migration_two_stores.py` | `graph_migration.py`: not kept against the converted old version before it on every run; `_migrate_record` checked with `record_tables.validate` in the plan; `_not_moved` (`<what> <id>: <field> not moved`) before the comparison's differences |
| run | V-3 | e4b48926 | TC-RUN-063 (both cases), `test_core_stored_graph.py` | `core.py`: `_stored_graph` turns any error of the graph store that is no `StorageError` into `StorageError("unavailable")`, logged as a warning with its type; the library lookup stays outside |
| snapshots | V-6 | 18d02bc9 | TC-WFM-214 (both), TC-IF-203-18 to 22 (real and mock; 21 skipped), the v2 snapshot suite, `test_snapshot_graphs.py` (changed: the unmapped item is skipped now; new: named only for later versions -> not_found, a version between two named ones), `test_snapshot_store.py`, `test_library_snapshots.py` | `workflow_library.migrated_versions` replaces `migrated_version`; `snapshot_store._resolved` maps to the greatest named old version up to the item's, returns None (skipped) when no entry names table and ID; the answer gets `skipped` only when non-empty |
| small | V-7b, V-8, V-9 | 50d03186 | TC-RTB-040, TC-IF-302-15 (real and mock), TC-WFM-220 (`test_review_entry.py`), `test_migrate_documents.py` (new case) | `record_tables._migrate_entries` requires `n`; `migrate._readable_report` before `retire`; `extensions/review/entry.py` guards the seed (`review` logger) |
| runbook | V-5 | 0f97bc1c | – | `deploy/RUNBOOK.md`: real move and `retire` on the files store before `files-to-db` |

Planted defects of the fix round: `fix-round/defects.json` (ten defects, kept in the repository this time, V-10), run with `python tools/plant_defects.py specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/fix-round/defects.json`; each was caught by its new case only:

| Finding | Defect | Caught by |
|---|---|---|
| V-1 | not kept decided against the newest stored version (the old code) | TC-WFM-204 (equal versions) |
| V-2 | `migrate` record not checked before the first write | TC-WFM-203 (c) |
| V-4 | fields not moved not reported | TC-WFM-206 (d) |
| V-3 | a driver error escapes the lookup | TC-RUN-063 (driver error) |
| V-6 | an unnamed item refused again | TC-WFM-214 (a, b), TC-IF-203-22 (real) |
| V-6 | a not-kept version not mapped to the one before it | TC-WFM-214 (b), TC-IF-203-22 (real) |
| V-6 | `skipped` left out of the answer | TC-WFM-214 (a, b), TC-IF-203-22 (real) |
| V-7b | `n` not checked | TC-RTB-040 (no n), TC-IF-302-15 (real) |
| V-8 | an unreadable report reaches `remove_old_rows` | `test_retire_with_a_report_it_cannot_read_says_so_in_one_line` |
| V-9 | a failed seed stops the review | TC-WFM-220 |

LLS change log of the fix round: none beyond A-244 (every changed behaviour has its requirement or interface text there).
Not fixed, as decided (D-578): V-5 (known limit, runbook order), V-7a (fingerprint sort order: the interface text was not changed in A-244 either; open for the re-verify), V-7c (note for SWITCH), V-10 (closed by keeping the defect file).

## Second fix round (A-245, D-580, D-581, 2026-11-30)
Amendment A-245 drafted in `d5cf563f` (four acceptance cases for R-1, the V-7a interface text); not installed yet (owner: `bash tools/apply_amendment_a245.sh --do`). R-2 fixed in `ca8565bd`.

| Finding | Commit | Tests green (reported) | Change |
|---|---|---|---|
| R-1 | d5cf563f (drafts) | the drafts of `test_migration_move.py` (26 tests), `test_migration_run.py` (8), `test_migration_snapshots.py` (6), run from `red-tests/` on 5dc60cc5: OK. The new cases are green on unchanged code, as expected: the code was right and the checks had a gap | none in the code; TC-WFM-203 (d), TC-WFM-204 (A, B, A), TC-WFM-214 (c), TC-RUN-063 (library error); REQ-WFM-206, 207, 225, REQ-RUN-063 acceptance criteria and TR-MIGRATION-009 Draft |
| R-2 | ca8565bd | `test_migrate_documents.py` (new case red first with `KeyError: 'fingerprint'`, then green) | `migrate._readable_report`: a JSON object without `fingerprint` gives `refused: cannot read the report <path>: no fingerprint`, exit 1; interface line of V-8 extended |
| V-7a | d5cf563f | – | `interface.md`: the fingerprint sorts rows by `json.dumps(row, sort_keys=True)`, not by `[table, id, version]`; code and reports unchanged |

Planted defects: `fix-round/defects-a245.json` (five). Against the drafts (a copy of the file with the `red-tests/` paths), each was caught by its new case. Against the installed tests (before A-245), the V-1 and V-2 defects were NOT CAUGHT, which confirms R-1 for them; the V-6 and V-3 defects as written were also caught by tests that existed before A-245 (V-6 by `test_a_snapshot_names_the_stored_graphs_and_restores_them_as_new_versions`; V-3 by eight existing tests, because the planted text uses the raw pipeline name as graph ID and breaks every stored-graph run). The new cases still discriminate (re-verify, R-3: all four fail under their defect; a finer V-3 defect is caught too). Wording corrected in the Commit phase (R-3). `fix-round/defects.json` again caught 10 of 10, and its V-8 defect is also caught by the new R-2 case.

| Finding | Defect | Caught by |
|---|---|---|
| R-1 (V-1) | "not kept" compared with the first old version | TC-WFM-204 (A, B, A) |
| R-1 (V-2) | `migrate` records checked for version 1 only | TC-WFM-203 (d) |
| R-1 (V-6) | the smallest earlier moved version restored | TC-WFM-214 (c) |
| R-1 (V-3) | the catch moved around the library lookup | TC-RUN-063 (library error) |
| R-2 | a report without fingerprint reaches `remove_old_rows` | `test_retire_with_a_report_without_fingerprint_says_so_in_one_line` |

Regression set (`tools/regress.sh --base 5dc60cc5`, on ca8565bd): unit suite 2707 tests OK (skipped 4, expected failures 2). Only `test_decide_guard.py` and `test_judge_calibration.py` failed among the acceptance scripts (`behaviour.FUNCTIONS`, as before). On the `git archive` export of the base, `test_graph_loader`, `test_migration_import`, `test_migration_run`, `test_migration_snapshots`, `test_rules_rule_set`, `test_run_graph_order` and `test_stored_graph_run` were red, and they are OK in the worktree. The base export has no git, and `fixture_at_commit` and the rule-set diff read git. `trace_check.py`: no line changed by the draft. No real model was run.
LLS change log: the reason `no fingerprint` (R-2) is in the interface text; nothing else.

## Planted defects (TR-MIGRATION-009)
Each defect patched in for one run of its check (script outside the repository, monkeypatching `graph_migration`); the check must fail.

| Task | Defect | Check | Result |
|---|---|---|---|
| T-01 | only the newest version moved | TC-WFM-200 (files) | fails |
| T-01 | a note dropped | TC-WFM-201 | fails |
| T-01 | a derived document moved | TC-WFM-202 | fails |
| T-01 | one graph saved before the bad one is found | TC-WFM-203 (a) | fails |
| T-01 | a version moved twice on a re-run | TC-WFM-204 (again) | fails |
| T-02 | the trial writing to the live store | TC-WFM-205 (files) | fails |
| T-02 | a fingerprint of other rows accepted | TC-WFM-207 (b) | fails |
| T-02 | removal before the archive | TC-WFM-207 (c) | fails |
| T-02 | a remove of `graphs` | TC-WFM-217 | fails |
| T-02 | a removed version left behind (FileBackend.remove cutting to one version) | TC-SLY-042 (files) | fails |
| T-05 | a snapshot without graph items | TC-WFM-212 | fails |
| T-05 | a restore by pointer (a `current_versions` pointer for the graph, no new version) | TC-WFM-212 | fails |
| T-05 | a half restore (no put back of a graph) | TC-WFM-213 | fails |
| T-05 | an old item not mapped | TC-WFM-214 | fails |
| T-06 | review seeded over an old row | TC-WFM-215 | fails |
| T-06 | a `workflows` write left in `sync_skills` | TC-WFM-216 | fails |
| T-03 | an import that always adds a version | TC-WFM-209, 210 | fails (2 failures) |
| T-03 | a changed import saved without the yes | TC-WFM-210 | fails |
| T-03 | chat imported | TC-WFM-211 | fails |
| T-04 | a Core without store in the app | TC-RUN-060 | fails |
| T-04 | no `graph_unused` | TC-RUN-061, 062 (a, b), 063 | fails (4 failures) |
| T-04 | a store error raised | TC-RUN-063 | fails |
| T-04 | a run without its answer step started | TC-RUN-064 | fails |
| A-243 | a moved graph saved into the library store instead of the graph store | TC-WFM-218 | fails |
| A-243 | a trial that copies only the library store | TC-WFM-218 | fails |
| A-243 | a removal that also removes from the graph store | TC-WFM-218 | fails |
| A-243 | a restore saved into the library store | TC-WFM-219 | fails (error: the graph store's version is not found) |
| A-243 | review seeded into the library store | TC-WFM-219 | fails (error: no `review` in the graph store) |

## Findings
| Finding | Task | Covered by test |
|---|---|---|
| F-1: TC-WFM-209 compares the import with the fixtures `tests/fixtures/graphs/research.escalate@1.json` and `verify.computable@2.json`, but `tools/make_core_fixtures.py` converted every pipeline with a fixed 300 s, while the interface ("built as `tools/eval.py store_skill_graph` builds it"), `skill_converter.run_converted` and RUN's `--stored` equivalence runs (D-495) convert with the skill's own budget (research 600 s, verify_computable 240 s). The two graphs differ only in `stop.max_seconds` of the master steps `step.read`, `step.escalate` (600 vs 300) and `step.repair` (240 vs 300); the other four skills have 300 s and match. So the fixtures are not "exactly the graphs RUN's equivalence runs used" (TR-MIGRATION-003, test spec). Stop condition: a protected test seems wrong. Options: (a) amendment: fixtures of these two regenerated with the skill budget (or TC-WFM-209 compares with the graph `store_skill_graph` builds); (b) the import converts with 300 s as the fixtures do, so the stored research graph stops its loops after 300 s instead of 600 s and differs from what RUN's runs measured. Recommended: (a) | T-03 | TC-WFM-209 (protected, red for two skills) |
| F-2: with `"store": "database"` the app keeps the library (and so the old rows `workflows`, `context_graphs`, the snapshots and the seeded `review`) on the files store `data/db` (`web_app._votes_store`), but the stored graphs in the database (`_live_store`). The move, the removal and the snapshot restore work on one Storage, so on such an installation `move-documents --data data/db` would write the stored graphs into the files store, and `--database-url` would find no old rows. The owner's installation has no `"store"` setting (files: one store, checked in `deploy/setup_cfg.compose.json` and the checkout's `data/db` on 2026-11-29), so the move as built fits it. Not a stop for the tasks: an open question for the owner whether a database installation must be served (then an amendment: the move reads the old rows from the files store and writes into the live store) | T-06 | none yet (open question) |
| F-3: seeding the review graph at app start (the `register` hook) broke TRANSFER's protected TC-API-062 and 064: a start must write no graph into the live store, or the copy shows a lag. Decided by the owner (D-576): the review is seeded when the first `/review` run starts; `entry.make`'s `run` calls `ensure_review_graph` before `run_review`, and the `register` hook is gone | T-06 | TC-API-062, 064 (protected, green again); TC-WFM-215, 216 |

## Plan amendments
| Amendment | What | Decision | State |
|---|---|---|---|
| A-242 | F-1: the graph fixtures converted with the skill's own budget (`tools/make_core_fixtures.py`, commit `45260553`); the fixture guard of TR-MIGRATION-003 (`FIXTURE_COMMIT`, two docstrings) moves from `d3d449bb` to that commit | D-574 | drafted; on a scratch clone the import checks are green with the T-03 draft; install with `tools/apply_amendment_a242.sh` |
| A-243 | F-2: library store and graph store: REQ-WFM-229 to 233, TC-WFM-218, 219, interface "Two stores" (`66c1b6e1`); new `test_migration_two_stores.py`; TR-MIGRATION-001, 005, 009, 011 changed | D-575, D-577 | installed by the owner (`c7b89a25`, together with A-242); approved by the owner in the session of 2026-11-29, the Status lines of REQ-WFM-229 to 233, TR-MIGRATION-001, 003, 005, 009, 011 and the TC-WFM-218/219 box still to be set by the owner; code: see the A-243 commit |
| A-244 | Fix round of V-1 to V-4, V-6, V-7b (D-578): new cases in TC-WFM-203, 204, 206, 214, TC-RUN-063, TC-RTB-040, TC-IF-203-22 (golden 17), TC-IF-302-15; mock `if_203_graph_snapshots.py`; contracts IF-203 v4 and IF-302 v16; REQ-WFM-206, 207, 211, 225, REQ-RUN-063, REQ-RTB-040 changed, REQ-WFM-234 new; TR-MIGRATION-001, 009, 010; interface "Fix round" with U-1 to U-20; runbook order (V-5) | D-578, D-579 | drafted 2026-11-29; every new case red on f7b792a3 for its finding (mock sides green); install with `tools/apply_amendment_a244.sh` |
| A-245 | R-1 of the re-verify (D-580): acceptance cases TC-WFM-203 (d), TC-WFM-204 (A, B, A), TC-WFM-214 (c), TC-RUN-063 (library error); REQ-WFM-206, 207, 225, REQ-RUN-063 acceptance criteria extended; TR-MIGRATION-009 defect list; no golden, no contract (no joint decision); V-7a interface text in the same commit | D-580, D-581 | drafted 2026-11-30; all four cases green on 5dc60cc5 (the code was right), each caught its planted defect of `fix-round/defects-a245.json` only, none of the four caught by the installed tests; install with `tools/apply_amendment_a245.sh` |

## Stop conditions hit
| Date | Task | Condition | Escalated to | Outcome |
|---|---|---|---|---|
| 2026-11-29 | T-03 | a protected test seems wrong (F-1) | owner | decided (D-574): amendment A-242; T-03 and T-04 wait for its install |

## Unspecified behavior (decisions no requirement covers)
| Decision | Where in code | Proposed requirement or amendment |
|---|---|---|
| The report's text file starts with one line `<kind> move, <time>, fingerprint <hex>, moved | nothing moved` before the rows | `graph_migration.report_lines` | none needed if the owner agrees; REQ-WFM-210/212 name kind, time and fingerprint as report content, the interface lists only the row lines |
| Difference texts beyond the interface's list: `description: title differs`, `step <id> added`, `connection <id> added`; for an old graph with more than one version every difference except `not kept` is prefixed `version <n>: ` | `graph_migration._differences`, `_row` | REQ-WFM-211 says "every step, connection or field that differs"; the wording of these cases is not fixed. Verify: accept or name the wanted texts |
| An ID in both `workflows` and `context_graphs` is refused as `conflict` (detail `in workflows and context_graphs`), one row per table, and nothing moves | `graph_migration._plan` | REQ-WFM-208 covers a stored graph of the same name; two old graphs of one ID would become one stored graph. Unit test `test_one_id_in_both_old_tables_moves_nothing` |
| A rule-report refusal names its parts joined by `, ` as `detail` | `graph_migration._check` | interface: `{"graph", "rule", "detail"}` |
| `move-documents --trial` leaves its temporary trial store (`/tmp/mia-migration-trial-*`) and prints its path, so the owner can look into it; the reports go to `<data>/reports/migration` (also for the trial on a copy: into the copy's folder, files only, no record) | `migrate._migration_command` | none; Verify: confirm or ask for removal of the trial store |
| `retire` without `--archive` writes the archive beside the report (by default `<data>/reports/migration`, as the Terms name it) | `migrate._retire` | none |
| A removal accepts a report whose fingerprint no longer matches only when an archive with the report's fingerprint is in the archive folder and every old row left is in it (the interrupted removal of REQ-WFM-215) | `graph_migration.remove_old_rows` | none |
| The snapshot store treats a library without `graph_ids` as one of IF-203 v2 without stored graphs (no graph items, old items by pointer only): the protected `tests/helpers/snapshot_lab.py` library of `test_snapshot_store.py` has no graph operations | `snapshot_store.SnapshotStore.graphs` | none |
| An old-kind item that is gone and that no `migrate` entry names is refused before the automatic `before restore of` snapshot is written (IF-203 v4 asks only that nothing changes) | `snapshot_store._resolved` | none; unit test `test_an_unmapped_old_item_is_refused_before_anything_is_written` |
| A graph put back after a failed restore gets a `restore` record whose reason is `put back after the failed restore of <name>` | `snapshot_store._put_back` | IF-203 v4 says "saving its content from before the call as a new version"; the record's reason is not fixed |
| `WorkflowLibrary.storage` (read-only) gives the review extension the Storage to seed its graph into, because the services of the app name only the library | `workflow_library.py`, `extensions/review/entry.py` | none |
| `sync_skills` keeps its name and signature and returns `{"stored", "not_imported", "graphs", "problems"}`; `tools/sync_workflows.py` prints that list and lost `--do` | `run_workflow.sync_skills`, `tools/sync_workflows.py` | plan option "a report of the skills and their stored graphs" |
| `migrate import` prints one line per skill (`<skill>: saved|unchanged <graph> version <n>`, `<skill>: refused, <reason>`, `<skill>: differs from <graph> version <n>, nothing saved (--yes saves it)` with one line per difference below); exit 1 when any skill was refused or differs without `--yes`, the other skills still run | `migrate._import` | interface names only the command; Verify: accept the texts |
| `migrate import` reads the skills and the library beside `migrate.py` (no option for other folders) | `migrate._skill_core` | none |
| `web_app` gives the library a separate graph store only with `"store": "database"`; on files the library keeps its one Storage (two Storage objects on one folder would split the change listeners) | `web_app._workflow_library` | none; `test_web_app_live_store.py` checks both |
| `migrate.py` with both `--data` and `--database-url`: `move-documents`, `retire` and `import` take the library from the folder and the graphs from the database; `files-to-db`, `db-to-files`, `lag`, `sync` keep their meaning | `migrate._open_stores` | interface "Two stores" (D-577: unit test `test_migrate_documents.py`) |
| `graph_unused` is written only when the Core has a graph store (the app always has one; a Core without a store, as in older tests and tools, writes no field) | `core.Core._lookup` | REQ-RUN-061 speaks of the app (REQ-RUN-060); Verify: confirm |
| The answer step is the `result` step of the skill's converted pipeline; the refusal text is `the stored graph <id> version <n> lacks the answer step <step>`; when the pipeline no longer converts the check is left out and the run falls back (`not_convertible`) | `core.Core._missing_answer`, `skill_converter.answer_step` | interface names step, graph and version only |
| The old runner's record gets `graph_unused` through `RunLog.next_run_fields` (the next run started in the thread, once; a nested sub-run gets none), because `pipeline.py` must not change | `run_log.RunLog` | none |
| `run_explain show` prints `graph not used: <reason>` with ` (<graph> version <n>)` or ` (<code>)` | `run_explain.cmd_show` | none |
| Report file names use UTC time with microseconds (`20261129T101500123456Z-trial.json`) so two reports of one second do not overwrite each other | `graph_migration.write_report` | interface: `<time>-<kind>.json` |

## Decisions
- T-06: `ensure_review_workflow` and `run_workflow.workflow_of_skill` are removed (no caller left). The unit test of TC-WFM-018 lost its promotion check (`not_promotable` for the draft row): the draft row of the document form is gone, the stored graph has no lifecycle of `workflow_meta`; the structural checks of the review stay. TC-RUN-014's sync test is replaced by a test of the report (REQ-WFM-227). Verify: confirm that REQ-WFM-018 ("a library entry") is met by the stored graph.
- T-05: the restore route's keep path is now the module function `graph_api_v2.restore_version` (with `keep` and `_log`), used by `GraphWriter.restore` and by `WorkflowLibrary.restore_graph`; the route's answers are unchanged (IF-104 v1 and v2 suites, `test_graph_api_v2.py`, `test_view_backend.py` green). `workflow_library` imports `graph_api_v2` inside `restore_graph`, because the graph API imports the library.
- T-05: a graph item's way back is recorded only after its restore succeeded: a refused graph was not changed and needs no put back.
- T-01: the `migrate` record is written before the version it names (its ID `<graph>/<version>` is the next version number). A record whose version does not exist yet is "pending": a re-run finds it, writes no second record and saves the version it names. So a stored version always has its record, and a stored version without one is a conflict (REQ-WFM-207, 208).
- T-01: "same content as the version before" is decided before the write by comparing the converted version with the newest stored one (read back), so no record is written for a version the save path would not keep.
- T-01: the move calls `GraphModel._scoped` and `_first_refusal` (the save path's own first refusal) for every version before the first write (plan note of T-01); `graph_model.py` is unchanged.

## Open questions for Phase 4
- **Re-verify of the second fix round (A-245):** only `d5cf563f` (drafts, D-581), the owner's install commit of A-245, and `ca8565bd` (R-2). Check the four cases against D-580 (1) and D-581, the planted defects of `fix-round/defects-a245.json` (before the install with the `red-tests/` paths), the R-2 refusal, and the V-7a interface text against `graph_migration.fingerprint`.
- Status lines of A-245 to be set by the owner: REQ-WFM-206, 207, 225, REQ-RUN-063; TR-MIGRATION-009; the A-245 box in `test-spec.md`.
- **Re-verify of the fix round (A-244):** only the commits b4a89111, e4b48926, 18d02bc9, 50d03186 (and the drafts 0f97bc1c, installed a6846ed9). Check D-579 (the exact rules, including the IF-203 v4 change and REQ-WFM-234 instead of a sentence in REQ-WFM-226), the planted defects of `fix-round/defects.json`, and V-7a, which neither A-244 nor the fix round touched (interface text vs. JSON-text sort order of the fingerprint).
- Status lines of A-244 to be set by the owner: REQ-WFM-206, 207, 211, 225, 234, REQ-RUN-063, REQ-RTB-040; TR-MIGRATION-001, 009, 010; the A-244 box in `test-spec.md`.
- The difference texts of the table above.
- F-1 and its decision (A-242, D-574): the fixtures were regenerated with the skill's budget (`45260553`); check that only `stop.max_seconds` of research.escalate@1 and verify.computable@2 changed.
- F-2 and its decision (A-243, D-575, D-577): the combined `migrate.py` option is covered by unit tests only (`test_migrate_documents.py`, `LibraryOnFilesGraphsInTheDatabase`).
- F-3 (D-576): the review is seeded at the first `/review` run, not at the start.
- Status lines: the owner approved A-242 and A-243 in the session of 2026-11-29; REQ-WFM-229 to 233, TR-MIGRATION-001, 003, 005, 009, 011 and the TC-WFM-218/219 box are still to be set by the owner (Verify: check they are set before the verdict).
- `graph_unused` only with a graph store (table above); the answer-step refusal text; `run_explain show` line.
- TD-96, TD-97, TD-99 are settled by T-04 (REQ-RUN-062 to 064); `specs/mia/deferred.md` (protected) still lists them as moved to MIGRATION: closed at Commit.
- `web_app.py`: the block from `_db_dir` to `_live_store` moved before the Core unchanged (diff shows a move); TRANSFER's TC-API-062, 064 (no graph written at start) green in the regression set.
- The planted-defect scripts are outside the repository (`/tmp/claude-1000/mig-defects/t03.py`, `a243.py`, `t04.py`), not kept; the table above lists each result.
