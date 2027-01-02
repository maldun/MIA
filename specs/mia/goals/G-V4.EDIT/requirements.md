# Requirements: G-V4.EDIT (low level, new and changed items)

**Top-level spec:** `specs/mia/goals/G-V4.EDIT/top-level-spec.md` (FR-68 to FR-73, FR-91, FR-92, NFR-18, NFR-19; REQ-GA-002 to REQ-GA-004)   **High-level spec:** `specs/mia/goals/G-V4.EDIT/high-level-spec.md` (HR-001 to HR-009, accepted by group, D-615)   **Status:** Approved (2026-11-28, written by the agent for Plan step 1b); all nine groups accepted by the owner (D-623 to D-629, D-660, D-661); the Status lines are the owner's to set

<!-- The requirements this subgoal adds, and the proposed wording change of one requirement in force (REQ-GA-043); amendment A-213 (D-681, D-682)
     proposes REQ-GA-090 and a change of REQ-GA-017 (the status bar).
     Basis: IF-104 v3 (A-210 with A-226, agreed D-612), prototype round 05 (CP21 to CP25, closed D-616; findings 14, 16, 18 to 20, 22 to 24;
     ASM-9 to ASM-12, ASM-19), decisions D-403, D-404, D-602, D-611, D-614 to D-622, D-371 (a reason per change, optional).
     Where they go at the merge: group BE and CH into N-2.1 (offered through IF-104 v3), group RD into N-2.3, the page groups (EC, RS, FP, LY,
     SC, AC) into N-5.
     Requirements in force that stay as they are: REQ-API-032 to 034, 036, 041, 044, 048, 050 (backend of keep, conflict, restore and refusals,
     VIEW's; D-605); REQ-GA-027 and 037 (the mark "changed since trusted", whose data CODE makes real: NFR-19's page side needs nothing new);
     REQ-GA-032 (a moved step stays; REQ-GA-064 adds that it can be moved again, D-618; met inside `drawing.js`, D-670); REQ-GA-036 (the left column stays read-only in layout B).
     Not here (D-608): the arrangement save, `copy-step` (route 14), the live store, TD-91 to TD-94 are G-V4.EDITPLUS's; the context profile
     and the header in the body are G-V4.CONTEXT's (REQ-API-067, 068, REQ-GA-046 to 055). -->

**Moved at the merge (2026-11-29, plan.md "At the merge"):** the requirements are now in the node files: REQ-API-069 to 078 in `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/requirements.md` (with the terms of this file), REQ-WFM-172 in `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/requirements.md`, REQ-GA-056 to 090 in `specs/mia/nodes/N-5-graph-app/requirements.md` (REQ-GA-043 and REQ-GA-017 changed in place; REQ-GA-073 with `Relaxed: TD-120`; REQ-GA-090 changed by D-685, Draft for the owner), each in the section "Iteration 4 (goal G-V4.EDIT ...)". HR-008 carries `Relaxed: TD-120` in `high-level-spec.md`. The node files are the source from now on (they win over this file for the same ID); this file stays as the record of the goal.

## Terms
| Term | Meaning |
|---|---|
| editing session | the time from Edit to Keep or Discard on one graph in one page |
| working copy | the editor's copy of the graph in an editing session; nothing of it is stored before Keep (HR-004) |
| kinds answer | the answer of route 12 `kinds` of IF-104 v3: one entry per kind of graph |
| profile | the entry of a kind in the kinds answer: `editable` (with `reason`), `node_types`, `connection_fields` (IF-104 v3 "Fields of `kinds`") |
| field | one item of a type's field list: `name` (a path into the step's `data`, ASM-10), `input` (`text`, `json`, `number`, `choice`), `required`, `above`, `whole`, `options`, `list`, `filter`, `label`, `message` |
| other fields | the keys of a step's `data` that its type's field list does not name, shown as one JSON text |
| editable kind | a kind whose profile has `editable: true` |
| rule report | the list `[{"rule", "parts", "text"}]` of route 8 `check` (IF-301 v4 `rule_report`); empty when every rule holds |
| entry | one item of the record of changes: `{"n", "op", "target", "before", "after", "reason"}` (IF-104 v2, v3) |
| side panel | the third column right of the picture that holds the editor in layout B (D-616) |
| actions row | the row of buttons above the picture (VIEW, REQ-GA-012) |
| edit state | the status bar's word for what the owner can do with the version shown (REQ-GA-017 changed, A-213): `editing` while an editing session runs on it; `editable` outside a session where the page offers Edit for it (the owner, the current version, an editable kind); `read-only` otherwise |

