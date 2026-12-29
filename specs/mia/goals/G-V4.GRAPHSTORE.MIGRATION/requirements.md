# Requirements: G-V4.GRAPHSTORE.MIGRATION (low level, new items)

**Top-level spec:** `specs/mia/goals/G-V4.GRAPHSTORE/top-level-spec.md` (FR-61, FR-62; FR-47 of `specs/mia/requirements.md`)   **High-level spec:** `high-level-spec.md` of this folder (HR-001 to HR-010, reviewed by group by delegation, D-563)   **Status:** Approved by the owner in batch in Emacs, 2026-11-29 (written by the agent by delegation, D-560); REQ-WFM-206, 207, 211, 225, REQ-RUN-063, REQ-RTB-040 changed and REQ-WFM-234 new by amendment A-244 (D-578, D-579), approved by the owner 2026-11-30; acceptance criteria of REQ-WFM-206, 207, 225, REQ-RUN-063 extended by amendment A-245 (D-580, D-581), Draft until the owner approves   **Plan baseline:** –

<!-- Where they go at the merge: groups MV, TR, RM (the commands), IM, SN, DW into N-2.3 (REQ-WFM); the removal operation of the backends (RM) into N-3.1 (REQ-SLY);
     the `migrate` entry (IF) into N-3.3 (REQ-RTB, with REQ-RTB-011); the run in the app (SW) into N-2.4.1 (REQ-RUN).
     Number blocks (D-564): EDIT and CONTEXT number in parallel on their branches, so this goal uses REQ-WFM-200 and up, REQ-SLY-040 and up,
     REQ-RTB-040 and up, REQ-RUN-060 and up, and the same numbers for its checks (TC-WFM-200 ..., TC-SLY-042 ..., TC-RTB-040 ..., TC-RUN-060 ...).
     Requirements in force that stay as they are: CORE's save path (REQ-WFM-144 to 159), RUN's stored-graph path (REQ-RUN-040 to 048), G-V2.SNAPSHOT's
     snapshot operations for the library kinds (REQ-WFM-061 to 066), TRANSFER's move, sync and format marker (REQ-SLY-016 to 039).
     Not here: retiring the IF-104 v1 routes and the document form's reading code (D-368 (2), D-562 (6)); the nine user-interface skills on the graph path (SWITCH). -->

**Moved at the merge (2026-12-01, plan.md "At the merge"):** the requirements are now in the node files: REQ-WFM-200 to 219 and 221 to 234 in `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/requirements.md` (with the terms of this file), REQ-SLY-040 in `specs/mia/nodes/N-3-database/nodes/N-3.1-storage-layer/requirements.md`, REQ-RTB-040 in `specs/mia/nodes/N-3-database/nodes/N-3.3-memories-history-feedback/requirements.md`, REQ-RUN-061 to 065 in `specs/mia/nodes/N-2-backend/nodes/N-2.4-workflow-execution/nodes/N-2.4.1-pipeline-runner/requirements.md` (REQ-RUN-065 renumbered from 060, D-582, A-246), each in the section "Iteration 4 (goal G-V4.GRAPHSTORE.MIGRATION ...)". HR-001 to HR-010 stay in `high-level-spec.md`. The node files are the source from now on (they win over this file for the same ID); this file stays as the record of the goal.

