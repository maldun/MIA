# IF-203 – Workflow library, v6

Owner (provider): N-2.3 Workflow management (after G-V4.KOKORO: the core)   Consumers: N-2.1 API and accounts, N-2.2 Chat agent, N-2.4 Workflow execution, and every agent built on the core (v5)   Decided by: N-2   Mock complexity: 2 (in-memory library)   Suite: `tests/acceptance/contract/test_if_203_workflow_library.py` (v6 step trust: `test_if_203_v6_step_trust.py`, mock `tests/helpers/mocks/if_203_step_trust.py`; the v1 to v5 suites stay as they are)

The library of workflows (and context graphs) as versioned data, with lifecycle and estimate. N-2.1 uses it for IF-104, N-2.2 to select skills, N-2.4 to fetch the workflow it runs. Python calls; draft v0. The graph rules are those of IF-102. Snapshots (v2): a named, never changed record of the state of the skill set; the owner takes, lists and restores them. Stored graphs in snapshots (v4): a snapshot also names the newest version of every stored graph (CORE's stored form, IF-301), and a restore saves the named content as a new version.

## Operations
| Name | Input | Output | Notes |
|---|---|---|---|
| `list_ids(kind)` | `workflows` or `context_graphs` | sorted ids | |
| `read(kind, id, version=None)` | | `{"id","version","author","time","status","doc"}` | |
| `save(kind, id, doc, author, expected_version=None)` | | `{"version"}` | a new immutable version; status `draft` |
| `history(kind, id)`, `diff(kind, id, a, b)`, `restore(kind, id, version, author)` | | as IF-104 | |
| `set_status(id, status, author)` | `draft`, `tested`, `trusted`, `retired` | `{"status"}` | promotion to `tested` or `trusted` needs a specification and a benchmark record (`attach(id, "specification" or "benchmark", doc)`) |
| `estimate(id, version=None)` | | `{"order", "critical_path", "seconds", "calls", "tokens"}` | from the graph and the costs of IF-202; `order` is a topological order of process nodes |
| **[v1]** `list_ids("transforms")`, `read("transforms", id, version=None)`, `save("transforms", id, doc, author, expected_version=None)`, `history("transforms", id)` | the kind `transforms` | as for the other kinds | `doc` is {id, version, inputs, outputs, code}: the versioned code of a transform (table `transforms`, IF-302 v9), `version` is the version of the code as the file states it; a missing, empty or null `code` is valid (a stub transform); every save is a new immutable version; `read` also gives `trust` and `lifecycle`; the first `save` of an id creates the meta record (table `transform_meta`, IF-302 v8) with trust `untrusted` and lifecycle `draft`, a later save leaves it as it is (REQ-WFM-092) |
| **[v1]** `get_meta(id)` | a transform id | `{"trust","lifecycle"}` and the optional `reason`, `evidence`, `baseline_allowed`, `shipped`, `changed_by` | |
| **[v1]** `get_trust(id)`, `get_lifecycle(id)` | a transform id | the value | the read side of the two setters |
| **[v1]** `set_trust(id, trust, author)` | `untrusted`, `trusted` | `{"trust"}` | who may set it (only the owner trusts, REQ-WFM-054) is a rule of the Workflow management, not of the library |
| **[v1]** `set_lifecycle(id, lifecycle, author, evidence=None)` | `draft`, `tested`, `retired` | `{"lifecycle"}` | `evidence` is stored when given; that `tested` needs it is a rule of the Workflow management (REQ-WFM-067) |
| **[v1]** `set_meta(id, author, **fields)` | trust, lifecycle, reason, evidence, baseline_allowed (boolean), shipped (boolean), changed_by | the meta record | one new version of the meta record; `changed_by` is set to the author |
| **[v2]** `snapshot(name, account)` | a non-empty name, the calling account | `{"name","time","author"}` | owner only (REQ-WFM-061, 066). Writes one `snapshots` record with every item of the kinds `skills`, `workflows`, `context_graphs`, `transforms` and its current version; for transforms also trust and lifecycle; and the model pins in force |
| **[v2]** `read_snapshot(name)` | | `{"name","time","author","items":[{"kind","id","version","trust","lifecycle"}],"pins":{pin id: model}}` | `trust`, `lifecycle` only on items of kind `transforms` |
| **[v2]** `list_snapshots(account)` | the calling account | `[{"name","time","author"}]`, oldest first | owner only; exactly these fields (REQ-WFM-062) |
| **[v2]** `restore_snapshot(name, account)` | | `{"kept_as": <name of the automatic snapshot>}` | owner only. 1. writes the current state as the snapshot `before restore of <name>` (author: the owner); 2. calls `set_current_version` for every item, with the stored version, and writes the stored trust and lifecycle back to every transform (an `untrusted` transform stays `untrusted`, AC-40; evidence of the status change: `restore of <name>`); 3. deletes no version of any item. If a step after 1 fails, the items already changed are changed back, the automatic snapshot stays and the error is raised |
| **[v4]** graph items of `snapshot` and `restore_snapshot` | | | `snapshot` also writes one item `{"kind": "graphs", "id", "version"}` per stored graph (header table `graphs`), with its newest version. `restore_snapshot` restores a graph item by saving the content of the named version as a new version of that graph; the content is the whole stored form of that version: steps, connections and every header field, for a context graph also `categories`, `relations` and `budget` (IF-301 v6). The rules come first, as the v2 restore route of IF-104 does (REQ-API-041): a version that breaks today's rules is refused, for example a context graph stored before IF-301 v6 without categories or source notes, which is expected and not an error of the restore with a `graph_changes` record holding one `restore` entry; a graph whose newest content equals the named content gets no version; no `current_versions` pointer is written for graphs. An item of kind `workflows` or `context_graphs` whose record no longer exists restores the stored graph version whose `migrate` entry (IF-302 v16) names that kind, id and the greatest version up to the item's version, in the same way (a version the move did not keep had the content of the version before it, A-244); such an item whose kind and id no `migrate` entry names (a derived document, which the move does not move) is skipped, changes nothing, and is listed in the answer: `{"kept_as", "skipped": [item, ...]}`, the key `skipped` only when an item was skipped. If a step fails, the items already changed are changed back; a graph is changed back by saving its content from before the call as a new version |
| **[v2]** `pins()` | | `{pin id: model}` | the model pins in force (`eval-spec.md`) |
| **[v2]** `set_current_version(kind, id, version, author)` | | `{"version"}` | makes `version` the current version of the item; creates and deletes no version; the pointer lives in the table `current_versions` (IF-302 v13: one record per `kind/id`, document `{"version": n}`, written with `put`, every move kept). `restore` of v0 and v1 is **unchanged** (a new version with the old content) |

The kinds of `list_ids`, `read`, `save`, `history`, `restore` and `set_current_version` also include `skills`, `transforms`, `snapshots` (A-90 and v1). A `snapshots` record is written once; no kind is deletable. `read(kind, id)` without a version returns the **current** version; an item without a pointer record reads as its newest version, so v0 and v1 behaviour is unchanged. `save` after a pointer move writes version max+1 and moves the pointer to it; `expected_version` is checked against the current version.

**Snapshot record (open):** the stored `snapshots` document (the table `snapshots` of IF-302 v14, record id = the snapshot name) is a JSON object. Required: `name`, `time`, `author`, `items` (a list of `{kind, id, version}`; plus `trust` and `lifecycle` on transforms) and `pins`. Further fields are optional, **kept as given and never refused**; known today: `format` (integer, 1 for this text, raised when the meaning of the record changes) and `note` (free text of the owner). `read_snapshot` returns the document as stored, so a reader gets the fields it knows and ignores the rest, and a restore uses only the required ones. Each item may carry extra fields too (kept, ignored by a restore). Exception: `list_snapshots` stays exactly `name`, `time`, `author` (REQ-WFM-062, TC-WFM-062). A snapshot is written once, so a record keeps the shape of the time it was taken.

## Graph services and the edit semantics [v5]
**G-V4.KOKORO, A-321, owner 2026-12-13 (FR-116, HR-006, findings 2 and 14).** The semantics of reading and changing a graph live in the core, in plain Python, and the IF-104 routes translate to them and add no rule of their own. Whoever asks (a route, an agent, a script) gets the same version, the same refusal with the same rule and the same record of changes. Results, refusals and records are those of IF-104 v3 as the routes give them today; no behaviour changes.

| Name | Input | Output | Notes |
|---|---|---|---|
| `reader.list_graphs()`, `reader.read_graph(id, version=None)`, `reader.versions(id)`, `reader.changes(id)`, `reader.read_arrangement(id)`, `reader.toolbox_entries()` | as the routes 3 to 7, 11 and the toolbox read | as the routes' answers, without the HTTP envelope | |
| `writer.check(id, body)` | a working copy | `{"rules": [...]}` and, with no rule broken, the record check's refusal as `refused` | nothing is stored |
| `writer.save(id, body, author)` | the working copy, `expected_version`, optional `changes` | `{"version", "changed", "logged", "entries"}` | one new version with its record of changes (`editor` entries when `changes` are sent, `derived` otherwise); an unchanged copy writes nothing |
| `writer.restore(id, body, author)` | `{"version", "reason"?}` | the new version with one `restore` entry | nothing is deleted |
| `writer.save_arrangement(id, body, author)` | `{"positions": {step: {"x", "y"}}}` | `{"version", "saved"}` | places rounded; unknown steps ignored |
| `writer.editable(id)` | a graph id | – | the guard of save and restore: refuses a kind the editor cannot change |
| pure edit semantics: `problems_of(graph)`, `derive(before, after)`, `apply_change(graph, change)`, `editor_entries(current, graph, changes)`, `restore_version(storage, id, version, author, reason)` | graphs and changes as values | problems, entries or the changed graph | no storage in the first four; the library no longer imports the web module to restore a graph |

Errors of these services are the refusals of IF-104 v3 (`Refused(status, code, …)`, `NotFound`), unchanged: `conflict` with `current`, `unknown_kind`, `not_editable` with the kind and its reason, `invalid`, `rules_broken`.

## Step trust [v6]
**G-V4.GRAPHAPI.CODE, A-262, owner 2026-12-29 (D-720 to D-738; REQ-CODE-001 to 009, 014, 015).** The owner's trust in a code step is kept apart from the trust of its tool and apart from the graph: records of the table `step_trust` of IF-302 v17, record ID `<graph ID>/<step ID>`, every change a new version. The signatures of `Toolbox` and `WorkflowLibrary` do not change; both get new methods, and a graph is passed as a value (the caller reads the current version), so neither needs to read graphs. A **code step** is a step that has a connection of role `code` or names the shipped code tool `code.python` (D-426, D-729; the ID is to be confirmed in the Plan of the tool, REQ-CODE-010); it is **well formed** when it has exactly one connection of role `code`, coming from a data step that holds the code text (REQ-CODE-008). The **fingerprint** of a code step is the SHA-256 over its code text, its code tool ID, its settings, and the names of its inputs and outputs (REQ-CODE-003); place, description and reason text are not part of it.

**Library** (the records; who may write them is the Toolbox's rule, as for `set_trust`):
| Name | Input | Output | Notes |
|---|---|---|---|
| `put_step_trust(graph_id, step_id, doc, author)` | `doc` = `{"fingerprint", "by", "time"}` as IF-302 v17 validates it | `{"version"}` | one new version of the record; a bad `doc` is `ServiceError("invalid", rule="schema", detail=<field>)` and nothing is written |
| `step_trust_history(graph_id, step_id)` | | the documents oldest first (a take-back has `fingerprint` null); `[]` when none | |

**Toolbox** (the rules; the toolbox gets its records from the library it was made with):
| Name | Input | Output | Notes |
|---|---|---|---|
| `fingerprint(graph, step_id)` | a graph as the stored form gives it (with its `id`), a step ID | the fingerprint, 64 hex digits | pure, a static method |
| `trust_step(graph, step_id, account)` | the current version of the graph, a step ID, the account | `{"graph", "step", "trusted": true, "fingerprint", "by", "time"}` | owner only; writes one record with the fingerprint of the step as `graph` has it; trusting again writes a new version |
| `untrust_step(graph, step_id, account)` | as `trust_step` | `{"graph", "step", "trusted": false, "by", "time"}` | owner only; writes a record with `fingerprint` null; earlier records stay |
| `step_trust(graph_id, step_id)` | | `{"fingerprint", "by", "time"}` or `None` | `None` when never trusted or taken back |
| `step_trust_history(graph_id, step_id)` | | as the library's | |
| `changed_since_trusted(graph, step_id)` | a graph and a step ID | `true` while the step has a current record and `fingerprint(graph, step_id)` differs from it, else `false` | `false` for a step that is not a well formed code step (D-720) |
| `run_check(graph)` | a graph as the stored form gives it | the refusals in the graph's step order, one per refused code step: `{"step", "reason"}`, `reason` the first that holds of `malformed_code_step`, `tool_untrusted`, `step_untrusted`; `[]` when every code step may run | the check of REQ-CODE-006 to 008, asked once before any step; the trust of the tool is the toolbox's; a changed trusted step is not refused (REQ-CODE-015); a `trusted` written in the graph's data counts for nothing (REQ-CODE-005) |

Errors (`ToolboxError` with `code`, as `set_trust` has; the test doubles raise `ServiceError` with the same code, `rule` and `detail`): the account is not the owner `owner_only` (nothing written); a step the graph does not have `unknown_step` with `detail` the step; a step that is not a well formed code step (`trust_step`) `invalid` with `rule` `not_code_step` and `detail` the step; `untrust_step` of a step without a current record `not_trusted` with `detail` the step. A refused call changes nothing.

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| a graph rule is broken | `ServiceError("invalid", rule=…)` | nothing stored |
| unknown id, version or kind | `not_found` | nothing changed |
| stale `expected_version` | `conflict` with `detail.current` | nothing changed |
| promotion without specification or benchmark | `not_promotable` with `detail` = the missing parts | status unchanged |
| **[v1]** a value outside the lists of trust or lifecycle, an optional meta field of the wrong type or an unknown field | `ServiceError("invalid", rule="schema", detail=<field>)` | the meta record is unchanged |
| **[v2]** the account is not the owner (the account that creates accounts, REQ-WFM-066) | `ServiceError("forbidden")` (the test double raises `snapshot_store.Refused`; the real code maps it) | no snapshot written, no item or status changed, list of snapshots unchanged |
| **[v2]** unknown snapshot name | `not_found` | nothing changed |
| **[v2]** `snapshot` with a name that exists | `conflict` | nothing written |
| **[v2]** `snapshot` with an empty name, or a `set_current_version` to a version that does not exist | `ServiceError("invalid", rule="schema")` | nothing written |
| **[v4]** a graph item's named version breaks a rule of IF-301 | `ServiceError("invalid", rule=<rule>, detail={"graph": id, "version": n})` | every item changed by this call is changed back (graphs by a new version with their earlier content); the automatic snapshot stays; no version is deleted |
| **[v4]** an item of an old kind whose record is gone and whose kind and id `migrate` entries name only for later versions (A-244; an item whose kind and id no entry names is skipped, not an error) | `not_found` with `detail` = the item | as above |
| **[v2]** the automatic name `before restore of <name>` exists | not an error: the name gets the suffix ` (2)`, ` (3)`, ... | the older snapshot is unchanged |

## Bounds
| Quantity | Bound | Source |
|---|---|---|
| estimate of a graph of 200 nodes | at most 1 s | proposal, set in Plan |
| **[v2]** `snapshot` and `restore_snapshot` | no time bound; neither deletes anything | A-121 |

## Golden examples
1. Typical: save, edit, `diff` names the changed node, `restore` makes version 3 equal to version 1; status stays `draft`.
2. Failure: `set_status(id, "tested", …)` before a specification and a benchmark is `not_promotable`, `detail == ["specification", "benchmark"]`.
3. Edge: `estimate` of a graph with a session node counts its maximum cycles times the cost of one cycle.
4. **[v1]** Typical: a new transform is untrusted and draft; a second save is version 2 (TC-IF-203-05).
5. **[v1]** Typical: trusted and tested (evidence `run-1`) survive version 2; version 1 still reads its own document (TC-IF-203-06).
6. **[v1]** Failure: `fine` is refused for trust and for lifecycle with the field as detail, the statuses stay (TC-IF-203-07).
7. **[v1]** Edge: the optional meta fields are kept, a boolean field with a text is refused (TC-IF-203-08); unknown ids and stale versions are `not_found` and `conflict` (TC-IF-203-09).
8. **[v2]** Typical: 2 skills, 2 workflow graphs, 1 context graph, 3 transforms; `snapshot("before-rework")`; `read_snapshot` has 8 items with versions, the transforms with trust and lifecycle, and the pin MP-light.
9. **[v2]** Restore: state S1 stored as `a`; a skill, a workflow graph, a context graph and a transform status change (S2); `restore_snapshot("a")` gives S1, the snapshot `before restore of a` holds S2 with the owner as author, and `restore_snapshot("before restore of a")` gives S2 again; restoring `a` a second time stores `before restore of a (2)`.
10. **[v2]** Failure: a second account (created by the owner) calls `snapshot` and `restore_snapshot`: both `forbidden`; list and state unchanged. A `snapshot` with an existing name is `conflict`.
11. **[v2]** Edge: the snapshot is older than the last 3 versions of every item; after the restore the version list of every item before the call is a prefix of the list after it; an `untrusted` transform in the snapshot is `untrusted` after the restore even if it was `trusted` before.
12. **[v2]** Edge (failure inside a restore): the write of the third item fails; the first two are changed back, the state equals the one before the call, `before restore of <name>` exists, the error is raised.
13. **[v4]** Typical: stored graphs `g1` (version 3) and `g2` (version 1); `snapshot("s")` has the items `{graphs, g1, 3}` and `{graphs, g2, 1}`; `g1` is saved twice more (version 5); `restore_snapshot("s")` gives `g1` version 6 with the content of version 3 and a `graph_changes` record `g1/6` with one `restore` entry (target 3); `g2` gets no version.
14. **[v4]** Failure: the snapshot names `g1` version 2, which breaks the rule `cycle` under today's rules, after `g2`'s item was restored: `invalid` with rule `cycle` and detail `{graph: g1, version: 2}`; `g2`'s newest content equals its content before the call.
15. **[v4]** Edge (old kind after the move): a snapshot with `{workflows, review, 1}` taken before the move; after the move and the removal of the old rows, `restore_snapshot` restores the stored version of `review` whose `migrate` entry names `workflows`, `review`, 1.
16. **[v4]** Edge (context graph): a snapshot names version 1 of the context graph `ctx` with the categories `topic`, `claim` and the budget 800; `ctx` is saved with a third category and budget 1200 (version 2); `restore_snapshot` gives version 3 with exactly the categories, relations and budget of version 1. A context graph stored before IF-301 v6 (no categories, a step without a source note) breaks first the rule `category` (its step's type is no category of its header) and the restore is refused as in golden 14.
17. **[v4, A-244]** Edge (old items the move did not keep): a snapshot names `{workflows, review, 2}`, whose content equals version 1, and `{workflows, verify_claim, 1}`, a derived document; after the move (only `review` version 1 has a `migrate` entry), the removal of both old records and an edit of `review`, `restore_snapshot` gives `review` version 3 with the content of version 1 and answers `{"kept_as": "before restore of s", "skipped": [{"kind": "workflows", "id": "verify_claim", "version": 1}]}`.
18. **[v6]** Typical: the graph `g1` has the code step `c1` (a data step `code` holding `print(1)` joined to it by a connection of role `code`, the tool `code.python`); `trust_step(g1, "c1", "anna")` gives `trusted: true` with `fingerprint(g1, "c1")`, by `anna`; `step_trust("g1", "c1")` gives the same three values; `untrust_step` gives `trusted: false`, `step_trust` is `None` and `step_trust_history` has two documents, the second with `fingerprint` null; a second `untrust_step` is `not_trusted`; `trust_step` of the data step `code` is `invalid` with rule `not_code_step`, of a step the graph does not have `unknown_step`; `ben` trying `trust_step` or `untrust_step` is `owner_only` and the history is unchanged (TC-IF-203-023, 024).
19. **[v6]** Edge (the check before a run): `run_check` of `g1` with the tool untrusted and the step trusted is `[{"step": "c1", "reason": "tool_untrusted"}]`; with the tool trusted and the step never trusted `step_untrusted`; with both trusted `[]`, also after the code text of `code` was changed (the step runs, `changed_since_trusted` is true); a graph whose step data says `"trusted": true` is `step_untrusted`; a step with two connections of role `code`, and a step that names `code.python` and has none, is `malformed_code_step`; steps that are not code steps are never listed (TC-IF-203-024).

## Version history
| Version | Date | Change | Amendment |
|---|---|---|---|
| v0 | 2026-10-25 | first draft | 8 |
| v1 | 2026-11-11 | the kind `transforms` and its meta record: operations `get_meta`, `get_trust`, `get_lifecycle`, `set_trust`, `set_lifecycle`, `set_meta`, golden examples 4 to 7 (suite TC-IF-203-05 to 09) | A-90, A-111 |
| v2 | 2026-11-18 | snapshot operations (`snapshot`, `read_snapshot`, `list_snapshots`, `restore_snapshot`), `pins()`, kinds `skills` and `snapshots`; `set_current_version` and the table `current_versions` (current-version pointer; `restore` unchanged); `forbidden`; golden examples 8 to 12 | A-90, A-121 |
| v3 | 2026-11-18 | the place of the snapshot record is named: the table `snapshots` of IF-302 v14 (IF-102 v8); no change of any operation, error or example | A-161 |
| v4 | (draft 2026-11-28) | graph items in snapshots and their restore as a new version; items of the old kinds restored through the `migrate` entry after the old records are removed; two error rows; golden examples 13 to 16 (16: a context graph's header restored whole; an old context graph refused by today's rules, noted by CONTEXT). v2 and v3 behaviour for the library kinds unchanged (joint amendment at G-V4, IF-203 is frozen; G-V4.GRAPHSTORE.MIGRATION, D-561 (1), (2)). A-244 (D-578, D-579, Verify finding V-6): an old item resolves through the greatest named version up to its own; an old item whose kind and id no `migrate` entry names is skipped and listed under `skipped` in the answer instead of `not_found`; golden example 17 | A-240, A-244 |
| v5 | 2026-12-13 | the graph read and write services and the pure edit semantics are services of the core without HTTP; the IF-104 routes translate to them (FR-116); no change of any route, refusal or record, and no behaviour change; `restore_graph` no longer imports the web module (finding 2). The suites of IF-104 v3 and IF-203 are unchanged: they hold the results | A-321 |
| v6 | 2026-12-29 | step trust: the library operations `put_step_trust`, `step_trust_history` and the Toolbox methods `fingerprint`, `trust_step`, `untrust_step`, `step_trust`, `step_trust_history`, `changed_since_trusted`, `run_check`, their errors; golden 18 and 19; no change of any signature, earlier operation, error or record (G-V4.GRAPHAPI.CODE, REQ-CODE-001 to 009, 014, 015) | A-262 |
