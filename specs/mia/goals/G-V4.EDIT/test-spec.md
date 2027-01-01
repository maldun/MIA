# Test specification: G-V4.EDIT

**Requirements:** `requirements.md` (REQ-API-069 to 078, REQ-WFM-172, REQ-GA-056 to 089, REQ-GA-043 changed; REQ-GA-090 and REQ-GA-017 changed proposed by amendment A-213; all groups accepted, D-623 to D-629, D-660, D-661)   **High-level spec:** HR-001 to HR-009 (no hard bound, D-614 (5))   **Contract:** IF-104 v3 (A-210 with A-226, agreed D-612; golden 9 to 16)   **Status:** Approved (2026-11-28, written by the agent, for the owner's review one check at a time)

Where they go at the merge: the TC-IF-104 and TC-API rows into the test spec of N-2.1, TC-WFM-192 into N-2.3, the TC-GA rows into N-5, SMOKE-EDIT-001 into the root smoke tests.

Every check is exact: the expected value is a status and error code, a version number, an entry list, a set of offered choices, a disabled or enabled control, or what the page shows. No check is statistical (no model step, no noisy measurement). The page checks run on the real page modules: on the fake DOM against the JS mock of IF-104 v3 (level *page*, stage 1) or in headless Firefox against the real backend (level *browser*, stage 2).

**Who writes which part of the v3 suite.** EDIT's step 4 writes the v3 mocks (Python and JS) with every route of v3, `copy-step` included, so G-V4.EDITPLUS's page checks can use them, and the suite cases of golden 9, 10, 13, 14, 15 (TC-IF-104-28 to 32). The cases of golden 11, 12 (copy) are written by G-V4.EDITPLUS's plan, golden 16 (context header) by G-V4.CONTEXT's, each against these mocks.

**Protected checks of VIEW that change** (amendment A-211, written outside the implementing session, TR-EDIT-007, D-670): TC-GA-039 (REQ-GA-043 changed). TC-GA-026 stays: REQ-GA-064 is met inside `drawing.js` (released after settling); the unit test `tests/js/graph-drawing-scheme.test.mjs` (not protected) changes test-first in the implementing task.

**The page's end in headless Firefox** (amendment A-212, D-679): headed Firefox goes by Tab from the page's last control to its toolbar (the address bar) and from there to the page's start; headless Firefox keeps the focus on the last control. In TC-GA-067's Tab part and TC-GA-069 a Tab that leaves the focus on the same element (not the body), and that the page did not cancel, counts as reaching the address bar; the check then puts the focus on the body, so the next Tab starts at the top of the page. A page that moves the focus itself (a trap) or cancels the Tab gets no such step. History: 2026-11-29, added for A-212 (D-679, T-06's stop condition).

**Amendment A-213** (drafted 2026-11-29, D-680 to D-682; protected changes drafted in `specs/mia/amendments/A-213/`, written outside the implementing session): TC-GA-074 (REQ-GA-090, one check when Edit starts) and TC-GA-075 (REQ-GA-017 changed, the edit state in the status bar) are new page checks in `tests/acceptance/graph_edit_page.test.mjs`; TC-IF-104-32 (golden 15) is extended by IF-104 v3's interpretation of an editor's `change_header` entry and of the first header field named, and both v3 mocks follow it. VIEW's TC-GA-021 stays: VIEW's page without the editor offers no Edit, so it still says `read-only`. The unit test `tests/js/store-note.test.mjs` (not protected) changes test-first in T-08 if `graphStatus` changes. History: 2026-11-29, added for A-213.

**Moved at the merge (2026-11-29):** the test cases, edge inputs and scenarios are now in the node test specs: `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/test-spec.md` (TC-IF-104-28 to 32, TC-API-071 to 080), `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/test-spec.md` (TC-WFM-192), `specs/mia/nodes/N-5-graph-app/test-spec.md` (TC-GA-052 to 075 and the smoke row SMOKE-EDIT-001, as VIEW's SMOKE-VIEW-002; TC-GA-039 (changed) in place), each in the section "Test cases of G-V4.EDIT". The test requirements TR-EDIT-001 to 010 go into `specs/mia/test-requirements.md` by the owner's script `tools/apply_merge_g_v4_edit.sh`. This file stays as the record of the goal.

## Test cases
| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-IF-104-28 | REQ-API-069, REQ-API-070, REQ-API-072 | contract | 1 | golden 9, real backend (files) and both mocks | as golden 9 | exact |
| TC-IF-104-29 | REQ-API-073 | contract | 1 | golden 10, real backend and both mocks | as golden 10 | exact |
| TC-IF-104-30 | REQ-API-075 | contract | 1 | golden 13, real backend and both mocks | as golden 13 | exact |
| TC-IF-104-31 | REQ-API-074, REQ-WFM-172 | contract | 1 | golden 14, real backend (files and PostgreSQL) and both mocks | as golden 14 | exact |
| TC-IF-104-32 | REQ-API-076, REQ-API-077 | contract | 1 | golden 15 (extended by A-213), real backend and both mocks | as golden 15: also `budget` and `relations` sent give `field: "relations"`; on version 5 a `change_header` with a `before` that is not the stored text, or of `categories`, is 422 `changes_do_not_match` with no version; with the stored text version 6 of kind `editor` | exact |
| TC-API-071 | REQ-API-069 | component | 1 | the v3 backend on a throw-away files store; sessions of `owner`, `guest`, none | `owner` and `guest` get the same answer: keys exactly `workflow`, `context`; `rules`, `runs` equal to IF-301 `kinds()`; `unknown_reason` not empty; no session 401 `unauthenticated` | exact |
| TC-API-072 | REQ-API-070 | component | 1 | as TC-API-071; IF-301's `rule_report` on a one-step graph per start content | the workflow profile as golden 9 (TR-EDIT-001's table); each start content gives no item of `step_kind` or `stop_limit` | exact |
| TC-API-073 | REQ-API-071, REQ-API-072 | component | 1 | as TC-API-071, once with the registry of IF-301, once with a registry that adds a kind `demo` | `context`: `editable: false`, the reason of REQ-API-072, `node_types: []`, `connection_fields: []`, no `types_from`, no `node_fields`; `demo`: `editable: false`, the reason of REQ-API-071, empty lists | exact |
| TC-API-074 | REQ-API-073 | component | 1 | the v3 backend on a store whose toolbox has five entries: `a.one`, `b.two` (retired), `control.loop`, `control.wait`, `z.last` | IDs `a.one`, `control.loop`, `control.wait`, `z.last` in this order; `controller` true for the two `control.` IDs only; each with trust and lifecycle as stored; no session 401 | exact |
| TC-API-075 | REQ-API-074, REQ-API-075 | component | 1 | the golden store with `ctx.one` and `odd.plan`; `owner`; for each graph a save with a malformed body, a save with a wrong `expected_version`, a restore of version 1 | `odd.plan`: 422 `unknown_kind`, `kind: "plan"`, three times; `ctx.one`: 422 `not_editable`, `kind: "context"`, the reason, three times; reading, check and arrangement save of both answer 200; the version lists are unchanged | exact |
| TC-API-076 | REQ-API-076 | component | 1 | `cp2.multi`; `owner`; check and save each with `categories`, then with `relations`, then with `budget` | 400 `bad_request` with the field named each time; no version written | exact |
| TC-API-077 | REQ-API-077 | component | 1 | `cp2.multi` version 4; `owner`; a save with only a new description; a save with a changed step and a new description; no `changes` sent | first: one entry `change_header`, `target: "description"`, `before`/`after` the texts; second: `change_step` `n` 1, `change_header` `n` 2 | exact |
| TC-API-078 | REQ-API-078 | component | 1 | `cp2.multi` version 4; `owner`; a save with a new description and `changes` without `change_header`; the same with it | first 422 `changes_do_not_match`, no version; second version 5, `logged: true`, `entries: 1` | exact |
| TC-API-079 | HR-009 (REQ-API-032 to 034 in force) | component | 1 | the v3 backend; `guest`; routes 8, 9, 10, 11 on `cp2.multi` with valid bodies | each 403 `not_owner`; no version and no arrangement written | exact |
| TC-API-080 | HR-008 | component | 1 | the v3 backend; `owner`; one workflow graph per rule of IF-301's workflow list, each breaking only that rule (RULES' rule graphs, TR-EDIT-002); each graph stored, then checked, saved, and restored from a version that breaks the rule | route 8's `rules`, route 9's `rules_broken` and route 10's `rules_broken` are equal per graph; no version written by the refused calls | 0 differences |
| TC-WFM-192 | REQ-WFM-172 | component | 1 | `odd.plan` (kind `plan`, two versions) written into a files store and into a throw-away PostgreSQL 16 store as a newer program would (TR-EDIT-002) | `list_graphs` names it with kind `plan`; `read_graph` of version 1 and 2 gives its steps and connections and `kind: "plan"`; no exception | exact |
| TC-GA-052 | REQ-GA-056 | page | 1 | the page on the JS mock, `cp2.multi` version 4, the owner | Edit shows the side panel with an empty rule report and no changes; after typing a connection name, Discard, opening `sample.code` and Edit, every editing input is empty | exact |
| TC-GA-053 | REQ-GA-057, REQ-GA-058 | page | 1 | as TC-GA-052, in edit mode | two added `transform` steps: two new distinct IDs, start content of golden 9, both handed to the drawing; removing `step.write`: the working copy lacks it, `e1` and `e2`, three entries; on a fresh page removing `e2` keeps both its steps (D-671); no save request | exact |
| TC-GA-054 (changed) | REQ-GA-220, REQ-GA-060 | browser | 2 | the real page in Firefox, `cp2.multi`, the owner | edit mode: a Shift-drag from `var.in` to `var.out` opens the connection form with both ends; confirm adds `var.in`→`var.out`; cancel adds nothing; outside edit mode the drag moves the step and opens no form; the form way: from `var.in`, to `var.out`, role `order` adds that connection; the choices list exactly the working copy's step IDs | exact |
| TC-GA-055 | REQ-GA-061, REQ-GA-062 | page | 1 | as TC-GA-052, in edit mode, the mock's check answering the real rule set (TR-EDIT-004) | before a change Keep disabled; `var.out`→`step.write` sends one check, shows `cycle` with its text and parts, Keep disabled with "Fix the rules above to keep"; Undo sends one check, no rule, Keep enabled | exact |
| TC-GA-056 | REQ-GA-063, REQ-GA-081 | page | 1 | as TC-GA-052, in edit mode | after Edit Undo and Redo disabled; three changes, Undo twice, Redo once: working copy and drawing show changes 1 and 2, two entries, only check requests; after a fourth change Redo disabled | exact |
| TC-GA-057 | REQ-GA-065, REQ-GA-043 (changed) | page | 1 | as TC-GA-052; two changes, a reason typed for the second; then a restore of version 2 from the history | Keep: one `PUT` with `expected_version: 4`, two entries, the second with the reason; version 5 shown as current, edit mode left; Restore: one `POST` restore; over the whole check only GET, `check`, that `PUT` and that `POST` were sent | exact |
| TC-GA-039 (changed) | REQ-GA-043 (changed) | browser | 2 | VIEW's check of opening, dragging, settings and history, extended by Edit, ten changes, Undo, Redo and Discard | only GET and `check` requests to IF-104 | exact |
| TC-GA-058 | REQ-GA-064 | browser | 2 | the real page in Firefox, `sample.code`; then the same with a saved arrangement | `step.check` dragged by 100 px twice ends 200 px from its first place and stays there 2 s; a saved step dragged by 100 px moves 100 px | ±2 px |
| TC-GA-059 | REQ-GA-066, REQ-GA-067 | page | 1 | as TC-GA-052 with two changes; the mock answering keep 409 `conflict` `current: 5`, then 422 `rules_broken` (`cycle`); a restore answered 422 `not_editable` | 409: the panel says the graph changed to version 5; working copy, entries and undo deep-equal to before; 422: `cycle` and its text named, working copy unchanged; restore: the reason named | exact |
| TC-GA-060 | REQ-GA-068, REQ-GA-069 | browser | 2 | the real page in Firefox, `cp2.multi` in edit mode | two changes: Discard asks "Drop 2 changes?", No keeps the session, Yes shows version 4 outside edit mode; no change: Discard leaves without asking; one change: choosing `sample.code` and choosing version 2 each ask "Drop 1 change?"; a reload raises the `beforeunload` dialog; with no change nothing asks | exact |
| TC-GA-061 | REQ-GA-070, REQ-GA-071 | page | 1 | as TC-GA-052; the history of `cp2.multi`; version 2 shown | Restore beside 3, 2, 1, not 4; Restore beside 2 sends one restore of 2, then version 5 current; in edit mode no Restore; on version 2 the actions row offers "Restore this version", on version 4 not | exact |
| TC-GA-062 | REQ-GA-072, REQ-GA-073, REQ-GA-076 | page | 1 | as TC-GA-052 with a `master` step (`stop.max_repetitions` 3), a `data` step `{"type": "data", "value": 1, "note": "x"}`, connection `e1` | the `master` form: `toolbox_id` a choice, the two stop limits number fields with the stored values and golden 9's labels; the `data` step: `value` in the form, `{"type": "data", "note": "x"}` as other-fields text, `note` changed to `"y"` there changes only `note`, `type` changed to `"transform"` there gives the processing step's form; `e1`: `role` choice and `as` text, empty; `role` = `order` changes only `data.role` | exact |
| TC-GA-063 | REQ-GA-074, REQ-GA-075 | page | 1 | as TC-GA-062; the mock's toolbox of TC-API-074 | `stop.max_seconds` = `-1` names the field ("above 0"); both limits cleared names the group's message; other-fields text `{"note":` names "not JSON"; working copy unchanged after each; `transform`'s choice offers `a.one`, `z.last`, `master`'s `control.loop`, `control.wait`, each with trust and lifecycle | exact |
| TC-GA-064 | REQ-GA-077 | page | 1 | the JS mock with the made-up profile `demo` of TR-EDIT-009 and a `demo` graph | add a step, fill its form, a missing required text refused with its message, connect with a relation; the side panel holds none of the words of TR-EDIT-009's list | exact |
| TC-GA-065 | REQ-GA-078 | page | 1 | the JS mock with `ctx.one` (context not editable) and `odd.plan` (kind `plan`, not in the answer) | `ctx.one`: "context" and REQ-API-072's reason shown, Edit disabled, no Restore in the history; `odd.plan`: "plan" and the `unknown_reason`, Edit disabled, no Restore | exact |
| TC-GA-066 | REQ-GA-079, REQ-GA-080 | browser | 2 | the real page in Firefox at 1500 × 900 px, `cp2.multi` | edit mode: the side panel's left edge right of the picture's right edge; its seven parts in the order of REQ-GA-079; the left column has the step list, the hint and no input; choosing a step in the list shows its form in the side panel; outside edit mode no side panel and the picture as wide as in VIEW | exact |
| TC-GA-067 | REQ-GA-082, REQ-GA-083 | browser | 2 | as TC-GA-066, a `transform` form open | side panel scrolled to its end: the rule report and Keep inside its visible box; Tab from the address bar: Edit, Undo, Redo, the step list, the picture, the first control of the side panel, before the history and the status bar | exact |
| TC-GA-068 | REQ-GA-084 | browser | 2 | as TC-GA-066, once with `mia.theme` dark, once light; a confirmation open | background and text colour of the side panel, a form field, the rule report and the confirmation equal the token values of that theme (TR-EDIT-005); the editor's style sheets hold no colour literal | exact |
| TC-GA-069 | REQ-GA-085 | browser | 2 | as TC-GA-066, key presses only | open `cp2.multi`, Edit, add a `data` step, set its value, connect it to `step.write` through the form, Undo, Redo, Keep: version 5 holds the step and the connection | exact |
| TC-GA-070 | REQ-GA-086, HR-009 | browser | 2 | the real page in Firefox as the second account, `cp2.multi` current and version 2 | none of Edit, Undo, Redo, Restore, "Restore this version", the side panel in the page | 0 controls |
| TC-GA-071 | REQ-GA-087 | browser | 2 | the real page in Firefox, `sample.code` and a graph holding the payloads of TR-EDIT-008 as step ID, field value, tool and connection name, in edit mode | each payload literally in the step choices, the form, the other-fields text and the changes; no element of a payload created; no dialog | exact |
| TC-GA-072 | REQ-GA-088, HR-008 | browser | 2 | the real page in Firefox on a throw-away files store with `cp2.multi`; the owner | the walk of HR-008 ends with version 5 holding exactly the kept changes and version 6 equal in content to version 2; no write request before Keep; each rule-breaking working copy of the walk gets the same rules from check and from keep | 0 differences |
| TC-GA-073 | REQ-GA-089 | browser | 2 | two Firefox pages as the owner on the store of TC-GA-072, both editing `cp2.multi` version 4 | the first keeps (version 5); the second's Keep says the graph changed to version 5, its working copy deep-equal to before; no version 6 | exact |
| TC-GA-074 | REQ-GA-090 | page | 1 | the page on the JS mock, `sample.broken` (its connection `e2` ends at the missing step `var.gone`) and `cp2.multi`, the owner; the check route held once until released | while the start check has not answered no `[data-rules-ok]`; then one check sent, `[data-rule=connection_endpoints]` with the mock report's text and parts, no `[data-rules-ok]`, Keep disabled with "Fix the rules above to keep", no entry; `cp2.multi`: Edit sends one check and shows `[data-rules-ok]`; only reads and checks sent | exact |
| TC-GA-075 | REQ-GA-017 (changed) | page | 1 | the page on the JS mock, `cp2.multi` (four versions) and `ctx.one`, the owner; a second page as `ben` | the status bar's text holds exactly one of `editing`, `editable`, `read-only`: `editable` on version 4; `editing` after Edit and after a change; `editable` after Discard (Yes); `editable` on version 5 after Keep; `read-only` on version 2, on `ctx.one` and for `ben` on `cp2.multi` | exact |
| SMOKE-EDIT-001 | REQ-API-069, REQ-API-072, REQ-GA-086 | smoke | 1 | the deployed backend on the target, read only | `GET /api/v2/kinds` as the owner gives `workflow` editable and `context` not editable; the page served as the second account shows no Edit | exact |

## Edge inputs
| Input | Expected | Checked by |
|---|---|---|
| a registry of IF-301 with no kind at all | `kinds: {}` and the `unknown_reason`; no exception | TC-API-073 |
| the toolbox store not reachable | route 13 503 `store_unreachable`; route 12 still answers (rules only from IF-301) | TC-API-074 |
| a stored graph of an unknown kind whose step record is in neither known member table | `read_graph` names the missing member as a drawable problem or refuses with a reason; no `KeyError`, no 500 | TC-WFM-192 |
| a save of `odd.plan` from a session that is not the owner | 403 `not_owner` (owner before kind, A-210 order) | TC-API-075 |
| a number field typed `1e309`, `NaN`, `" 3 "` | refused naming the field, or `3` taken for the last; working copy unchanged for the refused ones | TC-GA-063 |
| other-fields text of 1 MB | refused or taken; the page answers on its normal path, no hang (no bound) | TC-GA-063 |
| a drag from a step onto itself in edit mode | no connection form opens | TC-GA-054 |
| Undo pressed fifty times with three changes | three undone, the rest ignored; no error | TC-GA-056 |

## Statistical checks (M19)
None: every check is exact.

## Benchmarks and baselines
None (no hard bound, D-614 (5)).

## Smoke tests (run in Phase 6, target environment)
SMOKE-EDIT-001 (above).

## Validation criteria
| ID | Criterion | How, by whom | Settles |
|---|---|---|---|
| VAL-EDIT-01 | Without instructions, the owner opens a workflow graph, changes one field of one step and keeps it in under three minutes | the owner, in Validate of G-V5 (parked, D-386), timed from opening the graph to the kept version; descriptive (one user) | NFR-18 |

## Scenarios
<!-- one block per check, in plain language, approved before the check is built -->

### TC-IF-104-28 to TC-IF-104-32 – Contract suite IF-104 v3 (EDIT's cases)
- Verifies: REQ-API-069, 070, 072 to 077, REQ-WFM-172
- Given: the golden store of IF-104 v3 (v2's store plus `ctx.one`, `plan.b` and `odd.plan`); the real backend and the Python and JS mocks of v3
- When: golden 9, 10, 13, 14 and 15 run on each side
- Then: every side gives exactly the answer the golden example states
- And: golden 14 runs on the files and the PostgreSQL backend; golden 15 includes IF-104 v3's interpretation (A-213): `budget` and `relations` sent for `cp2.multi` name `relations`; on version 5 an editor's `change_header` of `description` with version 4's text as `before`, or one of `categories`, is refused `changes_do_not_match` with no version written, and with the stored text as `before` it is version 6 of kind `editor`
- History: 2026-11-29, golden 15's part extended by amendment A-213 (D-682, Verify V-9)

### TC-API-071 – The kinds answer for every session
- Verifies: REQ-API-069
- Given: the v3 backend on a fresh files store; the owner, a second account, and no session
- When: each asks for the kinds
- Then: the owner and the second account get the same answer: the kinds `workflow` and `context`, each with the rules and the "runs" flag of the rule registry, and a sentence for an unknown kind
- And: without a session the answer is "not logged in"

### TC-API-072 – The profile of the workflow kind
- Verifies: REQ-API-070
- Given: the kinds answer of TC-API-071
- When: the `workflow` entry is read, and each type's start content is checked by the rule set as a one-step graph
- Then: it is editable with the three closed types and their fields as TR-EDIT-001's table lists them; the tool field of a processing step offers processing tools, of a loop-controlling step controllers; a loop-controlling step needs one of its two stop limits
- And: no start content breaks the rules of a step on its own

### TC-API-073 – Kinds the editor cannot change are described as such
- Verifies: REQ-API-071, REQ-API-072
- Given: the v3 backend, once with today's rule registry and once with a registry that has a third kind `demo` without a description
- When: the kinds are asked
- Then: `context` is not editable, with the sentence "Editing context graphs comes with G-V4.CONTEXT." and no types
- And: `demo` is not editable, with the sentence "The editor has no description of this kind of graph." and no types

### TC-API-074 – The toolbox answer
- Verifies: REQ-API-073
- Given: a store whose toolbox holds five entries, one of them retired, two of them loop controllers
- When: the toolbox is asked
- Then: the four entries that are not retired come back sorted by ID, each with its trust and lifecycle, the two controllers marked as such
- And: without a session the answer is "not logged in"

### TC-API-075 – Kinds the editor cannot change cannot be kept or restored
- Verifies: REQ-API-074, REQ-API-075
- Given: the golden store with the context graph `ctx.one` and `odd.plan` of the unknown kind `plan`; the owner
- When: the owner sends for each a save with a broken body, a save with a wrong expected version, and a restore of version 1
- Then: every call on `odd.plan` is refused "unknown kind: plan", every call on `ctx.one` "not editable: context" with its reason, whatever else is wrong with the request
- And: reading, checking and saving the arrangement of both still work, and no version is written

### TC-API-076 – Header fields of a workflow graph are refused
- Verifies: REQ-API-076
- Given: the workflow graph `cp2.multi`; the owner
- When: the owner sends a check and a save carrying categories, then relations, then a budget
- Then: each is refused as a bad request naming the field
- And: no version is written

### TC-API-077 – A changed description gets its entry
- Verifies: REQ-API-077
- Given: `cp2.multi` at version 4; the owner
- When: the owner saves it with only a new description, and later with a changed step and a new description, without sending entries
- Then: the first new version is explained by one header entry for the description, with the old and the new text
- And: in the second the step entry comes first and the header entry second

### TC-API-078 – The editor's entries must explain the description
- Verifies: REQ-API-078
- Given: `cp2.multi` at version 4; the owner
- When: the owner saves a new description with an entry list that lacks the header entry, then with the header entry
- Then: the first is refused because the entries do not match, and no version is written
- And: the second is kept as version 5 with its record written

### TC-API-079 – Another account changes nothing through the v3 backend
- Verifies: HR-009
- Given: the v3 backend; the second account
- When: it calls check, save, restore and arrangement save on `cp2.multi` with valid bodies
- Then: each is refused "not the owner"
- And: no version and no arrangement is written

### TC-API-080 – Check, keep and restore name the same rules
- Verifies: HR-008
- Given: one workflow graph per rule of the workflow kind, each breaking only that rule
- When: each is checked, saved, and restored from a stored version that breaks the rule
- Then: the three answers name the same rules in the same order for every graph
- And: none of the refused calls writes a version

### TC-WFM-192 – A graph of an unknown kind can be read
- Verifies: REQ-WFM-172
- Given: `odd.plan`, a graph of the kind `plan` with two versions, written into a files store and into a PostgreSQL store as a newer program would write it
- When: the graphs are listed and each version of `odd.plan` is read
- Then: the list names it with kind `plan`, and each version comes back with its steps, connections and kind `plan`
- And: nothing fails

### TC-GA-052 – Edit starts clean
- Verifies: REQ-GA-056
- Given: the page with `cp2.multi` at version 4 open, as the owner
- When: the owner chooses Edit; later types a connection name, discards, opens `sample.code` and chooses Edit again
- Then: the side panel opens with no broken rule and no change listed
- And: on the second graph every editing input is empty

### TC-GA-074 – Edit shows the stored graph's rule report from the start
- Verifies: REQ-GA-090
- Given: the page on the JS mock with `sample.broken` at version 1 open, as the owner; its connection `e2` ends at the missing step `var.gone`, so the mock's check reports `connection_endpoints`; the check route holds its next answer until the check releases it
- When: the owner chooses Edit, and the held check is then answered
- Then: while the check has not answered, the side panel does not say "No rule is broken."; after it answered exactly one check was sent, the side panel names `connection_endpoints` with its text and parts and does not say "No rule is broken.", Keep is disabled with "Fix the rules above to keep", and no change is listed
- And: after Discard, on `cp2.multi` (which breaks no rule) Edit sends one check and the side panel says "No rule is broken."; only reads and checks were sent
- History: 2026-11-29, new by amendment A-213 (D-681, Verify V-3)

### TC-GA-075 – The status bar says what the owner can do
- Verifies: REQ-GA-017 (changed)
- Given: the page on the JS mock with `cp2.multi` (four versions) and `ctx.one` (a kind the editor cannot change), as the owner; a second page as `ben`
- When: the owner opens `cp2.multi`, chooses Edit, makes a change, discards (Yes), edits again, makes a change and keeps, shows version 2, opens `ctx.one`; `ben` opens `cp2.multi`
- Then: the status bar's text holds exactly one of the words `editing`, `editable`, `read-only`: `editable` on version 4 before Edit, `editing` after Edit and after the change, `editable` on version 4 after Discard and on version 5 after Keep
- And: `read-only` on version 2, on `ctx.one` and on `ben`'s page
- History: 2026-11-29, new by amendment A-213 (D-682, Verify V-5)

### TC-GA-053 – Add and remove
- Verifies: REQ-GA-057, REQ-GA-058
- Given: `cp2.multi` in edit mode
- When: the owner adds two processing steps, then removes the processing step `step.write`; on a fresh page, removes connection `e2`
- Then: the two new steps have different new IDs and the start content of a processing step, and both are drawn
- And: removing `step.write` also removes its two connections (three entries); removing a connection keeps its steps; nothing is saved

### TC-GA-054 (changed) – Connect by Shift-dragging and by the form
- Verifies: REQ-GA-220 (replaces REQ-GA-059), REQ-GA-060
- Given: the real page in Firefox, `cp2.multi`, the owner
- When: in edit mode the owner drags from `var.in` to `var.out` with Shift held, confirms; drags again with Shift held and cancels; outside edit mode drags the same way; in edit mode uses the connection form with from `var.in`, to `var.out`, role "order"
- Then: the Shift-drag in edit mode opens the connection form with both ends filled, and the connection is added only on confirm
- Changed by A-401 (G-V4.CTXQUALITY): the drag carried no Shift before; the plain drag is TC-GA-215's
- And: outside edit mode the drag only moves the step; the form adds the connection with the role, offering exactly the graph's steps as ends

### TC-GA-055 – Broken rules are shown and block Keep
- Verifies: REQ-GA-061, REQ-GA-062
- Given: `cp2.multi` in edit mode; the mock answers checks with the real rule set
- When: the owner adds a connection from `var.out` back to `step.write`, then undoes it
- Then: after the change the rule "cycle" is shown with its text and the steps involved, and Keep is disabled with "Fix the rules above to keep"
- And: after Undo no rule is shown and Keep is enabled; before any change Keep was disabled

### TC-GA-056 – Undo and redo
- Verifies: REQ-GA-063, REQ-GA-081
- Given: `cp2.multi` in edit mode
- When: the owner makes three changes, undoes two, redoes one, then makes a fourth
- Then: the picture and the working copy show changes one and two, two entries are listed, and only checks were sent
- And: Undo and Redo are disabled when there is nothing to undo or redo, and Redo is disabled after the fourth change

### TC-GA-057 – Keep, and the page writes only on Keep and Restore
- Verifies: REQ-GA-065, REQ-GA-043 (changed)
- Given: `cp2.multi` at version 4 in edit mode
- When: the owner makes two changes, gives the second a reason, keeps; then restores version 2 from the history
- Then: one save is sent with expected version 4 and the two entries, the second with its reason, and version 5 is shown as current outside edit mode
- And: one restore is sent; apart from these two, the page sent only reads and checks

### TC-GA-039 (changed) – The page writes nothing until Keep
- Verifies: REQ-GA-043 (changed)
- Given: VIEW's walk of opening, dragging, settings and history in Firefox
- When: the owner also chooses Edit, makes ten changes, undoes, redoes and discards
- Then: only reads and checks were sent

### TC-GA-058 – A placed step can be moved again
- Verifies: REQ-GA-064
- Given: the real page in Firefox with `sample.code`; later the same graph with a saved arrangement
- When: the owner drags `step.check` by 100 px, then by another 100 px; and drags a step with a saved place by 100 px
- Then: `step.check` ends 200 px from where it started and is still there 2 s later
- And: the saved step moves by 100 px

### TC-GA-059 – A conflict or refusal loses nothing
- Verifies: REQ-GA-066, REQ-GA-067
- Given: `cp2.multi` in edit mode with two changes; the mock answers the keep first with "conflict, current 5", then with the broken rule "cycle"; a restore with "not editable"
- When: the owner keeps twice and restores
- Then: after the conflict the panel says the graph changed to version 5, and the working copy, the entries and Undo are exactly as before
- And: after the refused keep "cycle" is named, after the refused restore the reason is named; the working copy stays unchanged

### TC-GA-060 – Discard and leaving ask first
- Verifies: REQ-GA-068, REQ-GA-069
- Given: the real page in Firefox, `cp2.multi` in edit mode
- When: with two changes the owner chooses Discard and answers No, then Yes; with none, Discard; with one change, picks `sample.code`, then version 2; reloads the page
- Then: Discard asks "Drop 2 changes?"; No keeps everything, Yes shows version 4 outside edit mode; with no change it leaves without asking
- And: picking another graph or version asks "Drop 1 change?"; the reload brings the browser's leave warning; with no change nothing asks

### TC-GA-061 – Restore from the history and from the version shown
- Verifies: REQ-GA-070, REQ-GA-071
- Given: `cp2.multi` with versions 1 to 4, outside edit mode
- When: the owner opens the history and chooses Restore beside version 2; later shows version 2 and version 4
- Then: Restore is offered beside versions 3, 2 and 1 and not beside 4; choosing it sends one restore of version 2, and version 5 becomes current
- And: on version 2 the actions row offers "Restore this version", on version 4 it does not; in edit mode no Restore is offered

### TC-GA-062 – Forms of steps and connections
- Verifies: REQ-GA-072, REQ-GA-073, REQ-GA-076
- Given: a graph in edit mode with a loop-controlling step (max repetitions 3), a data step with an extra key `note`, and connection `e1`
- When: the owner selects each in turn and changes the other-fields text and the role
- Then: the loop-controlling step shows its tool as a choice and its two stop limits as number fields, filled and labelled
- And: the data step shows `value` in the form and `type` and `note` as other-fields text; changing `note` there changes only `note`, changing `type` to processing gives the processing step's form (D-662); the connection shows its role and name fields, and changing the role changes only the role

### TC-GA-063 – Values that do not fit, and the tool choice
- Verifies: REQ-GA-074, REQ-GA-075
- Given: the graph of TC-GA-062 and a toolbox of five entries, one retired, two controllers
- When: the owner types `-1` as max seconds, clears both stop limits, types broken JSON as other fields, and opens the tool choices of a processing and a loop-controlling step
- Then: each wrong value is named beside its field with the reason, and the working copy is unchanged
- And: the processing step offers the two ordinary tools, the loop-controlling step the two controllers, each with trust and lifecycle

### TC-GA-064 – A kind the page has never seen
- Verifies: REQ-GA-077
- Given: a made-up kind `demo` described only in the kinds answer (TR-EDIT-009), and a graph of it
- When: the owner edits it: adds a step, fills its form, leaves a required text empty, connects two steps with a relation
- Then: everything works from the description alone, and the empty required text is refused with its message
- And: no word of the workflow kind appears in the side panel

### TC-GA-065 – Kinds the editor cannot change are shown read-only
- Verifies: REQ-GA-078
- Given: the context graph `ctx.one` and `odd.plan` of the unknown kind `plan`
- When: the owner opens each and its history
- Then: each shows its kind and why it cannot be edited
- And: Edit is disabled and no Restore is offered

### TC-GA-066 – Layout B
- Verifies: REQ-GA-079, REQ-GA-080
- Given: the real page in Firefox at 1500 × 900 px with `cp2.multi`
- When: the owner chooses Edit, then picks a step in the step list, then leaves edit mode
- Then: a side panel right of the picture holds the rule report, adding a step, the connection form, the form, the changes, Keep and Discard in this order
- And: the left column keeps the step list and a hint, with no input; picking a step there shows its form in the side panel; outside edit mode the side panel is gone and the picture as wide as before

### TC-GA-067 – Rule report and Keep in view; Tab order
- Verifies: REQ-GA-082, REQ-GA-083
- Given: layout B with a long processing-step form
- When: the side panel is scrolled to its end, and the owner presses Tab from the address bar
- Then: the rule report and Keep are both still visible in the side panel
- And: the focus goes Edit, Undo, Redo, the step list, the picture, the side panel, and only then history and status bar
- Note: "the address bar" is reached as headed Firefox does after the page's last control; in headless Firefox the check emulates that step (A-212, D-679, see above). History: 2026-11-29, note added by A-212 (proposed).

### TC-GA-068 – The editor in light and dark
- Verifies: REQ-GA-084
- Given: layout B in edit mode with a confirmation open, once in the dark and once in the light theme
- When: the colours of the side panel, a form field, the rule report and the confirmation are read
- Then: they equal the theme's token colours
- And: the editor's styles name no colour of their own

### TC-GA-069 – Editing by keyboard
- Verifies: REQ-GA-085
- Given: the real page in Firefox, key presses only (a Tab past the page's last control goes on at the page's start, as in headed Firefox; emulated in headless Firefox, A-212, D-679; History: 2026-11-29, added by A-212, proposed)
- When: the owner opens `cp2.multi`, chooses Edit, adds a data step, sets its value, connects it to `step.write` through the form, undoes and redoes the connection, keeps
- Then: version 5 holds the new step and the connection

### TC-GA-070 – Another account sees no editing control
- Verifies: REQ-GA-086, HR-009
- Given: the real page in Firefox as the second account, `cp2.multi`; on the same server the owner sees Edit, so the check can fail (D-672, TR-EDIT-006)
- When: it opens the current version and version 2
- Then: no Edit, Undo, Redo, Restore, "Restore this version" or side panel is in the page

### TC-GA-071 – Content in the editor is text
- Verifies: REQ-GA-087
- Given: `sample.code` and a graph whose step ID, a field value, a tool and a connection name are each a payload of TR-EDIT-008 (saved through route 9 as the owner)
- When: the owner edits them, opens the forms, the choices and the changes, and types a payload into the other-fields text (a closed type cannot store an extra key, D-672)
- Then: each payload is shown exactly as stored
- And: no element of a payload is created and no dialog opens

### TC-GA-072 – AC-1 in the browser
- Verifies: REQ-GA-088, HR-008
- Given: the real page in Firefox on a fresh store with `cp2.multi`, the owner
- When: the owner adds a step and a connection, changes a field through its form and one through the other-fields text, tries a value the form refuses, undoes two changes and redoes one, tries a connection that makes a cycle and sees the rule, keeps, and restores version 2
- Then: version 5 holds exactly the kept changes and version 6 has the content of version 2
- And: nothing was written before Keep; each rule-breaking working copy, sent as a save outside the page (Keep is disabled in the page), is refused with the same rules the check named (D-672); Restore from the history list asks nothing

### TC-GA-073 – AC-2 in the browser
- Verifies: REQ-GA-089
- Given: two Firefox pages as the owner, both editing `cp2.multi` at version 4
- When: the first keeps, then the second keeps
- Then: the first makes version 5; the second is told the graph changed to version 5
- And: the second's working copy is exactly as before, and there is no version 6

### SMOKE-EDIT-001 – The editor is there on the target
- Verifies: REQ-API-069, REQ-API-072, REQ-GA-086
- Given: the deployed release on the target host, read only
- When: the kinds are asked as the owner, and the page is opened as the second account
- Then: `workflow` is editable and `context` is not
- And: the second account sees no Edit