## Terms
| Term | Meaning |
|---|---|
| old graph | a record of the table `workflows` or `context_graphs` (the document form `{nodes, edges, ...}`), with all its versions |
| old rows | every version of every record of `workflows` and `context_graphs` in one store |
| derived document | an old graph whose newest version has a key `skill` (written by `run_workflow.sync_skills`, D-112) |
| stored graph | a graph in CORE's stored form (header `graphs`, scoped steps and connections), read and saved through `GraphModel` |
| the move | the conversion of every old graph that is not a derived document into versions of a stored graph with the same ID |
| trial | the move run on a copy of the live store in a new throw-away files store |
| real move | the move run on the live store |
| report | the result of a trial or a real move: a JSON file and a readable text file of the same content (`<data>/reports/migration/<time>-<trial or real>.json` and `.txt`) |
| fingerprint (of old rows) | the SHA-256 of the canonical JSON (sorted keys, no spaces) of the list of `[table, id, version, data, author, time]` of the old rows, sorted by table, id and version |
| new names | what the move adds or moves by rule: connection IDs `e1`, `e2`, ... where a connection had none, `toolbox_id` on a transform step, the scope of step and connection IDs, the title and the notes moved into `description` |
| `migrate` entry | the entry `{"n", "op": "migrate", "source_table", "source_id", "source_version", "source_author", "source_time"}` of a `graph_changes` record |
| import | storing a skill's pipeline, converted and bound as RUN's checks convert it (`pipeline_graph.convert`, `bind_skill`, the latest library nodes), as the stored graph `<pipeline name>@<pipeline version>` |
| the six skills | research, plan_question, verify_claim, verify_computable, extract_claims, extract_claims_rules (`SUITE_OF`) |
| the nine user-interface skills | the skills `skill_converter` keeps on the old runner as part of the user interface (chat, check_speech, memory_write, review_abstract, review_full, review_keywords, review_section, review_summary, summarize) |
| answer step | the data step the skill's pipeline names as the one that holds the skill's answer (`skill_converter`'s result node) |
| graph item (of a snapshot) | an item `{"kind": "graphs", "id", "version"}` of a snapshot record |
| library store | the store that holds the library: the old rows, the snapshots and the other tables of the library (`data/db`, `web_app._votes_store`) |
| graph store | the store that holds the stored graphs and their `graph_changes` records (`web_app._live_store`): the library store on a files installation, the PostgreSQL database with `"store": "database"` (A-243, D-575) |

## Groups
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 1 | MV | The move: every old version becomes a version of a stored graph (HR-004) | REQ-WFM-200, REQ-WFM-201, REQ-WFM-202, REQ-WFM-203, REQ-WFM-204, REQ-WFM-205, REQ-WFM-206, REQ-WFM-207 |
| 2 | TR | Trial, real move and report (HR-001, HR-002) | REQ-WFM-208, REQ-WFM-209, REQ-WFM-210, REQ-WFM-211, REQ-WFM-212 |
| 3 | RM | The old rows stay until the owner removes them (HR-003) | REQ-WFM-213, REQ-WFM-214, REQ-WFM-215, REQ-WFM-228, REQ-SLY-040 |
| 4 | IM | A skill's pipeline is imported once (HR-005) | REQ-WFM-216, REQ-WFM-217, REQ-WFM-218, REQ-WFM-219, REQ-WFM-221 |
| 5 | SW | Skills run from their stored graph in the app, and the run says why not (HR-006, HR-007) | REQ-RUN-065, REQ-RUN-061, REQ-RUN-062, REQ-RUN-063, REQ-RUN-064 |
| 6 | SN | Snapshots of stored graphs (HR-008, HR-009) | REQ-WFM-222, REQ-WFM-223, REQ-WFM-224, REQ-WFM-225 |
| 7 | DW | The document form gets no new rows (HR-010) | REQ-WFM-226, REQ-WFM-227, REQ-WFM-234 (A-244, Draft) |
| 8 | IF | The `migrate` entry in the record of changes (IF-302 v16, A-241) | REQ-RTB-040 |
| 9 | TS | The library and the stored graphs in two stores (HR-001, HR-003, HR-004, HR-008, HR-010; A-243, Draft) | REQ-WFM-229, REQ-WFM-230, REQ-WFM-231, REQ-WFM-232, REQ-WFM-233 |

## Group MV – the move

### REQ-WFM-200 – Every old version becomes a version
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move runs, Workflow management shall save each version of each old graph that is not a derived document, oldest first, as the next version of the stored graph with the old graph's ID.
- Rationale: refines HR-004; OC-1 ("reads back as before", with its versions)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store with `review` in three versions and a context graph `ctx` in one gives stored graphs `review` with versions 1 to 3 and `ctx` with version 1 (exact); version n of `review` is made from old version n
- Verified by: TC-WFM-200
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-201 – A process step becomes a transform with the graph's code
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move converts a step of kind `process`, Workflow management shall make it a step of type `transform` whose `toolbox_id` is the old graph's `implemented_by`.
- Rationale: refines HR-004; owner's choice for `review` (D-561 (3)): its steps are carried out by `review_chat.run_review`; a transform needs a `toolbox_id` (IF-301)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: `review` as the extension writes it gives 8 transform steps, each with `toolbox_id` `review_chat.run_review`, and its 9 data steps stay of type `data` with the same IDs (exact)
- Verified by: TC-WFM-201
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-202 – Title and notes go into the description
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move converts an old version, Workflow management shall write the old title and one line `<step ID>: <note>` per step note into the stored graph's `description`.
- Rationale: refines HR-004 and HR-002; workflow steps are closed (IF-301), so the notes have no other place; owner's choice (D-561 (3))
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the description of `review` version 1 is `Literature review` followed by 17 lines, the first `<first step ID>: <its note>` as in `STAGES` (exact text); a version without title and notes gives an empty description
- Verified by: TC-WFM-201
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-203 – Connections keep their order and get IDs
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move converts a connection without an ID, Workflow management shall give it the ID `e<n>`, n being its position in the old list counted from 1.
- Rationale: refines HR-004; as `graph_tables.from_document` does today; stored connections need IDs (IF-301)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the 16 connections of `review` become `e1` to `e16` in the old order with the same ends (exact); a connection that had an ID keeps it
- Verified by: TC-WFM-201
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-204 – Derived documents are listed, not moved
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move meets a derived document, Workflow management shall list it in the report with its skill and that skill's stored graph, or `not imported yet`, instead of converting it.
- Rationale: refines HR-002; a derived document is a view of a skill's pipeline (D-112); the skill's import is its graph (D-562 (3))
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store with derived documents of verify_claim (imported) and chat (not imported) gives no stored graph for either document and two report rows: `verify_claim → verify.single@1`, `chat → not imported yet` (exact)
- Verified by: TC-WFM-202
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-205 – Each moved version names its origin
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move saves a version, Workflow management shall write the `graph_changes` record of that version with kind `migrate` and one `migrate` entry naming the old table, ID, version, author and time.
- Rationale: refines HR-004 and HR-009 (D-561 (2)); the old author and time stay readable after the old rows are removed
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the record `review/2` holds `kind` `migrate` and one entry with `source_table` `workflows`, `source_id` `review`, `source_version` 2 and the old author and time of that version (exact)
- Verified by: TC-WFM-200
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-206 – All or nothing
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: If any old graph cannot be converted, breaks a rule of IF-301, or has a version whose `migrate` record the record tables would refuse (IF-302 v16), then Workflow management shall save no version of any graph, naming each such graph with its rule in the report.
- Rationale: refines HR-002 and HR-004; the risk "an old document breaks today's rules" of the high-level spec; the owner decides before anything moves
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store with `review` and a document `bad` with a step of kind `loop` saves nothing (no header, no step record, no `graph_changes` record) and its report names `bad` with `node_identity`; a store with `a1` by the owner and `z9` with an empty author saves nothing and names `z9` with `schema` and `source_author`; the same when `z9` version 1 is by the owner and only its version 2 (other content) has an empty author: nothing saved, `z9` named with `schema` and `source_author` (A-245) (exact)
- Verified by: TC-WFM-203
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; changed by amendment A-244 (D-578, D-579, Verify finding V-2), 2026-11-29, approved by the owner 2026-11-30; changed by amendment A-245 (D-580, re-verify finding R-1), 2026-11-30, acceptance criterion extended, Draft until the owner approves

### REQ-WFM-207 – A move run again adds nothing, an interrupted one finishes
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move runs on a store where versions were already moved, Workflow management shall skip each old version that a `migrate` entry names and each old version whose converted content equals that of the old version before it (not kept, REQ-WFM-211), and save only the others.
- Rationale: refines HR-004; NFR-16 (an interrupted move can be run again to finish); a stored graph with the same ID whose versions have no `migrate` entry is refused instead (REQ-WFM-208)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: running the move twice gives the same stored versions and records as running it once, also for old versions A, A, B (stored 1 = A, 2 = B, no third version) and for old versions A, B, A (stored 1 = A, 2 = B, 3 = A: only the version before counts, A-245); a move stopped after `review` version 1 (failing backend) and run again ends with versions 1 to 3 and one `migrate` entry each (exact)
- Verified by: TC-WFM-204
- Status: Approved 
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; changed by amendment A-244 (D-578, D-579, Verify finding V-1), 2026-11-29, approved by the owner 2026-11-30; changed by amendment A-245 (D-580, re-verify finding R-1), 2026-11-30, acceptance criterion extended, Draft until the owner approves

## Group TR – trial, real move and report

### REQ-WFM-208 – A stored graph of the same name is not overwritten
- Level: low   Subject: TaskRuntime
- Group: TR
- Text: If a stored graph has the ID of an old graph and a version that no `migrate` entry names, then Workflow management shall move nothing and name that graph in the report as `conflict`.
- Rationale: refines HR-002 and HR-004; an imported or edited graph must never get old versions on top (D-374 (2))
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store with the old graph `review` and a stored graph `review` saved by hand moves nothing and reports `review` with `conflict` (exact)
- Verified by: TC-WFM-203
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-209 – The trial runs on a copy
- Level: low   Subject: TaskRuntime
- Group: TR
- Text: When the owner runs the trial, Workflow management shall copy every record of the live store into a new throw-away files store, run the move there, and leave every record of the live store unchanged.
- Rationale: refines HR-001; FR-61 ("nothing real changes"); the real save path and its refusals run in the trial (high-level spec)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: on a files store and on a PostgreSQL store, the list of `[table, id, version, data, author, time]` of every record is the same before and after the trial, and the throw-away store holds the moved graphs (exact)
- Verified by: TC-WFM-205
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-210 – The report compares every old graph
- Level: low   Subject: TaskRuntime
- Group: TR
- Text: When a trial or a real move ends, Workflow management shall write a report with one row per old graph comparing steps, connections and versions and listing the differences.
- Rationale: refines HR-002; FR-61 ("compares each old graph with its new one (steps, connections, versions)")
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the report of the move of `review` has the row `review: steps 17/17, connections 16/16, versions 1/1, differences none` in the text file and the same numbers in the JSON file (exact)
- Verified by: TC-WFM-206
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-211 – What counts as a difference
- Level: low   Subject: TaskRuntime
- Group: TR
- Text: The Workflow management shall report a difference for every step, connection or field of an old version that differs from the stored version after the new names are taken out, and for every field of an old step, connection or document that the conversion of REQ-WFM-201 to 203 does not carry.
- Rationale: refines HR-002; "no difference except the new names" (FR-61) must be checked, not assumed; a version the save path did not keep (same content as the one before) is a difference too (risk row of the high-level spec)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: `review` reports none; an old graph with two equal consecutive versions reports `version 2: not kept, same content as version 1`; a fault that drops one note reports `description: note of <step> missing`; an old step `a` with `label` and `inputs`, a connection with `label` and a document field `kind` report `step a: inputs not moved`, `step a: label not moved`, `connection e2: label not moved`, `graph: kind not moved` in this order (exact)
- Verified by: TC-WFM-206
- Status: Approved (changed by A-244; Approved before)
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; changed by amendment A-244 (D-578, D-579, Verify finding V-4), 2026-11-29, Draft until the owner approves

### REQ-WFM-212 – The report carries the fingerprint of the rows it compared
- Level: low   Subject: TaskRuntime
- Group: TR
- Text: The Workflow management shall write into every report its kind (`trial` or `real`), its time and the fingerprint of the old rows it compared.
- Rationale: refines HR-003; the removal accepts only a real-move report of unchanged rows (REQ-WFM-213)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the fingerprint in the report equals the SHA-256 computed by hand for a store with `review` version 1 (value in the test, computed from the canonical JSON); the trial and the real move of the same rows give the same fingerprint (exact)
- Verified by: TC-WFM-206
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

## Group RM – the old rows stay until the owner removes them

### REQ-WFM-213 – Removal only with a matching real-move report
- Level: low   Subject: TaskRuntime
- Group: RM
- Text: If the owner asks to remove the old rows with anything but a real-move report carrying the current fingerprint, then Workflow management shall remove nothing and say why.
- Rationale: refines HR-003; FR-61 ("the old graphs remain until the owner confirms"); the owner removes only what he compared
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a trial report gives `refused: not a real-move report`; a real-move report followed by a new version of `review` gives `refused: the old rows changed since the report`; in both cases every old row is still there (exact)
- Verified by: TC-WFM-207
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-214 – The archive comes first
- Level: low   Subject: TaskRuntime
- Group: RM
- Text: When the owner removes the old rows, Workflow management shall write every old row with all its versions to a durable archive file before removing any row.
- Rationale: refines HR-003; nothing is lost if the owner wants an old graph back (D-562 (7))
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the archive file `<data>/reports/migration/<time>-archive.json` holds every `[table, id, version, data, author, time]` of the old rows and its fingerprint equals the report's; with a failing archive write no row is removed (exact)
- Verified by: TC-WFM-207
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-215 – A removal run again finishes
- Level: low   Subject: TaskRuntime
- Group: RM
- Text: When a removal was interrupted after its archive was written, Workflow management shall accept the same report again and remove the old rows that are left.
- Rationale: refines HR-003; NFR-16 (an interrupted step can be run again to finish)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a removal stopped after one of two old rows (failing backend) and run again with the same report ends with no old row and one archive file holding both (exact)
- Verified by: TC-WFM-208
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-SLY-040 – The backends remove every version of an old row
- Level: low   Subject: Persistence
- Group: RM
- Text: When asked to remove a record of `workflows` or `context_graphs`, the Persistence backends shall remove every version of that record.
- Rationale: refines HR-003; the removal uses the backends' existing `remove` (IF-102 has no delete for these tables); this check guards that it leaves no version behind on either backend (D-569)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: on both backends, after removing `workflows/review` (two versions) `versions` gives an empty list and `ids("workflows")` no longer has it, while `graphs/review` keeps its versions (exact)
- Verified by: TC-SLY-042
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; step 4, 2026-11-28: the refusal of other tables moved to REQ-WFM-228 (D-569); Approved in batch in Emacs on 2026-11-29

### REQ-WFM-228 – The removal touches only the old tables
- Level: low   Subject: TaskRuntime
- Group: RM
- Text: When the owner removes the old rows, Workflow management shall remove records of `workflows` and `context_graphs` only.
- Rationale: refines HR-003; the backends' `remove` is generic (TRANSFER's sync uses it on the copy), so the limit lives in the removal, not in the backends (D-569); FR-57: no version of a stored graph is deleted
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the log of every backend `remove` during the removal of TC-WFM-207 (d) names only `workflows/review` and `context_graphs/ctx`; every record of every other table keeps its versions (exact)
- Verified by: TC-WFM-217
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 4, 2026-11-28, new (replaces REQ-SLY-041, D-569); Approved in batch in Emacs on 2026-11-29

