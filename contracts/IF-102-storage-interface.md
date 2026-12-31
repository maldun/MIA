# IF-102 – Storage interface, v12

Owner (provider): N-3 Database (after G-V4.KOKORO: the storage layer of the core)   Consumers: N-2 Backend, and every agent built on the core (v10)   Decided by: N-0   Mock complexity: 2 (in-memory fake)   Suite: `tests/acceptance/contract/test_if_102_storage.py`, v11 and v12 `tests/acceptance/contract/test_if_102_v11_storage.py`

The only door to the shared state. Python calls on a storage client (the real one is the Storage layer on files or on PostgreSQL).

## Operations
| Name | Input | Output | Notes |
|---|---|---|---|
| `put(table, id, doc, author, expected_version=None)` | table name, record id, document, account name | `{"version": n}` | every put is a new immutable version, counted from 1 per record; `expected_version` must equal the current version, else `conflict` |
| `get(table, id, version=None)` | | `{"id","version","author","time","doc"}` | latest version if none given |
| `history(table, id)` | | list of `{"version","author","time"}`, oldest first | |
| `ids(table)` | | sorted list of ids | |
| `delete(table, id, author)` | | nothing | only for the tables whose definition allows it (IF-301, IF-302: `history`, `memory`, `tasks`, `memos`, `skill_runs`); refused with `immutable` for the others, `workflows` and `context_graphs` among them |
| `categories()` | | list of the vote categories, in their order: `answer_quality`, `reactions`, `character_behaviour`, `service` | read from the record tables (IF-302) inside N-3, so a consumer imports nothing of IF-302 (D-162) |
| `subscribe(table, callback)` | | a function that unsubscribes | `callback({"table","id","version","author"})` after every write; a delete is a write and is told with `"version": None` and the deleting account as `author`; a refused put or delete tells nothing |

Tables: the tables of IF-301 (`workflows`, `context_graphs`, **[v9]** and the record tables `graphs`, `graph_nodes`, `graph_edges`, `context_nodes`, `context_edges`, `skills`, versioned and not deletable) and IF-302 (`history`, `memory`, `votes`, `tasks`, `memos`, `accounts`, `presets`, `gestures`, `runs`, `source_trust`, `cases`, `behaviours`, `workflow_meta`, `reports`, **[v4]** `skill_runs`, **[v5]** `transform_meta`, **[v6]** `transforms`, **[v7]** `current_versions`, **[v8]** `snapshots`); their definitions decide the document rules and whether a record may be deleted.