## Groups
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 1 | BE | The backend routes of IF-104 v3 for the editor: `kinds`, `toolbox`, the guard of kinds the editor cannot change, header fields refused on a workflow graph (HR-001, HR-002) | REQ-API-069, REQ-API-070, REQ-API-071, REQ-API-072, REQ-API-073, REQ-API-074, REQ-API-075, REQ-API-076 |
| 2 | CH | Every kept version explained: `change_header` (HR-005) | REQ-API-077, REQ-API-078 |
| 3 | RD | A stored graph of an unknown kind can be read (D-614 (3)) | REQ-WFM-172 |
| 4 | EC | The editor core in the page: edit mode, add, remove, connect (also by dragging), undo and redo, Keep, conflicts, Discard, leaving (HR-003, HR-004) | REQ-GA-056, REQ-GA-057, REQ-GA-058, REQ-GA-059, REQ-GA-060, REQ-GA-061, REQ-GA-062, REQ-GA-063, REQ-GA-064, REQ-GA-065, REQ-GA-066, REQ-GA-067, REQ-GA-068, REQ-GA-069, REQ-GA-043 (changed), REQ-GA-090 |
| 5 | RS | Restore from the history list (D-619) | REQ-GA-070, REQ-GA-071 |
| 6 | FP | Forms from the profile; kinds the editor cannot change (HR-001, OC-5, OC-9) | REQ-GA-072, REQ-GA-073, REQ-GA-074, REQ-GA-075, REQ-GA-076, REQ-GA-077, REQ-GA-078 |
| 7 | LY | Layout B, light and dark, keyboard, the viewer's editor interface (D-616, NFR-14) | REQ-GA-079, REQ-GA-080, REQ-GA-081, REQ-GA-082, REQ-GA-083, REQ-GA-084, REQ-GA-085, REQ-GA-017 (changed) |
| 8 | SC | Only the owner edits; content is text (HR-006, HR-007) | REQ-GA-086, REQ-GA-087 |
| 9 | AC | End to end (HR-008, HR-009) | REQ-GA-088, REQ-GA-089 |

## Group BE – the backend routes of IF-104 v3

### REQ-API-069 – The kinds answer
- Level: low   Subject: WebApplication
- Group: BE
- Text: When a logged-in account asks route 12 `kinds` of IF-104 v3, the API and accounts shall answer one profile per kind of IF-301 `kinds()` with its `rules` and `runs`, and the `unknown_reason`.
- Rationale: refines HR-001; the page builds its forms only from this answer (D-403, D-404, ASM-9); a read route, any session (D-611 (1))
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 9 of IF-104 v3: `guest` gets the keys `workflow` and `context`, each `rules` and `runs` equal to IF-301 `kinds()`, and a non-empty `unknown_reason`; without a session 401 `unauthenticated` (exact)
- Verified by: TC-IF-104-28, TC-API-071
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: A-210 route 12; prototype round 05 CP21, `graph_profiles_proto.py`); accepted by group BE (D-623), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-API-070 – The profile of the workflow kind
- Level: low   Subject: WebApplication
- Group: BE
- Text: The API and accounts shall describe the kind `workflow` in the kinds answer as editable, with the closed types `data`, `transform` and `master` described as in IF-104 v3 golden 9.
- Rationale: refines HR-001 and FR-92; the field lists stay in EDIT's profile table until CONTEXT's IF-301 v6 gives them (D-614 (2)); round 05 finding 1: the forms of round 02 come out unchanged
- Parent: HR-001, FR-92
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 9: three types, each `closed: true`; `transform`'s `toolbox_id` a `choice` with `list: "toolbox"` and `filter: {"controller": false}`; `master` has a `need_one_of` group of `stop.max_repetitions` and `stop.max_seconds`; the start content of each type gives an empty rule report for the type's own step rules (exact)
- Verified by: TC-IF-104-28, TC-API-072
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21, findings 1 and 3); accepted by group BE (D-623), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-API-071 – A kind without a description is not editable
- Level: low   Subject: WebApplication
- Group: BE
- Text: Where a kind of IF-301 `kinds()` has no profile in the API and accounts, the kinds answer shall give it `editable: false` with the reason "The editor has no description of this kind of graph."
- Rationale: refines HR-002; ASM-11: an editor without a description could write content its rules never saw; a new kind of the registry is safe before its profile exists
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a registry that has a third kind `demo` and no profile for it, the answer has `demo` with `editable: false`, that reason, `node_types: []` and `connection_fields: []` (exact)
- Verified by: TC-API-073
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21, ASM-11); accepted by group BE (D-623), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-API-072 – The context kind until CONTEXT's merge
- Level: low   Subject: WebApplication
- Group: BE
- Text: While G-V4.CONTEXT's profile is not merged, the API and accounts shall give the kind `context` in the kinds answer `editable: false` with the reason "Editing context graphs comes with G-V4.CONTEXT."
- Rationale: refines HR-002; D-602, D-611 (4); CONTEXT's REQ-API-067 replaces this entry without a new version of IF-104
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 9: `context` has `editable: false`, that reason, `node_types: []`, `connection_fields: []`, no `types_from` and no `node_fields` (exact)
- Verified by: TC-IF-104-28, TC-API-073
- Status: Superseded by REQ-API-067
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: D-602, A-210); accepted by group BE (D-623), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; Commit of G-V4.CONTEXT, 2026-11-30: superseded by REQ-API-067 (Verify V-7 of G-V4.CONTEXT): its condition "while G-V4.CONTEXT's profile is not merged" ended with that merge; the kinds answer gives `context` the profile of REQ-API-067 (IF-104 v3 golden 9 and 16 since A-230).

### REQ-API-073 – The toolbox answer
- Level: low   Subject: WebApplication
- Group: BE
- Text: When a logged-in account asks route 13 `toolbox` of IF-104 v3, the API and accounts shall answer every toolbox entry not retired, sorted by ID, with trust, lifecycle and the controller flag.
- Rationale: refines FR-92; the tool field of a processing or loop-controlling step is a choice from this list (round 05 CP21, finding 3: 74 processing tools, 3 controllers)
- Parent: FR-92
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 10: the IDs in sorted order, `controller: true` exactly for the IDs starting with `control.`, no retired entry; without a session 401 (exact)
- Verified by: TC-IF-104-29, TC-API-074
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: A-210 route 13); accepted by group BE (D-623), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-API-074 – A keep or restore of an unknown kind is refused
- Level: low   Subject: WebApplication
- Group: BE
- Text: If a save or restore names a stored graph of a kind missing from the kinds answer, then the API and accounts shall refuse it with 422 `unknown_kind` naming the kind, before checking the body.
- Rationale: refines HR-002 and FR-72, FR-73 ("refused with the reason unknown kind"); round 05 finding 8: one answer instead of two; ASM-12: the kind decides whether anything can be kept, so it comes first
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 14: saving `odd.plan` with a broken body and a wrong `expected_version`, and restoring its version 1, each give 422 `unknown_kind` with `kind: "plan"`; the version list is unchanged (exact)
- Verified by: TC-IF-104-31, TC-API-075
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP22, findings 6 and 8); accepted by group BE (D-623), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-API-075 – A keep or restore of a kind that is not editable is refused
- Level: low   Subject: WebApplication
- Group: BE
- Text: If a save or restore names a stored graph whose kind is not editable, then the API and accounts shall refuse it with 422 `not_editable` naming the kind and reason, before checking the body.
- Rationale: refines HR-002; round 05 finding 6: without the guard a context graph could be changed through the API although the page offers no editor; reading, check and the arrangement stay open (D-611 (2), (3))
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 13: saving and restoring `ctx.one` give 422 `not_editable` with `kind: "context"` and the reason of REQ-API-072; reading it, checking it and saving its arrangement answer 200; the version list is unchanged (exact)
- Verified by: TC-IF-104-30, TC-API-075
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP22); accepted by group BE (D-623), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-API-076 – Header fields of a workflow graph are refused
- Level: low   Subject: WebApplication
- Group: BE
- Text: If a check or save sends `categories`, `relations` or `budget` for a graph whose kind has no header fields, then the API and accounts shall refuse it with 400 `bad_request` naming the field.
- Rationale: refines HR-002; A-210 "Graph body": only a context graph carries them; a workflow header stays as CORE stores it
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 15: sending `categories` for `cp2.multi` to save and to check gives 400 `bad_request` with `field: "categories"`; no version is written (exact)
- Verified by: TC-IF-104-32, TC-API-076
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: A-210, A-226 §2); accepted by group BE (D-623), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

## Group CH – every kept version explained

### REQ-API-077 – Header changes as entries
- Level: low   Subject: WebApplication
- Group: CH
- Text: When a save without the editor's entries changes the description or a header field, the API and accounts shall derive one `change_header` entry per changed field, after the step and connection entries.
- Rationale: refines HR-005; A-226 §3: a changed description made a version without an entry, which REPLAY cannot play back (NFR-20); applies to every kind
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 15: saving `cp2.multi` with only a new description gives a new version whose record lists one entry `change_header` with `target: "description"`, `before` the old and `after` the new text; with a changed step too, the `change_step` entry has `n` 1 and the `change_header` entry `n` 2 (exact)
- Verified by: TC-IF-104-32, TC-API-077
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: A-226 §3, round 06 finding 7); accepted by group CH (D-624), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-API-078 – The editor's entries must cover the header
- Level: low   Subject: WebApplication
- Group: CH
- Text: If the editor's entries of a save, played back on the current version, do not give the sent description and header fields, then the API and accounts shall refuse it with 422 `changes_do_not_match`.
- Rationale: refines HR-005; v2's check compared steps and connections only; a description changed without its entry would make a version REPLAY cannot explain
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: saving `cp2.multi` with a new description and an entry list without `change_header` gives 422 `changes_do_not_match` and no version; the same list with the `change_header` entry is kept with `logged: true` (exact)
- Verified by: TC-API-078
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: A-210 "Entries"); accepted by group CH (D-624), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

## Group RD – reading a graph of an unknown kind

### REQ-WFM-172 – A stored graph of an unknown kind can be read
- Level: low   Subject: TaskRuntime
- Group: RD
- Text: When a version of a stored graph of an unknown kind is read, the Workflow management shall give its stored kind, header, steps and connections, each member from the known table holding its record.
- Rationale: refines HR-002 and FR-72, FR-73 (the graph is shown before a change is refused); round 05 finding 7: `read_graph` raised `KeyError`, route 4 answered 500; D-614 (3); such a graph appears only in a store written by a newer program
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 14: `odd.plan` (kind `plan`, two versions, written into the store's files) is listed with `kind: "plan"`, and `read_graph` of each version gives its steps and connections with `kind: "plan"` and no error, on the files and the PostgreSQL backend (exact)
- Verified by: TC-IF-104-31, TC-WFM-192
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP22, finding 7); accepted by group RD (D-625), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

## Group EC – the editor core in the page

### REQ-GA-056 – Edit opens a working copy
- Level: low   Subject: GraphApp
- Group: EC
- Text: When the owner chooses Edit on the current version of a graph of an editable kind, the Graph app shall open an editing session on a working copy with empty editing inputs.
- Rationale: refines HR-004; round 05 finding 18: text typed for one graph stayed in the inputs for the next
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: on `cp2.multi` version 4: Edit shows the side panel with an empty rule report and no changes; after typing a connection name, Discard, opening `sample.code` and Edit, the connection inputs are empty (exact)
- Verified by: TC-GA-052
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP24); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-057 – Add a step
- Level: low   Subject: GraphApp
- Group: EC
- Text: When the owner adds a step of a type of the profile, the Graph app shall draw a new step with the type's start content and a free ID in the working copy.
- Rationale: refines FR-68; the start content keeps the step's own rules (round 05 finding 3)
- Parent: FR-68
- Priority: Must
- Verification method: Test
- Acceptance criterion: adding a `transform` to `cp2.multi` twice gives two new steps with distinct IDs not used before, each with the start content of golden 9, both drawn; the store's version list is unchanged (exact)
- Verified by: TC-GA-053
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02, round 05 CP21); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-058 – Remove a step or a connection
- Level: low   Subject: GraphApp
- Group: EC
- Text: When the owner removes the selected step or connection, the Graph app shall take it out of the working copy, a step together with every connection that ends at it.
- Rationale: refines FR-68; a connection to a missing step would be a drawable problem (REQ-GA-025), not an edit the owner meant
- Parent: FR-68
- Priority: Must
- Verification method: Test
- Acceptance criterion: removing step `step.write` of `cp2.multi` (connections `e1` and `e2` end at it) leaves the working copy without `step.write`, `e1` and `e2` and records three entries; removing one connection leaves both its steps (exact)
- Verified by: TC-GA-053
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-059 – Draw a connection in the picture
- Level: low   Subject: GraphApp
- Group: EC
- Text: While the owner edits a graph, when the owner drags from one step to another in the picture, the Graph app shall open the connection form with both ends filled.
- Rationale: refines FR-68; D-617 (round 05 finding 24): the owner expected to draw connections in the graph view; the connection is added only when the form is confirmed, so a slip of the mouse adds nothing
- Parent: FR-68
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox, dragging from `var.in` to `var.out` of `cp2.multi` in edit mode opens the connection form with from `var.in` and to `var.out`; confirming it adds one connection `var.in`→`var.out` to the working copy; cancelling adds nothing; outside edit mode the same drag moves the step and opens no form (exact)
- Verified by: TC-GA-054
- Status: Superseded
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-617); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; superseded by REQ-GA-219 and REQ-GA-220 (G-V4.CTXQUALITY, FB-029; amendment A-401): a plain drag moves, a Shift-drag connects; Status for the owner to set

### REQ-GA-060 – Connect through the form
- Level: low   Subject: GraphApp
- Group: EC
- Text: While the owner edits a graph, the Graph app shall let the owner add a connection in the connection form by choosing its two ends and filling the profile's connection fields.
- Rationale: refines FR-68; the keyboard way to connect (NFR-14, D-617)
- Parent: FR-68
- Priority: Must
- Verification method: Test
- Acceptance criterion: on `cp2.multi`, choosing from `var.in`, to `var.out` and role `order` adds one connection with those ends and `data.role` `order`; the from and to choices list exactly the working copy's step IDs (exact)
- Verified by: TC-GA-054
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-061 – The rule report after every change
- Level: low   Subject: GraphApp
- Group: EC
- Text: When the working copy changes, the Graph app shall send it to route 8 `check` and show each broken rule of the answer with its text and parts in the side panel.
- Rationale: refines HR-003 and FR-69 ("at once … before the owner tries to keep"); one rule set on the backend (D-363)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock, adding a connection `var.out`→`step.write` that closes a cycle in `cp2.multi` sends one check and shows the rule `cycle` with its text and parts; undoing it sends one check and shows no rule (exact)
- Verified by: TC-GA-055
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02, round 05 CP24); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-062 – No Keep while a rule is broken
- Level: low   Subject: GraphApp
- Group: EC
- Text: While the last rule report of the working copy names a broken rule, the Graph app shall offer Keep disabled with the words "Fix the rules above to keep".
- Rationale: refines HR-003 and FR-70; the backend refuses such a keep too (REQ-API-041)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the cycle of REQ-GA-061 Keep is disabled and shows those words; after Undo Keep is enabled; before the first change Keep is disabled because there is nothing to keep (exact)
- Verified by: TC-GA-055
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-090 – One check when editing starts
- Level: low   Subject: GraphApp
- Group: EC
- Text: When an editing session starts, the Graph app shall send the working copy once to route 8 `check` and show the rule report of its answer in the side panel.
- Rationale: refines HR-003 and FR-69; D-681 (Verify V-3 of G-V4.EDIT): without a check the empty report said "No rule is broken." for a stored version that already breaks a rule (`sample.broken`) until the first change; with the check the panel shows the stored graph's real report from the start and never claims that no rule is broken before a check answered
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock, Edit on `sample.broken` sends one check and shows `connection_endpoints` with its text and parts and Keep disabled with "Fix the rules above to keep"; until that check answers the side panel does not say "No rule is broken."; Edit on `cp2.multi` sends one check and shows "No rule is broken." (exact)
- Verified by: TC-GA-074
- Status: Approved
- History: G-V4.EDIT Verify, 2026-11-29, new by amendment A-213 (D-681, V-3), for the owner's review; Approved in batch in Emacs on 2026-11-29

### REQ-GA-063 – Undo and redo
- Level: low   Subject: GraphApp
- Group: EC
- Text: While the owner edits a graph, the Graph app shall undo the last change of the working copy on Undo and redo the last undone change on Redo, one change at a time.
- Rationale: refines HR-004 and FR-91; undone changes are not recorded (D-371); a new change after an Undo drops what could be redone
- Parent: FR-91
- Priority: Must
- Verification method: Test
- Acceptance criterion: FR-91's outcome: three changes, Undo twice, Redo once: the working copy and the picture show the first and second change, the changes list holds two entries, no save request was sent; after a fourth change Redo is disabled (exact)
- Verified by: TC-GA-056
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02, `undo-stack.js`); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-043 (changed) – The page writes only on Keep and Restore
- Level: low   Subject: GraphApp
- Group: EC
- Text: The Graph app shall send a request that changes a graph or a version only when the owner chooses Keep or Restore, and no request that changes an arrangement.
- Rationale: refines HR-004; the editor writes, so VIEW's "writes nothing" becomes "writes only on Keep and Restore"; route 8 `check` stores nothing; the arrangement save is G-V4.EDITPLUS's, which changes this requirement again
- Parent: HR-004, REQ-GA-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: during a session of opening, dragging, history, Edit, ten changes, Undo, Redo and Discard the page sends only GET requests and `check` requests to IF-104; Keep sends one `PUT` save and Restore one `POST` restore (exact)
- Verified by: TC-GA-039 (changed), TC-GA-057
- Status: Approved (replaces the Verified text of G-V4.VIEW: "The Graph app shall 
  send no request that changes a graph, an arrangement or a version.")
- History: G-V4.VIEW, Verified 2026-11-25; G-V4.EDIT Plan step 1b, 2026-11-28, change proposed; accepted by group EC (D-626), Status for the owner to set

### REQ-GA-064 – A placed step can be moved again
- Level: low   Subject: GraphApp
- Group: EC
- Text: When the owner drags a step that was dropped before or has a saved place, the Graph app shall move it and hold it at its new place while the graph is open.
- Rationale: refines FR-74 and REQ-GA-032; D-618 (round 05 finding 22): a dropped or saved step got `fixed: true` and could not be dragged again; the solver is off after settling, so it stays where dropped without `fixed`; holds in view and in edit mode
- Parent: REQ-GA-032
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox on `sample.code`: drag `step.check` by 100 px, then drag it again by 100 px: it ends 200 px from its first place and stays there for 2 s; with a saved arrangement, a saved step dragged by 100 px moves 100 px (±2 px) (exact)
- Verified by: TC-GA-058
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-618); VIEW's tests that expect `fixed` (`tests/js/graph-arrangement.test.mjs`, `graph-viewer-arrange.test.mjs`) change with it by amendment; accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-065 – Keep
- Level: low   Subject: GraphApp
- Group: EC
- Text: When the owner chooses Keep, the Graph app shall send the working copy to route 9 with the opened version as `expected_version` and the session's entries with their reasons, and then show the new version.
- Rationale: refines FR-71 and FR-72; a reason per change is optional (D-371, FR-77); the entries let REPLAY play the change back
- Parent: FR-71, FR-72
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock, two changes on version 4 of `cp2.multi`, a reason typed for the second, Keep: one save with `expected_version: 4`, two entries, the second with the reason; the page then shows version 5 as current and leaves edit mode (exact)
- Verified by: TC-GA-057
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02, `change-log.js`); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-066 – A conflict loses nothing
- Level: low   Subject: GraphApp
- Group: EC
- Text: If a keep is answered 409 `conflict`, then the Graph app shall say that the graph changed to version `current` meanwhile and keep the working copy, its entries and its undo history unchanged.
- Rationale: refines FR-72 and AC-2 ("is told that the graph changed and loses nothing"); HR-008's metric: the working copy after a conflict equals the one before
- Parent: FR-72
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock answering 409 with `current: 5`: the side panel says the graph changed to version 5; the working copy, the entries and Undo are as before the keep (deep equal) (exact)
- Verified by: TC-GA-059
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-067 – A refused keep or restore is said
- Level: low   Subject: GraphApp
- Group: EC
- Text: If a keep or restore is refused with `rules_broken`, `refused`, `unknown_kind` or `not_editable`, then the Graph app shall name the broken rules or the reason in the side panel (for a restore outside an editing session: in the actions row) and keep the working copy unchanged.
- Rationale: refines FR-70, FR-72, FR-73; a rule may break between the last check and the keep (another session), or a restore may break a rule of today
- Parent: FR-70
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock, a keep answered 422 `rules_broken` with the rule `cycle` shows `cycle` and its text; a restore answered 422 `not_editable` shows the reason; the working copy is unchanged after each (exact)
- Verified by: TC-GA-059
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP22); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; changed at T-04, 2026-11-28 (D-678): a restore is offered only outside an editing session, where there is no side panel, so its refusal is named in the actions row; back to Draft for the owner to approve; re-approved by the owner in 8ffaf224.

### REQ-GA-068 – Discard asks first
- Level: low   Subject: GraphApp
- Group: EC
- Text: When the owner chooses Discard while the working copy holds changes not kept, the Graph app shall ask once whether to drop them, naming their number, and leave edit mode only after the owner confirms.
- Rationale: refines HR-004; D-620: one confirmation protects a session's work; with no change Discard leaves at once
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: with two changes, Discard asks "Drop 2 changes?"; No keeps the session as it was; Yes shows the stored version 4 and leaves edit mode; with no change Discard leaves without asking (exact)
- Verified by: TC-GA-060
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-620); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-069 – Leaving an editing session asks first
- Level: low   Subject: GraphApp
- Group: EC
- Text: When the owner opens another graph or version, or leaves the page, while the working copy holds changes not kept, the Graph app shall ask whether to drop them before it goes on.
- Rationale: refines HR-004; D-621: opening another graph or version asks as Discard does; on reload or closing the tab the browser's own leave warning is asked (`beforeunload`)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: with one change, choosing `sample.code` in the list asks "Drop 1 change?"; No keeps `cp2.multi` in edit mode; Yes opens `sample.code`; choosing version 2 in the history asks the same; a reload in Firefox raises the `beforeunload` warning; with no change none of them asks (exact)
- Verified by: TC-GA-060
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-621); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

## Group RS – restore

### REQ-GA-070 – Restore beside each older version
- Level: low   Subject: GraphApp
- Group: RS
- Text: While the owner looks at the history of a graph of an editable kind outside an editing session, the Graph app shall offer Restore beside every version except the current one.
- Rationale: refines FR-73; D-619 (round 05 finding 23): the owner found no way to restore in either layout; the history list is where versions are chosen
- Parent: FR-73
- Priority: Must
- Verification method: Test
- Acceptance criterion: the history of `cp2.multi` (versions 1 to 4) shows Restore beside 3, 2 and 1 and not beside 4; choosing it beside 2 sends one restore of version 2 and then shows version 5 as current; in edit mode no Restore is shown (exact)
- Verified by: TC-GA-061
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-619); accepted by group RS (D-627), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-071 – Restore the version shown
- Level: low   Subject: GraphApp
- Group: RS
- Text: While an older version of a graph of an editable kind is shown, the Graph app shall offer "Restore this version" in the actions row.
- Rationale: refines FR-73; D-619 keeps ASM-18's place as a second way, for the owner who looks at an older version first
- Parent: FR-73
- Priority: Must
- Verification method: Test
- Acceptance criterion: showing version 2 of `cp2.multi` offers "Restore this version" in the actions row; on version 4 it is not shown; choosing it sends one restore of version 2 (exact)
- Verified by: TC-GA-061
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: ASM-18, D-619); accepted by group RS (D-627), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

## Group FP – forms from the profile

### REQ-GA-072 – The form of a step
- Level: low   Subject: GraphApp
- Group: FP
- Text: When the owner selects a step while editing, the Graph app shall show each field of its type's field list as a labelled form field of the field's input kind, filled from the step's data.
- Rationale: refines FR-92 and HR-001; `text` a text field, `number` a number field, `choice` a choice, `json` a JSON text; a path name reads the nested value (ASM-10)
- Parent: FR-92
- Priority: Must
- Verification method: Test
- Acceptance criterion: selecting a `master` step with `stop.max_repetitions` 3 shows its `toolbox_id` as a choice and `stop.max_repetitions`, `stop.max_seconds` as number fields with the stored values and the labels of golden 9 (exact)
- Verified by: TC-GA-062
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21); accepted by group FP (D-628), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-073 – Other fields as text
- Level: low   Subject: GraphApp
- Group: FP
- Text: When the owner selects a step while editing, the Graph app shall show the keys of its data that its type's field list does not name as one editable JSON text.
- Rationale: refines FR-92 ("any other field as editable text"); a closed type refuses unknown keys on keep (REQ-GTB-022), which the rule report then names; `type` is named by no field list, so it is edited here and the form follows it (D-662)
- Parent: FR-92
- Priority: Must
- Verification method: Test
- Acceptance criterion: a `data` step with `{"type": "data", "value": 1, "note": "x"}` shows `value` in the form and `{"type": "data", "note": "x"}` as the other-fields text; changing `note` to `"y"` there changes only `note` in the working copy; changing `type` to `"transform"` there shows the form of a processing step (exact)
- Verified by: TC-GA-062
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02); accepted by group FP (D-628), Status for the owner to set; criterion made explicit for `type` after the group review (D-662, Step 3), comes back for the owner's look; Approved confirmed in Emacs on 2026-11-28

### REQ-GA-074 – A value that does not fit is refused
- Level: low   Subject: GraphApp
- Group: FP
- Text: If a typed value does not fit its field, its type's `need_one_of` group, or JSON for the other-fields text, then the Graph app shall name the field and reason and leave the working copy unchanged.
- Rationale: refines FR-92 ("refused with the reason before it is kept"); the reason is the field's `message` when the profile gives one
- Parent: FR-92
- Priority: Must
- Verification method: Test
- Acceptance criterion: `stop.max_seconds` = `-1` names the field ("above 0"); both stop limits cleared names the group's message; other-fields text `{"note":` names "not JSON"; the working copy is unchanged after each (exact)
- Verified by: TC-GA-063
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21); accepted by group FP (D-628), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-075 – A choice from the toolbox
- Level: low   Subject: GraphApp
- Group: FP
- Text: Where a field is a `choice` with `list: "toolbox"`, the Graph app shall offer the entries of the toolbox answer that match every key of its `filter`, each with its trust and lifecycle in words.
- Rationale: refines FR-92; round 05 finding 3: a processing step offers the 74 processing tools, a loop-controlling step the 3 controllers
- Parent: FR-92
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the toolbox of TC-API-074 (five entries, `b.two` retired, two controllers), the `toolbox_id` of a `transform` offers `a.one` and `z.last`, of a `master` `control.loop` and `control.wait`, each with trust and lifecycle (exact)
- Verified by: TC-GA-063
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21); accepted by group FP (D-628), Status for the owner to set; criterion corrected to the toolbox of TC-API-074 (D-671, step 4), back for the owner's look; Approved confirmed in Emacs on 2026-11-28

### REQ-GA-076 – The fields of a connection
- Level: low   Subject: GraphApp
- Group: FP
- Text: When the owner selects a connection while editing, the Graph app shall show the connection fields of the profile as labelled form fields, filled from the connection's data.
- Rationale: refines FR-92; workflow: `role` and `as`; CONTEXT's relation comes through the same fields (REQ-GA-048)
- Parent: FR-92
- Priority: Must
- Verification method: Test
- Acceptance criterion: selecting connection `e1` of `cp2.multi` shows `role` as a choice and `as` as a text, both empty as stored; changing `role` to `order` changes only `data.role` (exact)
- Verified by: TC-GA-062
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21); accepted by group FP (D-628), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-077 – A kind the page has never seen
- Level: low   Subject: GraphApp
- Group: FP
- Text: Where the kinds answer gives an editable profile of a kind the page has never seen, the Graph app shall edit a graph of that kind with the types, forms and checks of that profile.
- Rationale: refines HR-001: the page names no kind, type or field (D-403); round 05 finding 2 and `cp21.test.mjs` showed it with a made-up kind
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock with a kind `demo` (a required text, a whole number, a fixed choice, a connection field `relation`), a `demo` graph can be edited: add a step, fill its form, a missing required text is refused, connect with a relation; no word of the workflow profile appears in the side panel (exact)
- Verified by: TC-GA-064
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21, finding 2); accepted by group FP (D-628), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-078 – A kind the editor cannot change
- Level: low   Subject: GraphApp
- Group: FP
- Text: When the owner opens a graph whose kind is not editable or not in the kinds answer, the Graph app shall show it read-only with its kind and reason, with Edit disabled and no Restore.
- Rationale: refines OC-9, FR-72, FR-73; D-602; the backend refuses too (REQ-API-074, 075)
- Parent: FR-72, FR-73
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock, `ctx.one` shows "context" and the reason of REQ-API-072, Edit disabled, and no Restore in its history; `odd.plan` shows "plan" and the `unknown_reason` (exact)
- Verified by: TC-GA-065
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP22); accepted by group FP (D-628), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; Commit of G-V4.EDIT, 2026-11-29, text changed by D-686 (Verify V-7): "without Edit or Restore" becomes "with Edit disabled and no Restore", as its criterion, TC-GA-065 and the page say; Status back to Draft for the owner's approval; approved by the owner on 2026-11-29 (e5409080).

## Group LY – layout B, look and keyboard

### REQ-GA-079 – The side panel
- Level: low   Subject: GraphApp
- Group: LY
- Text: While the owner edits a graph, the Graph app shall show the rule report, adding a step, the connection form, the selection's form, the changes, Keep and Discard in a side panel beside the picture.
- Rationale: refines FR-68 and FR-92; D-616: layout B chosen in CP25 (finding 16: the form has room, the picture keeps its height)
- Parent: FR-68
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox at 1500 px width in edit mode, the side panel is right of the picture and holds these seven parts top to bottom; outside edit mode there is no side panel and the picture is as wide as in VIEW (exact)
- Verified by: TC-GA-066
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP24 layout B, D-616); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-080 – The left column while editing
- Level: low   Subject: GraphApp
- Group: LY
- Text: While the owner edits a graph, the Graph app shall keep the left column read-only with the step list and a hint that the form is in the side panel.
- Rationale: refines FR-68; ASM-19 adopted (D-616): the step list is the keyboard path to a step's form (REQ-GA-041)
- Parent: FR-68
- Priority: Must
- Verification method: Test
- Acceptance criterion: in edit mode the left column shows the step list and the hint and no input; choosing a step in the list selects it and shows its form in the side panel (exact)
- Verified by: TC-GA-066
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: ASM-19, D-616); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-081 – Undo and Redo in the actions row
- Level: low   Subject: GraphApp
- Group: LY
- Text: While the owner edits a graph, the Graph app shall show Undo and Redo in the actions row, each disabled when there is nothing to undo or redo.
- Rationale: refines FR-91; layout B keeps Edit, Undo, Redo and Restore in the actions row (CP24)
- Parent: FR-91
- Priority: Must
- Verification method: Test
- Acceptance criterion: after Edit both are disabled; after one change Undo is enabled, Redo disabled; after Undo the reverse (exact)
- Verified by: TC-GA-056
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP24); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-082 – Rule report and Keep stay in view
- Level: low   Subject: GraphApp
- Group: LY
- Text: While the side panel scrolls, the Graph app shall keep the rule report at its top and Keep and Discard at its bottom in view.
- Rationale: refines HR-003; F14 as recommended (D-616); round 05 finding 14: the rule report scrolled out of view with a long form
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox at 1500 × 900 px with a `transform` form open and the side panel scrolled to its end, the rule report and Keep are both inside the visible part of the panel (exact)
- Verified by: TC-GA-067
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (F14, D-616); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-083 – Tab order follows the reading order
- Level: low   Subject: GraphApp
- Group: LY
- Text: While the owner edits a graph, the Graph app shall move the keyboard focus with Tab through the actions row, the left column, the picture and the side panel in this order.
- Rationale: refines NFR-14; round 05 finding 20: the side panel first came after the history and the status bar
- Parent: NFR-14
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox, pressing Tab from the address bar in edit mode reaches Edit, Undo, Redo, the step list, the picture, then the first control of the side panel, before the history and the status bar (exact)
- Verified by: TC-GA-067
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (finding 20); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-084 – The editor in light and dark
- Level: low   Subject: GraphApp
- Group: LY
- Text: The Graph app shall draw the side panel, its forms, the rule report and the confirmation questions in the theme of REQ-GA-016, with colours only from the design tokens.
- Rationale: refines NFR-14 and REQ-GA-015, 016; D-616: the owner asked that the editor follow dark mode as the product page does
- Parent: NFR-14
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox with `mia.theme` dark and light, the computed background and text colour of the side panel, a form field and the rule report equal the token values of that theme; the editor's style sheet has no colour literal outside `tokens.css` (exact)
- Verified by: TC-GA-068
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-616); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-085 – Editing by keyboard
- Level: low   Subject: GraphApp
- Group: LY
- Text: The Graph app shall let the owner start editing, add a step, change a field, connect two steps, undo, redo and keep with the keyboard alone.
- Rationale: refines NFR-14 and extends REQ-GA-041 to the editor; the connection form is the keyboard way to connect (D-617)
- Parent: NFR-14
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox with key presses only, the owner opens `cp2.multi`, chooses Edit, adds a `data` step, sets its value, connects it to `step.write` through the form, undoes and redoes the connection, and keeps: version 5 (exact)
- Verified by: TC-GA-069
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: REQ-GA-041, D-617); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-017 (changed) – Graph status
- Level: low   Subject: GraphApp
- Group: LY
- Text: The Graph app shall show in the status bar the shown graph's ID, the shown version, who stored it and when, and its edit state.
- Rationale: D-682 (Verify V-5 of G-V4.EDIT): during and after an editing session the status bar said "read-only" (VIEW's text) while the owner was editing the graph or could edit it; the edit state says what the owner can do instead; VIEW's page without the editor offers no Edit, so there it still says "read-only"
- Parent: FR-55, FR-68
- Priority: Must
- Verification method: Test
- Acceptance criterion: VIEW's page shows for `cp2.multi` version 4 `cp2.multi`, version 4, ben, its time and `read-only`; the editor's page as the owner shows `editable` on `cp2.multi` version 4, `editing` after Edit and after a change, `editable` after Discard and on version 5 after Keep, and `read-only` on version 2, on `ctx.one` and for the second account; each time exactly one of the three words (exact)
- Verified by: TC-GA-021, TC-GA-075
- Status: Approved
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new; Verified with G-V4.VIEW; G-V4.EDIT Verify, 2026-11-29, change proposed by amendment A-213 (D-682, V-5), for the owner's review; approved by the owner in 6cab4776.

## Group SC – only the owner edits; content is text

### REQ-GA-086 – No editing control for another account
- Level: low   Subject: GraphApp
- Group: SC
- Text: While the account is not the owner, the Graph app shall show no Edit, Restore or other editing control.
- Rationale: refines HR-006 and NFR-19 (route 1 `me.owner`); the backend refuses such an account anyway (REQ-API-032 to 034)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: as `guest` on `cp2.multi` and on its version 2, the page has no element of the editor's controls (Edit, Undo, Redo, Restore, the side panel) (exact)
- Verified by: TC-GA-070
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: HR-006, HR-009); accepted by group SC (D-660), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-087 – Content in the editor is text
- Level: low   Subject: GraphApp
- Group: SC
- Text: The Graph app shall put every name, field value, tool and rule text into the editor's forms, lists and messages as text, never as markup.
- Rationale: refines HR-007; a graph's content may come from outside and contain code text (TLS 3.5, VIEW's REQ-GA-029); `textContent` and input values only
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: editing `sample.code`, the step `<img src=x onerror=alert(1)> step "quoted" & more` appears in the step choices, the form and the changes exactly as stored; no `img` element is created and no script runs (exact)
- Verified by: TC-GA-071
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: HR-007, VIEW golden 3); accepted by group SC (D-660), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