## Group IM – a skill's pipeline is imported once

### REQ-WFM-216 – The first import stores the converted pipeline
- Level: low   Subject: TaskRuntime
- Group: IM
- Text: When the owner imports a skill that has no stored graph, Workflow management shall save its converted and bound pipeline as version 1 of the stored graph `<pipeline name>@<pipeline version>`.
- Rationale: refines HR-005; FR-62 ("a stored graph is created from it once"); the same graph as RUN's checks ran (D-476)
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: importing each of the six skills into an empty store gives version 1 of its graph, equal in steps and connections to its fixture in `tests/fixtures/graphs` (exact)
- Verified by: TC-WFM-209
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-217 – Importing again without a change adds nothing
- Level: low   Subject: TaskRuntime
- Group: IM
- Text: When the owner imports a skill whose converted pipeline equals the newest version of its stored graph, Workflow management shall save nothing and answer `unchanged`.
- Rationale: refines HR-005; FR-62 ("importing it again does not create a second copy")
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: a second import of verify_claim answers `unchanged` and the graph keeps one version (exact)
- Verified by: TC-WFM-209
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-218 – A changed import shows the differences first
- Level: low   Subject: TaskRuntime
- Group: IM
- Text: When the owner imports a skill whose converted pipeline differs from the newest version of its stored graph, Workflow management shall list the steps and connections added, removed and changed and save nothing.
- Rationale: refines HR-005; FR-62 ("the differences to the stored graph are shown first"); editor changes are never overwritten silently (D-374 (2))
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: after one prompt of the stored verify_claim graph is changed by hand (version 2), an import lists that step as changed with its field and keeps 2 versions (exact)
- Verified by: TC-WFM-210
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-219 – With the owner's yes a changed import adds a version
- Level: low   Subject: TaskRuntime
- Group: IM
- Text: When the owner imports a changed skill and agrees to the listed differences, Workflow management shall save the converted pipeline as the next version of the same stored graph.
- Rationale: refines HR-005; FR-62 ("a new version of the same graph is added only after the owner agrees")
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: the import of TC-WFM-210 with the yes gives version 3 equal to the converted pipeline; versions 1 and 2 are unchanged (exact)
- Verified by: TC-WFM-210
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-221 – What the import refuses
- Level: low   Subject: TaskRuntime
- Group: IM
- Text: If the owner imports a skill whose pipeline cannot be converted or that is one of the nine user-interface skills, then Workflow management shall save nothing and name the reason.
- Rationale: refines HR-005; the nine move onto the graph path with G-V4.GRAPHAPI.SWITCH (D-474, D-562 (2)); this refusal goes with SWITCH
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: importing chat answers `refused: chat stays on the old runner until G-V4.GRAPHAPI.SWITCH`; importing a skill bound to `verify.number_gate@5` answers `refused:` with the converter's reason; the store is unchanged (exact)
- Verified by: TC-WFM-211
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