## Agents' tables and name spaces [v10]
**No new operation; the layer is built differently (G-V4.KOKORO, A-321, owner 2026-12-13; FR-114, FR-121, finding 3).**
- The layer is built with the table sets of the agent (`Storage(backend, tables=[TableSet, …])`, IF-407) instead of loading MIA's record tables by name. The core's own tables (IF-301 and the core tables of IF-302: graphs, versions, edit records, arrangements, snapshots, current versions, transforms and trust, runs, reports, source trust) need no registration. `table_definitions(tables)` and `validate(table, doc, tables)` take the sets as arguments and keep no registry of their own.
- `categories()` is read from the registered sets, in their order (MIA's four are the categories of her set); a store with no set offers none.
- Own records per agent (IF-407, D-972): an agent's own tables are kept apart from those of another agent on the same store, by a name space; the core's tables are shared. The empty name space is MIA's: her records keep their names and stored form, nothing is converted (FR-118). The store's change notices of an agent's own table reach that agent only; those of the core's tables reach every agent.
- The layer owns its clock (`utc_now`) and imports nothing of MIA (it imported `chat_log` before).
- A table that a core table or another set of the same layer already holds is a `ValueError("tables of another set: …")` at construction; a table nobody defines is `unknown_table` as before.

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| unknown table | `StorageError("unknown_table")` | nothing changed |
| unknown id or version; **[v12]** also an id no record can have (the two rows on `invalid`/`schema`), in `get`, `history` and `delete` | `not_found` | nothing changed |
| `expected_version` differs from the current version | `conflict` with `detail.current` | nothing changed |
| delete on a table that is not deletable | `immutable` | nothing changed |
| a workflow breaks a graph rule | `invalid` with `rule` in `node_identity`, `adjacent_data_nodes`, `adjacent_process_nodes`, `session_stopping_criterion`, `cycle` (detail: the cycle as ids) | nothing stored, no version consumed |
| a text with a NUL character or a lone surrogate (U+D800 to U+DFFF; in the document, its keys or the id), a number that is not finite (NaN, inf) or an id that is not text (A-65) | `invalid` with `rule` `schema` | nothing stored, no version consumed |
| **[v12]** an id whose percent-encoded form (`urllib.parse.quote(id, safe="")`) is longer than 250 characters | `invalid` with `rule` `schema` | nothing stored, no version consumed; the same on every backend |

## Bounds
| Quantity | Bound | Source |
|---|---|---|
| change notification to a subscriber | at most 2 s | REQ-DB-006 |
| a stored version | never changes after it is written | REQ-DB-003 |

## Golden examples
1. Typical: `put("workflows","lookup",doc,"anna")` gives version 1; a second put gives version 2; `get(...,version=1)` returns the first document unchanged.
2. Failure: a workflow with an edge between two data nodes is refused with rule `adjacent_data_nodes`; `ids("workflows")` is unchanged.
3. Edge: `p->d->p` (process, data, process) is a `cycle` of `["p","d","p"]`; a self-loop `a->a` between two process nodes is `adjacent_process_nodes`, not a cycle; `expected_version=0` on a new record is accepted.
4. Delete: a subscriber of `memos` hears `delete("memos","m","ben")` as `{"table":"memos","id":"m","version":None,"author":"ben"}`; a second delete of `m` is `not_found` and tells nothing.
5. Categories: `categories()` gives `["answer_quality","reactions","character_behaviour","service"]`, and a vote of each category is accepted.

## Version history
| Version | Date | Change | Amendment |
|---|---|---|---|
| v0 | 2026-10-25 | first draft | – |
| v1 | 2026-10-26 | tables `runs` (run results with workflow version, model pin and benchmark version) and `source_trust` added, as IF-302 defines them (finding F-5) | 9 |
| v2 | 2026-10-31 | a delete is told to the subscribers with version None (golden 4, TC-IF-102-09; D-158, N-3.1 Verify F7); the tables and the delete rule follow the definitions of IF-301 and IF-302 (D-67 decision 2, D-69; N-3.1 Verify F12). The mock refuses delete for the graph tables only (complexity 2). `categories()`, the vote categories (golden 5, TC-IF-102-10; D-162) | A-59 |
| v3 | 2026-10-31 | values that not every backend keeps alike are refused with `invalid`/`schema`: NUL, numbers that are not finite, ids that are not text (TC-IF-102-11; D-168, N-3.1 re-verification R3a) | A-65 |
| v4 | 2026-11-08 | the table list names `skill_runs` (IF-302 v8); no new operation: the run records of an account are found by `ids` and `get` and removed by `delete`, which is told with version None (TC-IF-102-12; owner 2026-11-08, D-302) | A-141 |
| v5 | 2026-11-11 | the table list names `transform_meta` (IF-302 v10); no new operation | A-110 |
| v6 | 2026-11-11 | the table list names `transforms` (IF-302 v11); no new operation | A-112 |
| v7 | 2026-11-18 | the table list names `current_versions` (IF-302 v13); no new operation: the pointer is written with `put` and read with `get`; the PostgreSQL schema gets one more table of the generic versioned record shape | A-121 |
| v8 | 2026-11-18 | the table list names `snapshots` (IF-302 v14); no new operation; the PostgreSQL schema gets one more table of the generic versioned record shape | A-161 |
| v9 | 2026-11-22 | text only: the table list names the record tables of IF-301 (`graphs`, `graph_nodes`, `graph_edges`, `context_nodes`, `context_edges`, `skills`), which the storage layer has served since IF-301 v2 and v3 (`table_definitions()`); no new operation, no change of behaviour, the suite is unchanged (G-V4.GRAPHSTORE.TRANSFER survey; owner 2026-11-22, D-464) | A-186 |
| v10 | 2026-12-13 | built with the agent's table sets, categories from the registered sets, name spaces per agent, own clock, no import of MIA; no new operation; the suite of IF-102 is unchanged, the new behaviour is checked by TC-IF-407-01 to 04 and TC-IF-411-03 (G-V4.KOKORO; owner 2026-12-13) | A-321 |
| v11 | 2026-12-31 | a text with a lone surrogate is refused with `invalid`/`schema` like a NUL: no backend can write it, and the files store raised an encoding error (a 500 of the create route); no new operation; TC-IF-102-013 in `test_if_102_v11_storage.py`, the suite of the earlier versions is unchanged | A-412 |
| v12 | 2026-12-31 | an id too long for the name of a file (255 bytes with `.json`) is refused with `invalid`/`schema` on every backend: the files store raised an operating system error (a 500 of the save route) after a part of the graph was written; reading an id no record can have is `not_found`, not an encoding error; no new operation; TC-IF-102-014 | A-413 |
