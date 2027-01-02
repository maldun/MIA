# Requirements: G-V4.CONTEXT (low level, new and changed items)

**Top-level spec:** `specs/mia/goals/G-V4.CONTEXT/top-level-spec.md` (FR-75; REQ-GA-006)   **High-level spec:** `specs/mia/goals/G-V4.CONTEXT/high-level-spec.md` (HR-001 to HR-008, reviewed by group 2026-11-28, D-647; approval ticked by the owner)   **Status:** Approved (2026-11-28, written by the agent on the owner's word "start step 1b"; for the owner's review group by group)

<!-- The requirements this subgoal adds, and the proposed wording changes of requirements in force.
     Basis: prototype round 06 (validated, D-645; carry-over D-640), round 05's editor profile (CP21), the decisions D-429, D-631 to D-634,
     D-639 to D-647, the drafts A-225 (IF-301 v6) and A-226 (CONTEXT's part of IF-104 v3, inside EDIT's A-210).
     Where they go at the merge: groups HD (N-3.2 part), FL, RS into N-3.2, offered through IF-301 v6 (A-225); the save and read of the header
     (HD, N-2.3 part) into N-2.3; the context profile and the graph body (ED, N-2.1 part) into N-2.1; the page groups (ED, LK, SC, AC) into N-5.
     Requirements in force that stay as they are: REQ-GTB-007, 008 (the fields; "not empty" is the new REQ-GTB-067), REQ-GTB-024 (the shape
     check without categories), REQ-GTB-033, 034, 036, REQ-WFM-155 (its text already takes the rules from the registry; its criterion holds).
     Not here (D-646 (1)): the `kinds` route, `change_header` entries and restore with the rule report are built by EDIT (A-210 with A-226);
     the editor core (working copy, undo, keep, restore, conflicts, forms from a profile) is EDIT's (D-631). A form per category and proposals
     of categories are BUILDER's (D-639 F11). A finished run's context graph is a later VIEW slice (D-635). -->

**Moved at the merge (2026-11-30, plan.md "At the merge"):** the requirements are now in the node files: REQ-GTB-061 to 072 in `specs/mia/nodes/N-3-database/nodes/N-3.2-workflows-and-context-graphs/requirements.md` (with the terms of this file; REQ-GTB-035 changed in place), REQ-WFM-169 to 171 in `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/requirements.md` (REQ-WFM-156 changed in place), REQ-API-067, 068 in `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/requirements.md` (EDIT's REQ-API-072 there `Superseded by REQ-API-067`, Verify V-7), REQ-GA-046 to 055 in `specs/mia/nodes/N-5-graph-app/requirements.md` (VIEW's REQ-GA-028 was narrowed there in place by A-230), each in the section "Iteration 4 (goal G-V4.CONTEXT ...)". HR-001 to HR-008 stay in `high-level-spec.md`. The node files are the source from now on (they win over this file for the same ID); this file stays as the record of the goal.

## Terms
| Term | Meaning |
|---|---|
| context graph | a stored graph of the kind `context`: the confirmed knowledge a skill's steps may read, each item with its source (D-429 (1)) |
| header | the graph's own record in the table `graphs`; for a context graph it may hold `categories`, `relations` and `budget` beside the fields every graph has |
| category | a type of step of one context graph: `{id, name?, fields, need_one_of?}` in its header |
| relation | a type of connection of one context graph: `{name, from: [category ID], to: [category ID]}` in its header |
| budget | the number of tokens a skill may read from the graph; absent means no budget |
| field list | the description of a type of step in the field language of IF-301 v6: fields `{name, input, required?, …}` with `input` one of `text`, `json`, `number`, `choice` |
| source note | the text in `data.source` of a step or connection that says where the item comes from (ASM-13) |
| working copy | the editor's unsaved copy of a graph (EDIT, D-631) |
| rule report | the list of broken rules `[{"rule", "parts", "text"}]` of IF-301 `rule_report` |

## Groups
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 1 | HD | The header of a context graph: what it may hold, kept and versioned with the graph (HR-001) | REQ-GTB-061, REQ-GTB-062, REQ-WFM-169, REQ-WFM-170 |
| 2 | FL | One description of a type of step: the schema derived from the field list (HR-002, HR-008) | REQ-GTB-063, REQ-GTB-064, REQ-GTB-065, REQ-GTB-066, REQ-GTB-067, REQ-WFM-171 |
| 3 | RS | The eight rules of the context kind (HR-003) | REQ-GTB-035 (changed), REQ-GTB-068, REQ-GTB-069, REQ-GTB-070, REQ-GTB-071, REQ-GTB-072, REQ-WFM-156 (changed) |
| 4 | ED | Editing a context graph: the context profile, the header in the body, types, source notes, relations, the header editor and the copy (HR-004, HR-005) | REQ-API-067, REQ-API-068, REQ-GA-046, REQ-GA-047, REQ-GA-048, REQ-GA-049, REQ-GA-050, REQ-GA-051 |
| 5 | LK | The look per category in the picture (D-639 F9) | REQ-GA-052, REQ-GA-053 |
| 6 | SC | Content is text (HR-006) | REQ-GA-054 |
| 7 | AC | End to end (HR-007) | REQ-GA-055 |

## Group HD – the header

### REQ-GTB-061 – What the header of a context graph may hold
- Level: low   Subject: Persistence
- Group: HD
- Text: The Graph tables shall accept a context graph's header that holds, beside the fields of every header, a well-formed `categories` list, a well-formed `relations` list and a `budget` above 0, each optional.
- Rationale: refines HR-001; D-632 (applying D-429 (3), (4)); "well-formed" as rule C0 of IF-301 v6; a header without them reads as empty lists (ASM-15), so the context graphs of today keep their header
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 37 of IF-301 v6 gives `None`; the same header without `categories`, `relations` and `budget` gives `None` (exact)
- Verified by: TC-IF-301-41, TC-GTB-055
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP26, `header_problem`); Approved in batch in Emacs on 2026-11-28

### REQ-GTB-062 – A malformed header is refused
- Level: low   Subject: Persistence
- Group: HD
- Text: If a context graph's header holds malformed `categories` or `relations`, or a `budget` that is not a finite number above 0, then the Graph tables shall refuse it as `schema_break` naming the first such part.
- Rationale: refines HR-001; the Storage layer's guard (D-641 (4)): no malformed header is kept even if a caller skips the rule report; the rule report names every part (REQ-GTB-068)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 37 with `"budget": 0` names `budget`, with `true` names `budget`; with the relation's `to` = `["claim"]` names `relations`; with a category without `id` names `categories`; with a field `input` = `"date"` names `categories.topic` (exact)
- Verified by: TC-IF-301-41, TC-GTB-056
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP26); Approved in batch in Emacs on 2026-11-28

### REQ-WFM-169 – The header is kept with the graph
- Level: low   Subject: TaskRuntime
- Group: HD
- Text: When a context graph is saved, the Workflow management shall write its `categories`, `relations` and `budget` into the header of the new version.
- Rationale: refines HR-001; the product's save path dropped them (prototype finding 3); a change of the header alone makes a new version, like a change of a step
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: saving `ctx.lookup` with a changed `budget` and no other change gives version 2 whose header holds the new budget, version 1 keeps the old one; saving it again unchanged gives no new version (exact)
- Verified by: TC-WFM-189
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP26, `ContextGraphModel._write`); Approved in batch in Emacs on 2026-11-28

### REQ-WFM-170 – The header is read with every version
- Level: low   Subject: TaskRuntime
- Group: HD
- Text: When a version of a context graph is read, the Workflow management shall give its `categories`, `relations` and `budget` as stored with that version, at the top level of the graph.
- Rationale: refines HR-001; the editor and the rules read them where `read_graph` gives them (A-225 item 3, D-642)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: after the save of REQ-WFM-169, reading version 1 gives the old budget and reading version 2 the new one; a context graph saved without them reads without the three keys (exact)
- Verified by: TC-WFM-190
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, `ContextGraphModel.read_graph`); Approved in batch in Emacs on 2026-11-28

## Group FL – one description of a type of step

### REQ-GTB-063 – The schema follows from the field list
- Level: low   Subject: Persistence
- Group: FL
- Text: When `fields_to_schema` of IF-301 is given a type ID and a field list, the Graph tables shall return the JSON schema the field-language table of IF-301 v6 gives for each field.
- Rationale: refines HR-002; D-633: the field list is the one description; the table fixes each input kind, `required`, paths and the keys that only the form reads
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 38 of IF-301 v6; a field `stop.max_seconds` (`number`, `above` 0, `required`) makes `stop` a required object and refuses `{"stop": {}}` and `{"stop": {"max_seconds": 0}}` (exact)
- Verified by: TC-IF-301-42, TC-GTB-057
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype rounds 05 CP21 and 06 CP26, `fields_to_schema`); Approved in batch in Emacs on 2026-11-28

### REQ-GTB-064 – At least one of a group
- Level: low   Subject: Persistence
- Group: FL
- Text: Where a type has a `need_one_of` group, the Graph tables shall refuse a step whose data holds none of the group's fields.
- Rationale: refines HR-002; a loop-controlling step needs a stop limit (REQ-WFM-048); the fields of a group share one parent object (IF-301 v6)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the field list of `master` with the group `stop.max_repetitions`, `stop.max_seconds` refuses `{"type": "master", "toolbox_id": "x", "stop": {}}` and accepts it with either limit (exact)
- Verified by: TC-GTB-058
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21); Approved in batch in Emacs on 2026-11-28

### REQ-GTB-065 – Categories are open
- Level: low   Subject: Persistence
- Group: FL
- Text: The Graph tables shall accept fields of a context step that its category does not list.
- Rationale: refines HR-002; D-639 F10: knowledge items vary, the editor keeps such fields as "other" text (FR-92); the workflow types stay closed by REQ-GTB-022, in force (decision 13 of IF-301, `closed`)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 38 (open and closed); a `transform` step with a field `note` is `schema_break` naming `note`, as in v5 (exact)
- Verified by: TC-IF-301-42, TC-GTB-059
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, finding 10); Approved in batch in Emacs on 2026-11-28

### REQ-GTB-066 – The categories of a header as schemas
- Level: low   Subject: Persistence
- Group: FL
- Text: When `category_schemas` of IF-301 is given the header of a context graph, the Graph tables shall return the schema of every category whose field list is in the field language, keyed by its ID.
- Rationale: refines HR-002; the `categories` argument of `check_record` keeps its v2 form (A-225 item 2); a malformed category is left out and named by rule `header` (D-641 (2))
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: for golden 37 the answer has the key `topic` with the schema of REQ-GTB-063; with a second category whose field has `input` `"date"` that category is not in the answer and nothing raises (exact)
- Verified by: TC-GTB-060
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, `category_schemas`); Approved in batch in Emacs on 2026-11-28

### REQ-GTB-067 – A processing step names a tool
- Level: low   Subject: Persistence
- Group: FL
- Text: If a `transform` or `master` step has a `toolbox_id` that is the empty text, then the Graph tables shall refuse it as `schema_break` naming `toolbox_id`.
- Rationale: refines HR-002 and HR-008; D-639 F2: the stored schema and the field list agree (CP26: 2 of 20 samples differed only here); round 05 finding 11 asked the backend to refuse a step without a tool
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 42 of IF-301 v6, for `transform` and for `master`; `toolbox_id` `"x"` is accepted (exact)
- Verified by: TC-IF-301-46, TC-GTB-061, TC-GTB-062, SMOKE-CONTEXT-001
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, finding 2; checked against the v1 to v5 suites 2026-11-28, A-225 point 5); Approved in batch in Emacs on 2026-11-28

### REQ-WFM-171 – Each context step is checked against its own graph's categories
- Level: low   Subject: TaskRuntime
- Group: FL
- Text: When a context graph is saved, the Workflow management shall check each of its steps against the categories of that graph's header and write nothing if a step is refused.
- Rationale: refines HR-002; REQ-GTB-024 leaves this check to the caller; the categories now come from the header (A-225 item 2), the prototype fed them from the header (`ContextGraphModel._first_refusal`)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: a step `{"type": "topic"}` without the required `title` is refused and no version is written; the same graph with `title` is saved (exact)
- Verified by: TC-WFM-191
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP26); Approved in batch in Emacs on 2026-11-28

## Group RS – the eight rules of the context kind

### REQ-GTB-035 – The rules of a context graph (changed)
- Level: low   Subject: Persistence
- Group: RS
- Text: The Graph tables shall list in the registry of kinds for the kind `context` the rules `header`, `step_identity`, `connection_endpoints`, `duplicate_connection`, `category`, `budget`, `source_note` and `relation`, in this order.
- Rationale: in force: "…the rules `step_identity`, `connection_endpoints` and `duplicate_connection`, in this order, with the definitions used for `workflow`"; changed by D-634 and D-639 F6: the header first, then the shared structural rules with the workflow definitions, then the rules of categories, budget, source note and relations (A-225)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: `kinds()["context"]["rules"]` is exactly these eight names in this order; `runs` is false; two identical connections under different IDs give `duplicate_connection` naming the second ID, as in force (exact)
- Binding: fixed
- Verified by: TC-GTB-037, TC-GTB-038 (changed), TC-IF-301-43, TC-GTB-063
- Status: Approved
- History: G-V4.GRAPHAPI.RULES Plan step 1b, 2026-11-22, new; verified 2026-11-22; G-V4.CONTEXT Plan step 1b, 2026-11-28, changed (A-225, D-634, D-639 F6); the approved text stays in force until this change is approved; Approved in batch in Emacs on 2026-11-28

### REQ-GTB-068 – The header rule
- Level: low   Subject: Persistence
- Group: RS
- Text: The Graph tables shall report the rule `header` for a context graph whose `categories` or `relations` are not well-formed, naming each malformed part once.
- Rationale: refines HR-003; D-639 F6, D-641 (1), (3): a malformed header is named once, before its effects on the steps; the budget is rule `budget` (REQ-GTB-070)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 40 of IF-301 v6; a header with both a malformed category `topic` and a relation to an unknown category names `categories.topic`, then `relations` (exact)
- Verified by: TC-IF-301-44, TC-GTB-064, TC-GTB-069
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, finding 6); Approved in batch in Emacs on 2026-11-28

### REQ-GTB-069 – The category rule
- Level: low   Subject: Persistence
- Group: RS
- Text: The Graph tables shall report the rule `category` for every context step whose category is not in the header or whose data does not fit it, unless the rule `header` names that category.
- Rationale: refines HR-003; D-634 (4); one cause, one item (D-641 (2), as ASM-14)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 39 (`c1` of the unknown category `claim`), golden 41 (`p1`), and golden 40 (`t1` not named while `categories.topic` is) of IF-301 v6 (exact)
- Verified by: TC-IF-301-43, TC-IF-301-44, TC-IF-301-45, TC-GTB-065, TC-GTB-069, SMOKE-CONTEXT-001
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP27); Approved in batch in Emacs on 2026-11-28

### REQ-GTB-070 – The budget rule
- Level: low   Subject: Persistence
- Group: RS
- Text: The Graph tables shall report the rule `budget`, naming `budget`, for a context graph whose header holds a `budget` that is not a finite number above 0.
- Rationale: refines HR-003; FR-75 "a budget that is not a positive number"; D-634 (5), D-641 (1); a boolean is not a number
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: budgets `-1`, `0`, `true`, `"5"` and NaN are each named; `2000`, `0.5` and no budget are not (exact)
- Verified by: TC-IF-301-43, TC-GTB-066, TC-GTB-069
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP27); Approved in batch in Emacs on 2026-11-28

### REQ-GTB-071 – The source note rule
- Level: low   Subject: Persistence
- Group: RS
- Text: The Graph tables shall report the rule `source_note` for every step and connection of a context graph whose `data.source` is not a text with a character other than white space.
- Rationale: refines HR-003; D-634 (6), FR-102: every item says where it comes from (ASM-13); steps are named first, then connections
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 39 (`c1` with `""`); a connection with `"source": "  "` and one without `source` are named after the steps (exact)
- Verified by: TC-IF-301-43, TC-GTB-067, TC-GTB-069, SMOKE-CONTEXT-001
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP27); Approved in batch in Emacs on 2026-11-28