## Group SW – skills run from their stored graph in the app

### REQ-RUN-065 – The app runs skills with the live store
- Level: low-2   Subject: TaskRuntime
- Group: SW
- Text: When the app starts, the Pipeline runner shall look up the stored graphs of skills in the live graph backend.
- Rationale: refines HR-006; FR-62 in use; today the app builds `Core` without `graph_store=` and only `tools/eval.py` sets one
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: the app built on a files store with the imported verify_claim graph runs verify_claim from it on scripted replies; its run record has `graph` `verify.single@1` and `graph_version` 1 (exact)
- Verified by: TC-RUN-065
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; renumbered from REQ-RUN-060 (D-582, A-246)

### REQ-RUN-061 – A run without a stored graph says so
- Level: low-2   Subject: TaskRuntime
- Group: SW
- Text: When a skill runs without a stored graph, the Pipeline runner shall write into the run record the field `graph_unused` with the reason `none_stored`, or `variant` for a run of a given pipeline.
- Rationale: refines HR-006; FR-62 ("given a skill that has no stored graph yet, then it runs as before and the run says so"); additive, as RUN's two fields
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: a run of chat with an empty store has `graph_unused` `{"reason": "none_stored"}` and no `graph`; a variant run (REQ-RUN-048) has `{"reason": "variant"}`; a run from a stored graph has no `graph_unused` (exact)
- Verified by: TC-RUN-061
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-RUN-062 – A stored graph that is not used is named (TD-96)
- Level: low-2   Subject: TaskRuntime
- Group: SW
- Text: When a skill with a stored graph runs on another path, the Pipeline runner shall write `graph_unused` with the reason, the graph ID and the version.
- Rationale: refines HR-006; settles TD-96 (owner D-561 (4), direction D-562 (5)): such a run is recorded, not refused, so the run path stays as today
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: a stored graph with an `ask_user` step run with `ask` (reasons `ask_user` while `ask` is given, `not_convertible` for a pipeline that no longer converts) gives `graph_unused` `{"reason": "ask_user", "graph": <id>, "version": 1}`; a skill whose pipeline no longer converts gives `{"reason": "not_convertible", ...}` (exact)
- Verified by: TC-RUN-062
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-RUN-063 – A store error does not stop the skill (TD-99)
- Level: low-2   Subject: TaskRuntime
- Group: SW
- Text: If the lookup of a skill's graph meets an error of the store other than `not_found` (a storage error, or any other error such as a lost database connection), then the Pipeline runner shall run the skill without its stored graph and record the reason `store_error`.
- Rationale: refines HR-006; settles TD-99 (owner D-561 (4), direction D-562 (5)): an unreachable store must not stop every skill once the app has the live store (REQ-RUN-065)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store whose `graph_versions` raises `StorageError("unavailable")` gives a finished run of verify_claim on scripted replies with `graph_unused` `{"reason": "store_error", "detail": "unavailable"}` (the error's code); one that raises `ConnectionError` gives the same with `detail` `unavailable`; an error of the library's lookup of the skill's pipeline (not of the store) still raises and is not recorded as `store_error` (A-245); the TD-99 pin of RUN's unit test changes with it (exact)
- Verified by: TC-RUN-063
- Status: Approved 
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; changed by amendment A-244 (D-578, D-579, Verify finding V-3), 2026-11-29, approved by the owner 2026-11-30; changed by amendment A-245 (D-580, re-verify finding R-1), 2026-11-30, acceptance criterion extended, Draft until the owner approves

### REQ-RUN-064 – A stored graph without its answer step is refused (TD-97)
- Level: low-2   Subject: TaskRuntime
- Group: SW
- Text: If a skill's stored graph lacks the skill's answer step, then the Pipeline runner shall end the run `refused` before any model or tool call, naming that step.
- Rationale: refines HR-007; settles TD-97 (owner D-561 (4)); as REQ-RUN-045 does for a broken rule
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: the stored verify_claim graph saved without its answer step gives status `refused`, an error naming the step ID, the graph `verify.single@1` and `version 2`, and zero model and tool calls on the scripted model (exact)
- Verified by: TC-RUN-064
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

## Group SN – snapshots of stored graphs

### REQ-WFM-222 – A snapshot names every stored graph
- Level: low   Subject: TaskRuntime
- Group: SN
- Text: When the owner takes a snapshot, Workflow management shall add one graph item with the newest version for every stored graph to the snapshot record.
- Rationale: refines HR-008; FR-47 on the stored form; IF-203 v4 (A-240, D-561 (1)); the items of the library kinds stay as in v3
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store with stored graphs `review` (version 3) and `verify.single@1` (version 1) gives a snapshot with the graph items `{graphs, review, 3}` and `{graphs, verify.single@1, 1}` beside its library items (exact)
- Verified by: TC-WFM-212, TC-IF-203-18
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-223 – A restore saves the named content as a new version
- Level: low   Subject: TaskRuntime
- Group: SN
- Text: When the owner restores a snapshot, Workflow management shall save the content of each graph item's version as a new version with a `restore` entry, unless the content is unchanged.
- Rationale: refines HR-008; nothing is deleted (FR-57); the same keep path as the v2 restore route (REQ-API-041, D-561 (1)); the content is the whole stored form, for a context graph with its header's categories, relations and budget (IF-301 v6, CONTEXT's note, D-567)
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a snapshot with `{graphs, review, 1}` restored while `review` is at version 3 gives version 4 equal in content to version 1 and its `graph_changes` record with one `restore` entry targeting 1; a graph already equal gets no version (exact)
- Verified by: TC-WFM-212, TC-IF-203-18
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-224 – A restore that cannot save a graph changes nothing
- Level: low   Subject: TaskRuntime
- Group: SN
- Text: If a graph item's named version breaks a rule of IF-301, then Workflow management shall put back every item the restore already changed and refuse the restore naming the graph and the rule.
- Rationale: refines HR-008; as G-V2's restore rolls back (D-240); a put-back graph gets its content from before the restore as a new version, since no version is deleted; a context graph stored before IF-301 v6 (no categories, no source notes) is refused this way, which is expected (CONTEXT's note, D-567)
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a snapshot whose first graph item restores and whose second names a version that breaks rule `cycle` is refused with that graph and rule; the first graph's newest content equals its content before the restore (exact)
- Verified by: TC-WFM-213, TC-IF-203-19
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-225 – A snapshot from before the move still restores
- Level: low   Subject: TaskRuntime
- Group: SN
- Text: When the owner restores a snapshot item of kind `workflows` or `context_graphs` whose old row was removed, Workflow management shall restore the stored version whose `migrate` entry names that table, ID and the greatest old version up to the item's version, and skip an item whose table and ID no `migrate` entry names, listing it under `skipped` in the restore's answer.
- Rationale: refines HR-009; OC-2 ("restores either" snapshot); D-561 (2); A-244 (D-578, D-579): a version the move did not keep had the content of the version before it, and the only old graphs the move leaves without a `migrate` entry are derived documents (REQ-WFM-204), whose skill restores through its own item
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: snapshot before the move (`{workflows, review, 1}`), move, a new stored version 2, removal of the old rows, restore: `review` gets version 3 equal in content to stored version 1; a snapshot naming old `review` version 2 (not kept, same content as version 1) and the derived document `verify_claim`: `review` gets the content of stored version 1 and the answer is `{kept_as, skipped: [{workflows, verify_claim, 1}]}`; an item `{workflows, gone, 1}` is skipped the same way and no graph changes; old `g` in versions A, B, B (moved: old 1 and 2), a snapshot naming old version 3: `g` gets the content of the stored version made from old 2 (B), not of old 1 (A-245) (exact)
- Verified by: TC-WFM-214, TC-IF-203-20, TC-IF-203-22
- Status: Approved 
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; changed by amendment A-244 (D-578, D-579, Verify finding V-6), 2026-11-29, approved by the owner 2026-11-30; changed by amendment A-245 (D-580, re-verify finding R-1), 2026-11-30, acceptance criterion extended, Draft until the owner approves

