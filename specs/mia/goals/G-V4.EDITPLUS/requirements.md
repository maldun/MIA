# Requirements: G-V4.EDITPLUS (low level, new and changed items)

**Top-level spec:** `../G-V4.EDIT/top-level-spec.md` (FR-74, FR-94, FR-95; approved 2026-11-20, D-389) and the Targets of TD-91 to TD-94 (`../../deferred.md`)   **High-level spec:** `high-level-spec.md` (HR-001 to HR-018, each Approved by the owner in Emacs on 2026-11-29, `8c9151e0`; the owner's box ticked, `36fe2359`)   **Status:** Approved (Plan step 1b, 2026-11-29, written by the agent for the owner's batched review; the step-1b questionnaire answered, D-794 to D-801); the Status lines are the owner's to set

<!-- The requirements this subgoal adds, and the proposed changes of seven requirements in force of other goals (VIEW's REQ-GA-021, 027, 037,
     045; EDIT's changes of REQ-GA-017 and 043; TRANSFER's REQ-API-066).
     Basis: IF-104 v3 (A-210, A-213; route 14 `copy-step`, routes 1, 2, 9 to 11), IF-302 `arrangements`, TRANSFER's live store and copy
     (`move_graph`, REQ-SLY-030, 031; REQ-API-060 to 066), the living MVP (D-750 to D-755), prototype rounds 02, 03 and 05 (reuse map R2, R5,
     R6, R8: `arrangement.js`, `copy-panel.js`), decisions D-780 to D-793, D-363 (2), D-371, D-425 B, D-471 (3), D-544, D-600 (2), D-611 (3),
     D-618, D-656, D-673, D-693, D-696.
     Where they go at the merge: groups AR, CP, RO and VF into N-5 (`specs/mia/nodes/N-5-graph-app/requirements.md`), groups BE and LS into
     N-2.1 (`specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/requirements.md`, offered through IF-104 v3), REQ-OPR-013 into N-4.2
     (`specs/mia/nodes/N-4-evaluation-operation/nodes/N-4.2-operation/requirements.md`). The changed items are changed in place there.
     The changed items carry `Status: Draft (proposed change; in force until it is approved: <the approved text>)`; the generated model block
     of `specs/mia/architecture.sysml` keeps their approved text until the owner approves the change and the block is generated again (step 2).
     Requirements in force that stay as they are: REQ-API-044, 050 (route 11 and the store down, VIEW's; used unchanged); REQ-API-060 to 065
     (TRANSFER's copy, the store answer); REQ-GA-023 (the store does not answer, kept); REQ-GA-025 (a missing step drawn dashed and named);
     REQ-GA-030 (a saved arrangement is used); REQ-GA-032 (a dropped step stays, nothing sent: a drop alone saves nothing, D-788); REQ-GA-064
     (a placed step can be moved again, D-618); REQ-GA-086 (no editing control for another account: route 1 `me.owner`, D-471 (3)). -->

## Terms
| Term | Meaning |
|---|---|
| arrangement | the one record of a graph's step places of IF-302 `arrangements` (route 6 reads it, route 11 writes it): the same for every account, not a version, not in the record of changes (D-363 (2), D-371) |
| drawn step | a step the picture shows for the shown version, with its place on the canvas, including a step placed by the solver and a step added in an editing session |
| Save arrangement | the owner's control in the actions row that sends the places of all drawn steps through route 11 (D-788) |
| live store | the store MIA's writes go to; with no copy set, the one store the backend reads (TRANSFER's Terms, D-460) |
| copy | the store set by the configuration key `copy` that MIA reads while it runs (REQ-API-060); filled by the sync and by the move of a written graph (D-787) |
| move into the copy | `move_graph` of N-3.1 for one graph from the live store into the copy: its versions, members, record of changes and arrangement the copy lacks (REQ-SLY-030, 031) |
| copy form | the form in the left column by which the owner copies a selected step into another graph (round 03 `copy-panel.js`, R8) |
| target graph | the graph a step is copied into (route 14 `target`) |
| source graph | the graph a copied step comes from (route 14 `<id>`) |
| write route | a route of IF-104 v3 that stores something: 9 `save`, 10 `restore`, 11 `save_arrangement`, 14 `copy_step` |
| read-only reason | the words that say why the page offers no change (the live store does not answer) |
| edit state | the status bar's word for what the owner can do with the version shown: `editing`, `editable` or `read-only` (EDIT's Terms, REQ-GA-017 as changed by A-213) |
| status band | the one-line message area under the actions row (VIEW) |
| living MVP | the current-state deployment `mia-live` of G-V4 (D-750 to D-755) on its own data volume, a copy of the release's data folder |

