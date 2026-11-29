# Implementation log: G-V4.GRAPHSTORE.MIGRATION

Goal: G-V4.GRAPHSTORE.MIGRATION   Line of work: goal/v4.graphstore.migration   Supervision: supervised, Plan and Implement by delegation (D-560); accepted by Stefan Reiterer (owner)

Started 2026-11-29 from `plan-baseline-migration` (plan gate ticked 2026-11-28). Test runs with the venv mia312 (Python 3.12, psycopg 3); the PostgreSQL checks ran on a throw-away postgres:16 under podman. These runs are feedback, not verification.

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 The move and its report | done | 9eaed472 | TC-WFM-200 (files, PostgreSQL), 201 to 204, 206; TC-RTB-040; TC-IF-302-15 (real side); new unit tests `test_record_tables_migrate.py` (3), `test_graph_migration.py` (5) | defects of TR-MIGRATION-009 below |
| T-02 Trial, removal and the commands | done | f0ac320b | TC-WFM-205 (files, PostgreSQL), 207, 208, 217; TC-SLY-042 kept green (files, PostgreSQL); SMOKE-MIGRATION-001 green on a copy of a test store (review in three versions, ctx, a derived chat document; run through a symlink `MIA` to the worktree); new unit tests `test_migrate_documents.py` (3) | runbook section "Move of the old graph documents" |
| T-03 The import | stopped (F-1) | – | TC-WFM-210, 211 green with the draft; TC-WFM-209 red for research and verify_computable | waits for the owner's decision on F-1; the draft `graph_import.py` is in the working tree, not committed |
| T-04 Skills run from their stored graph in the app | waiting for T-03 | – | – | depends on T-03 |
| T-05 Snapshots of stored graphs | done | (this commit) | TC-WFM-212 to 214; TC-IF-203-18 to 20 (mock and real side); TC-IF-203-21 skipped on both sides until IF-301 v6; v2 snapshot suite, `test_snapshot_store.py`, `test_library_snapshots.py`, IF-104 v1 and v2 suites, `test_view_backend.py` green; new unit tests `test_snapshot_graphs.py` (4) | |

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

## Findings
| Finding | Task | Covered by test |
|---|---|---|
| F-1: TC-WFM-209 compares the import with the fixtures `tests/fixtures/graphs/research.escalate@1.json` and `verify.computable@2.json`, but `tools/make_core_fixtures.py` converted every pipeline with a fixed 300 s, while the interface ("built as `tools/eval.py store_skill_graph` builds it"), `skill_converter.run_converted` and RUN's `--stored` equivalence runs (D-495) convert with the skill's own budget (research 600 s, verify_computable 240 s). The two graphs differ only in `stop.max_seconds` of the master steps `step.read`, `step.escalate` (600 vs 300) and `step.repair` (240 vs 300); the other four skills have 300 s and match. So the fixtures are not "exactly the graphs RUN's equivalence runs used" (TR-MIGRATION-003, test spec). Stop condition: a protected test seems wrong. Options: (a) amendment: fixtures of these two regenerated with the skill budget (or TC-WFM-209 compares with the graph `store_skill_graph` builds); (b) the import converts with 300 s as the fixtures do, so the stored research graph stops its loops after 300 s instead of 600 s and differs from what RUN's runs measured. Recommended: (a) | T-03 | TC-WFM-209 (protected, red for two skills) |

## Plan amendments
None.

## Stop conditions hit
| Date | Task | Condition | Escalated to | Outcome |
|---|---|---|---|---|
| 2026-11-29 | T-03 | a protected test seems wrong (F-1) | owner | open; T-03 and T-04 wait, T-05 and T-06 (depend on T-01 only) go on |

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
| Report file names use UTC time with microseconds (`20261129T101500123456Z-trial.json`) so two reports of one second do not overwrite each other | `graph_migration.write_report` | interface: `<time>-<kind>.json` |

## Decisions
- T-05: the restore route's keep path is now the module function `graph_api_v2.restore_version` (with `keep` and `_log`), used by `GraphWriter.restore` and by `WorkflowLibrary.restore_graph`; the route's answers are unchanged (IF-104 v1 and v2 suites, `test_graph_api_v2.py`, `test_view_backend.py` green). `workflow_library` imports `graph_api_v2` inside `restore_graph`, because the graph API imports the library.
- T-05: a graph item's way back is recorded only after its restore succeeded: a refused graph was not changed and needs no put back.
- T-01: the `migrate` record is written before the version it names (its ID `<graph>/<version>` is the next version number). A record whose version does not exist yet is "pending": a re-run finds it, writes no second record and saves the version it names. So a stored version always has its record, and a stored version without one is a conflict (REQ-WFM-207, 208).
- T-01: "same content as the version before" is decided before the write by comparing the converted version with the newest stored one (read back), so no record is written for a version the save path would not keep.
- T-01: the move calls `GraphModel._scoped` and `_first_refusal` (the save path's own first refusal) for every version before the first write (plan note of T-01); `graph_model.py` is unchanged.

## Open questions for Phase 4
- The difference texts of the table above.
- F-1 and its decision.