## Group DW – the document form gets no new rows

### REQ-WFM-226 – The review graph is seeded in the stored form
- Level: low   Subject: TaskRuntime
- Group: DW
- Text: When the review extension starts on a store that has neither an old graph nor a stored graph `review`, Workflow management shall save `review` as a stored graph, converted as the move converts it.
- Rationale: refines HR-010; a fresh install gets the stored form; a store with the old row keeps it for the move (REQ-WFM-208 would refuse a seeded stored graph over it)
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: an empty store gets stored `review` version 1 equal to the move's result for the extension's document and no `workflows` row; a store with the old row gets no stored graph at start; a store with stored `review` gets no new version (exact)
- Verified by: TC-WFM-215
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-227 – No writer of the document form is left
- Level: low   Subject: TaskRuntime
- Group: DW
- Text: The Workflow management shall offer no operation outside the library and the IF-104 v1 routes that writes a row of `workflows` or `context_graphs`.
- Rationale: refines HR-010; `sync_skills`, `tools/sync_workflows.py` and `tools/eval.py` stop writing derived documents (D-562 (4)); the v1 routes leave with their own amendment (D-368 (2)); a row written by them later makes the removal refuse (REQ-WFM-213)
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: a search of the production modules finds a write of kind `workflows` or `context_graphs` only in `workflow_library.py` and `graph_api.py`; `sync_skills` on a store with skills writes no `workflows` row (exact)
- Verified by: TC-WFM-216
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-234 – A failed seed does not stop the review
- Level: low   Subject: TaskRuntime
- Group: DW
- Text: If the seed of REQ-WFM-226 fails (an error of the store, or a save that is refused), then the review extension shall log the failure and run the review on.
- Rationale: refines HR-010; the review never reads its stored graph, so a store that is down must not stop it (Verify finding V-9, D-578)
- Parent: HR-010
- Priority: Should
- Verification method: Test
- Acceptance criterion: a review run whose seed raises `ConnectionError` or `ValueError` calls the review with its question and logs one warning naming the error (exact)
- Verified by: TC-WFM-220
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION fix round, amendment A-244 (D-578, Verify finding V-9), 2026-11-29, new

