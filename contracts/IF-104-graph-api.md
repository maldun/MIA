# IF-104 – Workflow and graph API (REST with the backend's session), v5

Owner (provider): N-2 Backend (child N-2.1, workflow logic in N-2.3)   Consumers: N-5 Graph app   Decided by: N-0 (frozen at G-V4, D-368)   Mock complexity: 2 (fake REST server on the storage mock; for the JavaScript consumer a fake `fetch` on the routes)   Suites: v5 `tests/acceptance/contract/test_if_104_v5_graph_api.py` and `test_if_104_v5_graph_api.test.mjs` (the v5 additions, golden 21 to 23; the v2 and v3 suites stay and keep passing); v4 `tests/acceptance/contract/test_if_104_v4_graph_api.py` and `test_if_104_v4_graph_api.test.mjs` (the v4 additions, golden 18 to 20; TC-IF-104-36 to 38; the v3 suites stay and keep passing); v3 `tests/acceptance/contract/test_if_104_v3_graph_api.py` and `test_if_104_v3_graph_api.test.mjs` (the v3 additions, golden 9 to 17; the v2 suites stay and keep passing); v1 `tests/acceptance/contract/test_if_104_graph_api.py` and `test_if_104_graph_api.test.mjs` (unchanged); v2 `tests/acceptance/contract/test_if_104_v2_graph_api.py` (the routes on the real backend, files and PostgreSQL) and `test_if_104_v2_graph_api.test.mjs` (the same cases on the JS mock)   Mocks: v5 `tests/helpers/mocks/if_104_v5_graph_api.py`, `.mjs` (the v3 mocks with the v5 routes and fields; v3 and v2 mocks unchanged); v3 `tests/helpers/mocks/if_104_v3_graph_api.py`, `.mjs` (the v2 mocks with the v3 routes, fields and refusals; v2 mocks unchanged); v1 `tests/helpers/mocks/if_104_graph_api.py`, `.mjs` (unchanged); v2 `tests/helpers/mocks/if_104_v2_graph_api.py`, `.mjs`

Added by amendment 7 (D-47): the graph app has no database access and no login of its own. **v2** (A-171, G-V4.VIEW, D-425 A, D-430) adds the routes of the **stored form** (CORE: one header per graph, steps and connections as their own records, local IDs) under `/api/v2`, written from the prototype's routes (round 02, reuse map R5). **v1 stays as it is** beside v2 (D-430 (3)): its routes, mocks and suite are unchanged and are retired by the subgoal that replaces their last user. Everything below the heading "v1" is the text of v1, unchanged. **v3** (A-210, G-V4.EDIT with CONTEXT's part A-226, D-605, D-631, D-643, D-646 (1)) adds the editor's routes `kinds`, `toolbox` and `copy-step`, the header of a context graph in the graph body, the entry `change_header`, and the refusals of a kind the editor cannot change; the section "v3" says what changes, everything of v2 not named there stays as it is.

# v5 (trusted code steps, G-V4.GRAPHAPI.CODE; changes against v4)

Joint amendments A-260 and A-269 (M35): IF-104 is shared; EDIT, REPLAY and CONTEXT agree (Joint amendments table of G-V4). Everything of v2 to v4 holds unless a row below says otherwise. **v4** is the create route of G-V4.CTXQUALITY (A-400: route 15 `create`, `limits`, golden 18 to 20); its text follows below. A-260 had numbered this section v4 with the routes 15 and 16; A-269 (D-744) moved it to v5, the routes 16 and 17 and golden 21 to 23, with the same content.

## v5 Routes (added)
| # | Operation | Route | Who | Request body | Answer (200) |
|---|---|---|---|---|---|
| 16 | `trust_step` | `POST /api/v2/graphs/<id>/trust-step` | owner | `{"step"}` | `{"graph", "step", "trusted": true, "fingerprint", "by", "time"}`: the step trust record of IF-203 for this graph and step is written with the fingerprint of the step as the current version of the graph has it, the account and the time (REQ-CODE-001); trusting a step again gives a new record version and the same answer shape. The graph itself gets no new version |
| 17 | `untrust_step` | `POST /api/v2/graphs/<id>/untrust-step` | owner | `{"step"}` | `{"graph", "step", "trusted": false, "by", "time"}`: the trust is taken back; the earlier records stay readable (REQ-CODE-004) |
| 18 | `trust_tool` | `POST /api/v2/toolbox/<id>/trust` | owner | `{}` | `{"id", "trust": "trusted", "by"}`: the toolbox entry of the code tool (`code.python`, the only ID this route takes) is trusted by the account (REQ-CODE-021, D-747); an entry the store does not have yet is made first. Trusting it again gives the same answer. No step gets step trust from it (D-729) |
| 19 | `untrust_tool` | `POST /api/v2/toolbox/<id>/untrust` | owner | `{}` | `{"id", "trust": "untrusted", "by"}`: the trust in the code tool is taken back; the step trust records stay as they are |

A step is trusted for its **fingerprint** (REQ-CODE-003): the SHA-256 over its code text, its code tool ID, its settings, and the names of its inputs and outputs. Where the account is not the owner nothing is written (REQ-CODE-002). A graph that carries `trusted` in its data gets no trust from it (REQ-CODE-005).

## v5 Fields (changes of route 4)
- **`steps`**, for a step of kind `transform` or `master`: `changed_since_trusted` is `true` while the step has step trust and its current fingerprint differs from the trusted one, else `false` (a step without step trust and a step that is not a code step are `false`; D-720). It replaces v2's "always `false`".
- **`steps`**, for a code step (`code` true) one more key, `step_trust`: `null` while the step has no step trust, else `{"fingerprint", "by", "time"}` of the newest record. A step that is not a code step has no `step_trust` key.
- **`reason`** is the reason of the toolbox entry as IF-203 `look_up` gives it, as stored: empty when the entry has none (a trusted entry), else its text; an empty reason is answered empty (TD-95, REQ-CODE-020), not "it is in the toolbox". A step whose entry does not exist keeps the reason "it is not in the toolbox".
- **Every route that changes trust** (the step's and, where it exists, the code tool's) answers one more key `copy` while the routes read a copy, as the writes of v3 do: `"moved"` once the changed trust is in the copy, else `"behind"`; route 4 then shows it from the copy. Without a copy the key is absent (A-423, REQ-CODE-024).