### REQ-GTB-072 – The relation rule
- Level: low   Subject: Persistence
- Group: RS
- Text: The Graph tables shall report the rule `relation` for every context connection whose relation is not in the header or does not allow its ends' categories, unless the rule `category` or `header` names the cause.
- Rationale: refines HR-003; D-634 (7) typed relations; one cause, one item (ASM-14, D-641 (2))
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 39 with relation `knows` names `e1`; `about` from `topic` to `topic` where `about` allows only `from` `claim` names `e1`; `about` from `topic` to `topic` where `about` allows `from` `topic` and only `to` `claim` names `e1`; golden 40 and 41 do not name it (exact)
- Verified by: TC-IF-301-43, TC-IF-301-44, TC-IF-301-45, TC-GTB-068, TC-GTB-069
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP27, finding 8); Approved in batch in Emacs on 2026-11-28; G-V4.CONTEXT Verify V-1, 2026-11-30, acceptance criterion extended by a case for the `to` end (amendment A-231, D-860; text unchanged), Draft for the owner's approval; the approved criterion stays in force until then; approved by the owner on 2026-11-30 (D-860, A-231 note signed, 6348fd38).

### REQ-WFM-156 – No workflow rules for a context graph (changed)
- Level: low   Subject: TaskRuntime
- Group: RS
- Text: When a context graph is saved, the Workflow management shall not apply the order, alternation, writer and stop-limit rules of workflow graphs.
- Rationale: in force, text unchanged; the acceptance criterion changes because the graph of AC-CORE-16 has no categories and no source notes and is now refused by `category` and `source_note` (A-225)
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-16 with a header that lists the category and a relation allowing it, and a source note on every item: two connected steps of the same category and a cycle are accepted by this check (exact)
- Binding: open
- Verified by: TC-WFM-174
- Status: Approved
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new; verified 2026-11-22; G-V4.CONTEXT Plan step 1b, 2026-11-28, acceptance criterion changed (A-225); the approved criterion stays in force until this change is approved; Approved in batch in Emacs on 2026-11-28

## Group ED – editing a context graph

### REQ-API-067 – The editor profile of the context kind
- Level: low   Subject: WebApplication
- Group: ED
- Text: The API and accounts shall describe the kind `context` in the `kinds` answer as editable, with step types from the header, a required source note per item and a required relation from the header.
- Rationale: refines HR-004; A-226 section 1, D-643; the route is EDIT's (D-646 (1)), the context entry is CONTEXT's
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the entry `context` has `editable` true, `types_from` `"header"`, `node_fields` with the required text field `source`, and `connection_fields` with the required choice `relation` (`list` `"relations"`) and the required text `source`; `rules` are those of REQ-GTB-035 (exact)
- Verified by: TC-API-069
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP28, `graph_profiles_proto._CONTEXT`); Approved in batch in Emacs on 2026-11-28

### REQ-API-068 – The header in the graph body
- Level: low   Subject: WebApplication
- Group: ED
- Text: When the check or save route of IF-104 v3 receives a context graph, the backend shall take its `categories`, `relations` and `budget` when sent and keep the stored ones when not sent.
- Rationale: refines HR-004 and HR-001; A-226 section 2; header fields sent for a workflow graph are refused (D-641 (6), EDIT's route)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: a check of `ctx.lookup` with `"budget": 0` reports `budget`; a save with a new relation keeps it in the new version; a save without the three keys keeps the stored ones (exact)
- Verified by: TC-API-070
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP28, CP29); Approved in batch in Emacs on 2026-11-28

### REQ-GA-046 – The step types are the graph's categories
- Level: low   Subject: GraphApp
- Group: ED
- Text: While the owner edits a context graph, the Graph app shall offer as the kinds of a new step exactly the categories of the working copy's header.
- Rationale: refines HR-004; `types_from` `"header"` (REQ-API-067); a category added or copied in the working copy is offered at once
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: for `ctx.lookup` the choice lists its categories in header order; after copying `person` from `ctx.other` it lists `person` too; after undo it does not (exact)
- Verified by: TC-GA-042
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP28, `profileFor`); Approved in batch in Emacs on 2026-11-28

