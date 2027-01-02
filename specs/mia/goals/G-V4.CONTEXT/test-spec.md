# Test specification: G-V4.CONTEXT

**Requirements:** `requirements.md` (REQ-GTB-061 to 072, REQ-WFM-169 to 171, REQ-API-067, 068, REQ-GA-046 to 055; changes of REQ-GTB-035 and REQ-WFM-156; approved by the owner 2026-11-28)   **High-level spec:** HR-001 to HR-008 (no hard bound, D-646 (3))   **Contract:** IF-301 v6 (A-225, golden 37 to 42)   **Status:** Approved (written by the agent 2026-11-28, accepted by group by the owner 2026-11-28; 2026-11-29 Plan step 4 part 2: TC-API-070, TC-GA-043, 049, 050 changed with A-230 and D-657 to D-659, see their History lines)

Where they go at the merge: the TC-GTB and TC-IF-301 rows into the test spec of N-3.2, TC-IF-104-35 into N-2.1's, the TC-WFM rows into N-2.3, the TC-API rows into N-2.1, the TC-GA rows into N-5, SMOKE-CONTEXT-001 into the root smoke tests.

Every check is exact: the expected value is a rule name, a list of parts, a version number, a schema answer (accepted or refused, with the detail) or what the page shows. No check is statistical. The checks of the page run after G-V4.EDIT's editor core and IF-104 v3 are merged (D-631, D-646); the backend checks run after RUN's merge (IF-301 v5, D-644).

The fixtures `ctx.lookup` and `ctx.other` are those of prototype round 06 (`proto_checks/cp26_check_fixtures.py`, the graphs the owner validated, D-645), copied into a test helper (TR-CONTEXT-002).

**Moved at the merge (2026-11-30):** the test cases, edge inputs and scenarios are now in the node test specs: `specs/mia/nodes/N-3-database/nodes/N-3.2-workflows-and-context-graphs/test-spec.md` (TC-IF-301-41 to 46, the contract scenario split into one per check with the same text; TC-GTB-055 to 069; SMOKE-CONTEXT-001 with its scenario, beside the rules it checks; TC-GTB-037 and 038 rewritten in place for A-225's eight context rules), `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/test-spec.md` (TC-WFM-189 to 191; TC-WFM-174 (changed) in place), `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/test-spec.md` (TC-IF-104-35, TC-API-069, 070), `specs/mia/nodes/N-5-graph-app/test-spec.md` (TC-GA-042 to 051; SMOKE-EDIT-001's row and scenario follow A-230: `context` editable), each in the section "Test cases of G-V4.CONTEXT". The test requirements TR-CONTEXT-001 to 010 go into `specs/mia/test-requirements.md` by the owner's script `tools/apply_merge_g_v4_context.sh`. This file stays as the record of the goal.

