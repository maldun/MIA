# High-Level Specification: G-V4.GRAPHSTORE.MIGRATION – today's graphs moved, skills imported and run from their stored graph, snapshots of stored graphs

**Status:** Draft (2026-11-28, written by the agent by delegation, D-560); the approval of the whole document is the owner's box below
**Top-level spec:** `../G-V4.GRAPHSTORE/top-level-spec.md` (FR-61, FR-62 of the group spec; FR-47 of the product spec, `specs/mia/requirements.md`)   **Owner:** Stefan Reiterer   **Date:** 2026-11-28
**Basis:** the read-only survey of 2026-11-28 (in D-562), CORE, TRANSFER and RUN as merged into `goal/v4` (`d3d449bb`), the owner's points D-561 and the delegated points D-562.

## 1. Big parts and technology
Today two forms of a graph live side by side: the old **document form** (tables `workflows`, `context_graphs`, read and written through the library, IF-203) and the **stored form** (header `graphs` with scoped steps and connections, CORE's `GraphModel`). The only old graph in the host data is `review`; `run_workflow.sync_skills` can also have written one derived document per skill (D-112). No skill has a stored graph in the live store, the app's `Core` has no `graph_store`, and snapshots know only the library kinds.

MIGRATION adds three things to N-2.3 and one switch to the app:
- **the move**: every version of every document becomes a version of a stored graph, first as a trial on a copy, with a comparison report; the old rows stay until the owner confirms that report, then an owner command archives and removes them;
- **the import**: a skill's pipeline, converted as RUN's checks convert it, becomes its stored graph once; a later import shows the differences and adds a version only after the owner agrees;
- **snapshots of stored graphs**: a snapshot names graph versions, and a restore saves the named content as a new version;
- **the switch**: the app's `Core` gets the live store, so a skill with a stored graph runs from it; the run record says which graph it used, or why it used none (TD-96, TD-99), and a stored graph without the skill's result step is refused (TD-97).

| Part (node) | Purpose | Technology | New / existing | Decided in |
|---|---|---|---|---|
| N-2.3 Workflow management | the move and its report; the import; the skill record | new module `graph_migration.py` (move, report, archive and removal) and new module `graph_import.py` (import, differences); both save through `GraphModel.save_graph` and write one `graph_changes` record per new version | new modules | D-561, D-562 |
| N-2.3 Workflow management (snapshots) | snapshots capture stored graphs and restore one as a new version | `snapshot_store.py`: kind `graphs` in the items; restore through the same keep path as the v2 restore route (rules first, unchanged content writes nothing, a `restore` entry); a pre-move item of kind `workflows` whose row is gone restores the graph version its `migrate` entry names | existing, changed (IF-203 v4, A-240) | D-561 (1), (2) |
| N-3.2 Workflows and context graphs | the record of changes carries the origin of a moved version | `graph_changes` gets the entry `migrate` `{op, source_table, source_id, source_version, source_author, source_time}` (IF-302 v16, A-241); the rules and the save path stay | existing, changed (contract text and check) | D-561 (2) |
| N-3.1 Storage layer | the trial copy; the removal of the old rows | `storage_copy.copy_records` into a throw-away files store for the trial; the removal through a backend-level operation on both backends, as TRANSFER's `cut` (no IF-102 operation) | existing, changed | D-562 (7) |
| N-2.4.1 Pipeline runner / `core.py` | a skill with a stored graph runs from it in the app; the run says which graph, or why none | `web_app.py` passes `GraphModel` over the live graph backend as `graph_store=`; `Core.run` records the reason when no stored graph is used; the stored graph's result step is checked before the run | existing, changed | D-561 (4), D-562 (5) |
| N-2.4.3 Run log | the reason field | one additive field in the run record (as RUN's `graph`, `graph_version`) | existing, changed | D-562 (7) |
| `migrate.py` (command line) | the owner's commands | `move-documents --trial` / `--real`, `retire --confirm <report>`, `import <skill>... [--yes]` | existing, extended | D-562 (7) |

### Key decisions and alternatives
| Decision | Alternatives considered | Rationale | Record |
|---|---|---|---|
| Every version of an old document becomes one version of the stored graph with the same ID, oldest first; the origin of each new version is a `migrate` entry in `graph_changes` | only the newest version | OC-1 "reads back as before ... versions"; the entry lets old snapshots restore after the removal | D-561 (2) |
| The trial copies the whole live store into a throw-away files store and moves there; the live store is compared before and after and must be unchanged | a dry run without writing | the real save path and its refusals run in the trial, so the report of the trial is the report of the real move | FR-61, D-373 |
| The report is a file (JSON and a readable text) with a fingerprint of the old rows it compared; `retire` refuses unless it is given the fingerprint of a real-move report and the old rows still match it | removal by a flag | the owner removes only what he compared (OC-1) | D-562 (7) |
| The removal writes an archive file of every old row and version first, durable, then removes the rows | removal without archive | nothing is lost if the owner wants an old row back | D-562 (7) |
| `review`: process steps become `transform` with `toolbox_id` `review_chat.run_review`, title and notes go into `description` | IF-301 amendment for a step note; archive only | owner's choice | D-561 (3) |
| Derived documents (with a `skill` key) are listed, not moved | moved as graphs of their own | they are views of a skill's pipeline (D-112); the skill's import is its graph | D-562 (3) |
| The import converts as RUN's checks do (`pipeline_graph.convert`, `bind_skill`, the latest library nodes) | a new converter | the six skills' stored-graph path was decided on exactly this graph (RUN Verify, D-495) | D-476, D-562 (2) |
| A later import compares the converted graph with the newest stored version: equal → nothing; different → the differences are shown and a version is added only with the owner's yes | always add a version | FR-62; editor changes are never overwritten silently (D-374 (2)) | D-374 |
| MIGRATION's real import covers the six skills with equivalence suites; the nine user-interface skills are imported by SWITCH | all fifteen now | the nine move onto the graph path only after SWITCH's checks (D-474) | D-562 (2) |
| Snapshot restore of a graph saves the named content as a new version | the `current_versions` pointer for graphs | no reader of the stored form honours the pointer; a new version keeps FR-57 | D-561 (1) |
| On a storage error other than `not_found` the skill runs as before and its run record names the error | the run ends with the error | an unreachable store must not stop every skill (TD-99) | D-562 (5) |
| The writers of the document form stop (`ensure_review_workflow`, `sync_skills`, `tools/eval.py`) | leave them | otherwise a removed `review` comes back at the next start | D-562 (4) |

## 2. Dependencies
| ID | Kind | What | Pin / version | Why we need it | If it fails or changes | Used by | Update policy | Contract tests (what we rely on) |
|---|---|---|---|---|---|---|---|---|
| DEP-1 | tool | Python | 3.12 (venv `/home/maldun/prog/Python/venvs/mia312`) | runs the move, the import, the snapshots | as CORE | HR-001 to HR-010 | compatible range 3.12 to < 3.15 | the whole test suite on 3.12 |
| DEP-2 | library | networkx | `networkx==3.7` (already in `requirements.txt`, D-473 (2)) | the rule report on save and on restore | as RUN | HR-004, HR-005, HR-008 | exact pin | as RUN's DEP-2 |
| DEP-3 | service | PostgreSQL | 16 under podman (throw-away container in the tests) | the move, the import and the removal on the database backend | the database checks skip | HR-001, HR-003 | as CORE | the IF-102 contract suite |
| DEP-4 | data | the owner's live data (`data/db` on the host or the volume `mia-data`) | as it is on the day of the trial | the real move | the trial shows what is there | HR-001 to HR-003 | never changed by an agent | – |
| DEP-5 | data | the 15 converted skill graphs (`tests/fixtures/graphs`), the document `review` as the extension writes it, and RUN's stored-graph baselines (D-495) | as in the repository | the checks of the move and the import | re-made from the skills | HR-002, HR-005 | exact | the import gives the fixture graph of each of the six skills |

No new dependency.

## 3. High-level requirements
Hard bounds: **none** (the data is small: one old graph on the host and at most fifteen derived documents); the time of the trial is measured and reported, no bound.

### HR-001 – The trial changes nothing real
- Kind: rule
- Parent: FR-61
- Text: The trial of the move shall run on a copy of the live store and leave every record of the live store unchanged.
- Rationale: FR-61's outcome ("nothing real changes"); D-373 (a trial on a copy first).
- Depends on: DEP-3, DEP-4
- Status: Draft

### HR-002 – One report per move
- Kind: rule
- Parent: FR-61
- Text: Each trial and each real move shall produce a report that compares every old graph with its stored graph by steps, connections and versions and names every difference besides the new names.
- Rationale: FR-61's outcome; `review`'s notes in the description are the one named difference (D-561 (3)); derived documents are listed with the graph that replaces them (D-562 (3)).
- Depends on: DEP-5
- Status: Draft

### HR-003 – Old rows stay until the owner confirms
- Kind: rule
- Parent: FR-61
- Text: The old rows shall stay until the owner removes them with the fingerprint of a real-move report whose rows are still unchanged, and the removal shall archive every old row and version before removing any.
- Rationale: FR-61 ("the old graphs remain until the owner confirms"); D-562 (7).
- Depends on: DEP-3
- Status: Draft

### HR-004 – Every old version becomes a version
- Kind: rule
- Parent: FR-61
- Text: The move shall save every version of every old graph, oldest first, as a version of the stored graph with the same ID and record its origin in a `migrate` entry.
- Rationale: OC-1 ("reads back as before", versions); the entry serves the restore of old snapshots (D-561 (2)).
- Depends on: DEP-2
- Status: Draft

### HR-005 – A skill's pipeline is imported once
- Kind: rule
- Parent: FR-62
- Text: The import shall store a skill's converted pipeline as its stored graph once, add nothing when it is unchanged, and add a version for a changed one only after showing the differences and getting the owner's yes.
- Rationale: FR-62's outcome; D-374 (2).
- Depends on: DEP-2, DEP-5
- Status: Draft

### HR-006 – Skills run from their stored graph in the app
- Kind: rule
- Parent: FR-62
- Text: The app shall run a skill with a stored graph from that graph, and the run record of a skill run that uses no stored graph shall say why.
- Rationale: FR-62 ("the run says so"); OC-3; TD-96 and TD-99 settled (D-561 (4), D-562 (5)).
- Depends on: DEP-1
- Status: Draft

### HR-007 – A stored graph without its result step is refused
- Kind: rule
- Parent: FR-62
- Text: A run from a stored graph that lacks the data step the skill's pipeline names as its result shall be refused before any model or tool call, naming the step, the graph and the version.
- Rationale: TD-97 settled (D-561 (4)); as REQ-RUN-045 for a broken rule.
- Depends on: DEP-1
- Status: Draft

### HR-008 – Snapshots capture stored graphs
- Kind: technology
- Parent: FR-47
- Text: A snapshot shall name the current version of every stored graph, and its restore shall save each named content as a new version through IF-203 v4.
- Rationale: OC-2; D-561 (1); IF-203 is frozen at G-V4, so v4 is a joint amendment (A-240).
- Depends on: DEP-2
- Status: Draft

### HR-009 – Snapshots from before the move still restore
- Kind: rule
- Parent: FR-47
- Text: The restore of a snapshot item of an old graph whose row was removed shall restore the stored version whose `migrate` entry names that row and version.
- Rationale: OC-2 ("restores either"); D-561 (2).
- Depends on: DEP-1
- Status: Draft

### HR-010 – The document form gets no new rows
- Kind: rule
- Parent: FR-61
- Text: After the move, no part of MIA shall write a row of the document form.
- Rationale: a removed `review` would come back at the next start (D-562 (4)).
- Depends on: DEP-1
- Status: Draft

## 4. Split proposal
### Nodes (decomposition)
No new node. Interfaces that change: **IF-203 v4** (snapshot items of kind `graphs`, restore as a new version; joint amendment A-240, consumers VIEW, EDIT, CONTEXT, which do not use the snapshot operations: their agreement is recorded by delegation for VIEW and asked for EDIT and CONTEXT in their sessions) and **IF-302 v16** (the `migrate` entry; A-241).

### Goals and subgoals
| Proposed goal / subgoal | Outcome it delivers | Top-level items | Why this cut | How it is checked |
|---|---|---|---|---|
| MIGRATION (this) | the move with its report, the import, skills from stored graphs, snapshots of stored graphs | FR-61, FR-62, FR-47 | D-392; kept together (D-562 (8)) | HR-001 to HR-010 by tests; the owner's trial and real move |
| retiring the document form (later, own amendment) | IF-104 v1, `graph_rules.py`, the library kinds `workflows`, `context_graphs` go | – | D-368 (2) | its own plan |
Expected tasks (step 5): the move and the report; the trial and the commands; the removal; the import and the skill record; the app switch with TD-96, TD-97, TD-99; snapshots of stored graphs; the writers of the document form.

## 5. Integration with the existing system
- New: `graph_migration.py`, `graph_import.py` (N-2.3). Changed: `snapshot_store.py`, `workflow_library.py` (kind `graphs` in the snapshot operations), `graph_api_v2.py` (the keep path offered to the snapshot restore, its answers unchanged), `record_tables.py` (the `migrate` entry), `storage_files.py`, `storage_postgres.py` (the removal operation), `migrate.py`, `core.py`, `skill_converter.py` (the result step of a stored graph), `run_log.py` (the reason field, if the shape needs it), `web_app.py` (`graph_store=`), `extensions/review/review_entry.py`, `run_workflow.py`, `tools/sync_workflows.py`, `tools/eval.py` (the import function shared with `store_skill_graph`). Contracts through the owner's script: IF-203 v4 (A-240), IF-302 v16 (A-241); `deferred.md` (TD-96, TD-97, TD-99 closed by this goal's requirements).
- Unchanged: the save path and the rules (CORE, RULES), the loader and the run (RUN), the transfer (TRANSFER), the IF-104 v1 routes (retired later).
- Protected tests to watch: G-V2.SNAPSHOT's snapshot tests (they keep their answers for the library kinds), `tests/test_review_wiring.py` (review listed in `workflows`: changes with HR-010, an amendment of a non-protected test), `tests/test_run_workflow.py` (`sync_skills`), RUN's `tests/test_core_stored_graph.py` and the TD-99 pin there.

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| The volume `mia-data` or a database holds documents the survey did not see | the real move meets an unknown shape | the trial runs on a copy of exactly that data first; a document the move cannot convert is named in the report and nothing is moved (all or nothing) |
| Two consecutive old versions with the same content | `save_graph` writes nothing for an unchanged graph, so the version numbers would differ | the report names it; HR-004's check compares versions by content and order, not by number |
| An old document breaks today's rules | it cannot be saved | the report names the graph and the rule; nothing is moved; the owner decides |
| CONTEXT's IF-301 v6 tightens `toolbox_id` to non-empty | review's steps | `review_chat.run_review` is not empty |
| A snapshot's old graph version breaks today's rules | the restore cannot save it | the whole restore rolls back and names the graph (D-561 (1)), as G-V2's restore |
| EDIT and CONTEXT must agree to IF-203 v4 | joint amendment | v4 only adds a kind and does not change their operations; asked in their sessions |

## Approval
The approval of the whole document is the owner's: tick the box (in Emacs `C-c C-c` on the line) or say so in the chat; the agent then sets the status to Approved and never before.

- [ ] Approved by maldun (owner). Date:
