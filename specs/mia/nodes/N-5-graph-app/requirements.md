# Requirements: Graph app (N-5, high level)

**Parent:** `specs/mia/requirements.md` (top level N-0)   **Decomposition:** `specs/mia/decomposition.yaml`   **Status:** Draft (Plan, 2026-10-25)

An independent add-on tool that shows and edits workflow and context graphs through the backend API IF-104 (no database access of its own). Integrated last. Refines the top-level requirements named in each `Parent`; the details of low-level nodes follow when this node is cut. Numbers marked *Plan* are fixed in the node that owns the measurement.

## Requirements

### REQ-GA-001 – Graphs as nodes and edges
- Level: high   Subject: GraphApp
- Text: The Graph app shall show a workflow graph as nodes and edges.
- Rationale: refines FR-22
- Parent: FR-22
- Priority: Should
- Verification method: Demonstration
- Acceptance criterion: AC-16: a recorded library entry of the lookup is drawn with all its nodes and edges
- Verified by: TC-GA-001
- Status: Approved
- History: –

### REQ-GA-002 – Edit as JSON
- Level: high   Subject: GraphApp
- Text: When a logged-in user edits a node or an edge, the Graph app shall present it as a JSON dictionary of text data.
- Rationale: refines FR-22
- Parent: FR-22
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-16: a node edited as JSON is saved as the edited dictionary (exact)
- Verified by: TC-GA-002
- Status: Approved
- History: –

### REQ-GA-003 – Graph rules before saving
- Level: high   Subject: GraphApp
- Text: When a user saves, the Graph app shall check the identity of nodes, that no two data nodes are adjacent, that there is no cycle and that every session node has a stopping criterion, and name a broken rule.
- Rationale: refines FR-22, FR-7
- Parent: FR-22, FR-7
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-27: each violation is refused with the rule named, in the app and again by the backend
- Verified by: TC-GA-003
- Status: Approved
- History: –

### REQ-GA-004 – Versions, history and diff
- Level: high   Subject: GraphApp
- Text: The Graph app shall save every edit as a new version and show the version history, a diff and the restore of a former version.
- Rationale: refines FR-22
- Parent: FR-22
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-16: a former version is restored and saved as a new version
- Verified by: TC-GA-004
- Status: Approved
- History: –

### REQ-GA-005 – Work through the backend API
- Level: high   Subject: GraphApp
- Text: The Graph app shall read and write workflows and context graphs only through the workflow and graph API IF-104.
- Rationale: refines FR-22, CON-7
- Parent: FR-22, CON-7
- Priority: Should
- Verification method: Inspection, Test
- Acceptance criterion: AC-15: the Graph app imports no database driver (exact); every call goes to IF-104
- Verified by: TC-GA-005
- Status: Approved
- History: –

### REQ-GA-006 – Context graphs edited
- Level: high   Subject: GraphApp
- Text: The Graph app shall let a logged-in user adapt a context graph, every change a new version.
- Rationale: refines FR-30
- Parent: FR-30
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-10: a context graph edit appears as a new version
- Verified by: TC-GA-006
- Status: Approved
- History: –

### REQ-GA-007 – Login required
- Level: high   Subject: GraphApp
- Text: The Graph app shall require a login that the backend authenticates and use the backend session for every call.
- Rationale: refines FR-21, NFR-6
- Parent: FR-21, NFR-6
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-14: a request without a session shows the login only (exact); the Graph app holds no password check of its own
- Verified by: TC-GA-007
- Status: Approved
- History: –

### REQ-GA-008 – Library export and seed
- Level: high   Subject: GraphApp
- Text: The Graph app shall leave the export and the seed of the library to the commands of the Storage layer (superseded by REQ-SLY-009).
- Rationale: D-367 moved export and seed from the graph app to GRAPHSTORE; D-460 re-parents it to FR-59 as a storage command (shown in the plan review); the Graph app keeps no export button
- Parent: FR-22
- Priority: Could
- Verification method: Inspection
- Acceptance criterion: the Graph app's page has no export or seed control, and REQ-SLY-009's check covers export and seed (exact)
- Verified by: TC-SLY-009
- Status: Verified
- History: G-V1, approved, out (D-177); G-V4.GRAPHSTORE.TRANSFER Plan step 1b, 2026-11-22, superseded by REQ-SLY-009 (plan gate 2026-11-23); verified (G-V4.GRAPHSTORE.TRANSFER verification report and re-verify of the fix commits, both boxes ticked by the owner 2026-11-27) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.TRANSFER/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Approved confirmed in Emacs on 2026-11-27; Verified confirmed in Emacs on 2026-11-27

### REQ-GA-009 – Plain stack with a vendored library
- Level: high   Subject: GraphApp
- Text: The Graph app shall be plain HTML and JavaScript with a vendored graph library and no build step.
- Rationale: refines CON-3, FR-22
- Parent: CON-3, FR-22
- Priority: Should
- Verification method: Inspection
- Acceptance criterion: AC-20: no bundler files; the library is in the repository
- Verified by: TC-GA-009
- Status: Approved
- History: –

### REQ-GA-010 – No outside request
- Level: high   Subject: GraphApp
- Text: The Graph app shall load no resource from outside the host.
- Rationale: refines NFR-5
- Parent: NFR-5
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-5: a browser test finds 0 requests outside the host
- Verified by: TC-GA-010
- Status: Approved
- History: –

### REQ-GA-011 – Own container
- Level: high   Subject: GraphApp
- Text: The Graph app shall start as its own container alone and by the compose stack.
- Rationale: refines NFR-9
- Parent: NFR-9
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-29: starts alone against the mock of IF-104 and in the stack
- Verified by: TC-GA-011
- Status: Approved
- History: –

## Iteration 4 (goal G-V4.VIEW, graph viewer and the IF-104 v2 backend; moved at the merge 2026-11-25)
Requirements of the subgoal G-V4.VIEW (goal record `specs/mia/goals/G-V4.VIEW/`: plan, test requirements TR-VIEW-001 to 021, verification report). Verified 2026-11-24 (both boxes ticked by the owner); Verify findings decided in D-501: V-1, V-2, V-4, V-5, V-8, V-9, V-10, V-13 fixed, V-15 closed by the owner's image build, V-3 handed to G-V4.GRAPHSTORE.TRANSFER, V-6, V-7, V-11, V-12, V-14 accepted; the specification points of the merge in D-502. The routes are offered through IF-104 v2 (`contracts/`, A-171, A-174), the record tables through IF-302 v15 (A-172).

Terms (store setting, owner, record of changes, entry, what cannot be drawn): see the section "Terms of G-V4.VIEW" in `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/requirements.md`.

## Groups of G-V4.VIEW
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 7 | FL | Frame and look: the owner's layout, the empty areas, the main app's tokens, light and dark, status bar, store shown (D-425, D-430, D-431, HR-009, NFR-14) | REQ-GA-012, REQ-GA-013, REQ-GA-014, REQ-GA-015, REQ-GA-016, REQ-GA-017, REQ-GA-018 |
| 8 | LS | List and opening: list, filter, open, not logged in, store down (FR-48, NFR-12, AC-009, AC-035) | REQ-GA-019, REQ-GA-020, REQ-GA-021, REQ-GA-022, REQ-GA-023, REQ-GA-045 |
| 9 | PI | The picture: every step and connection, what cannot be drawn, kinds, marks, other kinds of graph, text stays text (FR-49, FR-50, FR-54, D-426, AC-010 to AC-012) | REQ-GA-024, REQ-GA-025, REQ-GA-026, REQ-GA-027, REQ-GA-028, REQ-GA-029 |
| 10 | AS | Arrangement and settings: saved arrangement, fixed seed, moved step, layered reset, settings (FR-52, FR-53, HR-003, AC-014, AC-015) | REQ-GA-030, REQ-GA-031, REQ-GA-032, REQ-GA-033, REQ-GA-034, REQ-GA-035 |
| 11 | LC | Left column and history: selection, trust in words, history list, earlier versions (FR-51, FR-55, AC-013, AC-016) | REQ-GA-036, REQ-GA-044, REQ-GA-037, REQ-GA-038, REQ-GA-039, REQ-GA-040 |
| 12 | QA | Keyboard, nothing from outside, nothing written (NFR-13, NFR-14, HR-005) | REQ-GA-041, REQ-GA-042, REQ-GA-043 |