### REQ-GA-047 – A source note on every item
- Level: low   Subject: GraphApp
- Group: ED
- Text: While the owner edits a step or connection of a context graph, the Graph app shall show its source note as a required field.
- Rationale: refines HR-004; `node_fields` and `connection_fields` of REQ-API-067; the rule `source_note` names an empty one (REQ-GTB-071)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the form of a step and of a connection of `ctx.lookup` has the required multi-line field "source note"; clearing an existing note shows the field's message and keeps the old value in the working copy; a new step and a new connection without a note are named by the rule `source_note` (exact)
- Verified by: TC-GA-043
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP28); Approved in batch in Emacs on 2026-11-28; Plan step 4 part 2, 2026-11-29: criterion changed by A-230 (D-657, Q-1: EDIT's form does not apply an empty required value, REQ-GA-074; D-659, Q-4: multi-line), Draft for the owner's re-approval

### REQ-GA-048 – Only relations the two ends allow
- Level: low   Subject: GraphApp
- Group: ED
- Text: When the owner connects two steps of a context graph, the Graph app shall offer only the relations whose `from` lists the first step's category and whose `to` lists the second's.
- Rationale: refines HR-004; D-634 (7); in AC-1 only `about` is offered between a claim and a topic
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: in `ctx.lookup`, from a `claim` step to `t.water` only `about` is offered; between two steps no relation allows, the form says that no relation of the graph allows this connection and offers none (exact)
- Verified by: TC-GA-044
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP28, `relationsBetween`); Approved in batch in Emacs on 2026-11-28

### REQ-GA-049 – The header edited as JSON text
- Level: low   Subject: GraphApp
- Group: ED
- Text: While the owner edits a context graph, the Graph app shall let the owner change its `categories`, `relations` and `budget` as JSON text in the working copy.
- Rationale: refines HR-004; D-639 F11: JSON text plus copy now, the form per category with BUILDER; the change goes through undo and the live rule check like a step change (ASM-16, ASM-17)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: setting the budget to 0 in the text shows the rule `budget` and disables Keep; undo restores the budget and enables Keep (exact)
- Verified by: TC-GA-045
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP29, `setHeader`); Approved in batch in Emacs on 2026-11-28

### REQ-GA-050 – Header text that is not JSON
- Level: low   Subject: GraphApp
- Group: ED
- Text: If the owner's header text is not valid JSON or not an object of the three fields, then the Graph app shall say so beside the text and leave the working copy unchanged.
- Rationale: refines HR-004; an unhappy path of REQ-GA-049
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the text `{"budget": 5,` and the text `[1]` each give a message next to the text, and the working copy, the undo list and the rule report stay as before (exact)
- Verified by: TC-GA-046
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP29); Approved in batch in Emacs on 2026-11-28

### REQ-GA-051 – Copy categories and relations from another graph
- Level: low   Subject: GraphApp
- Group: ED
- Text: When the owner copies categories and relations from another context graph, the Graph app shall add each to the working copy's header, except one whose ID or name the header already has, which it names.
- Rationale: refines HR-005; D-632: re-use by copy; ASM-16: in the working copy, so undo and the live rule check apply and no copy route is needed; kept with `change_header` entries (A-226)
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: copying `person` and `knows_about` from `ctx.other` into `ctx.lookup` adds both; copying `topic` names `topic` as already present and adds nothing for it; undo removes the copy (exact)
- Verified by: TC-GA-047
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP29, `copyDefinitions`); Approved in batch in Emacs on 2026-11-28

## Group LK – the look per category

### REQ-GA-052 – Shape, colour and words per category
- Level: low   Subject: GraphApp
- Group: LK
- Text: The Graph app shall draw each step of a context graph with the shape and colour that its page-side table gives for the step's category, and with the category's name.
- Rationale: D-639 F9, D-429 (6): CONTEXT's, from a page-side table; the prototype drew context steps with workflow shapes (finding 9); a category not in the table gets the table's default look
- Parent: HR-004
- Priority: Should
- Verification method: Test
- Acceptance criterion: with a table giving `topic` an ellipse and `claim` a box, the steps of `ctx.lookup` are drawn so; a step of the category `person`, not in the table, gets the default look and the label `person` (exact)
- Verified by: TC-GA-048
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, finding 9); Approved in batch in Emacs on 2026-11-28; refined by REQ-GA-215 and REQ-GA-216 (G-V4.CTXQUALITY, FB-027; amendment A-403): the label is the item's name over the category's name, the state is not in it; an item without a name shows its title (A-348)