## Test cases
| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-IF-301-41 | REQ-GTB-061, REQ-GTB-062 | contract | 0 | golden 37 and its variants, real side and mock side | as golden 37 | exact |
| TC-IF-301-42 | REQ-GTB-063, REQ-GTB-065 | contract | 0 | golden 38, both sides | as golden 38 | exact |
| TC-IF-301-43 | REQ-GTB-035, REQ-GTB-069 to 072 | contract | 0 | golden 39 and its variants, both sides | as golden 39 | exact |
| TC-IF-301-44 | REQ-GTB-068, REQ-GTB-069, REQ-GTB-072 | contract | 0 | golden 40, both sides | as golden 40 | exact |
| TC-IF-301-45 | REQ-GTB-069, REQ-GTB-072 | contract | 0 | golden 41, both sides | as golden 41 | exact |
| TC-IF-301-46 | REQ-GTB-067 | contract | 0 | golden 42, both sides | as golden 42 | exact |
| TC-IF-104-35 | HR-008 (TD-120's target, D-656) | contract | 1 | IF-104 v3 golden 17 (A-230), the real backend (files and PostgreSQL) and both v3 mocks | `cp2.multi` with the tool of `step.write` `""`: check `{"rules": [], "refused": {"rule": "schema_break", "detail": "toolbox_id"}}`, save 422 `refused` with the same rule and detail; with a cycle as well only its rules; the stored graph `{"rules": []}`; no version written | exact |
| TC-GTB-055 | REQ-GTB-061 | unit | 0 | the header of `ctx.lookup` with categories, relations and budget 2000; the same without the three | `check_record("graphs", …)` gives `None` for both | exact |
| TC-GTB-056 | REQ-GTB-062 | unit | 0 | the header of `ctx.lookup` with budget `0`, `true`; a relation `to` `["claim"]`; a category without `id`; a field `input` `"date"` in `topic` | `schema_break` with the detail `budget`, `budget`, `relations`, `categories`, `categories.topic` | exact |
| TC-GTB-057 | REQ-GTB-063 | unit | 0 | one field list per input kind (text required, json object, number whole above 0, choice with options, choice with `keep_unknown`); a field `stop.max_seconds` number above 0 required | each schema accepts and refuses the steps of TR-CONTEXT-001's table; `{"stop": {}}` and `{"stop": {"max_seconds": 0}}` refused, `{"stop": {"max_seconds": 1}}` accepted | exact |
| TC-GTB-058 | REQ-GTB-064 | unit | 0 | the field list of `master` with the group `stop.max_repetitions`, `stop.max_seconds` | `{"type": "master", "toolbox_id": "x", "stop": {}}` refused; with either limit accepted | exact |
| TC-GTB-059 | REQ-GTB-065 | unit | 0 | the category `claim` of golden 38; a `transform` step with a field `note` | the claim with `note` accepted; the transform `schema_break` naming `note` (REQ-GTB-022 in force) | exact |
| TC-GTB-060 | REQ-GTB-066 | unit | 0 | the header of golden 37; the same with a second category whose field has `input` `"date"` | `{"topic": <schema of REQ-GTB-063>}` both times; no exception | exact |
| TC-GTB-061 | REQ-GTB-067 | unit | 0 | `transform` and `master` steps with `toolbox_id` `""` and `"x"` | `""`: `schema_break` naming `toolbox_id`; `"x"`: accepted | exact |
| TC-GTB-062 | REQ-GTB-067, HR-008 | property | 1 | the field lists of `data`, `transform`, `master` (`closed`); the golden steps of IF-301, the 20 samples of CP26 and the generated steps of TR-CONTEXT-003 | the derived schema and `TYPE_SCHEMAS` give the same answer (accepted, or refused with the same detail) for every step | 0 differences |
| TC-GTB-063 | REQ-GTB-035 (changed) | unit | 0 | `kinds()`; a context graph with two identical connections under the IDs `e1`, `e2`, with categories, relations and source notes so no other rule breaks | the rules of `context` are the eight names in the order of REQ-GTB-035; `runs` false; the report is exactly `duplicate_connection ["e2"]` | exact |
| TC-GTB-064 | REQ-GTB-068 | unit | 0 | golden 39's graph with a malformed category `topic` and a relation to the unknown category `nope` | the first item is `header ["categories.topic", "relations"]`; no `category` item for `t1` | exact |
| TC-GTB-065 | REQ-GTB-069 | unit | 0 | golden 39, 40, 41; a `topic` step without the required `title` | `category ["c1"]`; none for `t1` in golden 40; `category ["p1"]`; `category` naming the step without `title` | exact |
| TC-GTB-066 | REQ-GTB-070 | unit | 0 | golden 39's graph with budget `-1`, `0`, `true`, `"5"`, NaN, `2000`, `0.5`, none | `budget ["budget"]` for the first five; no `budget` item for the last three | exact |
| TC-GTB-067 | REQ-GTB-071 | unit | 0 | golden 39 (`c1` with `""`), a connection with `"source": "  "`, one without `source` | `source_note` naming `c1`, then the two connections | exact |
| TC-GTB-068 | REQ-GTB-072 | unit | 0 | golden 39 with relation `knows`; `about` allowing only `from` `claim` used from `topic` to `topic`; `about` allowing `from` `topic` and only `to` `claim` used from `topic` to `topic` (A-231); golden 40 and 41 | `relation ["e1"]` three times; no `relation` item in golden 40 and 41 | exact |
| TC-GTB-069 | REQ-GTB-068 to 072 | unit | 0 | the malformed context inputs of "Edge inputs" | every input gives a list of rule items; no exception | exact |
| TC-WFM-189 | REQ-WFM-169 | component | 1 | `ctx.lookup` saved in a throw-away files store (version 1); saved again with budget 1000; saved a third time unchanged | version 2 with budget 1000 in its header; version 1 keeps 2000; the third save makes no version | exact |
| TC-WFM-190 | REQ-WFM-170 | component | 1 | the store of TC-WFM-189; a context graph saved without the three header fields | reading version 1 gives budget 2000, version 2 gives 1000, both with `categories` and `relations` at the top; the second graph reads without the three keys | exact |
| TC-WFM-191 | REQ-WFM-171 | component | 1 | `ctx.lookup` with a step `{"type": "topic", "source": "x"}` without `title`; the same with `title` | the first save is refused naming the category rule and writes no version; the second is saved | exact |
| TC-WFM-174 | REQ-WFM-156 (changed) | component | 1 | AC-CORE-16's graph with a header listing its category and a relation allowing it, and a source note on every item | the save is accepted (no order, alternation, writer or stop-limit rule applied) | exact |
| TC-API-069 | REQ-API-067 | component | 1 | the `kinds` route of IF-104 v3 on a throw-away files store | the entry `context` as in REQ-API-067's acceptance criterion | exact |
| TC-API-070 | REQ-API-068, HR-008 (TD-120) | component | 1 | `ctx.lookup` in a throw-away files store; the owner's session; `plan.b` (workflow) in the same store | check with `"budget": 0` reports `budget`; save with a new relation gives a version that holds it; save without the three keys keeps the stored ones; a topic step without `title` is named by `category` alone; `plan.b` with its tool `""`: check `{"rules": [], "refused": {"rule": "schema_break", "detail": "toolbox_id"}}`, save 422 `refused` with the same rule and detail (A-230, D-656) | exact |
| TC-GA-042 | REQ-GA-046 | page | 1 | the page with the IF-104 v3 mock, `ctx.lookup` open for editing; `ctx.other` listed | the step kinds are the categories of `ctx.lookup` in header order; after copying `person`, also `person`; after undo, not | exact |
| TC-GA-043 | REQ-GA-047, HR-008 (TD-120) | page | 1 | as TC-GA-042; one step and one connection selected in turn; a new claim and a new connection without a note; `cp2.multi` with a new processing step | each form has the required field "source note", its text fields multi-line (textarea, D-659); clearing it shows its message and leaves the working copy as it was; the rule `source_note` names the new step and connection, Keep disabled; for `cp2.multi` the refusal `schema_break` `toolbox_id` is shown in the rules part and Keep is disabled (A-230, Q-1, D-656) | exact |
| TC-GA-044 | REQ-GA-048 | page | 1 | as TC-GA-042; a new `claim` step; a pair of steps no relation allows | from the claim to `t.water` only `about` is offered; for the other pair no relation, with the sentence that none of the graph's relations allows it | exact |
| TC-GA-045 | REQ-GA-049 | page | 1 | as TC-GA-042; the header text | budget 0 in the text shows `budget`, Keep disabled; undo gives the old budget and enables Keep | exact |
| TC-GA-046 | REQ-GA-050 | page | 1 | as TC-GA-042; the texts `{"budget": 5,` and `[1]` | a message beside the text each time; working copy, undo list and rule report unchanged | exact |
| TC-GA-047 | REQ-GA-051 | page | 1 | as TC-GA-042; the copy from `ctx.other` | `person` and `knows_about` added; `topic` named as already present, nothing added for it; undo removes the copy | exact |
| TC-GA-048 | REQ-GA-052 | page | 1 | a look table giving `topic` an ellipse in one colour and `claim` a box in another; `ctx.lookup` and a step of `person` (not in the table) | the drawing options give each step its category's shape and colour and the category name; `person` gets the default look and the label `person` | exact |
| TC-GA-049 | REQ-GA-053 | page | 1 | `ctx.lookup`; a workflow graph | the legend lists the categories drawn with shape and colour and no workflow words; for `cp2.multi` the workflow step types its steps use (data "data" ellipse, transform "processing" box, as `step-marks.js` `kindOf`) and no category; `swarm.one` no legend (A-230, D-658) | exact |
| TC-GA-050 | REQ-GA-054 | browser | 2 | the real page in Firefox on a throw-away store; per payload of TR-CONTEXT-009 a context graph whose category name, relation name, one field value and one source note are that payload | each payload shows literally in the form, the kind choice of a new step (the "step list"), the relation choice, the header text, the legend and the picture labels; the text fields are textareas, so the 300-character payload keeps its new line (D-659); no element of the payloads is created; no dialog opens (A-230) | exact |
| TC-GA-051 | REQ-GA-055, HR-007 | browser | 2 | the real page in Firefox on a throw-away store with `ctx.lookup` and `ctx.other`; one graph per context rule | AC-1 ends with versions 2 and 3; per rule graph, the report while editing, the refused keep and the refused restore are equal | 0 differences |
| SMOKE-CONTEXT-001 | REQ-GTB-067, REQ-GTB-069, REQ-GTB-071 (D-639 F2, F4) | smoke | 1 | the live store on the target, read only, before the release | no context graph without categories, no step without a source note, no `transform` or `master` step with an empty `toolbox_id` | 0 found |

## Edge inputs
| Input | Expected | Checked by |
|---|---|---|
| a context graph that is not an object; `nodes` = `"x"`; a step that is not an object; `data` = `[]` | a list of rule items, no exception (as REQ-GTB-040) | TC-GTB-069 |
| `categories` = `{}`; a category that is a number; `fields` = `"x"`; `relations` = `null` | `header` naming `categories` or `relations`; no exception | TC-GTB-069, TC-GTB-064 |
| a budget of `1e309` (infinite after parsing) | `budget` | TC-GTB-066 |
| a source note of only tabs and new lines | `source_note` | TC-GTB-067 |
| header text of 1 MB in the page | the page answers within its normal path; refused or taken as JSON, no hang (no bound) | TC-GA-046 |

## Statistical checks (M19)
None: every check is exact.

## Benchmarks and baselines
None (no hard bound, D-646 (3)).

## Smoke tests (run in Phase 6, target environment)
SMOKE-CONTEXT-001 (above): the preflight of D-639 F2 and F4.

## Validation criteria
None new. The goal's Validate is the first test run of G-V5 (parked, D-386); OC-1 was tried by the owner on the prototype (D-645).

## Scenarios
<!-- one block per check, in plain language, approved before the check is built -->

### TC-IF-301-41 to TC-IF-301-46 – Contract suite IF-301 v6
- Verifies: REQ-GTB-061 to 063, 065, 067 to 072, REQ-GTB-035
- Given: the golden examples 37 to 42 of IF-301 v6; the real Graph tables and the mock of IF-301 v6
- When: each golden example runs on both sides
- Then: both sides give exactly the answer the golden example states

### TC-IF-104-35 – Contract suite IF-104 v3: route 8 names the record check's refusal
- Verifies: HR-008 (TD-120's target, D-656)
- Given: the golden store of IF-104 v3 with `cp2.multi` at version 4; the real backend (files and PostgreSQL) and the Python and JS mocks of v3
- When: the owner checks `cp2.multi` with its processing step's tool `""`, saves it, checks it with a cycle added, and checks it as stored
- Then: the first check answers no rule and the refusal `schema_break` `toolbox_id`, the save is refused with that rule and detail
- And: the body with a cycle gets its rule report only, the stored graph an empty report and no refusal, and no version is written
- History: 2026-11-29, new by A-230 (Plan step 4 part 2, golden 17)

### TC-GTB-055 – A well-formed header is accepted
- Verifies: REQ-GTB-061
- Given: the header of `ctx.lookup` with its categories, relations and budget 2000
- When: the Graph tables check the header record
- Then: nothing is refused
- And: the same header without categories, relations and budget is not refused either

### TC-GTB-056 – A malformed header is refused, naming the part
- Verifies: REQ-GTB-062
- Given: the header of `ctx.lookup`, changed in one place each time: budget `0`; budget `true`; a relation leading to the category `claim` the header does not have; a category without `id`; a field of `topic` with the input kind `"date"`
- When: the Graph tables check each header record
- Then: each is refused as `schema_break`, naming `budget`, `budget`, `relations`, `categories` and `categories.topic`

### TC-GTB-057 – The schema follows from the field list
- Verifies: REQ-GTB-063
- Given: one field list per input kind, and a field `stop.max_seconds` (a number above 0, required)
- When: the schema is derived from each list and the steps of TR-CONTEXT-001's table are checked against it
- Then: each step is accepted or refused as the table says
- And: `{"stop": {}}` and `{"stop": {"max_seconds": 0}}` are refused, `{"stop": {"max_seconds": 1}}` is accepted

### TC-GTB-058 – At least one of a group
- Verifies: REQ-GTB-064
- Given: the field list of a loop-controlling step, with the group "max repetitions or max seconds"
- When: a step with an empty `stop`, one with `max_repetitions` 3 and one with `max_seconds` 10 are checked
- Then: the first is refused, the other two are accepted

### TC-GTB-059 – Categories are open
- Verifies: REQ-GTB-065
- Given: the category `claim` of golden 38, and a processing step
- When: a claim with an extra field `note` and a processing step with an extra field `note` are checked
- Then: the claim is accepted
- And: the processing step is refused naming `note`, as before (REQ-GTB-022)

### TC-GTB-060 – The categories of a header as schemas
- Verifies: REQ-GTB-066
- Given: the header of golden 37, and the same with a second category whose field has an unknown input kind
- When: the schemas of the categories are asked
- Then: both answers hold `topic` with its schema and nothing else; nothing raises

### TC-GTB-061 – A processing step names a tool
- Verifies: REQ-GTB-067
- Given: a processing step and a loop-controlling step, each once with the tool `""` and once with `"x"`
- When: each is checked
- Then: with `""` both are refused naming `toolbox_id`; with `"x"` both are accepted

### TC-GTB-062 – The field lists and the stored schemas agree
- Verifies: REQ-GTB-067, HR-008
- Given: the field lists of the three workflow types; the golden steps of IF-301, the 20 samples of CP26 and the generated steps of TR-CONTEXT-003
- When: every step is checked against the schema derived from its type's field list and against the stored schema
- Then: both answers are the same for every step: accepted, or refused with the same detail (0 differences)

### TC-GTB-063 – Eight rules for a context graph
- Verifies: REQ-GTB-035 (changed)
- Given: the registry of kinds; a context graph whose header lists its categories and relations, every item with a source note, and two identical connections `e1` and `e2`
- When: the registry is read and the graph is checked
- Then: the context kind lists the eight rules in the order of REQ-GTB-035 and cannot run
- And: the report is exactly `duplicate_connection` naming `e2`

### TC-GTB-064 – The header rule names every broken part once
- Verifies: REQ-GTB-068
- Given: the graph of golden 39 with a field of `topic` that has an unknown input kind and a relation leading from the unknown category `nope`
- When: the graph is checked
- Then: the first item is `header` naming `categories.topic`, then `relations`
- And: the step `t1` of category `topic` is not named by `category`

### TC-GTB-065 – The category rule
- Verifies: REQ-GTB-069
- Given: golden 39, 40 and 41, and a `topic` step without its required `title`
- When: each is checked
- Then: golden 39 names `c1` under `category`; golden 40 has no `category` item; golden 41 names `p1`; the step without `title` is named

### TC-GTB-066 – The budget rule
- Verifies: REQ-GTB-070
- Given: the graph of golden 39 with the budget set to `-1`, `0`, `true`, `"5"`, NaN, `2000`, `0.5`, and without a budget
- When: each is checked
- Then: the first five give `budget` naming `budget`; the last three give no `budget` item

### TC-GTB-067 – The source note rule
- Verifies: REQ-GTB-071
- Given: golden 39 (the step `c1` with an empty source note), plus a connection whose note is two spaces and one without a note
- When: the graph is checked
- Then: `source_note` names `c1`, then the two connections

### TC-GTB-068 – The relation rule
- Verifies: REQ-GTB-072
- Given: golden 39 with the relation `knows`; a relation `about` that allows only claims as its start, used from a topic to a topic; a relation `about` that allows topics as its start and only claims as its end, used from a topic to a topic; golden 40 and 41
- When: each is checked
- Then: the first three name `e1` under `relation`; golden 40 and 41 have no `relation` item
- History: 2026-11-30, Verify V-1, amendment A-231 (D-860): the third graph added (only the `to` end is not allowed), so the check fails when the rule stops judging a relation's `to` end; Draft for the owner's approval with A-231. Approved by the owner on 2026-11-30 (A-231,D-860)

### TC-GTB-069 – Malformed context input never raises
- Verifies: REQ-GTB-068 to 072
- Given: the inputs of "Edge inputs"
- When: each is checked as a context graph
- Then: each gives a list of rule items, and no exception escapes

### TC-WFM-189 – The header is kept with the graph
- Verifies: REQ-WFM-169
- Given: a throw-away files store with `ctx.lookup` saved once (version 1, budget 2000)
- When: it is saved with budget 1000 and nothing else changed, then saved again unchanged
- Then: version 2 holds budget 1000 in its header and version 1 still holds 2000
- And: the unchanged save makes no new version

### TC-WFM-190 – The header is read with every version
- Verifies: REQ-WFM-170
- Given: the store of TC-WFM-189, and a context graph saved without categories, relations and budget
- When: versions 1 and 2 of `ctx.lookup` and the second graph are read
- Then: version 1 has budget 2000 and version 2 has 1000, both with categories and relations at the top of the graph
- And: the second graph has none of the three keys

### TC-WFM-191 – Each step is checked against its own graph's categories
- Verifies: REQ-WFM-171
- Given: `ctx.lookup` with an added `topic` step that has a source note but no `title`
- When: it is saved, then saved again with a `title`
- Then: the first save is refused with the category rule and writes no version; the second save writes one

### TC-WFM-174 – No workflow rules for a context graph (changed)
- Verifies: REQ-WFM-156 (changed)
- Given: AC-CORE-16's graph (two connected steps of the same category and a cycle), now with a header that lists the category and a relation allowing it, and a source note on every item
- When: it is saved
- Then: it is accepted: no order, alternation, writer or stop-limit rule is applied

### TC-API-069 – The editor profile of the context kind
- Verifies: REQ-API-067
- Given: the backend on a throw-away files store
- When: the `kinds` route is asked
- Then: the entry `context` is editable, takes its step types from the header, has the required text field `source` for steps, and for connections the required choice `relation` from the header's relations and the required text `source`
- And: its rules are the eight of REQ-GTB-035

### TC-API-070 – The header in the graph body
- Verifies: REQ-API-068
- Given: `ctx.lookup` in a throw-away files store, the owner logged in
- When: the owner checks it with budget 0, saves it with a new relation, and saves it without the three header fields
- Then: the check reports `budget`; the first save makes a version that holds the new relation; the second keeps the stored categories, relations and budget
- And: a check with a topic step that has no `title` names it by the rule `category` only, with no refusal beside it (one cause, one item)
- And (TD-120's target, D-656): a check of the workflow graph `plan.b` with its processing step's tool `""` reports no rule and the record check's refusal `schema_break` `toolbox_id`, the same rule and detail the save is refused with
- History: 2026-11-29, Plan step 4 part 2: the last two And lines added by A-230 (D-656: TD-120 built in CONTEXT)

### TC-GA-042 – The step kinds are the graph's categories
- Verifies: REQ-GA-046
- Given: the page on the IF-104 v3 mock with `ctx.lookup` open for editing and `ctx.other` in the list
- When: the owner opens "new step", copies `person` from `ctx.other`, opens "new step" again, undoes the copy and opens it once more
- Then: first the categories of `ctx.lookup` in header order; then also `person`; then without `person`

### TC-GA-043 – A source note on every item
- Verifies: REQ-GA-047
- Given: as TC-GA-042
- When: the owner selects a step, then a connection, and clears the source note of each; then adds a claim and a connection from it without a note
- Then: each form shows "source note" as a required field, every text field of the form multi-line (D-659), and clearing it shows the field's message and leaves the working copy as it was (a value that does not fit is not applied, EDIT's REQ-GA-074)
- And: the rule `source_note` names the new step and the new connection, and Keep is disabled
- And (TD-120's target, D-656): in the workflow graph `cp2.multi` a new processing step (its tool `""`) shows the check's refusal `schema_break` `toolbox_id` in the rules part, no "No rule is broken.", and Keep disabled with "Fix the rules above to keep"
- History: 2026-11-29, Plan step 4 part 2, A-230: "clearing it shows ... the rule naming the item" read as Q-1 of the A-230 note (the form does not apply an empty required value, so the rule names items that have no note); the TD-120 line added (D-656)

### TC-GA-044 – Only relations the two ends allow
- Verifies: REQ-GA-048
- Given: as TC-GA-042, with a new `claim` step
- When: the owner connects the claim to `t.water`, then two steps that no relation of the graph allows
- Then: only `about` is offered for the first; for the second, no relation is offered and the form says that no relation of the graph allows this connection

### TC-GA-045 – The header edited as JSON text
- Verifies: REQ-GA-049
- Given: as TC-GA-042
- When: the owner sets the budget to 0 in the header text, then undoes
- Then: the rule `budget` is shown and Keep is disabled; after undo the budget is the old one and Keep is enabled

### TC-GA-046 – Header text that is not JSON
- Verifies: REQ-GA-050
- Given: as TC-GA-042
- When: the owner enters `{"budget": 5,`, then `[1]`
- Then: each time a message appears beside the text, and the working copy, the undo list and the rule report stay as they were

### TC-GA-047 – Copy categories and relations from another graph
- Verifies: REQ-GA-051
- Given: as TC-GA-042
- When: the owner copies `person`, `knows_about` and `topic` from `ctx.other`, then undoes
- Then: `person` and `knows_about` are added; `topic` is named as already present and nothing is added for it; after undo the header is as before

### TC-GA-048 – Shape, colour and name per category
- Verifies: REQ-GA-052
- Given: a look table giving `topic` an ellipse in one colour and `claim` a box in another; `ctx.lookup` with an added step of category `person`, which the table does not list
- When: the page draws the graph
- Then: the topic steps are ellipses and the claim steps boxes in their colours, each labelled with its name (else its title, else its ID) over its category's name (changed by A-403 and A-348, REQ-GA-215)
- And: the `person` step has the table's default look and the category line `person`

### TC-GA-049 – The legend of a context graph
- Verifies: REQ-GA-053
- Given: `ctx.lookup`, then a workflow graph
- When: each is shown
- Then: for `ctx.lookup` the legend lists its categories with shape and colour and says nothing of data or processing steps
- And: for the workflow graph `cp2.multi` the legend lists the workflow step types its steps use, in the order data, transform, master, each with VIEW's word and shape (`graph_app/step-marks.js` `kindOf`: data "data" ellipse, transform "processing" box), and no category; a graph of another kind (`swarm.one`) shows no legend
- History: 2026-11-29, Plan step 4 part 2, A-230: the product page had no workflow legend; the owner chose to add one (D-658, Q-3, not the recommended option)

### TC-GA-050 – Context content is shown as text
- Verifies: REQ-GA-054
- Given: the real page in Firefox on a throw-away store, and a context graph whose category name, relation name, one field value and one source note are each one of the payloads of TR-CONTEXT-009
- When: the owner opens it, selects the step, opens the connection form between its two steps, and reads the header text
- Then: each payload is shown literally in the step's form, the kind choice of a new step, the relation choice, the header text, the legend and the picture labels; the form's text fields are multi-line, so the 300-character payload keeps its new line
- History: 2026-11-29, Plan step 4 part 2, A-230: "the step list" read as the kind choice of a new step (the step list of the left column shows step IDs only); one graph per payload; multi-line text fields by D-659 (Q-4, not the recommended option)
- And: no element the payloads describe is created and no dialog opens

### TC-GA-051 – AC-1 in the browser
- Verifies: REQ-GA-055, HR-007
- Given: the real page in Firefox on a throw-away store with `ctx.lookup` and `ctx.other`, and one graph per context rule (each breaking only that rule)
- When: the owner walks AC-1 (add a `claim`, see the rules, fill it and its source note, connect it by `about`, keep, restore version 1), and each rule graph is checked while editing, kept and restored
- Then: AC-1 ends with versions 2 and 3, version 3 equal in content to version 1
- And: for every rule graph the three rule reports are equal (0 differences)

### SMOKE-CONTEXT-001 – The live store holds nothing the new rules refuse
- Verifies: REQ-GTB-067, REQ-GTB-069, REQ-GTB-071 (D-639 F2, F4)
- Given: the live store on the target, read only, before the release
- When: every stored graph is read
- Then: no context graph is without categories, no context item is without a source note, and no processing or loop-controlling step has an empty tool