## v5 Errors (added rows)
| Condition | Signal | Routes |
|---|---|---|
| the account is not the owner | 403 `not_owner` (only the owner trusts) | 16, 17 |
| a request from a foreign `Origin` | 403 `bad_origin` | 16, 17 |
| unknown graph | 404 `not_found` | 16, 17 |
| unknown step | 404 `not_found` with `"detail": "step"` | 16, 17 |
| `step` is not a text | 422 `invalid` with `"detail": "step"` | 16, 17 |
| the step is not a code step (no connection of role `code` into it, or not exactly one from a data step, REQ-CODE-008) | 422 `not_code_step` with `step` | 16 |
| the step has no step trust to take back | 409 `not_trusted` with `step` | 17 |
| the store cannot be reached | 503 `store_unreachable` | 16, 17 |
| routes 18 and 19: the account is not the owner; a foreign `Origin`; the store cannot be reached | as for 16 and 17 | 18, 19 |
| the ID is not the code tool's | 422 `not_code_tool` with `id` (this route trusts no other entry) | 18, 19 |
| the code tool is not trusted (or has no entry) | 409 `not_trusted` with `id` | 19 |

A refused request changes nothing. Routes 16 and 17 do not need the sandbox: whether code can run is decided when a graph is run (REQ-CODE-009), not when the owner trusts it.

