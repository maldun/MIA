# Interface fixed by the red tests: G-V4.GRAPHSTORE.MIGRATION (Plan step 4, by delegation, D-570)

The names the red tests import and the answers they check. Stubs with these names are in the branch (they raise `NotImplementedError` or answer "not built yet"), so every check fails by assertion. `plan.md` repeats this list.

## `graph_migration.py` (N-2.3, new)
- `to_stored(graph_id, doc, kind="workflow") -> {"graph": <stored form>} | {"refused": {"rule", "detail"}}`: one old version in the stored form (REQ-WFM-201 to 203). A `process` step → `{"type": "transform", "toolbox_id": doc["implemented_by"]}`; a `data` step → `{"type": "data"}`; `note` and `title` leave the steps and go into `description` (`<title>\n<step>: <note>\n...`, no trailing newline; empty when neither exists); a connection without `id` gets `e<n>` (1-based position); a step of another kind is `{"rule": "node_identity", "detail": <step id>}`; a process step in a document without `implemented_by` is `{"rule": "schema_break", "detail": "toolbox_id"}`. `context_graphs` rows use `kind="context"`.
- `move_documents(storage, author="migration") -> report`: the move on one `Storage` (REQ-WFM-200, 204 to 208, 210, 211). All or nothing: every old graph is converted and checked (`graph_rule_set.rule_report`, the save path's first refusal) before the first write.
- `trial(live_backend, folder=None) -> (report, folder)`: copies every record of every table of `live_backend` into a new `FileBackend` in `folder` (default a new temporary folder outside the live root) and runs `move_documents` there (REQ-WFM-209). Report kind `trial`.
- `real_move(storage) -> report`: `move_documents` with report kind `real`.
- `fingerprint(backend) -> str`: the SHA-256 hex of `json.dumps(rows, sort_keys=True, separators=(",", ":"), ensure_ascii=False)` where `rows` is the list of `[table, id, version, data, author, time]` of every entry of `workflows` and `context_graphs` (`version` 1-based by position; `data`, `author`, `time` as the backend's entry holds them), sorted by each row's text `json.dumps(row, sort_keys=True)` (Python's default separators and `ensure_ascii`), not by `[table, id, version]`: the two orders differ from version 10 of one record on (`"…",10,` sorts before `"…",9,`) (REQ-WFM-212; text to the built order by A-245, D-580 (3), re-verify finding V-7a; reports already written stay valid).
- `write_report(report, folder) -> (json_path, txt_path)`: `<folder>/<time>-<kind>.json` and `.txt` (REQ-WFM-210).
- report (a dict): `{"kind": "trial" | "real", "time", "fingerprint", "moved": bool, "rows": [{"graph", "table", "steps": [old, new], "connections": [old, new], "versions": [old, new], "differences": [text]}], "derived": [{"document", "skill", "graph"}], "refused": [{"graph", "rule", "detail"}]}`; `graph` of a derived row is the stored graph ID or the text `not imported yet`; a `refused` row with rule `conflict` for REQ-WFM-208. Text file: one line per row, `"%s: steps %d/%d, connections %d/%d, versions %d/%d, differences %s"` with `none` or the differences joined by `; `; one line per derived row `"%s → %s"` (document → graph); one line per refused row `"refused %s: %s %s"`.
- Difference texts (REQ-WFM-211): `version <n>: not kept, same content as version <n-1>`; `description: note of <step> missing`; `step <id>: <field> differs`; `connection <id>: <field> differs`; `step <id> missing`; `connection <id> missing`.
- `remove_old_rows(storage, report_path, archive_folder) -> {"removed": [[table, id]], "archive": path}` (REQ-WFM-213 to 215, 228); refuses with `MigrationRefused(text)`, `text` starting `not a real-move report` or `the old rows changed since the report`. Writes `<archive_folder>/<time>-archive.json` = `{"fingerprint", "rows": [[table, id, version, data, author, time]]}` through a durable write (`FileBackend.put_file` style: fsync, rename, fsync of the folder) before the first `remove`; a second call with the same report after an interruption finishes the removal, writing no second archive when the first one exists with the same fingerprint.
- `MigrationRefused(Exception)`.
- `migrate` entry: `graph_changes` record `<graph>/<version>` = `{"graph", "version", "from_version": version - 1, "kind": "migrate", "entries": [{"n": 1, "op": "migrate", "source_table", "source_id", "source_version", "source_author", "source_time"}]}`, written with `expected_version=0` (REQ-WFM-205).

## `graph_import.py` (N-2.3, new)
- `import_skill(core, skill_name, store, agree=False, author="import") -> {"status", "graph", "version", "differences", "reason"}` (REQ-WFM-216 to 219, 221). `store` is a `GraphModel`; no skill record is written (D-571). `status`: `saved` (first import or a changed one with `agree=True`), `unchanged`, `differs` (nothing saved; `differences` a list of `{"what": "step" | "connection", "id", "change": "added" | "removed" | "changed", "fields": [names]}`), `refused` (`reason` text: `<skill> stays on the old runner until G-V4.GRAPHAPI.SWITCH`, or the converter's reason). The converted graph is built as `tools/eval.py store_skill_graph` builds it (`pipeline_graph.convert`, `bind_skill`, `skill_converter._latest_nodes`); `store_skill_graph` calls `import_skill` afterwards (T-task, not a test).
- `UI_SKILLS`: the nine user-interface skills (from `skill_converter`).

## Snapshots (N-2.3, IF-203 v4)
- `WorkflowLibrary(storage, ...).snapshot(name, account)` adds `{"kind": "graphs", "id", "version"}` per stored graph; `restore_snapshot(name, account)` restores graph items as new versions with a `restore` entry (`graph_changes` record `<graph>/<version>`, kind `restore`, one entry `{"n": 1, "op": "restore", "target": <version>, "before": None, "after": None, "reason": "restore of <name>"}`), old-kind items through the `migrate` entry, and raises `WorkflowLibraryError("invalid", rule=<rule>, detail={"graph", "version"})` on a broken rule after putting back. `snapshot_store.KINDS` keeps its four kinds; the graph items are added beside them.

## Run (N-2.4.1)
- `graph_model.live_store(backend, author="mia") -> GraphModel`: the one function `web_app.py` calls for its Core's `graph_store=` (REQ-RUN-065, TR-MIGRATION-008).
- Run record field `graph_unused`: `{"reason": "none_stored"}`, `{"reason": "variant"}`, `{"reason": "ask_user" | "not_convertible", "graph", "version"}`, `{"reason": "store_error", "detail": <StorageError code, or "unavailable" for any other error of the store (A-244)>}`; absent on a run from a stored graph (REQ-RUN-061 to 063).
- A stored graph without the answer step: `RunResult.status` `refused`, `error` containing the step ID, the graph ID and `version <n>` (REQ-RUN-064).

## The review extension (REQ-WFM-226)
- `extensions/review/review_entry.ensure_review_graph(storage, author="library") -> bool`: saves stored `review` (as `to_stored("review", review_workflow())` gives it) only when neither `workflows/review` nor stored `review` exists; `ensure_review_workflow` no longer writes `workflows`.

## Commands (`migrate.py`)
- `python -m MIA.migrate move-documents --trial | --real (--data DIR | --database-url URL) [--reports DIR]`: prints the report's text lines, exit 0 when moved, 1 when refused.
- `python -m MIA.migrate retire --report PATH (--data DIR | --database-url URL) [--archive DIR]`: exit 1 with the refusal text.
- `python -m MIA.migrate import SKILL... [--yes] (--data DIR | --database-url URL)`.

## Two stores (amendment A-243, D-575, Draft; REQ-WFM-229 to 233, TC-WFM-218, 219)
The library store holds the old rows, the snapshots and the other library tables; the graph store holds the stored graphs and their `graph_changes` records. Every new parameter is optional: left out (`None`), the graph store is the library store, and every answer above stays as it is (files installations, TC-WFM-200 to 217).
- `move_documents(storage, author="migration", kind="real", graphs=None) -> report`: the old rows and the fingerprint from `storage`; the stored graphs, the derived rows' lookup and the `migrate` records in `graphs` (REQ-WFM-229).
- `real_move(storage, graphs=None) -> report`: `move_documents` with report kind `real` on the two stores.
- `trial(library_backend, folder=None, graph_backend=None) -> (report, folder)`: copies every record of every table of `library_backend`, then of `graph_backend`, into one new `FileBackend` in `folder`, and runs `move_documents` there on that one store (REQ-WFM-230). The report's fingerprint is the one of the library store's old rows.
- `remove_old_rows(storage, report_path, archive_folder)`: unchanged signature; `storage` is the library store; the graph store is not opened (REQ-WFM-231).
- `WorkflowLibrary(storage, ..., graphs=None)`: snapshot records in `storage`; graph items, `graph_ids`, `newest_graph_version`, `migrated_version` and `restore_graph` (with its `restore` record) on `graphs` (REQ-WFM-232). Property `graph_storage`: the Storage of the stored graphs (`graphs`, or `storage` when left out); `storage` stays the library's.
- `extensions/review/review_entry.ensure_review_graph(storage, author="library", graphs=None) -> bool`: the old `workflows/review` looked up in `storage`, the stored `review` looked up in and saved into `graphs` (REQ-WFM-233). The review extension calls it with `services.library.storage` and `services.library.graph_storage`.
- `web_app.py`: the library gets `graphs=Storage(_live_store)` when `"store"` is `"database"`; on files it stays one store.
- `python -m MIA.migrate move-documents | retire` with `--data DIR` and `--database-url URL` together: the library store is the files store in `DIR`, the graph store the database. `move-documents` and `--trial` work on both; `retire` removes from `DIR` only. Either option alone is one store as before.

## Fix round (amendment A-244, D-578, D-579, Draft)
The answers of the Verify findings V-1 to V-4, V-6, V-7b, V-8, V-9; every answer above that this section does not name stays as it is.
- **Not kept on every run (V-1, REQ-WFM-207):** an old version whose converted content equals the converted content of the old version before it is not kept, on the first run and on every later one; it gets no `migrate` record and no stored version. The report row keeps `version <n>: not kept, same content as version <n-1>`.
- **Record refusals before the first write (V-2, REQ-WFM-206):** the plan builds each version's `migrate` record and checks it with `record_tables.validate("graph_changes", ...)`; a refusal is a `refused` row `{"graph", "rule": "schema", "detail": <field>}` and nothing is written.
- **Driver errors (V-3, REQ-RUN-063):** an error of the graph store that is not a `StorageError` (for example `psycopg.OperationalError`, `ConnectionError`) during the lookup counts as `StorageError("unavailable")`; it is logged as a warning with its class and text.
- **Fields not moved (V-4, REQ-WFM-211):** a field of an old step other than `id`, `kind`, `note`, of a connection other than `id`, `from`, `to`, `data`, or of the document other than `id`, `nodes`, `edges`, `title`, `implemented_by` gives the difference `step <id>: <field> not moved`, `connection <id>: <field> not moved` (`<id>` the stored connection ID, `e<n>` when the old one had none) or `graph: <field> not moved`. Order: these first (steps in document order, then connections, then the document; fields sorted by name), then the differences of the stored comparison. With more than one old version each is prefixed `version <n>: ` as before.
- **Restore of old items (V-6, REQ-WFM-225; IF-203 v4 golden 17):** an old-kind item whose record is gone restores the stored version whose `migrate` entry names its table, ID and the greatest old version up to the item's; an item whose table and ID no `migrate` entry names is skipped. `restore_snapshot` answers `{"kept_as": <name>, "skipped": [item, ...]}`, with `skipped` only when an item was skipped (otherwise `{"kept_as"}` as before); a skipped item changes nothing. `not_found` with the item stays for an item whose table and ID are named only for later old versions. `WorkflowLibrary.migrated_versions(table, id) -> {old version: stored version}` replaces `migrated_version`.
- **`n` of the `migrate` entry (V-7b, REQ-RTB-040, IF-302 v16 golden 6):** an entry without `n` is `{"rule": "schema", "detail": "n"}`; its value is not checked (the mock's rule).
- **`retire --report` (V-8):** a missing or unreadable report file, or one that is not JSON, prints one line `refused: cannot read the report <path>: <reason>` and exits 1; nothing is changed. A JSON object without `fingerprint` gives the same line with the reason `no fingerprint` (R-2, D-580).
- **Review seed (V-9, REQ-WFM-234):** the review extension calls `ensure_review_graph` inside a guard; any exception is logged as one warning (`review: the stored review graph was not seeded: <error>`) and the review runs on.
- **Runbook (V-5, known limit):** `deploy/RUNBOOK.md`, section "Move of the old graph documents": the real move and `retire` run on the files store before `files-to-db` (D-553); the two-store trial counts old rows twice when both stores hold them.

### Texts the owner sees (U-1 to U-20 of `implementation-log.md` and two review items, accepted as built, D-578)
- U-1: the report's text file starts with `<kind> move, <time>, fingerprint <hex>, moved | nothing moved`, then the row lines.
- U-2: further difference texts: `description: title differs`, `step <id> added`, `connection <id> added`; with more than one old version every difference except `not kept` is prefixed `version <n>: `.
- U-3: an ID in both `workflows` and `context_graphs` is refused as `conflict` with detail `in workflows and context_graphs`, one row per table; nothing moves.
- U-4: a rule-report refusal names its parts joined by `, ` as `detail`.
- U-5: `move-documents --trial` leaves its trial store (`<tmp>/mia-migration-trial-*`) and prints its path; the reports go to `<data>/reports/migration`.
- U-6: `retire` without `--archive` writes the archive beside the report.
- U-7: a removal accepts a report whose fingerprint no longer matches only when an archive with the report's fingerprint is in the archive folder and every old row left is in it (REQ-WFM-215).
- U-8: a library without `graph_ids` (IF-203 v2) has no graph items; old items restore by pointer only.
- U-9: an old item that `restore_snapshot` cannot resolve (`not_found`) is refused before the automatic `before restore of` snapshot is written; a skipped item (A-244) does not stop the restore.
- U-10: a graph put back after a failed restore gets a `restore` record with reason `put back after the failed restore of <name>`.
- U-11: `WorkflowLibrary.storage` (read only) is the library's Storage.
- U-12: `sync_skills` returns `{"stored", "not_imported", "graphs", "problems"}`; `tools/sync_workflows.py` prints it and has no `--do`.
- U-13: `migrate import` prints `<skill>: saved|unchanged <graph> version <n>`, `<skill>: refused, <reason>`, `<skill>: differs from <graph> version <n>, nothing saved (--yes saves it)` with one line per difference below; exit 1 when a skill was refused or differs without `--yes`, the others still run.
- U-14: `migrate import` reads the skills and the library beside `migrate.py`.
- U-15: the library gets a separate graph store only with `"store": "database"`.
- U-16: `graph_unused` is written only when the Core has a graph store (the app always has one).
- U-17: the answer step is the `result` step of the skill's converted pipeline; refusal text `the stored graph <id> version <n> lacks the answer step <step>`; when the pipeline no longer converts the check is left out (`not_convertible`).
- U-18: the old runner's record gets `graph_unused` through `RunLog.next_run_fields` (the next run started in the thread, once).
- U-19: `run_explain show` prints `graph not used: <reason>` with ` (<graph> version <n>)` or ` (<code>)`.
- U-20: report files are named by UTC time with microseconds (`20261129T101500123456Z-trial.json`).
- Review item 1: `move-documents --database-url` alone needs `--reports`.
- Review item 2: a refused move writes no comparison rows; the refusals are listed instead (REQ-WFM-210).