## Groups
| Order | Group | What it covers | Review | Requirements |
|---|---|---|---|---|
| 1 | AR | The arrangement saved: the owner's "Save arrangement" button, all drawn places, said in the band; one save after each successful Keep; no save offered on an earlier version or during a playback or comparison (HR-001, HR-002, OC-1; D-788, D-789, D-696) | discuss – a control and a message the owner uses; when places are lost (an unsaved move) | REQ-GA-140, REQ-GA-141, REQ-GA-142, REQ-GA-143, REQ-GA-144, REQ-GA-145 |
| 2 | CP | The copy form: offered to the owner outside an editing session on a selected step of the shown stored version, the targets of the same editable kind, the step's ID as the name, one request, the result and each refusal named, everything as text (HR-004, HR-006, HR-010, HR-014, OC-2; D-790) | discuss – a new form the owner works with | REQ-GA-146, REQ-GA-147, REQ-GA-148, REQ-GA-149, REQ-GA-150, REQ-GA-151, REQ-GA-152 |
| 3 | BE | Route 14 `copy-step` in the backend: a deep copy as a new version of the target, one `add_step` entry, the kind guard first, the refusals of IF-104 v3, the rules and the record check as route 9, golden 11 and 12 corrected (HR-003 to HR-005, OC-2) | accept – the route as the interface already states it, agreed by every consumer (D-612); golden 11, 12 fixed by joint amendment (D-673) | REQ-API-096, REQ-API-097, REQ-API-098, REQ-API-099, REQ-API-100, REQ-API-101 |
| 4 | LS | Writes to the live store: every write route to the live store (TRANSFER's requirement changed), the move of the written graph into the copy before the answer (D-787), a move that does not run said in the answer, writes refused while the live store does not answer, the living MVP's own store (HR-007, HR-008, OC-3; D-781) | discuss – changes a Verified requirement of TRANSFER; the answer key `copy` (D-794) | REQ-API-066 (changed), REQ-API-102, REQ-API-103, REQ-API-104, REQ-OPR-013 |
| 5 | RO | Read-only in the page and what the page writes: no change offered while the live store does not answer, the reason in the band, a refused write keeps the working copy, a "Try again" button that asks the store once (D-795), a copy that lags said, the edit state, the page's writes (HR-009, HR-002, OC-3; D-791; two of EDIT's changed items changed again) | discuss – what the owner sees when MIA cannot store; the "Try again" button (D-795, not the recommended option) | REQ-GA-153, REQ-GA-154, REQ-GA-155, REQ-GA-156, REQ-GA-157, REQ-GA-159, REQ-GA-017 (changed), REQ-GA-043 (changed) |
| 6 | VF | The four viewer fixes to the Targets of TD-91 to TD-94: one band line for any other failure, only the graph chosen last drawn, untrusted and missing steps told apart by their border, trust fields of every processing step (HR-010 to HR-013, OC-4; D-600 (2), D-793) | discuss – the look of an untrusted and a missing step as D-796, seen by the owner in the real page at the viewer-fixes task (D-797); the rest accept | REQ-GA-045 (changed), REQ-GA-021 (changed), REQ-GA-027 (changed), REQ-GA-037 (changed), REQ-GA-158 |

## Group AR – the arrangement saved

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-001, D-788, D-611 (3)); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-001, AC-3, round 02 R6 `arrangement.js`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved (proposed change; in force until it is approved: "When route 11 answers a save of the arrangement, the Graph app shall say in one line of the status band that the arrangement is saved, with the number of places kept.")
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-001, D-788); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); 2026-11-29 text narrowed to the button by D-905 (Q-3 of Plan step 4: the arrangement save that follows a Keep says nothing, the Keep's band line stays, TC-GA-158), for the owner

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-002, D-789; HR-002's two "shall"s split into REQ-GA-143 to 145 and 153); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); criterion's refusal word corrected from `version_conflict` to IF-104's `conflict` (D-806), the approval stands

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-002); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-002, D-696, D-693); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group CP – the copy form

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-006, D-790, R8 `copy-panel.js`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-006, `copyTargets` of R8); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-006); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-006, IF-104 v3 route 14); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-006, R8 `copyMessage`); the owner's answer D-799 (stay on the source graph), as drafted; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-004, HR-010, IF-104 v3 errors of route 14); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-014, VIEW golden 3); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group BE – route 14 `copy-step` in the backend