### REQ-GA-012 – The whole frame
- Level: low   Subject: GraphApp
- Group: FL
- Text: The Graph app shall show the seven areas of the owner's layout: graph list, search band, other things, left column, picture, actions row, history and replay row, status bar.
- Rationale: the owner's layout (D-425, `../G-V4/layout.drawio`); VIEW builds the whole frame now
- Parent: FR-51
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox at 1280 × 800 each of the seven areas is present and visible by its label (exact)
- Verified by: TC-GA-033
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-013 – Areas of later subgoals
- Level: low   Subject: GraphApp
- Group: FL
- Text: The Graph app shall show each area that a later subgoal fills as an empty area with one line naming that subgoal and with no control in it.
- Rationale: D-430 (5): no dead buttons; the actions row (EDIT), the replay buttons and start-with-input (REPLAY, RUN), the search band (later slice, FR-96) and the chat
- Parent: FR-51
- Priority: Must
- Verification method: Test
- Acceptance criterion: the actions row, the replay part, the start-with-input part and the search band each hold one line naming its subgoal and no button, field or link (exact)
- Verified by: TC-GA-033
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-014 – The main app's design tokens
- Level: low   Subject: GraphApp
- Group: FL
- Text: The Graph app shall load a copy of the main app's design tokens file that is identical byte for byte to `templates/static/chat/tokens.css`.
- Rationale: HR-009, D-431: the main app's look; a copy so the graph container starts alone (REQ-GA-011)
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: the copy and the main app's file have the same sha256 (exact)
- Verified by: TC-GA-031
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-015 – Styles only from the tokens
- Level: low   Subject: GraphApp
- Group: FL
- Text: The Graph app's own styles shall take every colour, font, spacing, radius and shadow from the variables of the design tokens.
- Rationale: HR-009: one look, no drift from the main app
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: the page's own style sheets contain no colour literal, font name or pixel radius outside `var(--…)` uses (exact, by a scan of the files)
- Verified by: TC-GA-032
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-016 – Light and dark
- Level: low   Subject: GraphApp
- Group: FL
- Text: The Graph app shall show the theme chosen in the main app on the same device (dark, light, or auto, which follows the system's light or dark setting; no choice or an unknown value counts as auto) through the themes of the design tokens, the picture included, also when the choice changes while the page is open.
- Rationale: NFR-14 and HR-009; the picture's colours are read from the tokens (D-431); one theme choice for the whole app (D-503: on the owner's host the system is light, so a page that follows only the system never shows dark)
- Parent: NFR-14
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox without a saved choice, with the colour scheme light and then dark, the page background and the step label colour equal the token values of that theme (exact); with the saved choice dark or light they equal those of the chosen theme under either colour scheme, and with auto or an unknown value those of the colour scheme (exact); a choice saved in another page of the same origin re-colours the open page without a reload
- Verified by: TC-GA-034, TC-GA-040
- Status: Approved
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").; changed by A-176 (D-503, 2026-11-26): follows the main app's theme choice `mia.theme`, auto as before (the owner's look at Deploy); TC-GA-040 added; Approved confirmed in Emacs on 2026-11-27

### REQ-GA-017 – Graph status
- Level: low   Subject: GraphApp
- Group: RO
- Text: The Graph app shall show in the status bar the shown graph's ID, the shown version, who stored it and when, and its edit state.
- Rationale: D-682 (Verify V-5 of G-V4.EDIT): the edit state says what the owner can do; EDITPLUS adds the case of an unreachable live store to `read-only` (HR-009, goal.md Open points); the text is unchanged, the criterion gets the case
- Parent: FR-55, FR-68, HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: VIEW's page shows for `cp2.multi` version 4 `cp2.multi`, version 4, ben, its time and `read-only`; the editor's page as the owner shows `editable` on `cp2.multi` version 4, `editing` after Edit and after a change, `editable` after Discard and on version 5 after Keep, and `read-only` on version 2, on `demo.one`, for the second account and while route 2 answers `live_reachable: false`; each time exactly one of the three words (exact)
- Verified by: TC-GA-021, TC-GA-075 (changed)
- Status: Verified
- Detail: The version reads `version n` for the current one and `version n of m` for an earlier one.
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new; Verified with G-V4.VIEW; G-V4.EDIT Verify, 2026-11-29, changed by A-213 (D-682, V-5), re-approved in 6cab4776, Verified with G-V4.EDIT; G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed (HR-009, goal.md Open points: `read-only` while the live store does not answer; `ctx.one` replaced by `demo.one` because CONTEXT's A-230 makes context graphs editable, D-785), for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-018 – Which store is shown
- Level: low   Subject: GraphApp
- Group: FL
- Text: The Graph app shall show under other things which store it reads and whether that store answers, read-only.
- Rationale: D-430 (6): the store is chosen by configuration and only shown; IF-104 v2 route 2
- Parent: FR-48
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the store route answering `files` and reachable the entry reads files and reachable, and it offers no control (exact)
- Verified by: TC-GA-021
- Status: Verified
- Detail: The store part has no visible heading (D-459).
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); D-502 (merge of G-V4.VIEW, 2026-11-25): behaviour the owner kept at Verify written down (D-501).

### REQ-GA-019 – The list of graphs
- Level: low   Subject: GraphApp
- Group: LS
- Text: The Graph app shall list every graph that IF-104 v2 names, each with its ID, kind, version and numbers of steps and connections.
- Rationale: FR-48; the kind is named for every graph, also an unknown one
- Parent: FR-48
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock with cp2.multi and sample.code both are listed with kind, version and counts (exact)
- Verified by: TC-GA-017 (witness of AC-009)
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-020 – Filter by name or description
- Level: low   Subject: GraphApp
- Group: LS
- Text: When the owner types into the list filter, the Graph app shall show only the graphs whose ID or description contains every typed word, ignoring case.
- Rationale: FR-48 and AC-009 (name or description)
- Parent: FR-48
- Priority: Must
- Verification method: Test
- Acceptance criterion: typing `chat` keeps the graphs whose ID or description holds chat; typing `CODE step` keeps sample.code (exact)
- Verified by: TC-GA-018 (witness of AC-009)
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-021 – Opening a graph
- Level: low   Subject: GraphApp
- Group: VF
- Text: When the owner chooses graphs in the list, the Graph app shall draw the current version of the graph chosen last, whatever order the answers arrive in.
- Rationale: refines HR-011, TD-94's Target (D-502 (3)): an answer for an earlier choice is dropped; saves on the same path make a stale answer matter more. `Relaxed: TD-94` and the Target are dropped (D-783)
- Parent: FR-48, HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: choosing `cp2.multi` draws version 4; choosing `cp2.multi` and then `plan.b` with the mock answering `plan.b` first and `cp2.multi` 200 ms later: `plan.b` is drawn and stays drawn, and the status bar names `plan.b` (exact)
- Verified by: TC-GA-017 (witness of AC-009), TC-GA-161 (TD-94's target check)
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new; Verified with G-V4.VIEW; D-502 (2026-11-25): Relaxed TD-94; G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed to TD-94's Target (HR-011, D-600 (2)), for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); at the merge 2026-12-13 TD-94 closed and its Relaxed and Target lines removed (G-V4.EDITPLUS, plan.md "At the merge"); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-022 – Not logged in
- Level: low   Subject: GraphApp
- Group: LS
- Text: If IF-104 v2 answers that no one is logged in, then the Graph app shall show no graph and ask the person to log in through the main app.
- Rationale: NFR-12 and AC-035; one login is enough (the session cookie of the main app)
- Parent: NFR-12
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the mock answering 401 the page shows no list and no picture and a link to the main app's login (exact)
- Verified by: TC-GA-019 (witness of AC-035)
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-023 – The store does not answer
- Level: low   Subject: GraphApp
- Group: LS
- Text: If IF-104 v2 answers that the store cannot be reached, then the Graph app shall say so and keep what it already shows.
- Rationale: FR-95 (page side for reading); IF-104 v2 503 `store_unreachable`
- Parent: FR-48
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the mock unreachable after opening cp2.multi the picture stays and a line says the store does not answer (exact)
- Verified by: TC-GA-020
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-045 – Another failure is said
- Level: low   Subject: GraphApp
- Group: VF
- Text: If an IF-104 route fails other than by "not logged in" or "store does not answer", then the Graph app shall name the failure and reason in one status-band line and keep what it shows.
- Rationale: refines HR-010, TD-91's Target (D-502 (2), D-600 (2)); "fails": an error answer, or no answer at all; widened from opening a graph to every route, because the same error path carries EDITPLUS's writes (copy, arrangement); a refusal the page names in its own words (REQ-GA-067, 151) is not "another failure". `Relaxed: TD-91` and the Target are dropped: the record closes at EDITPLUS's merge (D-783)
- Parent: FR-48, HR-010
- Priority: Should
- Verification method: Test
- Acceptance criterion: with the mock answering 404 for a listed graph, 500, and no answer, on opening `cp2.multi` and on "Save arrangement": the band names each time what failed ("The graph could not be loaded" or "The arrangement could not be saved") and the reason (`not_found`, `500`, "MIA does not answer"); the picture and the places shown before stay (exact)
- Verified by: TC-GA-160 (TD-91's target check)
- Status: Verified
- History: D-502 (merge of G-V4.VIEW, 2026-11-25), new (Verify V-11); deferred to the Plan of G-V4.EDIT (TD-91), carried by G-V4.EDITPLUS (D-608); G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed to TD-91's Target, widened to every route (HR-010, D-600 (2)), for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); at the merge 2026-12-13 TD-91 closed and its Relaxed and Target lines removed (G-V4.EDITPLUS, plan.md "At the merge"); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-024 – Every step and connection
- Level: low   Subject: GraphApp
- Group: PI
- Text: When a graph is opened, the Graph app shall draw every step and every connection of it, each connection with its direction.
- Rationale: FR-49
- Parent: FR-49
- Priority: Must
- Verification method: Test
- Acceptance criterion: sample.code is drawn with 7 steps and 6 arrows (exact)
- Verified by: TC-GA-022 (witness of AC-010)
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-025 – What cannot be drawn
- Level: low   Subject: GraphApp
- Group: PI
- Text: When IF-104 v2 names a connection to a missing step, the Graph app shall draw that connection dashed to a marked missing step and name the problem beside the picture.
- Rationale: FR-49 ("nothing is dropped silently") and AC-010
- Parent: FR-49
- Priority: Must
- Verification method: Test
- Acceptance criterion: sample.broken shows e2 dashed to a step marked missing step `var.gone` and the problem named in the left column (exact)
- Verified by: TC-GA-023 (witness of AC-010)
- Status: Verified
- Detail: A step ID used twice is drawn once. The stored text shown for a missing step is `{id, missing: true}`.
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); D-502 (merge of G-V4.VIEW, 2026-11-25): behaviour the owner kept at Verify written down (D-501); behaviour kept from the code written down (Verify V-14, accepted D-501) (item 2).

### REQ-GA-026 – Kinds of step at a glance
- Level: low   Subject: GraphApp
- Group: PI
- Text: The Graph app shall draw data steps as ellipses, processing steps as boxes and loop-controlling steps as hexagons, each with its kind in words.
- Rationale: FR-50 ("without relying on colour alone") and AC-011; prototype round 02 (step-marks.js)
- Parent: FR-50
- Priority: Must
- Verification method: Test
- Acceptance criterion: in sample.code var.in is an ellipse labelled data, step.check a box labelled processing, loop.review a hexagon labelled loop-controlling (exact)
- Verified by: TC-GA-024 (witness of AC-011)
- Status: Verified
- Detail: The label has two lines: the step's ID, then its kind and marks, joined by a middle dot.
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); D-502 (merge of G-V4.VIEW, 2026-11-25): behaviour the owner kept at Verify written down (D-501).

### REQ-GA-027 – A mark only where attention is needed
- Level: low   Subject: GraphApp
- Group: VF
- Text: The Graph app shall put a mark of at most one word on a processing or loop-controlling step that is untrusted, changed since trusted or holds code, and no mark on any other step.
- Rationale: D-426: minimal marks in the picture, trusted steps plain; FR-50, AC-011. The text stays; the known gap of TD-92 (the dashed `--danger` border of an untrusted step looked like a missing step's) is closed by REQ-GA-158, so `Relaxed: TD-92` and the Target are dropped (D-783)
- Parent: FR-50, HR-012
- Priority: Must
- Verification method: Test
- Acceptance criterion: in sample.code the hostile step carries the marks untrusted and code; step.check and loop.review (trusted) carry none (exact)
- Verified by: TC-GA-024 (witness of AC-011), TC-GA-162
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new; Verified with G-V4.VIEW; D-502 (2026-11-25): Relaxed TD-92; G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed: the Relaxed mark dropped, the gap closed by REQ-GA-158 (HR-012, D-600 (2)), for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); at the merge 2026-12-13 TD-92 closed and its Relaxed and Target lines removed (G-V4.EDITPLUS, plan.md "At the merge"); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-028 – A graph of another kind
- Level: low   Subject: GraphApp
- Group: PI
- Text: When a graph is neither a workflow graph nor a context graph, the Graph app shall draw its steps in one neutral shape with their type in words, without trust marks, read-only.
- Rationale: D-425 C/D: context graphs drawn generically, an unknown kind plain; FR-48, FR-50
- Parent: FR-50
- Priority: Must
- Verification method: Test
- Acceptance criterion: a graph of kind `swarm` is drawn with boxes labelled by type, no marks, and its kind named in the status bar (exact)
- Verified by: TC-GA-025
- Status: Approved
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); G-V4.CONTEXT Plan step 4 part 2, 2026-11-29: narrowed to kinds other than workflow and context by A-230 (D-657, Q-2: a context graph is drawn with the look of its categories, REQ-GA-052; TC-GA-025 on `swarm.one` only), Draft for the owner's re-approval.; Approved confirmed in Emacs on 2026-11-29

### REQ-GA-029 – Stored text stays text
- Level: low   Subject: GraphApp
- Group: PI
- Text: The Graph app shall show every ID, name and value of a graph as plain text and never as markup, a link or code it runs.
- Rationale: FR-54, AC-012, THR-011; the page builds its elements with text only
- Parent: FR-54
- Priority: Must
- Verification method: Test
- Acceptance criterion: sample.code's step `<img src=x onerror=alert(1)> step "quoted" & more` appears as that text in the picture, the step list and the left column, no image element exists and no dialog opens (exact)
- Verified by: TC-GA-035 (witness of AC-012)
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-030 – The saved arrangement
- Level: low   Subject: GraphApp
- Group: AS
- Text: When a graph with a saved arrangement is opened, the Graph app shall place its steps where the arrangement puts them.
- Rationale: FR-52 and HR-003
- Parent: FR-52
- Priority: Must
- Verification method: Test
- Acceptance criterion: cp2.multi with var.in saved at 10, -3 opens with var.in at 10, -3 (exact)
- Verified by: TC-GA-026 (witness of AC-014)
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-031 – The same picture every time
- Level: low   Subject: GraphApp
- Group: AS
- Text: When a graph without a saved arrangement is opened, the Graph app shall arrange it with one fixed solver and one fixed seed.
- Rationale: HR-003 (D-436: replaces the "physics off" line of the old test); FR-52
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: opening sample.code twice gives the same place for every step (exact, rounded to whole pixels)
- Verified by: TC-GA-036
- Status: Verified
- Detail: Fixed layout numbers: Barnes-Hut with `avoidOverlap` 0.6, 400 stabilisation iterations, then `fit`.
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); D-502 (merge of G-V4.VIEW, 2026-11-25): behaviour kept from the code written down (Verify V-14, accepted D-501) (item 6).

### REQ-GA-032 – A moved step stays
- Level: low   Subject: GraphApp
- Group: AS
- Text: When the owner drags a step, the Graph app shall keep it where it was dropped while the graph is open.
- Rationale: FR-52; nothing is saved (saving the arrangement is EDIT's page side)
- Parent: FR-52
- Priority: Must
- Verification method: Test
- Acceptance criterion: after dragging step.check by 100 px it stays there and nothing is sent to IF-104 v2 (exact)
- Verified by: TC-GA-037 (witness of AC-014)
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-033 – The layered reset
- Level: low   Subject: GraphApp
- Group: AS
- Text: When the owner asks for the layered arrangement, the Graph app shall place the steps in layers so that every connection points forward.
- Rationale: FR-52 (the reproducible reset) and AC-014
- Parent: FR-52
- Priority: Must
- Verification method: Test
- Acceptance criterion: after the reset every connection of sample.code goes from a lower to a higher layer (exact)
- Verified by: TC-GA-027 (witness of AC-014)
- Status: Verified
- Detail: Layers are 220 px apart. The reset is offered inside the settings popover.
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); D-502 (merge of G-V4.VIEW, 2026-11-25): behaviour kept from the code written down (Verify V-14, accepted D-501) (items 6, 7).

### REQ-GA-034 – Settings in one place
- Level: low   Subject: GraphApp
- Group: AS
- Text: When the owner changes the connection style (rounded or straight) or the automatic arrangement (on or off) in the one settings place, the Graph app shall redraw the picture at once.
- Rationale: FR-53 and AC-015
- Parent: FR-53
- Priority: Must
- Verification method: Test
- Acceptance criterion: switching to straight and arrangement off changes the drawn connections and stops the movement without reloading; moved steps stay (exact)
- Verified by: TC-GA-028, TC-GA-037 (witness of AC-015)
- Status: Verified
- Detail: The view settings sit in the picture's header (D-458). With "arrangement on" the picture settles once, then physics is switched off.
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); D-502 (merge of G-V4.VIEW, 2026-11-25): behaviour the owner kept at Verify written down (D-501); behaviour kept from the code written down (Verify V-14, accepted D-501) (item 5).

### REQ-GA-035 – Settings remembered
- Level: low   Subject: GraphApp
- Group: AS
- Text: The Graph app shall remember the settings on the device for the next visit and work with its defaults when they cannot be kept.
- Rationale: FR-53 and AC-015; defaults rounded connections and arrangement on (prototype)
- Parent: FR-53
- Priority: Must
- Verification method: Test
- Acceptance criterion: after a reload the settings are still straight and off; with the storage blocked the page opens with rounded and on (exact)
- Verified by: TC-GA-028 (witness of AC-015)
- Status: Verified
- Detail: The settings are kept under the key `mia-graph-viewer-settings`; a stored value that is not valid is dropped silently and its default used.
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); D-502 (merge of G-V4.VIEW, 2026-11-25): behaviour kept from the code written down (Verify V-14, accepted D-501) (item 3).

### REQ-GA-036 – Content of the selection
- Level: low   Subject: GraphApp
- Group: LC
- Text: When the owner selects a step or a connection, the Graph app shall show in the left column its known values as labelled read-only fields and its full stored text.
- Rationale: FR-51 and AC-013
- Parent: FR-51
- Priority: Must
- Verification method: Test
- Acceptance criterion: selecting step.check shows its kind and toolbox ID as fields and its stored text; clicking empty space empties the column (exact)
- Verified by: TC-GA-029 (witness of AC-013)
- Status: Verified
- Detail: The drawing interface reports a selection through `onSelect`.
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); D-502 (merge of G-V4.VIEW, 2026-11-25): behaviour the owner kept at Verify written down (D-501).

### REQ-GA-044 – Nothing selected
- Level: low   Subject: GraphApp
- Group: LC
- Text: When the owner selects nothing, the Graph app shall leave the left column empty.
- Rationale: FR-51 ("selecting nothing clears it") and AC-013; split from REQ-GA-036
- Parent: FR-51
- Priority: Must
- Verification method: Test
- Acceptance criterion: after selecting step.check, a click on empty space empties the left column (exact)
- Verified by: TC-GA-029 (witness of AC-013)
- Status: Verified
- Detail: The left column then reads "Nothing selected."
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); D-502 (merge of G-V4.VIEW, 2026-11-25): behaviour kept from the code written down (Verify V-14, accepted D-501) (item 9).

### REQ-GA-037 – Trust and lifecycle in words
- Level: low   Subject: GraphApp
- Group: VF
- Text: When the owner selects a processing or loop-controlling step, the Graph app shall show its trust, lifecycle, reason, changed since trusted and code in the left column, also without trust data.
- Rationale: refines HR-013, TD-93's Target (D-502 (3)): "without trust data" is a step whose data carries no trust of its own; a transform step without a toolbox entry is marked untrusted, and the column says why; a field the step lacks is shown as "none". `Relaxed: TD-93` and the Target are dropped (D-783)
- Parent: FR-50, HR-013
- Priority: Must
- Verification method: Test
- Acceptance criterion: selecting the hostile step of sample.code shows untrusted, no lifecycle, "it is not in the toolbox", not changed, holds code; selecting a transform step whose step data carries no trust shows the same five fields, trust untrusted with its reason (exact)
- Verified by: TC-GA-029, TC-GA-164 (TD-93's target check)
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new; Verified with G-V4.VIEW; D-502 (2026-11-25): Relaxed TD-93; G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed to TD-93's Target (HR-013, D-600 (2)), for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); at the merge 2026-12-13 TD-93 closed and its Relaxed and Target lines removed (G-V4.EDITPLUS, plan.md "At the merge"); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-038 – The history list
- Level: low   Subject: GraphApp
- Group: LC
- Text: When the owner opens the history of a graph, the Graph app shall list its versions newest first with who stored each and when, the current one marked.
- Rationale: FR-55 and AC-016
- Parent: FR-55
- Priority: Must
- Verification method: Test
- Acceptance criterion: cp2.multi lists 4, 3, 2, 1 with ben, anna, ben, anna, version 4 marked current (exact)
- Verified by: TC-GA-030 (witness of AC-016)
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-039 – An earlier version
- Level: low   Subject: GraphApp
- Group: LC
- Text: When the owner chooses an entry of the history, the Graph app shall draw that version read-only and name it with its time in the status bar.
- Rationale: FR-55 and AC-016
- Parent: FR-55
- Priority: Must
- Verification method: Test
- Acceptance criterion: choosing version 2 draws the step naming t2 and the status bar reads version 2 with its time (exact)
- Verified by: TC-GA-030 (witness of AC-016)
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-040 – Previous and next
- Level: low   Subject: GraphApp
- Group: LC
- Text: The Graph app shall let the owner step from the shown version to the next older and the next newer one, and offer no step beyond the oldest or the newest.
- Rationale: FR-55 and AC-016
- Parent: FR-55
- Priority: Must
- Verification method: Test
- Acceptance criterion: from version 2, previous shows 1 and next shows 3; at version 1 previous is not offered (exact)
- Verified by: TC-GA-030 (witness of AC-016)
- Status: Verified
- Detail: Previous and next are offered only after the history is opened.
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); D-502 (merge of G-V4.VIEW, 2026-11-25): behaviour kept from the code written down (Verify V-14, accepted D-501) (item 8).

### REQ-GA-041 – By keyboard
- Level: low   Subject: GraphApp
- Group: QA
- Text: The Graph app shall let the owner pick a graph, move from step to step, select a step and open the settings with the keyboard alone.
- Rationale: NFR-14; a step list beside the picture serves the keyboard (prototype round 02)
- Parent: NFR-14
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox with key presses only the owner opens sample.code, reaches step.check, selects it (its fields appear) and opens the settings (exact)
- Verified by: TC-GA-038
- Status: Verified
- Detail: The arrow keys also move through the graph list.
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge"); D-502 (merge of G-V4.VIEW, 2026-11-25): behaviour kept from the code written down (Verify V-14, accepted D-501) (item 4).

### REQ-GA-042 – Nothing from outside
- Level: low   Subject: GraphApp
- Group: QA
- Text: The Graph app shall request nothing from an address other than its own origin.
- Rationale: NFR-13 and REQ-GA-010; the vendored library and the copied tokens are served by the graph container
- Parent: NFR-13
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox, opening sample.code, selecting steps, opening the history and the settings makes no request to another origin (exact)
- Verified by: TC-GA-039
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new (Track B; basis: prototype round 02 R6, R7, the owner's layout D-425, D-426, D-430, D-431, D-436); verified (G-V4.VIEW verification report, both boxes ticked by the owner 2026-11-24) and moved here from `specs/mia/goals/G-V4.VIEW/requirements.md` at the merge (plan.md, "At the merge").

### REQ-GA-043 – What the page writes
- Level: low   Subject: GraphApp
- Group: RO
- Text: The Graph app shall send a request that changes a graph, a version or an arrangement only when the owner chooses Keep, Restore, "Save arrangement" or Copy, or right after a successful Keep.
- Rationale: refines HR-001, HR-002 and HR-006; EDIT's text forbids any request that changes an arrangement and names only Keep and Restore, which the button (REQ-GA-141), the save after Keep (REQ-GA-143) and the copy (REQ-GA-149) contradict; EDIT's rationale foresaw this change ("the arrangement save is G-V4.EDITPLUS's, which changes this requirement again"); the change decided D-798
- Parent: HR-004 (EDIT), REQ-GA-005, HR-001, HR-002, HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: during a session of opening, dragging, history, Edit, ten changes, Undo, Redo and Discard the page sends only GET requests and `check` requests to IF-104; Keep sends one `PUT` save followed by one `PUT` arrangement; Restore one `POST` restore; "Save arrangement" one `PUT` arrangement; Copy one `POST` copy-step (exact)
- Verified by: TC-GA-039 (changed), TC-GA-057 (changed), TC-GA-159
- Status: Verified
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new; Verified with G-V4.VIEW; G-V4.EDIT Plan step 1b, 2026-11-28, changed (D-626), Verified with G-V4.EDIT; G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed (D-788, D-789, D-790: the arrangement save, the save after Keep and the copy), the change decided D-798, wording for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

## Iteration 4 (goal G-V4.EDIT, the graph editor and the IF-104 v3 backend; moved at the merge 2026-11-29)
Requirements of the subgoal G-V4.EDIT (goal record `specs/mia/goals/G-V4.EDIT/`: plan, test requirements TR-EDIT-001 to 010, page interface note, verification report). Verified 2026-11-29 (both boxes ticked by the owner, the first Verify and the re-verify of T-08 and A-213); Verify findings decided in D-680 to D-685: V-1 and V-2 deferred as TD-120, V-3 closed by A-213 and T-08, V-4 to V-9 decided in D-683 and D-684, V-10 and V-11 written down at the merge (D-685), V-12 records for the owner. The routes are offered through IF-104 v3 (`contracts/`, A-210 with A-226, A-213). The texts are those of the goal file with the approved changes in force (A-210 to A-213, the plan gate); the Status lines stay Approved until the owner sets Verified. Terms (editing session, working copy, kinds answer, profile, field, other fields, editable kind, rule report, entry, side panel, actions row, edit state): see the section "Terms of G-V4.EDIT" in `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/requirements.md`.

## Groups of G-V4.EDIT (N-5)
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 4 | EC | The editor core in the page: edit mode, add, remove, connect (also by dragging), undo and redo, Keep, conflicts, Discard, leaving (HR-003, HR-004) | REQ-GA-056, REQ-GA-057, REQ-GA-058, REQ-GA-059, REQ-GA-060, REQ-GA-061, REQ-GA-062, REQ-GA-063, REQ-GA-064, REQ-GA-065, REQ-GA-066, REQ-GA-067, REQ-GA-068, REQ-GA-069, REQ-GA-043 (changed), REQ-GA-090 |
| 5 | RS | Restore from the history list (D-619) | REQ-GA-070, REQ-GA-071 |
| 6 | FP | Forms from the profile; kinds the editor cannot change (HR-001, OC-5, OC-9) | REQ-GA-072, REQ-GA-073, REQ-GA-074, REQ-GA-075, REQ-GA-076, REQ-GA-077, REQ-GA-078 |
| 7 | LY | Layout B, light and dark, keyboard, the viewer's editor interface (D-616, NFR-14) | REQ-GA-079, REQ-GA-080, REQ-GA-081, REQ-GA-082, REQ-GA-083, REQ-GA-084, REQ-GA-085, REQ-GA-017 (changed) |
| 8 | SC | Only the owner edits; content is text (HR-006, HR-007) | REQ-GA-086, REQ-GA-087 |
| 9 | AC | End to end (HR-008, HR-009) | REQ-GA-088, REQ-GA-089 |

REQ-GA-043 (group EC, changed: the page writes only on Keep and Restore) and REQ-GA-017 (group LY, changed: the edit state in the status bar, A-213) are replaced in place above, in the section of G-V4.VIEW.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP24); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02, round 05 CP21); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-617); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02, round 05 CP24); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

### REQ-GA-090 – One check when editing starts
- Level: low   Subject: GraphApp
- Group: EC
- Text: When an editing session starts, the Graph app shall send the working copy once to route 8 `check`, show "Not checked yet." in the rule report of the side panel until that check answers or when it fails, and show the rule report of its answer.
- Rationale: refines HR-003 and FR-69; D-681 (Verify V-3 of G-V4.EDIT): without a check the empty report said "No rule is broken." for a stored version that already breaks a rule (`sample.broken`) until the first change; with the check the panel shows the stored graph's real report from the start and never claims that no rule is broken before a check answered
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock, Edit on `sample.broken` sends one check and shows `connection_endpoints` with its text and parts and Keep disabled with "Fix the rules above to keep"; until that check answers the side panel does not say "No rule is broken."; Edit on `cp2.multi` sends one check and shows "No rule is broken."; while that check runs, and after it failed, the rule report says "Not checked yet." (hook `[data-rules-unchecked]`) (exact)
- Verified by: TC-GA-074
- Status: Approved
- History: G-V4.EDIT Verify, 2026-11-29, new by amendment A-213 (D-681, V-3), for the owner's review; Approved in batch in Emacs on 2026-11-29; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified; Commit of G-V4.EDIT, 2026-11-29, changed by D-685 (Q-8, Verify V-10): the words "Not checked yet." while the start check runs or after it failed written into text and criterion, Status back to Draft for the owner's approval; approved by the owner on 2026-11-29 (e5409080).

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02, `undo-stack.js`); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-618); VIEW's tests that expect `fixed` (`tests/js/graph-arrangement.test.mjs`, `graph-viewer-arrange.test.mjs`) change with it by amendment; accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02, `change-log.js`); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP22); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; changed at T-04, 2026-11-28 (D-678): a restore is offered only outside an editing session, where there is no side panel, so its refusal is named in the actions row; back to Draft for the owner to approve; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.  REQ-GA-017 re-approved in 6cab4776, REQ-GA-067 in 8ffaf224.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-620); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-621); accepted by group EC (D-626), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-619); accepted by group RS (D-627), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: ASM-18, D-619); accepted by group RS (D-627), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21); accepted by group FP (D-628), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 02); accepted by group FP (D-628), Status for the owner to set; criterion made explicit for `type` after the group review (D-662, Step 3), comes back for the owner's look; Approved confirmed in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified; D-684 (merge of G-V4.EDIT, 2026-11-29): Relaxed TD-120; Commit of G-V4.CONTEXT, 2026-11-30: `Relaxed: TD-120` and its Target removed, TD-120 done (its target built in G-V4.CONTEXT, D-656; TC-IF-104-35, TC-API-070, TC-GA-043 green after the update with `goal/v4`).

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21); accepted by group FP (D-628), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21); accepted by group FP (D-628), Status for the owner to set; criterion corrected to the toolbox of TC-API-074 (D-671, step 4), back for the owner's look; Approved confirmed in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21); accepted by group FP (D-628), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP21, finding 2); accepted by group FP (D-628), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP22); accepted by group FP (D-628), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified; Commit of G-V4.EDIT, 2026-11-29, text changed by D-686 (Verify V-7): "without Edit or Restore" becomes "with Edit disabled and no Restore", as its criterion, TC-GA-065 and the page say; Status back to Draft for the owner's approval; approved by the owner on 2026-11-29 (e5409080).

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP24 layout B, D-616); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: ASM-19, D-616); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP24); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (F14, D-616); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (finding 20); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (D-616); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: REQ-GA-041, D-617); accepted by group LY (D-629), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: HR-006, HR-009); accepted by group SC (D-660), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: HR-007, VIEW golden 3); accepted by group SC (D-660), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: HR-008); accepted by group AC (D-661), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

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
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: HR-008); accepted by group AC (D-661), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

## Iteration 4 (goal G-V4.CONTEXT, context graphs in the graph app; moved at the merge 2026-11-30)
Requirements of the subgoal G-V4.CONTEXT (goal record `specs/mia/goals/G-V4.CONTEXT/`: plan, test requirements TR-CONTEXT-001 to 010, verification report). Verified 2026-11-30 (all boxes ticked by the owner, the first Verify and the re-verify after A-231); Verify findings decided in D-860 to D-864: V-1 closed by A-231, V-2, V-5, V-6 accepted (D-861 to D-863), V-9 accepted as a deviation (D-864), V-3 and V-7 done at the merge, V-4 and V-8 records for the owner. The header, the field language and the eight rules of the context kind are offered through IF-301 v6 (`contracts/IF-301-graph-tables.md`, A-225, A-228); the context profile and the header in the body through IF-104 v3 (A-226 in A-210, A-230). The texts are those of the goal file with the approved changes in force (A-225, A-227 to A-231, the plan gate); the Status lines stay Approved until the owner sets Verified. Terms (context graph, header, category, relation, budget, field list, source note, working copy, rule report): see the section "Terms of G-V4.CONTEXT" in `specs/mia/nodes/N-3-database/nodes/N-3.2-workflows-and-context-graphs/requirements.md`. REQ-GA-028 (VIEW) was narrowed in place by A-230 (D-657, approved 2026-11-29).

## Groups of G-V4.CONTEXT (N-5)
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 4 | ED | Editing a context graph: the context profile, the header in the body, types, source notes, relations, the header editor and the copy (HR-004, HR-005) | REQ-GA-046, REQ-GA-047, REQ-GA-048, REQ-GA-049, REQ-GA-050, REQ-GA-051 |
| 5 | LK | The look per category in the picture (D-639 F9) | REQ-GA-052, REQ-GA-053 |
| 6 | SC | Content is text (HR-006) | REQ-GA-054 |
| 7 | AC | End to end (HR-007) | REQ-GA-055 |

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
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP28, `profileFor`); Approved in batch in Emacs on 2026-11-28; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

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
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP28); Approved in batch in Emacs on 2026-11-28; Plan step 4 part 2, 2026-11-29: criterion changed by A-230 (D-657, Q-1: EDIT's form does not apply an empty required value, REQ-GA-074; D-659, Q-4: multi-line), Draft for the owner's re-approval; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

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
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP28, `relationsBetween`); Approved in batch in Emacs on 2026-11-28; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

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
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP29, `setHeader`); Approved in batch in Emacs on 2026-11-28; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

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
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP29); Approved in batch in Emacs on 2026-11-28; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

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
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP29, `copyDefinitions`); Approved in batch in Emacs on 2026-11-28; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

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
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, finding 9); Approved in batch in Emacs on 2026-11-28; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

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
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, finding 9); Approved in batch in Emacs on 2026-11-28; Plan step 4 part 2, 2026-11-29: text and criterion changed by A-230 (D-658, Q-3, not the recommended option: a workflow legend is added; the product page had none, unlike the prototype), Draft for the owner's re-approval; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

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
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-28; Plan step 4 part 2, 2026-11-29: criterion changed by A-230 (D-659, Q-4, not the recommended option: the text fields of a context graph's form are multi-line), Draft for the owner's re-approval; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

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
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP28 browser walk); Approved in batch in Emacs on 2026-11-28; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

## Iteration 4 (goal G-V4.EDITPLUS, arrangement save, copy of a step, live store, viewer defects; moved at the merge 2026-12-13)
Requirements of the subgoal G-V4.EDITPLUS (goal record `specs/mia/goals/G-V4.EDITPLUS/`: plan, test requirements TR-EDITPLUS-001 to 013, verification report). New items: REQ-GA-140, REQ-GA-141, REQ-GA-142, REQ-GA-143, REQ-GA-144, REQ-GA-145, REQ-GA-146, REQ-GA-147, REQ-GA-148, REQ-GA-149, REQ-GA-150, REQ-GA-151, REQ-GA-152, REQ-GA-153, REQ-GA-154, REQ-GA-155, REQ-GA-156, REQ-GA-159, REQ-GA-157, REQ-GA-158. The changed items of other goals are changed in place above and below, each with its History line. Statuses as in the goal file; Verified is for the owner to set.

### REQ-GA-140 – The Save arrangement button
- Level: low   Subject: GraphApp
- Group: AR
- Text: While the account is the owner and the current version of a graph is shown, the Graph app shall offer a "Save arrangement" button in the actions row.
- Rationale: refines HR-001 (D-788, round 05 CP25); also for a kind the editor cannot change (D-611 (3): route 11 stays open for it) and also during an editing session (HR-002 lists when no save is offered, an editing session is not among them; route 11 ignores the places of steps not kept yet). Another account gets no button (route 11 is the owner's; REQ-GA-086). The cases without a button are REQ-GA-144, 145 and 153
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the IF-104 v3 JS mock as `owner`: the button is offered on `cp2.multi` version 4, on `cp2.multi` version 4 after Edit, and on `demo.one`; as `guest` on `cp2.multi` version 4 there is no such button (exact)
- Verified by: TC-GA-140
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-001, D-788, D-611 (3)); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified confirmed in Emacs on 2026-12-13

### REQ-GA-141 – All drawn places in one request
- Level: low   Subject: GraphApp
- Group: AR
- Text: When the owner presses "Save arrangement", the Graph app shall send the places of all drawn steps of the shown graph in one route 11 request.
- Rationale: refines HR-001: all drawn steps, also those the solver placed, so the picture reopens as it was left (FR-74, AC-3); one record per graph, the last save counts (two owner sessions, FR-74); not a version and not an entry of the record of changes (route 11, REQ-API-044)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock, `cp2.multi` version 4 with `var.in` dragged to (120, −40): pressing the button sends exactly one `PUT /api/v2/graphs/cp2.multi/arrangement` whose `positions` has the keys `var.in`, `step.write`, `var.out`, `var.in` at (120, −40) and the other two at their drawn places (±1 px); route 5 lists the same versions before and after (exact)
- Verified by: TC-GA-141, TC-GA-165
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-001, AC-3, round 02 R6 `arrangement.js`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified confirmed in Emacs on 2026-12-13