## v5 Golden examples (added)
On the store of v3's examples; `sample.code`'s hostile step (toolbox ID `import.demo`, a code step, untrusted entry) is called `hostile`; `anna` is the owner, `ben` a second account:
21. Trust route: `ben` trusting `hostile` gets 403 `not_owner` and the step still has `step_trust: null`; `anna` trusting it gets `trusted: true` with the fingerprint, `by: "anna"` and a time, and route 4 then shows `step_trust` with the same three values and `changed_since_trusted: false`; the graph has no new version; a foreign `Origin` gets 403 `bad_origin` and writes nothing; `anna` taking trust back gets `trusted: false`, `step_trust` is `null` again, and taking it back a second time gives 409 `not_trusted`; trusting `var.in` (a data step) gives 422 `not_code_step`; an unknown step gives 404 `not_found` with `detail: "step"`.
22. The mark: after `anna` trusted `hostile`, saving the graph with another code text in its data step changes the fingerprint: route 4 shows `changed_since_trusted: true` and `step_trust` still holds the old fingerprint; saving only a new place or description for the step leaves it `false`; trusting again makes it `false` and `step_trust` shows the new fingerprint; `step.check` (a transform that is not a code step) shows `false` and no `step_trust` key.
23. The reason as stored: a trusted toolbox entry has no reason and is answered with `reason: ""` (the entry's own reason is empty while it is trusted, IF-203 `look_up`); an untrusted entry that has a reason (`tool.imp`, untrusted, reason "imported, not reviewed") is answered with that text; the hostile step (not in the toolbox) with "it is not in the toolbox"; the text "it is in the toolbox" is not answered for any step.
24. The code tool: `code.one` has the code step `step.code` with the tool `code.python`, which has no entry yet. `ben` trusting the tool gets 403 `not_owner`; `anna` trusting `tool.imp` gets 422 `not_code_tool` and `tool.imp` stays untrusted; `anna` trusting `code.python` gets `{"id": "code.python", "trust": "trusted", "by": "anna"}`, route 4 shows `step.code` with `trust: "trusted"` and still `step_trust: null`, route 13 lists the entry as trusted; taking it back gives `trust: "untrusted"`, a second time 409 `not_trusted`.

## Not in v5
The run of a graph with code steps (IF-203, REQ-CODE-006 to 016), what the sandbox allows (N-2.4.2), a list of all trusted steps of the store, trust for any other toolbox entry than the code tool (D-747).

# v4 (create a graph, the limits for the page; changes against v3)

Added by amendment A-400 (G-V4.CTXQUALITY, S1b; FB-024, FB-027). A joint amendment at G-V4: IF-104 is frozen there (D-368); VIEW, EDIT, EDITPLUS, REPLAY and CONTEXT agree.

## v4 Routes (added)
| # | Operation | Route | Who | Request body | Answer (200) |
|---|---|---|---|---|---|
| 15 | `create` | `POST /api/v2/graphs` | owner | `{"id", "kind", "description"?}` | `{"graph", "kind", "version"}`: an empty graph of `kind` is stored as version 1 under `id`, authored by the account; `description` is the text sent, else `""`. The graph has no steps and no connections; a graph of kind `context` has the header `{"categories": [], "relations": []}`, a graph of kind `workflow` has `context_graph_id` and `testbench_id` empty. Its record of changes (route 7) has one item: version 1, `kind` `editor`, `author` the account, `entries` `[]`, `from_version` `null` |

## v4 Fields
- **`limits`** (route 1, any session): `{"label_chars": n}`, the number of characters after which the page shortens the label of a step or a connection. The backend reads it from its option `char_limit_ctx_name` (default 50). The page keeps no number of its own.
- **The ID limit** is the option `graph_id_max_chars` (default 64); route 15 refuses a longer ID. It is not part of any answer.

## v4 Order of the refusals (route 15)
After the guards of every write route (no session `401 unauthenticated`, a foreign `Origin` `403 bad_origin`, not the owner `403 not_owner`, the store down `503 store_unreachable`), in this order: the ID (`422 invalid`, `detail: "id"`), the kind (not a text `422 invalid`, `detail: "kind"`; not in route 12's answer `422 unknown_kind` with `kind`; not editable `422 not_editable` with `kind` and `reason`), the ID in use (`409 graph_exists`), the rules and the record check as a save does (`422 rules_broken` with `rules`, `422 refused` with `rule` and `detail`). A refused request writes nothing. Two requests for one new ID at once give one `200` and one `409`.

An ID is a text of 1 to the ID limit characters, each one of the ASCII letters, digits, dot, dash, underscore and colon (`A-Z a-z 0-9 . - _ :`), and it is not `.` or `..`; `a..b` and `a:b` are IDs. Everything else is refused, including a text with a non-ASCII character, a space, a slash, a NUL or a lone surrogate (the files store makes a file name from the ID, and the database and the encoder refuse some texts; D-1084).

## v4 Errors (added rows)
| Condition | Signal | Routes |
|---|---|---|
| the ID is not a text, empty, too long, has a character outside `A-Z a-z 0-9 . - _ :`, or is `.` or `..` | 422 `invalid` with `detail: "id"` | 15 |
| the kind is not a text | 422 `invalid` with `detail: "kind"` | 15 |
| a stored graph has this ID | 409 `graph_exists` | 15 |
| the kind is not in route 12's answer, or not editable | 422 `unknown_kind` with `kind`, 422 `not_editable` with `kind`, `reason` | 15 |
| the empty graph breaks a rule of its kind, or a record check refuses it | 422 `rules_broken` with `rules`, 422 `refused` with `rule`, `detail` | 15 |

## v4 Golden examples (added)
On the golden store of v3 (TC-IF-104-36 to 38; `anna` is the owner, `ben` the guest):
18. Create: `anna` posts `{"id": "tester1", "kind": "context"}`: `{"graph": "tester1", "kind": "context", "version": 1}`. Route 4 shows `tester1` as version 1 (current) of kind `context` with no steps, no connections, `categories` `[]` and `relations` `[]`; the list (route 3) names it with kind `context`, 0 steps and 0 connections; route 7 lists one item: version 1, kind `editor`, author `anna`, `entries` `[]`, `from_version` `null`. `anna` posts `{"id": "fresh.wf", "kind": "workflow", "description": "made for a test"}`: version 1, no steps, that description (the three rules of a workflow graph hold on no steps). Posting `tester1` again and posting `cp2.multi` (four versions) give `409 graph_exists` and change nothing; after a save of `tester1` with `expected_version` 1 that changes its description (version 2) posting `tester1` again is still `409` and the version is 2.
19. Refusals: `anna` posts the IDs `""`, `"a/b"`, `"."`, `".."`, `"x/.."`, `"a b"`, `" "`, `"ä"`, `"a<NUL>b"` (a NUL inside), the lone surrogate U+D800 (sent as the JSON escape `"\ud800"`), 65 times `a` and the number `123`: each `422 invalid` with `detail: "id"`; the IDs of 64 times `a`, `"a..b"`, `"a_b"` and `"a:b"` give `200`. The kind `plan` (a stored but unknown kind) and `nonsense`: `422 unknown_kind` with the kind; a kind that is not a text: `422 invalid` with `detail: "kind"`. The ID `".."` with the kind `plan`: the ID is refused first; `cp2.multi` with the kind `plan`: the kind is refused first. `ben` posting `{"id": "g1", "kind": "context"}` gets `403 not_owner`, a request with no session `401 unauthenticated`; `g1` and every refused ID are absent from the list afterwards.
20. Limits: `anna` and `ben` each get `limits` `{"label_chars": 50}` in route 1 beside `user` and `owner`.

## Not in v4
Deleting a graph, renaming a graph, creating a graph from another (a copy of a whole graph), a wider set of characters in an ID (the set above is the whole rule; the store need not check more), and the option `char_limit_ctx_name` below 10 (the backend does not start, REQ-API-111; not a route).

# v3 (editor routes, header of a context graph; changes against v2)

## v3 Routes (added)
| # | Operation | Route | Who | Request body | Answer (200) |
|---|---|---|---|---|---|
| 12 | `kinds` | `GET /api/v2/kinds` | session | | `{"kinds": {<kind>: entry}, "unknown_reason": text}`: one entry per kind of IF-301 `kinds()` (fields below); `unknown_reason` is the sentence the page shows for a stored kind that is not in the answer |
| 13 | `toolbox` | `GET /api/v2/toolbox` | session | | a list sorted by ID of `{"id", "trust", "lifecycle", "controller"}`: every toolbox entry that is not retired (IF-203 `offer`, `look_up`); `controller` true for an entry of the loop controllers (ID starting with `control.`) |
| 14 | `copy_step` | `POST /api/v2/graphs/<id>/copy-step` | owner | `{"step", "target", "name"?, "version"?}` | `{"graph", "step", "version", "changed"}`: step `step` of graph `<id>` (of `version`, default the current one) is added to graph `target` as an independent copy with the same `data` (a deep copy) under `name` (default the step's ID), with no connections, as a new version of `target` authored by the account; the record of changes of `target` gets one `add_step` entry of kind `editor`. `graph` is `target`, `step` the new step's ID |

## v3 Fields of `kinds` (route 12)
| Field | Meaning |
|---|---|
| `rules` | IF-301 `kinds()[kind]["rules"]` |
| `runs` | IF-301 `kinds()[kind]["runs"]` |
| `editable` | whether the editor may change a graph of this kind; with `reason`, a sentence for the owner, when false. A kind of IF-301 without a profile is `editable: false` with the reason "The editor has no description of this kind of graph." |
| `node_types` | the fixed types of step as field lists: `[{"type", "name", "fields", "start", "need_one_of"?, "closed"}]`; workflow: `data`, `transform`, `master` (`closed: true`); context: `[]` |
| `types_from` | context only: `"header"`, the types of step are the `categories` of the graph's own header (IF-301 v6) |
| `node_fields` | context only: the fields every step carries beside its category's fields: `[{"name": "source", "input": "text", "required": true, ...}]` |
| `connection_fields` | the fields of a connection; a `choice` may take its options from `list`: `"toolbox"` (route 13, entries matching every key of `filter`) or `"relations"` (the header's relations whose `from` and `to` allow the categories of the two ends) |

A field is IF-301 v6's field language (`name` a path into `data`, `input` one of `text`, `json`, `number`, `choice`; `required`, `object`, `above`, `whole`, `options`, `keep_unknown`) plus the form keys `label`, `message` (own words for a refusal), `list`, `filter`, and `start` on a type (the content of a new step). The form keys do not change the schema IF-301 v6 derives from a field list. `need_one_of` is `[{"fields": [names], "message"}]`: at least one of the named fields has a value.

**Until G-V4.CONTEXT is merged** the `context` entry is fixed: `editable: false`, `reason` "Editing context graphs comes with G-V4.CONTEXT.", `node_types: []`, `connection_fields: []`, no `types_from` and `node_fields` (D-602); CONTEXT replaces it by the entry above without a new version of the interface, as v2 did with the fields of the live store.

**After G-V4.CONTEXT's merge** (A-230, D-655; REQ-API-067) the `context` entry is: `editable: true` (no `reason`), `types_from: "header"`, `node_types: []`, `node_fields: [source]` and `connection_fields: [relation, source]`, where `source` is `{"name": "source", "label": "source note (where this comes from)", "input": "text", "required": true, "message": "Every item needs a source note."}` and `relation` is `{"name": "relation", "label": "relation", "input": "choice", "list": "relations", "required": true, "message": "A connection needs a relation."}` (the labels of prototype round 06, D-645).

## v3 Graph body (routes 4, 8, 9)
- A **graph** of kind `context` also carries its header fields `categories`, `relations` and `budget` (IF-301 v6) at the top: route 4 returns them when the stored header has them.
- The body of routes 8 and 9 is `{"graph": {"description"?, "nodes", "edges", "categories"?, "relations"?, "budget"?}}`.
- **Route 8 and the record check** (A-230, D-656, TD-120's target): when the rule report of route 8 is empty and a record check of the store (IF-301 `check_record`) refuses the sent graph, the answer is `{"rules": [], "refused": {"rule", "detail"}}` with the `rule` and `detail` route 9 would answer as `422 refused` for the same body; otherwise the answer has no `refused` (a body that breaks a rule gets its rule report only, as Keep refuses it with the rules first). Nothing is stored. Why: a refusal of the record check showed first on Keep, so the page offered Keep for a change Keep refuses (HR-008, Verify V-1 and V-2 of G-V4.EDIT). For a stored graph of kind `context` a header field is taken when sent and kept when not sent; route 8 reports the rule `header` first (IF-301 v6). For a graph of any other kind a sent header field is refused (`400 bad_request` with `field`); when several are sent, `field` names the first in the order `categories`, `relations`, `budget`, whatever their order in the body (interpretation, A-213, D-682).

## v3 Entries (routes 7, 9)
A new `op` **`change_header`**: `target` the field name (`categories`, `relations`, `budget`, `description`), `before` and `after` its value (`null` when absent); one entry per changed field, after the step and connection entries. It applies to every kind (a changed `description` of a workflow graph gets one too). Derived entries (no `changes` sent) include it; an editor's list whose play-back does not give the sent header and description is `changes_do_not_match`. IF-302 `graph_changes` is unchanged (it checks only that `entries` is a list). Why: a header or description change made a version with no entry, which REPLAY cannot play back (round 06 finding 7, NFR-20).

**Interpretation (A-213, D-682): playing back an editor's `change_header` entry.** An entry of an editor's list (route 9 with `changes`) plays back only when its `target` is `description` or a header field of the stored graph's kind, and its `before` equals that field's value in the graph the entries before it give (`null` when the field is absent; equal as JSON values). Otherwise the list is `422 changes_do_not_match` and no version is written. This is the rule v2 already applies to a step's `before` on the real side; the v3 mocks apply it to `change_header` too. Why: an entry whose `before` is not what was stored would let REPLAY play back a history that never happened (Verify V-9 of G-V4.EDIT).

## v3 Kinds the editor cannot change (routes 9, 10, 14)
Before any other check of the body (after session, `Origin` and owner), the kind of the stored graph (route 14: of both graphs) is looked up in the same answer as route 12: a kind that is not in it is refused `422 unknown_kind` with `kind`; a kind whose entry is `editable: false` is refused `422 not_editable` with `kind` and `reason`. Route 14 refuses two different kinds first, `422 kinds_differ` with `from_kind` and `to_kind`. Route 14's refusals come in one fixed order (A-270, D-804): `step` or `target` not a text (`invalid`, `step and target`), an unknown graph (`not_found`), the two kinds (`kinds_differ`, then the target's `unknown_kind`, `not_editable`), then `name` (`invalid`, `name`), `same_graph`, the step (`not_found`, `step`), `name_taken`, the rules and record checks; so two kinds are refused also with an empty `name`. Routes 4 to 7 and 11 stay open for such a graph: it can be looked at, and its arrangement saved (the arrangement is not a version, FR-74). Route 8 stays open too (it stores nothing).

## v3 Errors (added rows)
| Condition | Signal | Routes |
|---|---|---|
| a header field sent for a graph whose kind has no header fields | 400 `bad_request` with `field` | 8, 9 |
| the stored graph's kind is not in the `kinds` answer | 422 `unknown_kind` with `kind` | 9, 10, 14 |
| the stored graph's kind is not editable | 422 `not_editable` with `kind`, `reason` | 9, 10, 14 |
| the two graphs of a copy have different kinds | 422 `kinds_differ` with `from_kind`, `to_kind` | 14 |
| `step` or `target` not a text, or `name` empty or with a slash | 422 `invalid` with `detail` (`step and target`, `name`) | 14 |
| `target` is the graph itself | 422 `same_graph` | 14 |
| `name` already a step of `target` | 409 `name_taken` with `name` | 14 |
| unknown step | 404 `not_found` with `"detail": "step"` | 14 |
| the target graph with the copy breaks a rule of its kind, or a record check refuses it | 422 `rules_broken` with `rules`, or 422 `refused` with `rule`, `detail` (as route 9) | 14 |
| the store cannot be reached | 503 `store_unreachable` | 12 (rules only from IF-301, so 12 answers without the store; listed for 13, 14) |
| with a copy set, the live store cannot be reached (also when the copy can be read) | 503 `store_unreachable` | 9, 10, 11, 14 (A-270) |

v2's row "a rule of the graph's kind is broken: 422 `rules_broken` … routes 9, 10" already holds for a restore; VIEW's backend answers so (`graph_api_v2.py` `_keep`). A-226 §4 named `refused` as v2's answer, which was the prototype's (round 06 finding 5), not v2's: no change here.

## v3 Answers of the write routes while a copy is set (A-270, D-794)
While the backend reads a copy (route 2 `shown: "copy"`, G-V4.GRAPHSTORE.TRANSFER), the answers of routes 9, 10, 11 and 14 carry one more key, `copy`: `"moved"` when the written graph was moved into the copy before the answer; `"behind"` when the move did not run (the copy's lock held by a sync, or a conflict): the write stands in the live store and the next sync carries it. Without a copy the key is absent. The key is additive, so v3 keeps its number (as v2's live-store fields did). The mocks never set a copy, so they never send it.

## v3 Golden examples (added)
On the store of v2's examples plus `ctx.one`, a context graph with two categories, one relation and two versions, and `plan.b`, a second workflow graph with the one data step `var.b`:
9. Kinds: `guest` gets `kinds` with `workflow` (`editable: true`, three node types `data`, `transform`, `master`, each `closed: true`; the `transform` type's `toolbox_id` field a `choice` with `list: "toolbox"` and `filter: {"controller": false}`) and `context`; before CONTEXT's merge `context` is `editable: false` with its reason.
10. Toolbox: `guest` gets the toolbox entries sorted by ID; the loop controllers have `controller: true`; no retired entry is listed.
11. Copy: `owner` copies step `step.write` of `cp2.multi` into `plan.b`: `plan.b` gets a new version with step `step.write` (same `data`, no connections), `changed: true`, and the answer carries no `copy` key (no copy set); `changes` of `plan.b` lists it as `editor` with one `add_step` entry; a later change of `step.write` in `cp2.multi` leaves `plan.b` unchanged (corrected by A-270: `cp2.multi` has no step `a`, D-673, D-800).
12. Copy refusals: copying `step.write` into `plan.b` again gives 409 `name_taken`; into `cp2.multi` itself 422 `same_graph`; into `ctx.one` 422 `kinds_differ` with `from_kind: "workflow"`, `to_kind: "context"`, also with an empty `name`; none writes a version (corrected by A-270).
13. Not editable (before CONTEXT's merge; replaced by golden 16 at CONTEXT's merge, A-230): `owner` saving or restoring `ctx.one` gets 422 `not_editable` with `kind: "context"` and the reason; reading it and saving its arrangement work. After the merge a kind the editor cannot change is one of the registry without a profile (golden 9, REQ-API-071).
14. Unknown kind: a graph of kind `plan` written into the store's files by a newer program is listed with `kind: "plan"` and read without an error; saving or restoring it gives 422 `unknown_kind` with `kind: "plan"`.
15. Header entry: `owner` saves `cp2.multi` with only a new `description`: a new version, `changes` lists one `change_header` entry with `target: "description"` and the old and new text; sending `categories` for `cp2.multi` gives 400 `bad_request` with `field: "categories"`, and sending `budget` and `relations` (in this order) gives `field: "relations"`. On version 5, an editor's list with a `change_header` of `description` whose `before` is not the stored text, or with a `change_header` of `categories` (not a header field of a workflow graph), is 422 `changes_do_not_match` with no version written; the same list with the stored text as `before` and without the `categories` entry is version 6 of kind `editor` (A-213).
16. Context header (after CONTEXT's merge): `owner` saves `ctx.one` with one category added and nothing else: a new version whose `read_graph` shows the category, `changes` lists one `change_header` entry with `target: "categories"`; a save without `categories` keeps them. Since A-230 `ctx.one`'s header is two categories (`claim` with the required text `text`, `source` with the required text `url`) and the relation `supports` from `source` to `claim`, and every step and connection has a source note, so the eight rules of IF-301 v6 keep it.
17. Record check in route 8 (A-230, TD-120's target): `owner` checks `cp2.multi` with the tool of `step.write` set to `""`: `{"rules": [], "refused": {"rule": "schema_break", "detail": "toolbox_id"}}`; saving the same body gives 422 `refused` with that `rule` and `detail`; the same body with a cycle added gives its rule report (`cycle`) and no `refused`; the stored graph gives `{"rules": []}`; nothing is written.

## Not in v3
The run (`run`, G-V4.GRAPHAPI.RUN), the sync of the copy (`sync`, G-V4.GRAPHSTORE.TRANSFER), a copy of categories between graphs (done in the page's working copy and kept by route 9, D-639 F11), shape, words and colour per category in the picture (a page-side table, D-639 F9).


# v2 (stored form)

## v2 Wire (HTTP)
The session is the cookie `mia_session` of the existing accounts (IF-101: `POST /api/login`, `POST /api/logout`, `GET /api/whoami`); the page keeps no token and sends the cookie with every call (`credentials: 'same-origin'`). Every v2 route needs a session. A route that changes something also needs the `Origin` of the page (the existing guard) and an account that is the **owner** (the first account, or `owner_account` of the configuration; NFR-19). Bodies and answers are JSON. The graph ID in the path is URL-encoded; a graph ID has no slash (REQ-GTB-029), so `/api/v2/graphs/<id>/versions` is never ambiguous.

A **graph** in v2 is the stored form with local IDs, as CORE's `read_graph` gives it (REQ-WFM-144, 157): `{"id", "kind"?, "description", "context_graph_id", "testbench_id", "nodes": [{"id", "data"}], "edges": [{"id", "from", "to", "data"}]}`. `kind` is present only for a kind other than `workflow` (a workflow graph keeps its earlier shape); `data.type` of a node is its kind of step (`data`, `transform`, `master` for a workflow graph; a category for a context graph).

| # | Operation | Route | Who | Request body | Answer (200) |
|---|---|---|---|---|---|
| 1 | `me` | `GET /api/v2/me` | session | | `{"user": <account>, "owner": bool}` |
| 2 | `store` | `GET /api/v2/store` | session | | `{"store": "files" or "database", "reachable": bool, "shown": "live" or "copy", "live_reachable": bool, "lag": {"graphs": n, "since": time or null}}`: which store the backend reads (its configuration, D-430 (6)) and whether it answers now; the fields of the live store and its copy (D-460) are below |
| 3 | `list_graphs` | `GET /api/v2/graphs` | session | | a list sorted by ID of `{"id", "kind", "version", "author", "time", "description", "steps", "connections"}`; `kind` is always named here (`workflow`, `context`, or the stored text of another kind); `steps` and `connections` are counts |
| 4 | `read_graph` | `GET /api/v2/graphs/<id>` or `?version=n` | session | | `{"graph", "version", "current", "author", "time", "problems", "steps"}`: the graph of that version (default the current one); `version` the one shown, `current` the newest; `author` and `time` of the shown version; `problems` and `steps` below |
| 5 | `versions` | `GET /api/v2/graphs/<id>/versions` | session | | `[{"version", "author", "time"}]`, oldest first (REQ-WFM-158) |
| 6 | `read_arrangement` | `GET /api/v2/graphs/<id>/arrangement` | session | | `{"positions": null}` when none is saved; else `{"positions": {<step ID>: {"x", "y"}}, "version", "author", "time"}` (whole numbers) |
| 7 | `changes` | `GET /api/v2/graphs/<id>/changes` | session | | one item per graph version, oldest first: `{"version", "kind", "from_version", "author", "time", "entries"}`; `kind` is `editor`, `derived`, `restore`, or `before_the_record` (a version kept without a record: `from_version` absent, `entries` empty) |
| 8 | `check` | `POST /api/v2/graphs/<id>/check` | owner | `{"graph": {"description"?, "nodes", "edges"}}` | `{"rules": [{"rule", "parts", "text"}]}`: the rule report of IF-301 v4 `rule_report` for the stored graph's kind with the sent steps and connections; `[]` when every rule holds. Nothing is stored |
| 9 | `save` | `PUT /api/v2/graphs/<id>` | owner | `{"graph": {"description"?, "nodes", "edges"}, "expected_version"?, "changes"?}` | `{"version", "changed", "logged", "entries"}`: a new version authored by the account when something changed (`changed: true`), else the current version (`changed: false`, nothing written); `logged` whether the record of changes was written (`null` when nothing changed); `entries` the number of entries |
| 10 | `restore` | `POST /api/v2/graphs/<id>/restore` | owner | `{"version", "reason"?}` | `{"version", "restored", "changed"}`: the content of `version` saved as a new version; nothing is deleted (FR-73) |
| 11 | `save_arrangement` | `PUT /api/v2/graphs/<id>/arrangement` | owner | `{"positions": {<step ID>: {"x", "y"}}}` | `{"version", "saved"}`: one record per graph, the same for every account, not part of a graph version (FR-74, D-363); `saved` the number of places kept |

### v2 Fields
- **`problems`** (route 4): what cannot be drawn, never a rule report (D-425 A): `{"problem": "missing_step", "connection", "step", "end": "from" or "to"}` for a connection to a step the graph does not have, `{"problem": "duplicate_step", "step"}` for a step ID used twice; `[]` when everything can be drawn. The rules of a graph are route 8.
- **`steps`** (route 4): per step ID `{"kind"}` (its `data.type`, `unknown` when missing); for a step of kind `transform` or `master` also `{"trust", "lifecycle", "reason", "code", "changed_since_trusted"}`: `trust` and `lifecycle` of its toolbox entry (`untrusted`, `null`, reason "it is not in the toolbox" when the entry does not exist), `code` true when a connection into the step has `data.role` = `code` (D-426), `changed_since_trusted` always `false` until G-V4.GRAPHAPI.CODE records the trusted content (reuse map R10, D-426). A context graph's steps carry `kind` only.
- **Live and copy** (route 2, D-460): `shown` names whether the graphs shown come from the live store or from its copy, `live_reachable` whether the live store answers, `lag` how many graphs the copy is behind on and since when (the time of the oldest version the copy does not have yet). **Until G-V4.GRAPHSTORE.TRANSFER brings the copy, the values are fixed:** `shown` = `live`, `live_reachable` = `reachable`, `lag` = `{"graphs": 0, "since": null}`; TRANSFER makes them real without a new version of the interface.
- **Save body** (route 9): the stored graph's `id`, `kind`, `context_graph_id` and `testbench_id` are kept; `description` is taken when sent. `changes` is the editor's list of entries (below); when it is sent, playing it back on the current version must give the sent graph exactly, else nothing is written (`changes_do_not_match`); when it is not sent, the backend derives the entries from the two graphs and the record's `kind` is `derived`.
- **Entries** (routes 7, 9): `{"n", "op", "target", "before", "after", "reason"}`, `n` from 1; `op` is `add_step`, `remove_step`, `change_step` (target a step ID, before and after its `data`), `add_connection`, `remove_connection`, `change_connection` (target a connection ID, before and after `{"from", "to", "data"}`), or `restore` (target the restored version, one entry). A record of changes is written once, after its version, and never changed (FR-80; IF-302 `graph_changes`, A-172).
- **Arrangement body** (route 11): a place for a step the graph does not have is ignored; `x` and `y` are finite numbers, stored rounded to whole numbers.

## v2 Errors
Every error answers its status with `{"error": code}` and the fields named here. A refused request changes nothing.

| Condition | Signal | Routes |
|---|---|---|
| no or unknown session | 401 `unauthenticated` | all |
| a change from a foreign `Origin` | 403 `bad_origin` | 8 to 11 |
| the account is not the owner | 403 `not_owner` | 8 to 11 |
| unknown graph, or unknown version | 404 `not_found` (`"detail": "version"` for a version) | 4 to 11 |
| a body that is not the shape above (no `graph` object, `nodes` or `edges` not lists, `positions` not an object, a place that is not two finite numbers) | 422 `invalid` with `detail` (`graph`, `positions`, or the step ID) | 8, 9, 11 |
| `expected_version` is not the current version | 409 `conflict` with `current` | 9 |
| a rule of the graph's kind is broken | 422 `rules_broken` with `rules` (the rule report of route 8) | 9, 10 |
| a record check of the store refuses the graph (IF-301 `check_record`) | 422 `refused` with `rule` and `detail` | 9, 10 |
| the sent `changes` do not give the sent graph | 422 `changes_do_not_match` | 9 |
| the store cannot be reached | 503 `store_unreachable` | all except 1; route 2 answers `reachable: false` instead |

## v2 Bounds
None (D-425 E-H: no hard bound for opening; the opening time of a graph of about fifty steps is measured as a smoke number in VIEW's low-level spec). The v1 proposals below stay v1's.

## v2 Golden examples
On the seeded sample store (the prototype's `make_sample_store.py --broken --code`, R11) plus `cp2.multi`, a small workflow with four stored versions (the fixture of VIEW's plan, as the prototype's `cp8_check.py` builds it); owner `owner`, a second account `guest`:
1. Typical: `guest` lists the graphs and gets each with its kind, version, author, time, description and counts; reads `cp2.multi` and gets version 4 of 4 with `problems: []`; `versions` gives four entries oldest first; `?version=2` gives version 2 with its own author and time and `current: 4`.
2. Drawable problem: `read_graph("sample.broken")` gives the graph with `problems == [{"problem": "missing_step", "connection": "e2", "step": "var.gone", "end": "to"}]`; the steps `var.in`, `step.a` and the connections `e1`, `e2` are all in `graph`.
3. Marks: in `read_graph("sample.code")` the step `<img src=x onerror=alert(1)> step "quoted" & more` (toolbox ID `import.demo`, not in the toolbox) has `trust: "untrusted"` and `code: true` (its connection `e2` has the role `code`); `loop.review` has `kind: "master"`; every step of kind `transform` or `master` has `changed_since_trusted: false`; the names come back exactly as stored.
4. Save: `owner` saves `cp2.multi` with one changed step and `expected_version: 4`: version 5, `changed: true`, `logged: true`, `entries: 1`; `changes` lists version 5 as `derived` from version 4 with one `change_step` entry; saving the same graph again gives `changed: false` and no version 6.
5. Refusals: `guest` saving anything gets 403 `not_owner`; `owner` saving with `expected_version: 3` gets 409 `conflict` with `current: 5`; saving a graph with a cycle gets 422 `rules_broken` whose last item is `cycle`; none of them writes a version.
6. Restore: `owner` restores version 1 of `cp2.multi`: a new version equal in content to version 1, `restored: 1`; `changes` lists it as `restore` with one entry.
7. Arrangement: `read_arrangement` of a graph never arranged gives `positions: null`; `owner` saves `{"a": {"x": 10.4, "y": -3}, "nope": {"x": 0, "y": 0}}` and gets `saved: 1`; reading gives `{"a": {"x": 10, "y": -3}}`; a place `{"x": "far"}` gives 422 `invalid` with `detail: "a"`.
8. Store: `store` gives `{"store": "files", "reachable": true, "shown": "live", "live_reachable": true, "lag": {"graphs": 0, "since": null}}` on the file store and `"store": "database"` on PostgreSQL; with the database stopped every route but `me` and `store` answers 503 `store_unreachable`.

## Not in v2
Routes of the prototype that later subgoals add as a new version when they need them: the tool list of the editor (`toolbox`, G-V4.EDIT, FR-92; added in v3), copying a step into another graph (`copy-step`, G-V4.EDIT, FR-94; added in v3), the run (`run`, G-V4.GRAPHAPI.RUN), the sync of the copy (`sync`, G-V4.GRAPHSTORE.TRANSFER, FR-93; the fields of route 2 are already in v2, D-460).

# v1 (document form, unchanged)

## Operations
| Name | Input | Output | Notes |
|---|---|---|---|
| `login(user, password)` | account, password | session token | the same accounts and throttle as IF-101 |
| `list_ids(session, kind)` | | sorted ids | |
| `read(session, kind, id, version=None)` | | `{"id","version","author","time","doc"}` | |
| `save(session, kind, id, doc, expected_version=None)` | document | `{"version": n}` | a new immutable version, author = the session's account |
| `history(session, kind, id)` | | list of `{"version","author","time"}` | |
| `diff(session, kind, id, a, b)` | two versions | `{"nodes_added","nodes_removed","nodes_changed","edges_added","edges_removed"}` | edges as `from->to` |
| `restore(session, kind, id, version)` | | `{"version": n}` | saves the former content as a new version; the former version stays |

## Wire (HTTP) **[v1]**
The session is the cookie `mia_session` that `POST /api/login` sets, as in IF-101 v1; the page keeps no token and sends the cookie with every call (`credentials: 'same-origin'`). Bodies are JSON.

| Operation | Route | Request body | Answer (200) |
|---|---|---|---|
| `login` | `POST /api/login` | `{"user", "password"}` | `{"ok": true}` and the cookie |
| `list_ids` | `GET /api/{kind}` | | the sorted ids (a list) |
| `read` | `GET /api/{kind}/{id}` or `?version=n` | | `{"id","version","author","time","doc"}` |
| `save` | `PUT /api/{kind}/{id}` | `{"doc"}` or `{"doc", "expected_version"}` | `{"version": n}` |
| `history` | `GET /api/{kind}/{id}/history` | | list of `{"version","author","time"}` |
| `diff` | `GET /api/{kind}/{id}/diff?a=&b=` | | the diff of the operations table |
| `restore` | `POST /api/{kind}/{id}/restore` | `{"version"}` | `{"version": n}` |

An error answers its status with `{"error": code}`, plus `"rule"` for 422 and `"detail"` where the table below names one (`{"current": n}` for 409, the broken node, edge or cycle for 422). The id in the path is URL-encoded.

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| no or unknown session | 401 `unauthenticated` | nothing changed |
| wrong credentials | 401 `bad_credentials` | no session |
| unknown id, version or kind | 404 `not_found` / `unknown_kind` | nothing changed |
| `expected_version` differs from the current version | 409 `conflict` with `detail.current` | nothing changed |
| a graph rule is broken | 422 `invalid` with `rule` (`node_identity`, `adjacent_data_nodes`, `adjacent_process_nodes`, `session_stopping_criterion`, `cycle`) | no version consumed |

## Bounds
| Quantity | Bound | Source |
|---|---|---|
| read of one graph | at most 200 ms for a graph of 200 nodes | proposal, set in Plan |
| graph size | at most 500 nodes | proposal, set in Plan |

## Golden examples
1. Typical: anna logs in, saves the lookup workflow (version 1), edits one node (version 2), `diff(…,1,2)` lists the changed node, `restore(…,1)` gives version 3 equal to version 1.
2. Failure: saving a graph with a cycle `a->b->a` gives 422 `cycle`; `list_ids` shows no new id.
3. Edge: a request with a made-up session token is 401; saving with `expected_version=1` when the record is at version 2 is 409.


## Version history
| Version | Date | Change | Amendment |
|---|---|---|---|
| v0 | 2026-10-25 | first draft | 7 |
| v1 | 2026-10-31 | the wire of the routes (bodies, cookie, error body), a JavaScript mock of the routes for the Graph app and the same contract cases on them (N-5 Q-3, D-122); the operations are unchanged | A-36 |
| v2 | 2026-11-22 | the routes of the stored form under `/api/v2` (read, versions, arrangement, changes, check, save, restore, me, store), the fields `problems` and `steps` (with `changed_since_trusted` and `code`), owner-only changes, the record of changes; Python and JS mocks and suites of their own; v1 unchanged | A-171 |
| v3 | 2026-11-28 | routes `kinds`, `toolbox`, `copy-step`; the header of a context graph in the graph body; the entry `change_header`; the refusals `unknown_kind`, `not_editable`, `kinds_differ`, `bad_request` for header fields; the context entry fixed until G-V4.CONTEXT; v3 mocks and suites; v1 and v2 unchanged | A-210 (with A-226), agreed D-612 |
| v3 (interpretation) | 2026-11-29 | the play-back of an editor's `change_header` entry (target a header field of the stored kind, `before` the stored value) and the first header field named in `bad_request`, as the real side does; both v3 mocks follow it; golden 15 and TC-IF-104-32 extended; routes, bodies and answers unchanged | A-213 (D-682) |
| v3 (CONTEXT) | 2026-11-29 | the `context` entry after CONTEXT's merge (REQ-API-067); route 8 names the record check's refusal as `refused` when no rule is broken (TD-120, D-656); golden 9 with the context entry, golden 13 replaced by golden 16 at CONTEXT's merge, `ctx.one` with a valid header, golden 17; both v3 mocks follow (the context rules of IF-301 v6, the record check of an empty tool); no new version of the interface (the context entry was announced, `refused` is a field added to route 8's answer) | A-230 (D-655, D-656) |
| v3 (A-270) | 2026-11-29 | golden 11 and 12 copy the existing step `step.write` (TC-IF-104-33, 34), `plan.b` holds the one data step `var.b`; the answer key `copy` of routes 9, 10, 11, 14 while a copy is set, and their 503 while the live store does not answer; route 14's refusals in one order (the kinds first); both v3 mocks follow the order; additive, no new number | A-270 (D-673, D-794, D-800, D-803, D-804), joint amendment of G-V4 |
| v4 (A-400) | 2026-12-29 | route 15 `create` (`POST /api/v2/graphs`, golden 18 and 19), the key `limits` of route 1 (golden 20), the errors `graph_exists` and `invalid` with `detail: "id"`; suites TC-IF-104-36 to 38 | A-400 |
| v4 (A-408) | 2026-12-29 | the ID rule of route 15 is a safe character set (`A-Z a-z 0-9 . - _ :`, 1 to the ID limit characters, not `.` or `..`); golden 19 refuses a space, `"ä"`, a NUL, a lone surrogate and names `"a_b"`, `"a:b"` as accepted; TC-IF-104-37 | A-408 |
| v5 | 2026-12-29 | routes `trust_step` and `untrust_step`; `steps` gets `step_trust` for a code step and a real `changed_since_trusted`; `reason` as stored (TD-95); errors `not_code_step`, `not_trusted`; golden 21 to 23 (TC-IF-104-039 to 041); first numbered v4 with the routes 15 and 16, renumbered on 2026-12-30 because CTXQUALITY's create route is v4 | A-260, A-269 (D-720 to D-737, D-744, REQ-CODE-001, 002, 004, 014, 017, 020) |
