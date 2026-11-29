# Interface fixed by the red tests: G-V4.GRAPHSTORE.MIGRATION (Plan step 4, by delegation, D-570)

The names the red tests import and the answers they check. Stubs with these names are in the branch (they raise `NotImplementedError` or answer "not built yet"), so every check fails by assertion. `plan.md` repeats this list.

## `graph_migration.py` (N-2.3, new)
- `to_stored(graph_id, doc, kind="workflow") -> {"graph": <stored form>} | {"refused": {"rule", "detail"}}`: one old version in the stored form (REQ-WFM-201 to 203). A `process` step → `{"type": "transform", "toolbox_id": doc["implemented_by"]}`; a `data` step → `{"type": "data"}`; `note` and `title` leave the steps and go into `description` (`<title>\n<step>: <note>\n...`, no trailing newline; empty when neither exists); a connection without `id` gets `e<n>` (1-based position); a step of another kind is `{"rule": "node_identity", "detail": <step id>}`; a process step in a document without `implemented_by` is `{"rule": "schema_break", "detail": "toolbox_id"}`. `context_graphs` rows use `kind="context"`.
- `move_documents(storage, author="migration") -> report`: the move on one `Storage` (REQ-WFM-200, 204 to 208, 210, 211). All or nothing: every old graph is converted and checked (`graph_rule_set.rule_report`, the save path's first refusal) before the first write.
- `trial(live_backend, folder=None) -> (report, folder)`: copies every record of every table of `live_backend` into a new `FileBackend` in `folder` (default a new temporary folder outside the live root) and runs `move_documents` there (REQ-WFM-209). Report kind `trial`.
- `real_move(storage) -> report`: `move_documents` with report kind `real`.
- `fingerprint(backend) -> str`: the SHA-256 hex of `json.dumps(rows, sort_keys=True, separators=(",", ":"), ensure_ascii=False)` where `rows` is the sorted list of `[table, id, version, data, author, time]` of every entry of `workflows` and `context_graphs` (`version` 1-based by position; `data`, `author`, `time` as the backend's entry holds them) (REQ-WFM-212).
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
- `graph_model.live_store(backend, author="mia") -> GraphModel`: the one function `web_app.py` calls for its Core's `graph_store=` (REQ-RUN-060, TR-MIGRATION-008).
- Run record field `graph_unused`: `{"reason": "none_stored"}`, `{"reason": "variant"}`, `{"reason": "ask_user" | "not_convertible", "graph", "version"}`, `{"reason": "store_error", "detail": <StorageError code>}`; absent on a run from a stored graph (REQ-RUN-061 to 063).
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