### REQ-API-096 – A step copied as a new version of the target
- Level: low   Subject: WebApplication
- Group: BE
- Text: When the owner copies a step into another graph of the same, editable kind, the API and accounts shall store a deep copy of the step without connections as a new version of the target.
- Rationale: refines HR-003 and FR-94 ("its own history from that moment"): the copy is stored under route 14's `name` (default the step's ID); a later change of either step leaves the other as it was; the version of the source read is route 14's `version` (default the current one); the new version is authored by the account; the source graph gets no version (IF-104 v3 route 14, A-210; R5 adapt)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 11 of IF-104 v3 as corrected (REQ-API-101), on the files and the PostgreSQL backend: `plan.b` gets one new version with `step.write` whose `data` equals the source's (as `content` compares) and no connection at it; the answer is `{"graph": "plan.b", "step": "step.write", "version": <new>, "changed": true}`; `cp2.multi` keeps its versions; a later save of `cp2.multi` that changes `step.write` leaves `plan.b`'s step unchanged (exact)
- Verified by: TC-IF-104-33, TC-API-096
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-003, A-210 route 14); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-API-097 – One add_step entry in the target's record
- Level: low   Subject: WebApplication
- Group: BE
- Text: When the API and accounts store a copied step, they shall write one record of kind `editor` with one `add_step` entry for the new version of the target.
- Rationale: refines HR-003; every kept version explained (NFR-20, REPLAY plays it back); the entry's `target` is the copy's name, `before` null, `after` the step as stored, `reason` null
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: after golden 11, route 7 of `plan.b` has for the new version `kind: "editor"`, `from_version` the version before, and `entries` of length 1 with `op: "add_step"`, `target: "step.write"`; the record of `cp2.multi` is unchanged (exact)
- Verified by: TC-IF-104-33, TC-API-097
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-003, IF-302 `graph_changes`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-API-098 – Two kinds refused first
- Level: low   Subject: WebApplication
- Group: BE
- Text: If the two graphs of a copy have different kinds, then the API and accounts shall answer 422 `kinds_differ` with both kinds before any other check of the body.
- Rationale: refines HR-004 and FR-94 ("refused naming both kinds and nothing is written"): no version is written (REQ-API-099's rule holds for this row too); IF-104 v3 "Kinds the editor cannot change": after session, `Origin` and owner, the kinds of both graphs come first
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 12 as corrected: copying `step.write` of `cp2.multi` into `ctx.one` gives 422 `kinds_differ` with `from_kind: "workflow"`, `to_kind: "context"`, also with an empty `name`; no store holds a new version (exact)
- Verified by: TC-IF-104-34, TC-API-098
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-004, IF-104 v3 errors); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-API-099 – The other refusals of a copy
- Level: low   Subject: WebApplication
- Group: BE
- Text: If a copy meets a condition of IF-104 v3's error rows for route 14, then the API and accounts shall answer that row's signal and write no version.
- Rationale: refines HR-004; the rows: `unknown_kind` and `not_editable` of either graph, `invalid` (`step and target`, `name`), `same_graph`, `name_taken` with the name, `not_found` with `"detail": "step"`, `store_unreachable`; and the session, `Origin` and owner refusals of v2 (401, 403)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 12 as corrected (`name_taken` on a second copy into `plan.b`, `same_graph` into `cp2.multi`) and one call per further row (`not_editable` into `demo.one`, `unknown_kind` into a `plan` graph, `invalid` with a name holding a slash, `not_found` for step `nope`, 403 as `guest`): each the row's status and `error`, and 0 versions written (exact)
- Verified by: TC-IF-104-34, TC-API-099
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-004, IF-104 v3 errors of route 14); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-API-100 – The rules and the record check as on route 9
- Level: low   Subject: WebApplication
- Group: BE
- Text: If the target graph with the copied step breaks a rule of its kind or the record check refuses it, then the API and accounts shall answer as route 9 does and write no version.
- Rationale: refines HR-003 and HR-004: `422 rules_broken` with `rules`, or `422 refused` with `rule` and `detail`; the record check of route 8 is CONTEXT's (D-656, TD-120); EDITPLUS's check uses a workflow rule and does not depend on CONTEXT (D-785)
- Parent: HR-003, HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: copying a step whose `data` breaks the workflow kind's rules in `plan.b` (a transform step whose type schema refuses its data) gives the answer route 9 gives for `plan.b` with that step added, and `plan.b` keeps its versions (exact)
- Verified by: TC-API-100
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-003, HR-004, D-656, D-785); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-API-101 – Golden 11 and 12 copy an existing step
- Level: low   Subject: WebApplication
- Group: BE
- Text: The API and accounts shall pass IF-104 v3's golden examples 11 and 12 as corrected by a joint amendment to copy the step `step.write` of `cp2.multi`.
- Rationale: refines HR-005 (D-673): they copy "step `a` of `cp2.multi`", which has only `var.in`, `step.write`, `var.out`; `step.write` as the high-level spec proposes, decided D-800; the cases are TC-IF-104-33 (golden 11) and TC-IF-104-34 (golden 12); every consumer (VIEW, EDIT, CONTEXT, REPLAY) agrees at G-V4 (D-612's way), REPLAY's golden store does not use golden 11 (D-710); written with the cases in step 3 and installed by the owner in step 4
- Parent: HR-005
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: `contracts/IF-104-graph-api.md` golden 11 and 12, both v3 mocks and both v3 suites name `step.write` where they named `a`; the v3 suites pass on both mocks and on the files and PostgreSQL backends (exact)
- Verified by: TC-IF-104-33, TC-IF-104-34
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-005, D-673); the owner's answer D-800 (`step.write`), as drafted; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group LS – writes to the live store

### REQ-API-066 (changed) – Writes go to the live store
- Level: low   Subject: WebApplication
- Group: LS
- Text: While a copy is set, the API and accounts shall write every change of a write route of IF-104 v3 to the live store and none to the copy directly.
- Rationale: refines HR-007 (FR-95, D-544); the live store is the master, so a save on the copy would be set aside by the next sync; route 14 joins save, restore and arrangement. The copy now follows by the move of REQ-API-102 (D-787), no longer only at the next sync, so "leave the copy unchanged" of the approved text no longer holds
- Parent: HR-007, HR-002 (TRANSFER)
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-006 with `copy` set and no AutoSync, the move of REQ-API-102 replaced by a stand-in that records its calls: a save of `cp2.multi` on version 6 answers version 7 and the live store holds 7 versions; a restore, an arrangement save and a copy into `plan.b` are each in the live store; the copy's graph group is unchanged entry by entry, and the stand-in was called once per write with the written graph (exact)
- Verified by: TC-API-066 (changed), TC-API-101
- Status: Approved
- History: G-V4.GRAPHSTORE.TRANSFER Implement, 2026-11-27, new by A-195 (D-544); Verified with TRANSFER (2026-11-27); G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed by D-787 (the written graph moved into the copy before the answer; route 14 added), for the owner's approval and TRANSFER's agreement in G-V4's Joint amendments table; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-API-102 – The written graph moved into the copy
- Level: low   Subject: WebApplication
- Group: LS
- Text: When a write to the live store succeeds while a copy is set, the API and accounts shall move that graph into the copy before they answer the write.
- Rationale: refines HR-008 (D-471 (3), D-787): the page reads the copy (REQ-API-060); without the move it shows the old version after Keep, the next Keep is a conflict and a saved arrangement is lost on reopening until the next sync. The move is `move_graph` of N-3.1 (the graph's versions, members, record of changes and arrangement, REQ-SLY-030, 031), under the copy's lock, used unchanged
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a files live store and a files copy, and with a postgres:16 live store and a files copy: after each of a save, a restore, an arrangement save and a copy into `plan.b`, the answer's version is the current version of that graph in the copy, its record of changes and arrangement equal the live store's, and every other graph of the copy is unchanged; route 2 answers `lag: {"graphs": 0, "since": null}` (exact)
- Verified by: TC-API-101, TC-GA-167, SMOKE-EDITPLUS-001
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-008, D-787); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-API-103 – A move that does not run is said
- Level: low   Subject: WebApplication
- Group: LS
- Text: If the move of a written graph into the copy does not run, then the API and accounts shall keep the write in the live store and answer it with `copy: "behind"`.
- Rationale: refines HR-008 ("say in the answer when the move did not run"); the move cannot run while a sync holds the copy's lock or the copy has versions of its own (`conflict`); the next sync carries the write (OC-3). Decided D-794: an added key `copy` in the answers of routes 9, 10, 11 and 14 while a copy is set, `"moved"` or `"behind"`, absent without a copy, by a joint amendment of IF-104 v3 that rides with golden 11 and 12 (REQ-API-101; round 03's answer carried `synced` and `sync_problem` the same way). One log line names the graph and why
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the copy's lock held by a stand-in sync: a save of `cp2.multi` answers 200 with its new version and `copy: "behind"`, the live store holds the version, the copy does not; route 2 counts the graph in `lag.graphs`; after the next sync the copy holds it; without the lock the same save answers `copy: "moved"`; without a copy set the answer has no `copy` key (exact)
- Verified by: TC-API-102
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-008, D-787); the owner's answer D-794 (the key `copy` by a joint amendment of IF-104 v3 with golden 11 and 12), as drafted; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-API-104 – No write while the live store does not answer
- Level: low   Subject: WebApplication
- Group: LS
- Text: If the live store does not answer while a copy is set, then the API and accounts shall answer every write route with 503 `store_unreachable` and write to neither store.
- Rationale: refines HR-009 (backend side) and HR-017 ("nothing shall be written"): a write to the copy would be set aside by the next sync (REQ-API-066); reads go on from the copy (REQ-API-060, 063) and route 2 answers `live_reachable: false` (REQ-API-064); without a copy REQ-API-050 holds as it is
- Parent: HR-009, HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a files copy and the live store's address unreachable (a closed port for postgres:16, a missing folder for files): routes 9, 10, 11 and 14 each answer 503 `store_unreachable`; the copy's graph group and arrangements are unchanged entry by entry; routes 3 and 4 still answer from the copy (exact)
- Verified by: TC-API-103, TC-GA-167, SMOKE-EDITPLUS-001
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-009, HR-017, D-471 (3)); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-OPR-013 – The living MVP writes only its own data
- Level: low   Subject: OperationLayer
- Group: LS
- Text: The Operation shall run the living MVP with no copy set, so that every write of its editor stays in the living MVP's own data volume.
- Rationale: refines HR-007 (D-781): the living MVP's live store is its own copy of the release's data folder (D-750 (2), D-754), so nothing kept there reaches the owner's data; FR-95's path "live store, then the copy" is checked by tests and a smoke on a throw-away database (`mia_smoke`) until the owner's gate that moves the live store to the database (D-460 (1))
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: in the living MVP after a refresh: route 2 answers `shown: "live"`; one Keep of `cp2.multi` and one Save arrangement through the page; the checksum of the release's data folder (as `deploy/deploy-current.sh` computes it, D-754) is the same before and after, and the living MVP's volume holds the new version (exact)
- Verified by: SMOKE-EDITPLUS-002
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-007, HR-017, D-781, D-754); kept by the owner's answer D-801 (1); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group RO – read-only in the page, and what the page writes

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-009, HR-002, D-471 (3); FB-2 of the prototype as its scenario); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-009); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-009, D-791); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-009, D-791); rewritten after the owner's answer D-795 (a "Try again" button, not route 2 every 10 s); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new by the owner's answer D-795; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-008, D-787); the answer key by D-794; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-017 (changed) – Graph status
- Level: low   Subject: GraphApp
- Group: RO
- Text: The Graph app shall show in the status bar the shown graph's ID, the shown version, who stored it and when, and its edit state.
- Rationale: D-682 (Verify V-5 of G-V4.EDIT): the edit state says what the owner can do; EDITPLUS adds the case of an unreachable live store to `read-only` (HR-009, goal.md Open points); the text is unchanged, the criterion gets the case
- Parent: FR-55, FR-68, HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: VIEW's page shows for `cp2.multi` version 4 `cp2.multi`, version 4, ben, its time and `read-only`; the editor's page as the owner shows `editable` on `cp2.multi` version 4, `editing` after Edit and after a change, `editable` after Discard and on version 5 after Keep, and `read-only` on version 2, on `demo.one`, for the second account and while route 2 answers `live_reachable: false`; each time exactly one of the three words (exact)
- Verified by: TC-GA-021, TC-GA-075 (changed)
- Status: Approved
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new; Verified with G-V4.VIEW; G-V4.EDIT Verify, 2026-11-29, changed by A-213 (D-682, V-5), re-approved in 6cab4776, Verified with G-V4.EDIT; G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed (HR-009, goal.md Open points: `read-only` while the live store does not answer; `ctx.one` replaced by `demo.one` because CONTEXT's A-230 makes context graphs editable, D-785), for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-043 (changed) – What the page writes
- Level: low   Subject: GraphApp
- Group: RO
- Text: The Graph app shall send a request that changes a graph, a version or an arrangement only when the owner chooses Keep, Restore, "Save arrangement" or Copy, or right after a successful Keep.
- Rationale: refines HR-001, HR-002 and HR-006; EDIT's text forbids any request that changes an arrangement and names only Keep and Restore, which the button (REQ-GA-141), the save after Keep (REQ-GA-143) and the copy (REQ-GA-149) contradict; EDIT's rationale foresaw this change ("the arrangement save is G-V4.EDITPLUS's, which changes this requirement again"); the change decided D-798
- Parent: HR-004 (EDIT), REQ-GA-005, HR-001, HR-002, HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: during a session of opening, dragging, history, Edit, ten changes, Undo, Redo and Discard the page sends only GET requests and `check` requests to IF-104; Keep sends one `PUT` save followed by one `PUT` arrangement; Restore one `POST` restore; "Save arrangement" one `PUT` arrangement; Copy one `POST` copy-step (exact)
- Verified by: TC-GA-039 (changed), TC-GA-057 (changed), TC-GA-159
- Status: Approved
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new; Verified with G-V4.VIEW; G-V4.EDIT Plan step 1b, 2026-11-28, changed (D-626), Verified with G-V4.EDIT; G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed (D-788, D-789, D-790: the arrangement save, the save after Keep and the copy), the change decided D-798, wording for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group VF – the four viewer fixes

### REQ-GA-045 (changed) – Another failure is said
- Level: low   Subject: GraphApp
- Group: VF
- Text: If an IF-104 route fails other than by "not logged in" or "store does not answer", then the Graph app shall name the failure and reason in one status-band line and keep what it shows.
- Rationale: refines HR-010, TD-91's Target (D-502 (2), D-600 (2)); "fails": an error answer, or no answer at all; widened from opening a graph to every route, because the same error path carries EDITPLUS's writes (copy, arrangement); a refusal the page names in its own words (REQ-GA-067, 151) is not "another failure". `Relaxed: TD-91` and the Target are dropped: the record closes at EDITPLUS's merge (D-783)
- Parent: FR-48, HR-010
- Priority: Should
- Verification method: Test
- Acceptance criterion: with the mock answering 404 for a listed graph, 500, and no answer, on opening `cp2.multi` and on "Save arrangement": the band names each time what failed ("The graph could not be loaded" or "The arrangement could not be saved") and the reason (`not_found`, `500`, "MIA does not answer"); the picture and the places shown before stay (exact)
- Verified by: TC-GA-160 (TD-91's target check)
- Status: Approved
- History: D-502 (merge of G-V4.VIEW, 2026-11-25), new (Verify V-11); deferred to the Plan of G-V4.EDIT (TD-91), carried by G-V4.EDITPLUS (D-608); G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed to TD-91's Target, widened to every route (HR-010, D-600 (2)), for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-021 (changed) – Opening a graph
- Level: low   Subject: GraphApp
- Group: VF
- Text: When the owner chooses graphs in the list, the Graph app shall draw the current version of the graph chosen last, whatever order the answers arrive in.
- Rationale: refines HR-011, TD-94's Target (D-502 (3)): an answer for an earlier choice is dropped; saves on the same path make a stale answer matter more. `Relaxed: TD-94` and the Target are dropped (D-783)
- Parent: FR-48, HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: choosing `cp2.multi` draws version 4; choosing `cp2.multi` and then `plan.b` with the mock answering `plan.b` first and `cp2.multi` 200 ms later: `plan.b` is drawn and stays drawn, and the status bar names `plan.b` (exact)
- Verified by: TC-GA-017 (witness of AC-009), TC-GA-161 (TD-94's target check)
- Status: Approved
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new; Verified with G-V4.VIEW; D-502 (2026-11-25): Relaxed TD-94; G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed to TD-94's Target (HR-011, D-600 (2)), for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-027 (changed) – A mark only where attention is needed
- Level: low   Subject: GraphApp
- Group: VF
- Text: The Graph app shall put a mark of at most one word on a processing or loop-controlling step that is untrusted, changed since trusted or holds code, and no mark on any other step.
- Rationale: D-426: minimal marks in the picture, trusted steps plain; FR-50, AC-011. The text stays; the known gap of TD-92 (the dashed `--danger` border of an untrusted step looked like a missing step's) is closed by REQ-GA-158, so `Relaxed: TD-92` and the Target are dropped (D-783)
- Parent: FR-50, HR-012
- Priority: Must
- Verification method: Test
- Acceptance criterion: in sample.code the hostile step carries the marks untrusted and code; step.check and loop.review (trusted) carry none (exact)
- Verified by: TC-GA-024 (witness of AC-011), TC-GA-162
- Status: Approved
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new; Verified with G-V4.VIEW; D-502 (2026-11-25): Relaxed TD-92; G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed: the Relaxed mark dropped, the gap closed by REQ-GA-158 (HR-012, D-600 (2)), for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-037 (changed) – Trust and lifecycle in words
- Level: low   Subject: GraphApp
- Group: VF
- Text: When the owner selects a processing or loop-controlling step, the Graph app shall show its trust, lifecycle, reason, changed since trusted and code in the left column, also without trust data.
- Rationale: refines HR-013, TD-93's Target (D-502 (3)): "without trust data" is a step whose data carries no trust of its own; a transform step without a toolbox entry is marked untrusted, and the column says why; a field the step lacks is shown as "none". `Relaxed: TD-93` and the Target are dropped (D-783)
- Parent: FR-50, HR-013
- Priority: Must
- Verification method: Test
- Acceptance criterion: selecting the hostile step of sample.code shows untrusted, no lifecycle, "it is not in the toolbox", not changed, holds code; selecting a transform step whose step data carries no trust shows the same five fields, trust untrusted with its reason (exact)
- Verified by: TC-GA-029, TC-GA-164 (TD-93's target check)
- Status: Approved
- History: G-V4.VIEW Plan step 1b, 2026-11-22, new; Verified with G-V4.VIEW; D-502 (2026-11-25): Relaxed TD-93; G-V4.EDITPLUS Plan step 1b, 2026-11-29, change proposed to TD-93's Target (HR-013, D-600 (2)), for the owner's approval; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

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
- Status: Approved
- History: G-V4.EDITPLUS Plan step 1b, 2026-11-29, new (basis: HR-012, TD-92's Target, D-793); the owner's answers D-796 (the look as drafted) and D-797 (seen in the real page at the viewer-fixes task, a change then by amendment; no throw-away page); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Assumptions
| ID | Assumption | Checked in |
|---|---|---|
| ASM-EDITPLUS-1 | a move of one graph into the copy takes well under a second for graphs of about fifty steps and a few hundred versions (as ASM-EDIT-1), so the write answers without a noticeable delay; no bound (D-792) | a smoke number in step 3; Validate (G-V5) |
| ASM-EDITPLUS-2 | a sync and a write's move meet the copy's lock rarely (AutoSync runs at start and at an orderly stop, REQ-API-062); when they meet, the write stands and the next sync carries it (REQ-API-103) | REQ-API-103's check with a held lock |
| ASM-EDITPLUS-3 | route 3's list gives every graph's kind and route 12 every kind's `editable`, so the page can build the copy targets without another route | REQ-GA-147 on the golden store |

## Not covered here, and why
| Item | Where |
|---|---|
| The arrangement route itself (round, store, refusals) | REQ-API-044, 050 (VIEW), Verified, used unchanged |
| A drop saves nothing; a placed step can be moved again | REQ-GA-032 (VIEW), REQ-GA-064 (EDIT), in force as they are (D-788, D-618) |
| Another account: no editing, copy or arrangement control | REQ-GA-086 (EDIT) for the editing controls; REQ-GA-140, 146 name the owner for the new ones |
| The record check of route 8 before Keep | CONTEXT's T-04 (D-656, TD-120); route 14 refuses as route 9 (REQ-API-100) |
| Store-level move and sync | REQ-SLY-019 to 038 (TRANSFER), used unchanged |
| The smoke on a throw-away database `mia_smoke` (HR-017) | a check in step 3 (as SMOKE-TRANSFER-001), not a product requirement |
| The Trigger lines of TD-91 to TD-94 | EDITPLUS's first amendment (step 4, D-783), `deferred.md` is protected |
| Times of the arrangement save, the copy and the write path | no hard bound (D-792); smoke numbers in step 3 |
| The browser walks of HR-015 to HR-018 | the test requirements and checks of step 3 (Firefox, DEP-3) |