### REQ-GA-142 – The save is said
- Level: low   Subject: GraphApp
- Group: AR
- Text: When route 11 answers a save the owner started with "Save arrangement", the Graph app shall say in one line of the status band that the arrangement is saved, with the number of places kept.
- Rationale: refines HR-001; a drop alone saves nothing (D-788, REQ-GA-032), so the owner needs to see that the button took effect; the number is route 11's `saved`. A refusal or a failure of route 11 is said by REQ-GA-045 (changed) and REQ-GA-155
- Parent: HR-001
- Priority: Should
- Verification method: Test
- Acceptance criterion: the mock answering `{"version": 1, "saved": 3}`: the band reads "Arrangement saved: 3 places." (exact)
- Verified by: TC-GA-142
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-001, D-788); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); 2026-11-29 text narrowed to the button by D-905 (Q-3 of Plan step 4: the arrangement save that follows a Keep says nothing, the Keep's band line stays, TC-GA-158), for the owner; approved by the owner on 2026-11-29 (D-904, D-905; A-270 note signed).; moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified confirmed in Emacs on 2026-12-13

### REQ-GA-143 – Keep saves the places once
- Level: low   Subject: GraphApp
- Group: AR
- Text: When a Keep succeeds, the Graph app shall send the places of all drawn steps of the kept version in one route 11 request.
- Rationale: refines HR-002, first part (D-789): route 11 ignores the places of steps not kept yet, so the steps added in an editing session get theirs right after the Keep, together with all other drawn places; apart from this one save the arrangement is saved only by the button (D-788). It is sent after route 9 has answered with the new version, so every kept step is known to route 11
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock, Edit on `cp2.multi` version 4, a step `step.new` added and placed at (300, 80), Keep: after route 9 answers version 5, exactly one route 11 request follows, whose `positions` holds `step.new` at (300, 80) (±1 px) and the three other steps; a Keep the mock refuses (409 `conflict`) sends no route 11 request (exact)
- Verified by: TC-GA-143, TC-GA-165
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-002, D-789; HR-002's two "shall"s split into REQ-GA-143 to 145 and 153); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); criterion's refusal word corrected from `version_conflict` to IF-104's `conflict` (D-806), the approval stands; moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-144 – No save on an earlier version
- Level: low   Subject: GraphApp
- Group: AR
- Text: While an earlier version of a graph is shown, the Graph app shall offer no "Save arrangement" button.
- Rationale: refines HR-002, second part: an earlier version may lack steps of the current one, so its places would overwrite the current arrangement with fewer steps
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: as `owner` on `cp2.multi` version 2 of 4 there is no such button; back on version 4 it is offered again (exact)
- Verified by: TC-GA-144
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-002); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-145 – No save during a playback or comparison
- Level: low   Subject: GraphApp
- Group: AR
- Text: While a playback or a comparison of REPLAY's replay part runs, the Graph app shall offer no "Save arrangement" button.
- Rationale: refines HR-002, second part; REPLAY keeps places during a playback and saves nothing (D-696). REPLAY is not merged into `goal/v4` yet: the check is written against REPLAY's replay part by whichever of the two lines merges second (D-693) and skips with a message until then
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: with REPLAY's replay part present, as `owner` on `cp2.multi`: during a playback of versions 4 to 5 and during a comparison of versions 3 and 5 there is no such button; after leaving them it is offered again (exact)
- Verified by: TC-GA-145
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-002, D-696, D-693); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13)