## Group AC – end to end

### REQ-GA-088 – AC-1 in the browser
- Level: low   Subject: GraphApp
- Group: AC
- Text: The Graph app shall let the owner carry out AC-1 of the top-level spec in Firefox on the files backend, ending with the kept version and a restored older one.
- Rationale: refines HR-008; HR-008's method (add a step and a connection, a field through its form and one through the other-fields text, a refused value, undo two and redo one, a cycle refused with the rule named, keep, restore)
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: the walk of HR-008 on `cp2.multi` ends with version 5 holding exactly the kept changes and version 6 equal in content to version 2; no write before Keep; the rule reports of check and keep agree for every rule-breaking graph of the walk (exact)
- Verified by: TC-GA-072
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: HR-008); accepted by group AC (D-661), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

### REQ-GA-089 – AC-2 in the browser
- Level: low   Subject: GraphApp
- Group: AC
- Text: The Graph app shall tell the second of two sessions that keeps a change on the same version of a graph that the graph changed, with its working copy intact.
- Rationale: refines HR-008 and AC-2
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox, two pages as `owner` edit `cp2.multi` version 4; the first keeps (version 5); the second's Keep says the graph changed to version 5, its working copy deep-equals the one before, and no version 6 exists (exact)
- Verified by: TC-GA-073
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: HR-008); accepted by group AC (D-661), Status for the owner to set; Approved in batch in Emacs on 2026-11-28

## Assumptions
| ID | Assumption | Checked in |
|---|---|---|
| ASM-EDIT-1 | graphs edited in the web app have at most about fifty steps, so a check per change answers at once (no bound, D-614 (5)) | Validate (G-V5) |

## Not covered here, and why
| Item | Where |
|---|---|
| NFR-18 (a first change in under three minutes) | a validation criterion, Validate of G-V5 (step 3 writes VAL-EDIT-01) |
| HR-009, the backend half (every changing route as `guest` gives 403) | REQ-API-032 to 034 in force; checked again with the v3 routes by a test requirement (step 3) |
| Backend checks of a step against its type's fields (round 05 finding 11) | the record check of IF-301 already refuses a workflow step that breaks its type's schema (`refused`); CONTEXT's REQ-GTB-063 to 067 derive the schemas from the field lists |