## Group IF – the `migrate` entry

### REQ-RTB-040 – The record of changes accepts a `migrate` record
- Level: low   Subject: Persistence
- Group: IF
- Text: The Record tables shall accept a `graph_changes` record of kind `migrate` with exactly one `migrate` entry, and refuse an entry missing one of its fields as `schema` naming that field.
- Rationale: refines HR-004 and HR-009; IF-302 v16 (amendment A-241, D-561 (2)); the record stays write-once as A-172 made it; the first moved version has no version before it, so `from_version` is 0 there
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: `validate("graph_changes", ...)` gives `None` for the record of `review` version 1 with `from_version` 0 and one entry (golden 6 of IF-302 v16); without `source_version` it gives `{rule: schema, detail: source_version}`; without `n` it gives `{rule: schema, detail: n}`; `from_version` 0 with `version` 2 gives detail `from_version`; two entries give detail `entries` (exact)
- Verified by: TC-RTB-040, TC-IF-302-15
- Status: Approved (changed by A-244; Approved before)
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; changed by amendment A-244 (D-578, D-579, Verify finding V-7b), 2026-11-29, Draft until the owner approves

## Group TS – the library and the stored graphs in two stores

### REQ-WFM-229 – The move reads the library store and saves into the graph store
- Level: low   Subject: TaskRuntime
- Group: TS
- Text: When the owner runs the real move, Workflow management shall read the old rows from the library store, save the moved versions and their `migrate` records into the graph store, and compute the fingerprint from the old rows of the library store.
- Rationale: refines HR-004; F-2: with `"store": "database"` the old rows stay on `data/db` while the app reads stored graphs from PostgreSQL (D-575); where both are one store (a files installation) the move is the one of REQ-WFM-200 to 208; a derived document names the stored graph found in the graph store (REQ-WFM-204)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: old `review` and `ctx` and a derived document of `verify_claim` in a files library store, `verify.single@1` in a PostgreSQL graph store: after the real move the graph store holds `ctx`, `review`, `verify.single@1` and the records `ctx/1`, `review/1`; the library store holds no record of the graph tables and its old rows are unchanged; the report's fingerprint is the one of the library store's old rows; the derived row names `verify.single@1` (exact)
- Verified by: TC-WFM-218
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Implement, amendment A-243 (D-575, F-2), 2026-11-29, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-230 – The trial copies both stores into one throw-away store
- Level: low   Subject: TaskRuntime
- Group: TS
- Text: When the owner runs the trial on two stores, Workflow management shall copy every record of the library store and of the graph store into one new throw-away files store, run the move there, and leave every record of both stores unchanged.
- Rationale: refines HR-001; REQ-WFM-209 for two stores; one throw-away store is enough because the move then runs as on a files installation, with the real save path and the refusal of a stored graph of the same name (REQ-WFM-208)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: the stores of TC-WFM-218: the list of entries of each store is the same before and after the trial; the report kind is `trial` with the library store's fingerprint; the throw-away store holds the graphs `ctx`, `review`, `verify.single@1` (exact)
- Verified by: TC-WFM-218
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Implement, amendment A-243 (D-575, F-2), 2026-11-29, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-231 – The removal works on the library store only
- Level: low   Subject: TaskRuntime
- Group: TS
- Text: When the owner removes the old rows on two stores, Workflow management shall remove them from the library store and leave every record of the graph store unchanged.
- Rationale: refines HR-003; REQ-WFM-213 to 215 and 228 apply to the library store, whose old rows the real-move report fingerprints; FR-57: no version of a stored graph is deleted
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: after the real move of TC-WFM-218, the removal with its report removes `context_graphs/ctx`, `workflows/review` and `workflows/verify_claim` from the library store; the entries of the graph store are the same before and after (exact)
- Verified by: TC-WFM-218
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Implement, amendment A-243 (D-575, F-2), 2026-11-29, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-232 – Snapshots name and restore the stored graphs of the graph store
- Level: low   Subject: TaskRuntime
- Group: TS
- Text: When the owner takes or restores a snapshot on two stores, Workflow management shall keep the snapshot record in the library store and take the graph items from, and save the restored versions with their `restore` records into, the graph store.
- Rationale: refines HR-008; REQ-WFM-222 to 225 for two stores; the snapshot record stays with the library (IF-203 v4), the graphs it names are where the app reads them
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a library on a files store and `g1` in two versions in a PostgreSQL graph store: the snapshot names `{graphs, g1, 2}`; after a version 3 and the restore, `g1` has version 4 in the graph store with the content of version 2 and a record `g1/4` of kind `restore`; the library store holds no record of the graph tables (exact)
- Verified by: TC-WFM-219
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Implement, amendment A-243 (D-575, F-2), 2026-11-29, new; Approved in batch in Emacs on 2026-11-29

### REQ-WFM-233 – The review seed goes into the graph store
- Level: low   Subject: TaskRuntime
- Group: TS
- Text: When the review extension seeds its graph on two stores, Workflow management shall look for the old `workflows/review` in the library store and the stored `review` in the graph store, and save the stored `review` into the graph store.
- Rationale: refines HR-010; REQ-WFM-226 for two stores; the seed is written at the first `/review` run (D-576), so the start still writes nothing into the live store
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: an empty files library store and an empty PostgreSQL graph store: the seed answers true, the graph store holds `review` version 1 and the library store no graph record; a library store with the old `review`: the seed answers false and the graph store stays empty (exact)
- Verified by: TC-WFM-219
- Status: Approved
- History: G-V4.GRAPHSTORE.MIGRATION Implement, amendment A-243 (D-575, F-2), 2026-11-29, new; Approved in batch in Emacs on 2026-11-29
