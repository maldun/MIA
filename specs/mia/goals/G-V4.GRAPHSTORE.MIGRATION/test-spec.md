# Test specification: G-V4.GRAPHSTORE.MIGRATION

**Requirements:** `requirements.md` (REQ-WFM-200 to 228 without 220 (withdrawn, D-571), REQ-SLY-040, REQ-RTB-040, REQ-RUN-061 to 065; reviewed by group by delegation, D-564; REQ-WFM-229 to 233 Draft by amendment A-243, D-575; REQ-WFM-234 and the changes of A-244 approved 2026-11-30, D-578, D-579; the extended acceptance criteria of A-245 Draft, D-580, D-581)   **High-level spec:** HR-001 to HR-010 (no hard bound)   **Contracts:** IF-203 v4 (`specs/mia/amendments/A-240/IF-203-workflow-library.md`, golden 13 to 15), IF-302 v16 (`specs/mia/amendments/A-241/IF-302-record-tables.md`, golden 6)   **Test requirements:** `test-requirements.md` (TR-MIGRATION-001 to 012)   **Status:** Approved by the owner 2026-11-28 (box at the end); written by the agent by delegation (D-560)

Where they go at the merge: the TC-WFM rows and TC-IF-203-18 to 21 into the test spec of N-2.3, TC-SLY-042 into N-3.1, TC-RTB-040 and TC-IF-302-15 into N-3.3, the TC-RUN rows into N-2.4.1, SMOKE-MIGRATION-001 into the root smoke table. This file stays as the record of the goal.

Every check is exact: the expected values are IDs, versions, texts, record lists and counts. No check needs a model: runs use the fake model with scripted replies (TR-MIGRATION-007), and no prompt, schema or model step changes, so there is no eval criterion and no statistical check. The import is checked to give exactly the graphs RUN's equivalence runs used (TC-WFM-209), so RUN's decision on the six skills (D-495) carries over unchanged. Every store check runs on a throw-away files store, and the ones marked "both" also on a throw-away PostgreSQL 16 (TR-MIGRATION-005); no check reads or writes the owner's data (TR-MIGRATION-011).

**Moved at the merge (2026-12-01, plan.md "At the merge"):** the test cases, edge inputs, smoke row and scenarios are now in the node test specs: `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/test-spec.md` (the TC-WFM rows, TC-IF-203-18 to 22 and SMOKE-MIGRATION-001 with its scenario), `specs/mia/nodes/N-3-database/nodes/N-3.1-storage-layer/test-spec.md` (TC-SLY-042), `specs/mia/nodes/N-3-database/nodes/N-3.3-memories-history-feedback/test-spec.md` (TC-RTB-040, TC-IF-302-15), `specs/mia/nodes/N-2-backend/nodes/N-2.4-workflow-execution/nodes/N-2.4.1-pipeline-runner/test-spec.md` (TC-RUN-061 to 065), each in the section "Test cases of G-V4.GRAPHSTORE.MIGRATION". The test requirements TR-MIGRATION-001 to 012 go into `specs/mia/test-requirements.md` by the owner's script `tools/apply_merge_g_v4_migration.sh`. This file stays as the record of the goal.