### REQ-GA-053 – The legend of a context graph
- Level: low   Subject: GraphApp
- Group: LK
- Text: While a graph is shown, the Graph app shall show a legend of what it draws: for a context graph its categories, for a workflow graph its step types.
- Rationale: D-639 F9; the prototype said "ellipse: data step" for a context graph (finding 9)
- Parent: HR-004
- Priority: Should
- Verification method: Test
- Acceptance criterion: opening `ctx.lookup` shows in the legend each category of its steps (header order) with its name, shape and colour, and no "data step", "processing" or "loop-controlling"; opening `cp2.multi` shows each workflow step type its steps use, in the order data, transform, master, with the word and shape of VIEW's workflow look (`graph_app/step-marks.js` `kindOf`: data "data" ellipse, transform "processing" box, master "loop-controlling" hexagon) and no category; a graph of another kind shows no legend (exact)
- Verified by: TC-GA-049
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, finding 9); Approved in batch in Emacs on 2026-11-28; Plan step 4 part 2, 2026-11-29: text and criterion changed by A-230 (D-658, Q-3, not the recommended option: a workflow legend is added; the product page had none, unlike the prototype), Draft for the owner's re-approval

## Group SC – content is text

### REQ-GA-054 – Context content is shown as text
- Level: low   Subject: GraphApp
- Group: SC
- Text: The Graph app shall put every field, category name, relation name and source note of a context graph into the page and the picture as text, never as markup.
- Rationale: refines HR-006; TLS 3.5: the content may come from documents and web text; BUILDER fills context graphs from such text later
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: a context graph whose category name, relation name, a field value and a source note are each `<img src=x onerror=alert(1)>` shows that text literally in the form, the step list, the legend and the picture labels, and no element `img` is created; the text fields of the form are multi-line, so a value with a new line is shown as typed (exact)
- Verified by: TC-GA-050
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-28; Plan step 4 part 2, 2026-11-29: criterion changed by A-230 (D-659, Q-4, not the recommended option: the text fields of a context graph's form are multi-line), Draft for the owner's re-approval

## Group AC – end to end

### REQ-GA-055 – AC-1 in the browser
- Level: low   Subject: GraphApp
- Group: AC
- Text: When the owner walks AC-1 on `ctx.lookup` in Firefox, the Graph app shall end with a kept version and a restored earlier version, each refusal naming the same rules in every entry point.
- Rationale: refines HR-007 (OC-1); the entry points are editing, keep and restore; validated in the prototype (D-645); the walk of `cp28_browser.py`, adapted (D-640)
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-1 as in `rounds/06/validation.md` (add a `claim`, see the rules, fill it and its source note, connect it by `about`, keep, restore version 1) ends with versions 2 and 3; for one graph per context rule, the rule report of the check, the refused keep and the refused restore are equal (0 differences)
- Verified by: TC-GA-051
- Status: Approved
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP28 browser walk); Approved in batch in Emacs on 2026-11-28

## Assumptions
| ID | Assumption | Checked by |
|---|---|---|
| ASM-13 | the source note is the key `source` in the data of every step and connection | the rule `source_note` (REQ-GTB-071) and the form (REQ-GA-047) |
| ASM-14 | the relation rule skips an end whose category is unknown; extended by D-641 (2) to the category of a malformed header entry | REQ-GTB-069, REQ-GTB-072 |
| ASM-15 | a header without `categories` or `relations` reads as an empty list | REQ-GTB-061 |
| ASM-16 | categories and relations are copied in the page, into the working copy | REQ-GA-051 |
| ASM-17 | the header is edited as JSON text | REQ-GA-049 (D-639 F11) |
