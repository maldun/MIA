# Implementation log: G-V4.GRAPHSTORE.MIGRATION

Goal: G-V4.GRAPHSTORE.MIGRATION   Line of work: goal/v4.graphstore.migration   Supervision: supervised, Plan and Implement by delegation (D-560); accepted by Stefan Reiterer (owner)

Started 2026-11-29 from `plan-baseline-migration` (plan gate ticked 2026-11-28). Test runs with the venv mia312 (Python 3.12, psycopg 3); the PostgreSQL checks ran on a throw-away postgres:16 under podman. These runs are feedback, not verification.

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 The move and its report | done | 9eaed472 | TC-WFM-200 (files, PostgreSQL), 201 to 204, 206; TC-RTB-040; TC-IF-302-15 (real side); new unit tests `test_record_tables_migrate.py` (3), `test_graph_migration.py` (5) | defects of TR-MIGRATION-009 below |
| T-02 Trial, removal and the commands | done | (this commit) | TC-WFM-205 (files, PostgreSQL), 207, 208, 217; TC-SLY-042 kept green (files, PostgreSQL); SMOKE-MIGRATION-001 green on a copy of a test store (review in three versions, ctx, a derived chat document; run through a symlink `MIA` to the worktree); new unit tests `test_migrate_documents.py` (3) | runbook section "Move of the old graph documents" |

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

## Findings
| Finding | Task | Covered by test |
|---|---|---|

## Plan amendments
None.

## Stop conditions hit
| Date | Task | Condition | Escalated to | Outcome |
|---|---|---|---|---|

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
| Report file names use UTC time with microseconds (`20261129T101500123456Z-trial.json`) so two reports of one second do not overwrite each other | `graph_migration.write_report` | interface: `<time>-<kind>.json` |

## Decisions
- T-01: the `migrate` record is written before the version it names (its ID `<graph>/<version>` is the next version number). A record whose version does not exist yet is "pending": a re-run finds it, writes no second record and saves the version it names. So a stored version always has its record, and a stored version without one is a conflict (REQ-WFM-207, 208).
- T-01: "same content as the version before" is decided before the write by comparing the converted version with the newest stored one (read back), so no record is written for a version the save path would not keep.
- T-01: the move calls `GraphModel._scoped` and `_first_refusal` (the save path's own first refusal) for every version before the first write (plan note of T-01); `graph_model.py` is unchanged.

## Open questions for Phase 4
- The difference texts of the table above.