### REQ-GA-146 – When the copy form is offered
- Level: low   Subject: GraphApp
- Group: CP
- Text: While the account is the owner, no editing session runs and a step of a stored version is selected, the Graph app shall offer the copy form for that step in the left column.
- Rationale: refines HR-006 (D-790): a copy writes another graph from a stored version (route 14 `version`), so it is offered on the shown stored version, current or earlier, and not inside an editing session (its working copy is not stored). Not offered while the live store does not answer (REQ-GA-153)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock as `owner`, `step.write` of `cp2.multi` selected: the form is offered on version 4 and on version 2; after Edit it is not offered; as `guest` it is not offered (exact)
- Verified by: TC-GA-146
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-006, D-790, R8 `copy-panel.js`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-147 – Only graphs a copy can go to
- Level: low   Subject: GraphApp
- Group: CP
- Text: The Graph app shall list as targets in the copy form only the other graphs of the source graph's kind whose kind route 12 answers as editable.
- Rationale: refines HR-006 (round 03 and 05, CP23); the kinds from route 3's list, editability from route 12 `kinds`; the backend still refuses on its own (REQ-API-098, 099), the page is not a trust boundary (D-611). Before CONTEXT's merge the context kind is not editable, so a context graph has no targets; the checks use `demo.one` where a kind the editor cannot change is needed (D-785)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the golden store of IF-104 v3 with `demo.one` added: for `step.write` of `cp2.multi` the targets are exactly the other workflow graphs (`plan.b` among them, `cp2.multi` not); `ctx.one` and `demo.one` are not listed; for a step of `demo.one` the form lists no target (exact)
- Verified by: TC-GA-147
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-006, `copyTargets` of R8); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-148 – The step's ID as the proposed name
- Level: low   Subject: GraphApp
- Group: CP
- Text: When the copy form opens for a step, the Graph app shall propose the step's ID as the name of the copy.
- Rationale: refines HR-006; route 14's default name is the step's ID too; the owner may change it before copying (a name taken in the target is refused, REQ-GA-151)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: the form for `step.write` shows `step.write` in the name field; the owner can replace it (exact)
- Verified by: TC-GA-148
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-006); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-149 – One copy request
- Level: low   Subject: GraphApp
- Group: CP
- Text: When the owner confirms the copy form, the Graph app shall send one route 14 request with the step, the chosen target graph, the name and the shown version.
- Rationale: refines HR-006 and FR-94; route 14 body `{"step", "target", "name", "version"}`; nothing is sent before the owner confirms and the button stays inactive until a target graph is chosen (R8)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock, `step.write` of `cp2.multi` version 4, target `plan.b`, name `step.write`: exactly one `POST /api/v2/graphs/cp2.multi/copy-step` with body `{"step": "step.write", "target": "plan.b", "name": "step.write", "version": 4}`; with no target chosen the button is inactive and nothing is sent (exact)
- Verified by: TC-GA-149, TC-GA-166
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-006, IF-104 v3 route 14); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-150 – A copy made is said
- Level: low   Subject: GraphApp
- Group: CP
- Text: When route 14 answers a copy, the Graph app shall name in one status-band line the step, the target graph, the copy's name and the target's new version.
- Rationale: refines HR-006 and FR-94; the source graph stays shown, the owner stays where the copy was started (D-799; not chosen: open the target graph); words as round 03 `copyMessage`
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: the mock answering `{"graph": "plan.b", "step": "step.write", "version": 3, "changed": true}`: the band reads "Copied "step.write" into plan.b as "step.write": plan.b is now version 3."; the picture still shows `cp2.multi` version 4 (exact)
- Verified by: TC-GA-150, TC-GA-166
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-006, R8 `copyMessage`); the owner's answer D-799 (stay on the source graph), as drafted; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-151 – A refused copy is named in words
- Level: low   Subject: GraphApp
- Group: CP
- Text: If route 14 refuses a copy, then the Graph app shall name the refusal in words in the copy form and keep the form's choices.
- Rationale: refines HR-004 (page side) and HR-010: `name_taken` names the name, `kinds_differ` both kinds, `same_graph`, `not_editable` with its reason, `unknown_kind`, `not_found`, `invalid`, `rules_broken` with the rules and parts, `refused` with the rule and detail; the words as round 03 `copyMessage`; 503 `store_unreachable` is REQ-GA-155, other failures REQ-GA-045 (changed)
- Parent: HR-004, HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: the mock refusing with 409 `name_taken` (`name: "step.write"`), 422 `same_graph`, 422 `kinds_differ` (`from_kind: "workflow"`, `to_kind: "context"`) and 422 `not_editable` (with its reason): each time the form shows one sentence naming the refusal (the name; both kinds; the reason), the chosen target and the typed name stay, and no version is shown as written (exact)
- Verified by: TC-GA-151, TC-GA-166
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-004, HR-010, IF-104 v3 errors of route 14); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-152 – Copy form, notices and band as text
- Level: low   Subject: GraphApp
- Group: CP
- Text: The Graph app shall put every graph ID, step name, reason and refusal into the copy form, the read-only notice and the status band as text, never as markup.
- Rationale: refines HR-014; a step's ID and a refusal's `detail` may come from an imported graph (TLS 3.5 of EDIT, REQ-GA-029, 087); `textContent` and input values only
- Parent: HR-014
- Priority: Must
- Verification method: Test
- Acceptance criterion: copying the step `<img src=x onerror=alert(1)> step "quoted" & more` of `sample.code` into a graph that already has it: the form, the target list and the refusal show the ID exactly as stored; no `img` element is created and no dialog opens (exact)
- Verified by: TC-GA-152
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-014, VIEW golden 3); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-153 – No change offered while the live store does not answer
- Level: low   Subject: GraphApp
- Group: RO
- Text: While route 2 answers `live_reachable: false`, the Graph app shall offer no Edit, Restore, "Save arrangement" or copy form.
- Rationale: refines HR-009 and HR-002 (no arrangement save while the live store cannot be reached); read-only from `store.live_reachable` and `me.owner`, no new field (D-471 (3)); the graph can still be looked at (FR-95's outcome). Without a copy `live_reachable` equals `reachable` (IF-104 v2 "Live and copy"), so the same holds when the one store is down
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock as `owner`, route 2 answering `{"shown": "copy", "reachable": true, "live_reachable": false, ...}`: `cp2.multi` version 4 is drawn, and the page has no Edit, Restore, "Save arrangement" or copy form; with `live_reachable: true` all four are offered (exact)
- Verified by: TC-GA-153, TC-GA-167
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-009, HR-002, D-471 (3); FB-2 of the prototype as its scenario); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-154 – The reason in the status band
- Level: low   Subject: GraphApp
- Group: RO
- Text: While route 2 answers `live_reachable: false`, the Graph app shall say in one line of the status band that changing is not possible now because the live store does not answer.
- Rationale: refines HR-009 ("the editor says that changing is not possible now and why", FR-95); the words: "Changing is not possible now: the live store does not answer. What you see is MIA's copy."
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: in the state of REQ-GA-153's mock the band holds exactly that sentence once, followed by a "Try again" button (REQ-GA-156, D-795); with `live_reachable: true` both are gone (exact)
- Verified by: TC-GA-154, TC-GA-167
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-009); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-155 – A write refused for the store keeps the working copy
- Level: low   Subject: GraphApp
- Group: RO
- Text: If a write route answers 503 `store_unreachable`, then the Graph app shall keep the working copy and the drawn places, and become read-only with the reason of REQ-GA-154.
- Rationale: refines HR-009 (D-791): no unkept work is lost; the Keep and the arrangement save are not offered while read-only (REQ-GA-153); the band says it as REQ-GA-154
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock, Edit on `cp2.multi` version 4, two changes, Keep answered 503 `store_unreachable`: the working copy deep-equals the one before the Keep, the drawn places are unchanged, the edit state says `read-only`, the band holds the sentence of REQ-GA-154, and no further write request is sent (exact)
- Verified by: TC-GA-155
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-009, D-791); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-156 – "Try again" asks the store once
- Level: low   Subject: GraphApp
- Group: RO
- Text: When the owner presses "Try again" in the read-only notice, the Graph app shall ask route 2 once and leave the read-only state if it answers `live_reachable: true`.
- Rationale: refines HR-009 (D-791: "Keep is offered again once the store answers"); the owner chose a button over polling route 2 (D-795): the page asks the store only when the owner asks, nothing runs in the background. Leaving the read-only state offers again what REQ-GA-153 withholds, and Keep for the working copy REQ-GA-155 kept. A still unreachable store is REQ-GA-159
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock with a fake clock, in the state after REQ-GA-155: no route 2 request is sent during 60 s without a press; one press sends exactly one route 2 request; when it answers `live_reachable: true`, Keep is offered, the edit state says `editing`, the notice is gone, and a Keep sends the working copy of before (exact)
- Verified by: TC-GA-156, TC-GA-167
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-009, D-791); rewritten after the owner's answer D-795 (a "Try again" button, not route 2 every 10 s); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-159 – The store still does not answer
- Level: low   Subject: GraphApp
- Group: RO
- Text: If route 2 still answers `live_reachable: false` after "Try again", then the Graph app shall add to the read-only notice that the live store still does not answer, with the time of the try.
- Rationale: refines HR-009 (D-795): the owner sees that the press took effect; the page stays read-only; the words: "Tried again at hh:mm:ss: the live store still does not answer."; the working copy stays (REQ-GA-155), the button stays for another try; a route 2 that fails itself is said by REQ-GA-045 (changed)
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: in the state after REQ-GA-155, route 2 answering `live_reachable: false` to a press at 12:00:05: the notice reads the sentence of REQ-GA-154 and "Tried again at 12:00:05: the live store still does not answer.", the "Try again" button is still offered, no Keep is offered, and the working copy deep-equals the one before (exact)
- Verified by: TC-GA-157
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new by the owner's answer D-795; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-157 – A copy that lags is said
- Level: low   Subject: GraphApp
- Group: RO
- Text: When a write route answers `copy: "behind"`, the Graph app shall say in one status-band line that the change is kept in the live store and reaches MIA's copy later.
- Rationale: refines HR-008 (page side) and OC-3; "later" is the next sync (the words: "Kept in the live store as version n; MIA's copy gets it at the next sync."); the page reads the copy, so until the next sync it shows the copy's version; the answer key of D-794 (REQ-API-103)
- Parent: HR-008
- Priority: Should
- Verification method: Test
- Acceptance criterion: the mock answering a Keep with `{"version": 5, "changed": true, "logged": true, "entries": 2, "copy": "behind"}`: the band reads "Kept in the live store as version 5; MIA's copy gets it at the next sync." (exact)
- Verified by: TC-GA-158
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-008, D-787); the answer key by D-794; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13

### REQ-GA-158 – Untrusted and missing steps differ by their border
- Level: low   Subject: GraphApp
- Group: VF
- Text: The Graph app shall draw an untrusted step with a solid border in the token `--danger` and a missing step with a dashed border in the token `--text-muted`.
- Rationale: refines HR-012, TD-92's Target (D-502 (3)): today both are dashed in `--danger` (`drawing.js`); the two then differ in border style and colour without reading their words, in light and dark (tokens only, REQ-GA-015, 016). The look is proposed here from the page's tokens and decided D-796; the owner sees it in the real page in Firefox on `sample.broken` and `sample.code` at the viewer-fixes task and may change it then by amendment (D-793, D-797)
- Parent: HR-012
- Priority: Must
- Verification method: Test
- Acceptance criterion: the drawing options of the hostile step of `sample.code` have `borderDashes: false` and the border colour of `--danger`, width 2; those of the missing step `var.gone` of `sample.broken` have dashes and the colour of `--text-muted`; the hexagon renderer strokes an untrusted loop-controlling step solid in `--danger` (exact)
- Verified by: TC-GA-162, TC-GA-163 (TD-92's target checks; the owner's close look of D-797 at the viewer-fixes task)
- Status: Verified
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-012, TD-92's Target, D-793); the owner's answers D-796 (the look as drafted) and D-797 (seen in the real page at the viewer-fixes task, a change then by amendment; no throw-away page); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); moved here from `specs/mia/goals/G-V4.EDITPLUS/requirements.md` at the merge (2026-12-13); Verified by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-13