## Test cases
| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-WFM-200 | REQ-WFM-200, REQ-WFM-205 | component | 1 | store (both) with `review` in three versions (authors `library`, `owner`, `owner`) and a context graph `ctx` in one | stored `review` versions 1 to 3 made from old 1 to 3, stored `ctx` version 1; records `review/1` to `review/3` and `ctx/1` of kind `migrate`, one entry each with the old table, ID, version, author and time | exact |
| TC-WFM-201 | REQ-WFM-201, REQ-WFM-202, REQ-WFM-203 | unit | 0 | `review_entry.review_workflow()` as the extension writes it (TR-MIGRATION-002); a document with one connection that has the ID `x7`; a document without title and notes | 8 transform steps with `toolbox_id` `review_chat.run_review`, 9 data steps, the same step IDs; description `Literature review` + 17 lines `<step>: <note>` in step order; connections `e1` to `e16` in the old order with the same ends; `x7` kept; the empty document gives an empty description | exact |
| TC-WFM-202 | REQ-WFM-204 | component | 1 | store with `review`, the derived documents of verify_claim and chat, and the stored graph `verify.single@1` | no stored graph `verify_claim` or `chat`; report rows `verify_claim → verify.single@1` and `chat → not imported yet`; `review` moved | exact |
| TC-WFM-203 | REQ-WFM-206, REQ-WFM-208 | component | 1 | (a) store with `review` and a document `bad` with a step of kind `loop`; (b) store with old `review` and a stored `review` saved by hand; (c) (A-244) store with `a1` by the owner and `z9` with an empty author; (d) (A-245) store with `a1` by the owner and `z9` in two versions of different content, version 1 by the owner, version 2 with an empty author | (a) no header, step, connection or `graph_changes` record written; report names `bad` with `node_identity`; (b) nothing moved, report names `review` with `conflict`; (c) nothing written, report names `z9` with `schema`, `source_author`; (d) the same as (c) | exact record counts |
| TC-WFM-204 | REQ-WFM-207 | component | 1 | store of TC-WFM-200; the move run twice; the same store behind a failing backend that fails the first write of `review` version 2 (TR-MIGRATION-006), then the move run again without the fault; (A-244) old `g` in versions A, A, B, the move run twice; (A-245) old `g` in versions A, B, A, the move run twice | the second run writes nothing; the interrupted run, run again, ends with versions 1 to 3 and one `migrate` entry each, as one uninterrupted run; `g`: stored versions 1 = A, 2 = B after both runs, records naming old 1 and 3, the second run writes nothing and reports `version 2: not kept, same content as version 1`; (A-245) `g`: stored versions 1 = A, 2 = B, 3 = A after both runs, records naming old 1, 2, 3, the second run writes nothing | exact |
| TC-WFM-205 | REQ-WFM-209 | component | 2 | live store (both) with `review` (one version), accounts, votes and a skill run; the trial | every `[table, id, version, data, author, time]` of the live store equal before and after; the throw-away store holds stored `review` version 1 and is not inside the live data folder | exact |
| TC-WFM-206 | REQ-WFM-210, REQ-WFM-211, REQ-WFM-212 | component | 1 | (a) `review` version 1; (b) an old graph with two equal consecutive versions; (c) a planted fault that drops the note of `search`; (d) (A-244) an old graph whose step `a` has `label` and `inputs`, whose connection 2 has `label`, and whose document has `kind`; the fingerprint of (a) computed by hand (TR-MIGRATION-004) | (a) text row `review: steps 17/17, connections 16/16, versions 1/1, differences none`, the same numbers in the JSON; kind `trial` for the trial and `real` for the real move, both with the hand-computed fingerprint; (b) `version 2: not kept, same content as version 1`; (c) `description: note of search missing`; (d) moved, differences `step a: inputs not moved`, `step a: label not moved`, `connection e2: label not moved`, `graph: kind not moved` | exact |
| TC-WFM-207 | REQ-WFM-213, REQ-WFM-214 | component | 1 | store after a real move of `review`; removal asked with (a) the trial report, (b) the real report after a new old version of `review`, (c) the real report with a failing archive write, (d) the real report | (a) `refused: not a real-move report`; (b) `refused: the old rows changed since the report`; (c) refused, no row removed; (a) to (c) every old row still there; (d) the archive file holds every old row and version with the report's fingerprint, then no old row is left | exact |
| TC-WFM-208 | REQ-WFM-215 | component | 1 | store with old `review` and `ctx`, a real-move report; the removal behind a failing backend that fails the removal of `ctx`, then run again with the same report | first run: archive written, `review` removed, `ctx` left; second run: no old row, one archive file with both | exact |
| TC-SLY-042 | REQ-SLY-040 | component | 1 | both backends with `workflows/review` (two versions) and `graphs/review` | after `remove("workflows", "review")`: `versions` empty, `ids("workflows")` without it; `graphs/review` keeps its versions; green from the start (it guards the existing `remove`) | exact |
| TC-WFM-217 | REQ-WFM-228 | component | 1 | the store of TC-WFM-207 (d) with old `review` and `ctx` and stored graphs, every backend `remove` logged | the removes name only `workflows/review` and `context_graphs/ctx`; every other record keeps its versions | exact |
| TC-WFM-209 | REQ-WFM-216, REQ-WFM-217 | component | 1 | an empty throw-away store; the six skills; their fixtures in `tests/fixtures/graphs` (TR-MIGRATION-003) | each first import gives version 1 of `<pipeline>@<version>` equal in steps and connections to its fixture; a second import of verify_claim answers `unchanged` and keeps one version | exact |
| TC-WFM-210 | REQ-WFM-218, REQ-WFM-219 | component | 1 | the store of TC-WFM-209; one prompt of the stored verify_claim graph changed by hand (version 2) | the import without a yes lists that step as changed with the field and keeps 2 versions; with the yes version 3 equals the converted pipeline; versions 1 and 2 unchanged | exact |
| TC-WFM-211 | REQ-WFM-221 | component | 0 | an empty store; chat; a test skill bound to `verify.number_gate@5` | chat: `refused: chat stays on the old runner until G-V4.GRAPHAPI.SWITCH`; the test skill: `refused:` with the converter's reason; the store unchanged | exact |
| TC-RUN-065 | REQ-RUN-065 | component | 2 | the app's Core built by the app's own start function on a throw-away files store holding the imported verify_claim graph (TR-MIGRATION-008); scripted replies | verify_claim runs from the stored graph; its run record has `graph` `verify.single@1` and `graph_version` 1 | exact |
| TC-RUN-061 | REQ-RUN-061 | component | 1 | an empty store; chat; a variant run of verify_claim with `verify.jury@1`; verify_claim with its stored graph | chat: `graph_unused` `{reason: none_stored}`, no `graph`; variant: `{reason: variant}`; stored: no `graph_unused` | exact |
| TC-RUN-062 | REQ-RUN-062 | component | 1 | (a) a stored graph with an `ask_user` step, run with `ask`; (b) a stored verify_claim graph whose pipeline is made unconvertible in a test library copy | (a) `graph_unused` `{reason: ask_user, graph: <id>, version: 1}`; (b) `{reason: not_convertible, graph: verify.single@1, version: 1}`; both runs end as on the old path | exact |
| TC-RUN-063 | REQ-RUN-063 | component | 1 | a store whose `graph_versions` raises `StorageError("unavailable")`; (A-244) one whose `graph_versions` raises `ConnectionError` (a driver error); (A-245) a sound store and a library whose lookup of the pipeline fails (an error that is no LibraryError) once the run's own pipeline lookup is done; verify_claim; scripted replies | each run ends `done` with the answer of the path without a stored graph; `graph_unused` `{reason: store_error, detail: unavailable}`; RUN's TD-99 pin in `tests/test_core_stored_graph.py` replaced; (A-245) the run raises the library's error, no `store_error` recorded, no model or tool call | exact |
| TC-RUN-064 | REQ-RUN-064 | component | 1 | the stored verify_claim graph saved again without its answer step (version 2); a scripted model counting calls; tools counting calls | status `refused`; error names the step ID, `verify.single@1` and `version 2`; 0 model calls, 0 tool calls | exact counts |
| TC-WFM-212 | REQ-WFM-222, REQ-WFM-223 | component | 1 | stored graphs `review` (3 versions) and `verify.single@1` (1); `snapshot("s")`; `review` saved twice more (version 5); `restore_snapshot("s")` | items `{graphs, review, 3}` and `{graphs, verify.single@1, 1}` beside the library items; after the restore `review` version 6 equals version 3 in content, record `review/6` has one `restore` entry targeting 3; `verify.single@1` gets no version | exact |
| TC-WFM-213 | REQ-WFM-224 | component | 1 | a snapshot whose first graph item restores and whose second names a version that breaks `cycle` under today's rules (written into the store below the save path, TR-MIGRATION-006) | refused naming that graph and `cycle`; the first graph's newest content equals its content before the call; the snapshot `before restore of s` exists; no version deleted | exact |
| TC-WFM-214 | REQ-WFM-225, OC-2 | component | 2 | snapshot `before` (`{workflows, review, 1}`); real move; stored `review` version 2 saved; snapshot `after`; removal of the old rows; restore `before`; restore `after`; an item `{workflows, gone, 1}` no `migrate` entry names; (b) (A-244) old `review` in two equal versions and the derived document `verify_claim`, a snapshot `mid` naming `{workflows, review, 2}` and `{workflows, verify_claim, 1}`, real move, stored `review` version 2, removal, restore `mid`; (c) (A-245) old `g` in versions A, B, B (moved: old 1 and 2), a snapshot `late` naming `{workflows, g, 3}`, real move, stored `g` version 3, removal, restore `late` | restore `before`: `review` version 3 equal to stored version 1; restore `after`: version 4 equal to version 2; the item `gone`: skipped, the answer `{kept_as, skipped: [the item]}`, no graph changed; (b) `review` version 3 equal to stored version 1, answer `{kept_as: before restore of mid, skipped: [{workflows, verify_claim, 1}]}`; (c) `g` version 4 equal to stored version 2 (from old 2), not to version 1; answer `{kept_as: before restore of late}` | exact |
| TC-WFM-215 | REQ-WFM-226 | component | 1 | (a) an empty store; (b) a store with old `review`; (c) a store with stored `review`; the review extension registered on each | (a) stored `review` version 1 equal to the move's result for the extension's document, no `workflows` row; (b) no stored graph; (c) no new version | exact |
| TC-WFM-216 | REQ-WFM-227 | inspection and component | 0 | the production modules, read with `ast` (calls of `save`/`put` with the kind or table `workflows` or `context_graphs`); `sync_skills` on a store with the 15 skills | writes found only in `workflow_library.py` and `graph_api.py`; `sync_skills` writes no `workflows` row | exact |
| TC-WFM-218 | REQ-WFM-229, REQ-WFM-230, REQ-WFM-231 | component | 2 | library store: a new files store with old `review` (one version), `ctx` and the derived document of verify_claim; graph store: a throw-away PostgreSQL 16 with `verify.single@1`; the trial, the real move, the removal with its report (A-243, Draft) | trial: both stores' entries unchanged, kind `trial` with the library store's fingerprint, the throw-away store holds `ctx`, `review`, `verify.single@1`; real move: moved, the same fingerprint, the graph store holds `ctx`, `review`, `verify.single@1` and the records `ctx/1`, `review/1`, the library store no record of the graph tables and unchanged old rows, derived row `verify_claim → verify.single@1`; removal: removed `context_graphs/ctx`, `workflows/review`, `workflows/verify_claim` from the library store, graph store entries unchanged | exact |
| TC-WFM-219 | REQ-WFM-232, REQ-WFM-233 | component | 2 | library on a new files store, `g1` in two versions in a throw-away PostgreSQL 16 graph store; snapshot `s`, a version 3 of `g1`, restore of `s`; the review seed on these stores, and on a files library store with old `review` and an empty PostgreSQL graph store (A-243, Draft) | `s` names `{graphs, g1, 2}`; `g1` versions 1 to 4 in the graph store, version 4 equal in content to version 2, record `g1/4` of kind `restore`; no record of the graph tables in the library store; the seed answers true and the graph store holds `review` version 1; with the old row: false, the graph store empty | exact |
| TC-RTB-040 | REQ-RTB-040 | unit | 0 | golden 6 of IF-302 v16 and its four broken variants (the one without `n` by A-244) | `None`; `{schema, source_version}`; `{schema, from_version}`; `{schema, entries}`; `{schema, n}` | exact |
| TC-IF-203-18 to TC-IF-203-22 | REQ-WFM-222 to REQ-WFM-225 | contract | 1 | golden 13 to 17 of IF-203 v4 (17 by A-244) (TC-IF-203-10 to 17 are the v2 suite's, D-571) (16 only once IF-301 v6 of CONTEXT is merged into `goal/v4`; skipped before, TR-MIGRATION-010), real side and mock side | as the golden examples | exact |
| TC-IF-302-15 | REQ-RTB-040 | contract | 0 | golden 6 of IF-302 v16 and (A-244) its variant without `n`, real side and mock side | as golden 6; the variant `{schema, n}` | exact |
| TC-WFM-220 | REQ-WFM-234 | unit | 0 | the review extension's run with a seed that raises `ConnectionError`, then `ValueError`; a recording review (A-244, unit test in `tests/test_review_entry.py`, not protected) | the review is called with the question each time; one warning per run naming the error | exact |

The G-V2.SNAPSHOT checks (TC-WFM-061 to 066, TC-IF-203-08 to 12) and the IF-302 v15 suite stay as they are and green: v4 and v16 add, they do not change (TR-MIGRATION-010).

## Edge inputs
| Requirement | Edge | Test ID | Expected result |
|---|---|---|---|
| REQ-WFM-202 | a version without title and without notes | TC-WFM-201 | empty description |
| REQ-WFM-203 | a connection that already has an ID | TC-WFM-201 | the ID kept |
| REQ-WFM-207 | the move run twice; interrupted after one version; old versions A, A, B run twice (A-244); old versions A, B, A run twice (A-245) | TC-WFM-204 | nothing written the second time; finished on re-run; no third version; A, B, A kept as three versions |
| REQ-WFM-211 | two equal consecutive old versions | TC-WFM-206 | reported as not kept |
| REQ-WFM-213 | a new old version after the real move | TC-WFM-207 | removal refused |
| REQ-WFM-215 | removal interrupted after the archive | TC-WFM-208 | finished on re-run, one archive |
| REQ-WFM-228 | stored graphs in the same store | TC-WFM-217 | no remove outside the two old tables |
| REQ-WFM-229 to 233 | the library and the stored graphs in two stores (`"store": "database"`) | TC-WFM-218, TC-WFM-219 | old rows read and removed in the library store, stored graphs and their records only in the graph store |
| REQ-WFM-217 | an import with no change | TC-WFM-209 | `unchanged`, no version |
| REQ-RUN-063 | a store error other than `not_found`; a driver error that is no StorageError (A-244); an error of the library's lookup, not of the store (A-245) | TC-RUN-063 | the run goes on, the error recorded (`unavailable` for the driver error); the library's error raises |
| REQ-WFM-224 | an old version that breaks today's rules | TC-WFM-213 | the whole restore put back |
| REQ-WFM-225 | an old item whose table and ID no `migrate` entry names; a version the move did not keep (A-244); moved old versions 1 and 2, item old version 3 (A-245) | TC-WFM-214, TC-IF-203-22 | skipped, listed in the answer; the stored version of the version before it; the one made from old 2 |
| REQ-WFM-206 | an old row whose `migrate` record would be refused (empty author, A-244); only in version 2 of a graph (A-245) | TC-WFM-203 | nothing saved, `schema`, `source_author` |
| REQ-WFM-211 | fields the conversion does not carry (A-244) | TC-WFM-206 | `<what> <id>: <field> not moved` |
| REQ-RTB-040 | `from_version` 0 on a version other than 1; an entry without `n` (A-244) | TC-RTB-040 | `schema`, `from_version`; `schema`, `n` |

## Statistical checks (M19)
None: no model-dependent behaviour changes. The six skills' stored-graph path was decided in RUN's Verify (D-490, D-495) on the graphs TC-WFM-209 shows the import produces.

## Benchmarks and baselines
None: no hard bound. The time of a trial on the owner's copy is printed by SMOKE-MIGRATION-001 for the record. No eval baseline is touched.

## Smoke tests (run in Phase 6, target environment)
| Test ID | Verifies | Target | Conditions | Expected result |
|---|---|---|---|---|
| SMOKE-MIGRATION-001 | REQ-WFM-209, REQ-WFM-210 | the owner's host, the installed build, a copy of the owner's live data (run by the owner, D-560) | `python -m MIA.migrate move-documents --trial` on that copy | exit 0; the live data unchanged (checked by the script); the report lists every old graph; `review` with `differences none`; the time printed |

## Validation criteria
None in this subgoal: MIGRATION's Validate is the first test run of G-V5 (parked, D-386). The owner's comparison of the real-move report before the removal is part of OC-1 and of the Deploy record, not a validation criterion.

## Scenarios

### TC-WFM-200 – Every old version becomes a version with its origin
- Verifies: REQ-WFM-200, REQ-WFM-205
- Given: a throw-away store (files and PostgreSQL) with the old graph `review` in three versions, by `library`, `owner`, `owner`, and a context graph `ctx` in one version
- When: the move runs
- Then: stored `review` has versions 1 to 3, version n made from old version n; stored `ctx` has version 1
- And: the records `review/1` to `review/3` and `ctx/1` are of kind `migrate` with one entry each naming the old table, ID, version, author and time

### TC-WFM-201 – review in the stored form
- Verifies: REQ-WFM-201, REQ-WFM-202, REQ-WFM-203
- Given: the document the review extension writes (`review_workflow()`), a document with one connection that has the ID `x7`, and a document without title and notes
- When: each is converted as the move converts it
- Then: `review` has 8 transform steps with `toolbox_id` `review_chat.run_review` and 9 data steps with the same IDs as before
- And: its description is `Literature review` followed by 17 lines `<step>: <note>` in step order
- And: its connections are `e1` to `e16` in the old order with the same ends; `x7` keeps its ID; the empty document has an empty description

### TC-WFM-202 – Derived documents are listed, not moved
- Verifies: REQ-WFM-204
- Given: a store with `review`, the derived documents of verify_claim and chat, and the stored graph `verify.single@1`
- When: the move runs
- Then: there is no stored graph `verify_claim` or `chat`, and `review` is moved
- And: the report lists `verify_claim → verify.single@1` and `chat → not imported yet`

### TC-WFM-203 – All or nothing, and no overwrite
- Verifies: REQ-WFM-206, REQ-WFM-208
- Given: (a) a store with `review` and a document `bad` with a step of kind `loop`; (b) a store with old `review` and a stored `review` saved by hand
- When: the move runs on each
- Then: (a) no record is written, and the report names `bad` with `node_identity`
- And: (b) nothing is moved, and the report names `review` with `conflict`
- And (A-244): (c) with `a1` by the owner and `z9` with an empty author, whose `migrate` record would be refused, nothing is written and the report names `z9` with `schema` and `source_author`
- And (A-245): (d) the same when `z9` version 1 is by the owner and only its version 2 (other content) has an empty author: nothing is written, `a1` and `z9` version 1 included, and the report names `z9` with `schema` and `source_author`

### TC-WFM-204 – Run again, and finish after an interruption
- Verifies: REQ-WFM-207
- Given: the store of TC-WFM-200; the same store behind a backend that fails the first write of `review` version 2
- When: the move runs twice on the first; on the second it runs, fails, and runs again without the fault
- Then: the second run on the first store writes nothing
- And: the interrupted store ends with versions 1 to 3 and one `migrate` entry each, like one uninterrupted run
- And (A-244): old `g` in versions A, A, B, moved twice, keeps stored versions 1 = A and 2 = B with records naming old versions 1 and 3; the second run writes nothing
- And (A-245): old `g` in versions A, B, A, moved twice, keeps stored versions 1 = A, 2 = B, 3 = A with records naming old versions 1, 2, 3, because only the version before counts; the second run writes nothing

### TC-WFM-205 – The trial changes nothing real
- Verifies: REQ-WFM-209
- Given: a live store (files and PostgreSQL) with `review`, accounts, votes and a skill run
- When: the owner runs the trial
- Then: every record of the live store, with all its versions, authors and times, is the same as before
- And: the throw-away store holds stored `review` version 1 and lies outside the live data folder

### TC-WFM-206 – The report compares and carries the fingerprint
- Verifies: REQ-WFM-210, REQ-WFM-211, REQ-WFM-212
- Given: (a) `review` in one version, with its fingerprint computed by hand; (b) an old graph with two equal consecutive versions; (c) a fault that drops the note of `search`
- When: the trial and the real move run on (a), the move on (b) and (c)
- Then: (a) the text row is `review: steps 17/17, connections 16/16, versions 1/1, differences none`, the JSON has the same numbers, the kinds are `trial` and `real`, both with the hand-computed fingerprint
- And: (b) reports `version 2: not kept, same content as version 1`; (c) reports `description: note of search missing`
- And (A-244): (d) an old step `a` with `label` and `inputs`, a connection with `label` and a document field `kind` are moved and reported as `step a: inputs not moved`, `step a: label not moved`, `connection e2: label not moved`, `graph: kind not moved`

### TC-WFM-207 – Removal only with a matching real-move report, archive first
- Verifies: REQ-WFM-213, REQ-WFM-214
- Given: a store after a real move of `review`
- When: the owner asks for the removal with (a) the trial report, (b) the real report after a new old version of `review`, (c) the real report while the archive write fails, (d) the real report
- Then: (a) `refused: not a real-move report`; (b) `refused: the old rows changed since the report`; (c) refused; in all three every old row is still there
- And: (d) the archive file holds every old row and version with the report's fingerprint, and no old row is left

### TC-WFM-208 – An interrupted removal finishes
- Verifies: REQ-WFM-215
- Given: a store with old `review` and `ctx` and a real-move report; a backend that fails the removal of `ctx`
- When: the owner removes, the removal fails, and the owner removes again with the same report
- Then: after the first run the archive is written, `review` is gone and `ctx` is left
- And: after the second there is no old row and one archive file holding both

### TC-SLY-042 – The backends remove every version of an old row
- Verifies: REQ-SLY-040
- Given: the files backend and the PostgreSQL backend, each with `workflows/review` in two versions and `graphs/review`
- When: `workflows/review` is removed
- Then: its versions are gone and it leaves the list of `workflows`
- And: `graphs/review` keeps its versions

### TC-WFM-217 – The removal touches only the old tables
- Verifies: REQ-WFM-228
- Given: a store after a real move with old `review` and `ctx`, the stored graphs, and every backend `remove` logged
- When: the owner removes the old rows with the real report
- Then: the removes name only `workflows/review` and `context_graphs/ctx`
- And: every record of every other table keeps its versions

### TC-WFM-209 – The first import, and again without a change
- Verifies: REQ-WFM-216, REQ-WFM-217
- Given: an empty throw-away store and the six skills with their fixtures in `tests/fixtures/graphs`
- When: each skill is imported, then verify_claim once more
- Then: each graph is version 1 of `<pipeline>@<version>`, equal in steps and connections to its fixture
- And: the second import answers `unchanged` and keeps one version

### TC-WFM-210 – A changed import shows the differences, then adds a version with the yes
- Verifies: REQ-WFM-218, REQ-WFM-219
- Given: the store of TC-WFM-209 with one prompt of the verify_claim graph changed by hand (version 2)
- When: verify_claim is imported without a yes, then with it
- Then: without the yes the changed step and its field are listed and 2 versions stay
- And: with the yes version 3 equals the converted pipeline and versions 1 and 2 are unchanged

### TC-WFM-211 – What the import refuses
- Verifies: REQ-WFM-221
- Given: an empty store, chat, and a test skill bound to `verify.number_gate@5`
- When: each is imported
- Then: chat answers `refused: chat stays on the old runner until G-V4.GRAPHAPI.SWITCH`
- And: the test skill answers `refused:` with the converter's reason; the store is unchanged

### TC-RUN-065 – The app runs a skill from its stored graph
- Renumbered from TC-RUN-060 (D-582, A-246: G-V4.TINY holds TC-RUN-060)
- Verifies: REQ-RUN-065
- Given: a throw-away files store with the imported verify_claim graph; the app's Core built by the app's own start function; scripted replies
- When: verify_claim runs
- Then: it runs from the stored graph
- And: its run record has `graph` `verify.single@1` and `graph_version` 1

### TC-RUN-061 – A run without a stored graph says so
- Verifies: REQ-RUN-061
- Given: an empty store; chat; a variant run of verify_claim with `verify.jury@1`; verify_claim with its stored graph
- When: each runs
- Then: chat's record has `graph_unused` `{reason: none_stored}` and no `graph`; the variant's has `{reason: variant}`
- And: the run from the stored graph has no `graph_unused`

### TC-RUN-062 – A stored graph that is not used is named
- Verifies: REQ-RUN-062
- Given: (a) a stored graph with an `ask_user` step; (b) a stored verify_claim graph whose pipeline no longer converts in a test copy of the library
- When: (a) runs with `ask` given; (b) runs
- Then: (a) records `graph_unused` `{reason: ask_user, graph: <id>, version: 1}`; (b) `{reason: not_convertible, graph: verify.single@1, version: 1}`
- And: both runs end as on the path without a stored graph

### TC-RUN-063 – A store error does not stop the skill
- Verifies: REQ-RUN-063
- Given: a store whose lookup of versions raises `StorageError("unavailable")`; verify_claim; scripted replies
- When: verify_claim runs
- Then: it ends `done` with the answer of the path without a stored graph
- And: its record has `graph_unused` `{reason: store_error, detail: unavailable}`; the same holds when the lookup raises `ConnectionError`, as a database driver does (A-244)
- And (A-245): when the store is sound but the library's lookup of the skill's pipeline fails during the stored-graph lookup (after the run's own pipeline lookup), the run raises the library's error, records no `store_error`, and makes no model or tool call

### TC-RUN-064 – A stored graph without its answer step is refused
- Verifies: REQ-RUN-064
- Given: the stored verify_claim graph saved again without its answer step (version 2); a model and tools that count their calls
- When: verify_claim runs
- Then: the run ends `refused` with an error naming the step ID, `verify.single@1` and `version 2`
- And: the model and the tools were called 0 times

### TC-WFM-212 – Snapshots name stored graphs and restore them as new versions
- Verifies: REQ-WFM-222, REQ-WFM-223
- Given: stored graphs `review` (3 versions) and `verify.single@1` (1 version)
- When: the owner takes `s`, `review` is saved twice more, and the owner restores `s`
- Then: `s` holds `{graphs, review, 3}` and `{graphs, verify.single@1, 1}` beside its library items
- And: after the restore `review` version 6 equals version 3 in content with one `restore` entry targeting 3; `verify.single@1` gets no version

### TC-WFM-213 – A restore that cannot save a graph changes nothing
- Verifies: REQ-WFM-224
- Given: a snapshot whose first graph item restores and whose second names a version that breaks `cycle` under today's rules
- When: the owner restores it
- Then: the restore is refused naming that graph and `cycle`
- And: the first graph's newest content equals its content before the call; `before restore of s` exists; no version is deleted

### TC-WFM-214 – Snapshots from before and after the move both restore (OC-2)
- Verifies: REQ-WFM-225
- Given: the snapshot `before` with `{workflows, review, 1}`; the real move; stored `review` version 2; the snapshot `after`; the removal of the old rows; an item `{workflows, gone, 1}` that no `migrate` entry names
- When: the owner restores `before`, then `after`, then a snapshot with the item `gone`
- Then: after `before`, `review` version 3 equals stored version 1; after `after`, version 4 equals version 2
- And: the item `gone` is skipped and named under `skipped` in the answer, and no graph changes (A-244)
- And (A-244): a snapshot `mid` naming old `review` version 2 (not kept, same content as version 1) and the derived document `verify_claim` restores `review` with the content of stored version 1 and names `verify_claim` under `skipped`
- And (A-245): old `g` in versions A, B, B is moved as stored 1 (old 1) and 2 (old 2), old 3 not kept; after an edit (stored 3) and the removal, a snapshot `late` naming old `g` version 3 restores version 4 with the content of stored version 2, not of version 1, and skips nothing

### TC-WFM-215 – review is seeded in the stored form, once
- Verifies: REQ-WFM-226
- Given: (a) an empty store; (b) a store with old `review`; (c) a store with stored `review`
- When: the review extension starts on each
- Then: (a) gets stored `review` version 1, equal to the move's result for the extension's document, and no `workflows` row
- And: (b) gets no stored graph; (c) gets no new version

### TC-WFM-216 – No writer of the document form is left
- Verifies: REQ-WFM-227
- Given: the production modules, read with `ast`; `sync_skills` on a store with the 15 skills
- When: the writes of the kind or table `workflows` or `context_graphs` are listed and `sync_skills` runs
- Then: writes appear only in `workflow_library.py` and `graph_api.py`
- And: `sync_skills` writes no `workflows` row

### TC-WFM-218 – Move, trial and removal across two stores
- Verifies: REQ-WFM-229, REQ-WFM-230, REQ-WFM-231 (A-243, Draft)
- Given: a files library store with old `review`, `ctx` and the derived document of verify_claim; a PostgreSQL graph store with `verify.single@1`
- When: the trial runs on both stores, then the real move, then the removal with the real report
- Then: the trial leaves both stores as they were and its throw-away store holds `ctx`, `review` and `verify.single@1`; the real move saves `review` and `ctx` with their `migrate` records into the graph store only, with the fingerprint of the library store's old rows
- And: the removal removes the three old rows from the library store and leaves the graph store as it was

### TC-WFM-219 – Snapshots and the review seed across two stores
- Verifies: REQ-WFM-232, REQ-WFM-233 (A-243, Draft)
- Given: a library on a files store whose stored graphs are in a PostgreSQL graph store holding `g1` in two versions
- When: the owner takes snapshot `s`, `g1` gets version 3, and `s` is restored; then the review seed runs on these stores and on a library store that holds the old `review`
- Then: `s` names `g1` version 2, and `g1` version 4 in the graph store has the content of version 2 and a `restore` record; the library store holds no graph record
- And: the seed saves `review` version 1 into the graph store; with the old row in the library store nothing is seeded

### TC-RTB-040 – The `migrate` record of changes
- Verifies: REQ-RTB-040
- Given: golden 6 of IF-302 v16 and four variants: without `source_version`, with `from_version` 0 on version 2, with two entries, without `n` (A-244)
- When: each is validated
- Then: golden 6 gives `None`
- And: the variants give `schema` with `source_version`, `from_version`, `entries`, `n`

### TC-IF-203-18 to TC-IF-203-22 – Contract suite IF-203 v4
- Verifies: REQ-WFM-222 to REQ-WFM-225
- Given: golden 13 to 17 of IF-203 v4 (16: a context graph's header restored whole, an old context graph refused; runs once IF-301 v6 is merged; 17 by A-244: a version the move did not keep and a derived document), on the real library and on the mock
- When: each is run
- Then: both sides answer as the golden example
- And: the v2 and v3 rows of the suite stay green unchanged

### TC-IF-302-15 – Contract suite IF-302 v16
- Verifies: REQ-RTB-040
- Given: golden 6 of IF-302 v16 and its variant without `n` (A-244), real side and mock side
- When: each is validated
- Then: both answer as golden 6, and the variant as `{schema, n}`
- And: TC-IF-302-01 to 14 stay green unchanged

### TC-WFM-220 – A failed seed does not stop the review (A-244)
- Verifies: REQ-WFM-234
- Given: the review extension's run, with a seed that raises `ConnectionError` (the store is down), then one that raises `ValueError` (the save is refused); a review that records its calls
- When: a review run starts each time
- Then: the review is called with the question
- And: one warning per run names the error

### SMOKE-MIGRATION-001 – The trial on a copy of the owner's data
- Verifies: REQ-WFM-209, REQ-WFM-210
- Given: the owner's host, the installed build, a copy of the owner's live data (the owner runs it)
- When: `python -m MIA.migrate move-documents --trial` runs on that copy
- Then: it exits 0, the live data is unchanged, and the report lists every old graph with `review` at `differences none`
- And: the time of the trial is printed

## Approval
The approval of the whole test spec (checks, edge inputs, smoke row, scenarios) is the owner's: tick the box (in Emacs `C-c C-c` on the line); the agent then sets the status to Approved and never before.

- [X] Approved by maldun (owner). Date: 2026-11-28
- [x] Approved by maldun (owner): the rows, edge input and scenarios of TC-WFM-218 and TC-WFM-219 (amendment A-243, D-575). Date: (Mal'Dun Finsterschreck, 2026-11-29)
- [X] Approved by maldun (owner): the rows, edge inputs and scenarios changed or added by amendment A-244 (TC-WFM-203 (c), 204, 206 (d), 214, TC-RUN-063, TC-RTB-040, TC-IF-203-22, TC-IF-302-15, TC-WFM-220; D-578, D-579). Date: 2026-11-29
- [X] Approved by maldun (owner): the rows, edge inputs and scenarios changed by amendment A-245 (TC-WFM-203 (d), TC-WFM-204 (A, B, A), TC-WFM-214 (c), TC-RUN-063 (library error); D-580, D-581). Date: 2026-11-30
