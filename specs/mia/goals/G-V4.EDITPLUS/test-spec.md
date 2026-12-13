# Test specification: G-V4.EDITPLUS

**Requirements:** `requirements.md` (REQ-GA-140 to 159, REQ-API-096 to 104, REQ-OPR-013, and the changed REQ-GA-017, 021, 027, 037, 043, 045, REQ-API-066; approved by the owner, D-802)   **High-level spec:** HR-001 to HR-018 (no hard bound, D-792; measures HR-015 to HR-018), approved `36fe2359`   **Contract:** IF-104 v3 (A-210, A-213) with the joint amendment drafted as A-270 (golden 11 and 12, D-673, D-800; the answer key `copy`, D-794), IF-302 `arrangements` unchanged   **Status:** Draft (2026-11-29, Plan step 3, written by the agent for the owner's review one check at a time)

Where they go at the merge: the TC-GA rows and their scenarios into `specs/mia/nodes/N-5-graph-app/test-spec.md` (a section "Test cases of G-V4.EDITPLUS"), the TC-API rows into `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/test-spec.md`, TC-IF-104-33 and 34 beside TC-IF-104-28 to 32, SMOKE-EDITPLUS-001 and 002 into the root smoke tests beside SMOKE-TRANSFER-001; the changed checks are changed in place where they are; the test requirements TR-EDITPLUS-001 to 013 into `specs/mia/test-requirements.md` by an owner's script, as for VIEW, EDIT and TRANSFER.

Every check is exact: the expected value is a request list with bodies, a text the page shows, a set of offered controls, a place in whole pixels (±1 px where the page reads a drawn place), a version count, an answer with its status and signal, or an equality of stores entry by entry. No check is statistical (no model step, no noisy measurement). Levels: *page* runs the real page modules of `graph_app/` under `node --test` on the fake DOM against the JS mock of IF-104 v3, with EDITPLUS's answer wrapper where the mock cannot give an answer (stage 1); *component* runs the real v3 backend in Python on throw-away stores (stage 1; with PostgreSQL stage 2); *contract* runs the v3 contract suites on both mocks and on the files and PostgreSQL backends (stage 1, PostgreSQL stage 2); *browser* runs the real page in headless Firefox against the real v3 backend (stage 2); *smoke* runs on the owner's host (Phase 6). The stores, answers and stand-ins are fixed in `test-requirements.md` (TR-EDITPLUS-002 to 009).

**Independent of G-V4.CONTEXT (D-785).** No check relies on `ctx.one` being not editable: where a kind the editor cannot change is needed, the checks use `demo.one` (kind `demo` in the registry of kinds without a profile, so route 12 answers it `editable: false`, TR-EDITPLUS-002); `ctx.one` appears only where its kind differs from `workflow` (`kinds_differ`), which holds before and after A-230. Route 8's record check is CONTEXT's (D-656); REQ-API-100's check uses a workflow rule.

**Viewport (D-805):** the browser checks run at 1500 × 900 px, as EDIT's (D-666). **Planted defects wait for REPLAY (D-808):** the tasks whose planted defects run against `.mjs` checks (the page checks TC-GA-141, 143, 144, 147, 153, 155, 156, 159 to 162, 164) wait for REPLAY's merge into `goal/v4`, which brings the Node runner of `tools/plant_defects.py`; step 5 orders them so (TR-EDITPLUS-011).

**Needs G-V4.REPLAY for one check (D-693).** TC-GA-145 runs against REPLAY's replay part; until REPLAY is merged into this branch's base it is skipped with the message "needs G-V4.REPLAY's replay part (D-693)", and whichever of the two lines merges second makes it run (TR-EDITPLUS-010).

## Test cases
| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-GA-140 | REQ-GA-140 | page | 1 | the golden store on the JS mock (TR-EDITPLUS-002) with `demo.one`; a page as `owner`, a page as `guest` | as `owner`: "Save arrangement" in the actions row on `cp2.multi` version 4, on version 4 after Edit, on `demo.one`; as `guest` on `cp2.multi` version 4: no such button | exact |
| TC-GA-141 | REQ-GA-141 | page | 1 | `cp2.multi` version 4 as `owner`; `var.in` dragged to (120, −40) through the recording drawing; the request list cleared | one press sends exactly one `PUT /api/v2/graphs/cp2.multi/arrangement`; its `positions` has exactly the keys `var.in`, `step.write`, `var.out`, `var.in` at (120, −40), the other two at the places the drawing reports; route 5 lists versions 1 to 4 before and after | exact; places ±1 px |
| TC-GA-142 | REQ-GA-142 | page | 1 | as TC-GA-141; the wrapper answers route 11 with `{"version": 1, "saved": 3}` | the status band holds exactly one line, "Arrangement saved: 3 places." | exact |
| TC-GA-143 | REQ-GA-143 | page | 1 | Edit on `cp2.multi` version 4; one data step added (the editor's new ID, written `step.new` below) and placed at (300, 80); Keep; then a second page whose Keep the mock answers 409 `conflict` (another account kept version 5 meanwhile, as TC-GA-059) | after route 9 answers version 5 exactly one route 11 request follows (none before it); its `positions` holds `step.new` at (300, 80) and `var.in`, `step.write`, `var.out` at their drawn places; on the refused Keep no route 11 request | exact; places ±1 px |
| TC-GA-144 | REQ-GA-144 | page | 1 | `cp2.multi` as `owner`; history open; version 2 shown, then version 4 | on version 2 no "Save arrangement"; on version 4 it is offered again | exact |
| TC-GA-145 | REQ-GA-145 | page | 1 | REPLAY's replay part present (TR-EDITPLUS-010); `cp2.multi` with versions 5 (sequence A of TR-REPLAY-002) as `owner`; a playback 4 to 5, then a comparison 3 and 5 | during the playback and during the comparison no "Save arrangement"; after End and after leaving the comparison it is offered again | exact |
| TC-GA-146 | REQ-GA-146 | page | 1 | `cp2.multi` as `owner`; `step.write` selected on version 4, then on version 2; then Edit on version 4 with `step.write` selected; a page as `guest` with `step.write` selected | the copy form in the left column on version 4 and on version 2; none after Edit; none for `guest` | exact |
| TC-GA-147 | REQ-GA-147 | page | 1 | the golden store with `demo.one` (TR-EDITPLUS-002); as `owner` the copy form for `step.write` of `cp2.multi`, then for `n1` of `demo.one` | the targets for `step.write` are exactly `plan.b`, `sample.broken`, `sample.code` (not `cp2.multi`, `ctx.one`, `odd.plan`, `demo.one`); for `n1` no target and the copy button inactive | exact |
| TC-GA-148 | REQ-GA-148 | page | 1 | the copy form for `step.write` of `cp2.multi` version 4 | the name field holds `step.write`; after typing `step.copy` it holds `step.copy` | exact |
| TC-GA-149 | REQ-GA-149 | page | 1 | the copy form for `step.write` of `cp2.multi` version 4; first no target chosen, then target `plan.b`, name `step.write`, Copy | with no target the copy button is inactive and a press sends nothing; with the target exactly one `POST /api/v2/graphs/cp2.multi/copy-step` with body `{"step": "step.write", "target": "plan.b", "name": "step.write", "version": 4}` | exact |
| TC-GA-150 | REQ-GA-150 | page | 1 | as TC-GA-149; the wrapper answers route 14 with `{"graph": "plan.b", "step": "step.write", "version": 3, "changed": true}` | the band reads `Copied "step.write" into plan.b as "step.write": plan.b is now version 3.`; the status bar still names `cp2.multi` version 4 and the drawing still holds `cp2.multi`'s steps | exact |
| TC-GA-151 | REQ-GA-151 | page | 1 | the copy form for `step.write`, target `plan.b`, name `step.write`; the wrapper answers route 14 in turn 409 `name_taken` (`name: "step.write"`), 422 `same_graph`, 422 `kinds_differ` (`from_kind: "workflow"`, `to_kind: "context"`), 422 `not_editable` (`kind: "demo"`, reason of NO_PROFILE) | each time the form holds one sentence naming the refusal (the name `step.write`; "the same graph"; both kinds `workflow` and `context`; the reason) and no band line says a version was written; target `plan.b` and name `step.write` stay chosen | exact |
| TC-GA-152 | REQ-GA-152 | browser | 2 | Firefox; a throw-away files store with VIEW's `sample.code` and `plan.b`; the hostile step of `sample.code` copied once into `plan.b` through route 14 by the check; then the owner copies it again in the page (TR-EDITPLUS-007, 008) | the target list, the name field and the refusal show the step's ID exactly as stored; the number of `img`, `script` and `b` elements is the same before and after; no dialog | exact |
| TC-GA-153 | REQ-GA-153 | page | 1 | `cp2.multi` version 4 as `owner`, `step.write` selected; the wrapper answers route 2 with `{"store": "files", "shown": "copy", "reachable": true, "live_reachable": false, "lag": {"graphs": 0, "since": null}}`; then the same page with `live_reachable: true` | with `false`: `cp2.multi` version 4 drawn; no Edit, no Restore, no "Save arrangement", no copy form; with `true` all four offered | exact |
| TC-GA-154 | REQ-GA-154 | page | 1 | as TC-GA-153 | with `false`: the band holds the sentence "Changing is not possible now: the live store does not answer. What you see is MIA's copy." exactly once, followed by a "Try again" button; with `true`: neither | exact |
| TC-GA-155 | REQ-GA-155 | page | 1 | Edit on `cp2.multi` version 4; two changes; the wrapper answers the Keep 503 `store_unreachable`; the request list kept | the working copy deep-equals the one before Keep; the drawn places are unchanged; the edit state says `read-only`; the band holds REQ-GA-154's sentence; after Keep no further request other than GET was sent | exact |
| TC-GA-156 | REQ-GA-156 | page | 1 | the state after TC-GA-155 with a fake clock (TR-EDITPLUS-003); 60 s advanced; then "Try again" pressed with route 2 answering `live_reachable: true`; then Keep | no route 2 request during the 60 s; the press sends exactly one route 2 request; then Keep is offered, the edit state says `editing`, the notice is gone; the Keep sends the working copy of before (its `changes` the two entries) | exact |
| TC-GA-157 | REQ-GA-159 | page | 1 | the state after TC-GA-155; the clock at 12:00:05; "Try again" pressed with route 2 answering `live_reachable: false` | the notice holds REQ-GA-154's sentence and "Tried again at 12:00:05: the live store still does not answer."; "Try again" still offered; no Keep offered; the working copy deep-equals the one before | exact |
| TC-GA-158 | REQ-GA-157 | page | 1 | Edit on `cp2.multi` version 4, one change, Keep; the wrapper answers it `{"version": 5, "changed": true, "logged": true, "entries": 1, "copy": "behind"}` | the band reads "Kept in the live store as version 5; MIA's copy gets it at the next sync." | exact |
| TC-GA-159 | REQ-GA-043 (changed) | page | 1 | `cp2.multi` as `owner`, the request list from the start: opening, a drag, history, Edit, ten changes, Undo, Redo, Discard (Yes); then Edit, one change, Keep; Restore of version 2; "Save arrangement"; the copy of `step.write` into `plan.b` | up to Discard only GET and `check` requests; then in order: one `PUT` save and one `PUT` arrangement (Keep), one `POST` restore, one `PUT` arrangement, one `POST` copy-step; no other request that is not GET or `check` | exact |
| TC-GA-160 | REQ-GA-045 (changed) | page | 1 | `cp2.multi` drawn with `var.in` dragged to (120, −40); the wrapper answers in turn: opening `cp2.multi` with 404 `not_found`, 500, and no answer (fetch rejected); "Save arrangement" with 404, 500 and no answer | each time one band line names what failed ("The graph could not be loaded" or "The arrangement could not be saved") and the reason (`not_found`, `500`, "MIA does not answer"); the drawing and the places shown before stay | exact |
| TC-GA-161 | REQ-GA-021 (changed) | page | 1 | the list with `cp2.multi` and `plan.b`; the wrapper holds `cp2.multi`'s route 4 answer 200 ms (fake clock) and answers `plan.b` at once; the owner chooses `cp2.multi`, then `plan.b` | `plan.b` is drawn and stays drawn after `cp2.multi`'s answer arrives; the status bar names `plan.b`; choosing `cp2.multi` alone draws its version 4 (TC-GA-017 unchanged) | exact |
| TC-GA-162 | REQ-GA-158, REQ-GA-027 (changed) | page | 1 | `sample.code` opened, then `sample.broken`; the hexagon renderer of `drawing.js` called with a loop-controlling step marked untrusted (TR-EDITPLUS-002) | the hostile step's drawing options: `borderDashes` false, `borderWidth` 2, the border colour the value of `--danger`; `var.gone`'s: dashes, the colour of `--text-muted`; the hexagon renderer strokes the untrusted loop-controlling step solid in `--danger`; the marks of TC-GA-024 unchanged | exact |
| TC-GA-163 | REQ-GA-158 | browser | 2 | Firefox; `sample.code` and `sample.broken` on a throw-away files store; light, then dark (`mia.theme`) | in each theme the hostile step's border colour equals that theme's `--danger` and `var.gone`'s equals its `--text-muted`; the two differ; the untrusted step's border is solid, the missing one's dashed | exact (RGB) |
| TC-GA-164 | REQ-GA-037 (changed) | page | 1 | `sample.code` opened; the hostile step selected; then a transform step whose step data carries no trust field (`step.plain` of TR-EDITPLUS-002) selected | the hostile step: the five fields in the words TC-GA-029 checks (untrusted, no lifecycle, "it is not in the toolbox", not changed, holds code); `step.plain`: the same five fields shown, trust untrusted with its reason, a field it lacks as "none" | exact |
| TC-GA-165 | HR-015; REQ-GA-141, REQ-GA-143 | browser | 2 | Firefox; a throw-away files store with `cp2.multi` (TR-EDITPLUS-007); the owner drags `var.in`, `step.write`, `var.out`, presses "Save arrangement", closes the page; opens it again; `guest` opens it; a second owner page drags `var.out` again and saves, the first reopens; then Edit, a data step added and placed, Keep, reopen | every step at its saved place on each reopening, for the owner and for `guest`; after the second save `var.out` at the second place (the last save counts); the kept step at its place; route 5 lists the same versions before and after the arrangement saves; route 7 has no entry for an arrangement save | 0 steps off by more than 1 px; 0 new versions; 0 entries |
| TC-GA-166 | HR-016; REQ-GA-149, REQ-GA-150, REQ-GA-151 | browser | 2 | Firefox; the real v3 backend with the registry that adds `demo` (as TC-API-073), the golden store of TR-EDITPLUS-004 with `demo.one`, `demo.two`; the owner copies `step.write` of `cp2.multi` into `plan.b`, changes `step.write` in `cp2.multi` and keeps, reads `plan.b`; then copies again (`name_taken`); then three copies whose request the check rewrites with Playwright's request routing (TR-EDITPLUS-007, D-809): target `cp2.multi` (`same_graph`), target `ctx.one` (`kinds_differ`), source `demo.two` step `n1` into `demo.one` (`not_editable`) | `plan.b` has 1 new version with `step.write` equal to the source's data and 1 `add_step` entry; after the change of the source `plan.b`'s step unchanged; each refusal named in the form; 0 versions written by the refusals; `cp2.multi` gets only the version of the owner's change | 0 differences |
| TC-GA-167 | HR-017; REQ-GA-153, REQ-GA-154, REQ-GA-156, REQ-API-102, REQ-API-104 | browser | 2 | Firefox; the backend with a files live store and a files copy (TR-EDITPLUS-005), `copy` set, no AutoSync; the owner keeps a change of `cp2.multi`; then the live store's folder renamed away; the page reloaded; "Try again"; the folder renamed back; "Try again" | after Keep the page shows the kept version (read from the copy) at once; with the folder away: the graph drawn, no Edit, Restore, "Save arrangement" or copy form, REQ-GA-154's sentence; a write sent by the check through the route answers 503 and neither store changes; after the folder is back and "Try again": the controls offered again | exact |
| TC-IF-104-33 | REQ-API-096, REQ-API-097, REQ-API-101 | contract | 1 (PostgreSQL 2) | golden 11 as corrected by A-270, on both v3 mocks and the real backend (files and PostgreSQL), the golden store of TR-EDITPLUS-004 | `owner` copies `step.write` of `cp2.multi` into `plan.b`: answer exactly `{"graph": "plan.b", "step": "step.write", "version": 2, "changed": true}` (no `copy` key: no copy set); `plan.b` version 2 holds `step.write` with `cp2.multi`'s data (as `content` compares) and no connection at it; route 7 of `plan.b`: kind `editor`, one `add_step` entry with target `step.write`; `cp2.multi` keeps versions 1 to 4; a later save of `cp2.multi` changing `step.write`'s tool leaves `plan.b`'s step unchanged | exact |
| TC-IF-104-34 | REQ-API-098, REQ-API-099, REQ-API-101 | contract | 1 (PostgreSQL 2) | golden 12 as corrected by A-270, after TC-IF-104-33's copy, on both v3 mocks and the real backend | copying `step.write` into `plan.b` again: 409 `name_taken` with `name: "step.write"`; into `cp2.multi`: 422 `same_graph`; into `ctx.one`: 422 `kinds_differ` with `from_kind: "workflow"`, `to_kind: "context"`, also with `name: ""`; no store holds a new version | exact |
| TC-API-096 | REQ-API-096 | component | 1 (PostgreSQL 2) | the v3 backend on the golden store of TR-EDITPLUS-004, files and PostgreSQL; `owner` copies `step.write` of `cp2.multi` with `version: 2` and `name: "step.copy"` into `plan.b` | `plan.b`'s new version holds `step.copy` with version 2's data (`toolbox_id` `t2`), no connection, authored by `owner`; `cp2.multi` has no new version | exact |
| TC-API-097 | REQ-API-097 | component | 1 | after TC-IF-104-33's copy, route 7 of `plan.b` and of `cp2.multi` | the new record: `kind: "editor"`, `from_version: 1`, `entries` exactly `[{"n": 1, "op": "add_step", "target": "step.write", "before": null, "after": <the step's data>, "reason": null}]`; `cp2.multi`'s records unchanged | exact |
| TC-API-098 | REQ-API-098 | component | 1 | the golden store; `owner` copies `step.write` of `cp2.multi` into `ctx.one` with `name: ""`, with `name: "a/b"`, and step `nope` into `ctx.one` | each 422 `kinds_differ` with both kinds; no store holds a new version | exact |
| TC-API-099 | REQ-API-099 | component | 1 | the golden store with `demo.one`, `demo.two` (kind `demo` in the registry, no profile) and `odd.plan2` (kind `plan`, written as `odd.plan`; both added by the check, D-807); one call per row: `n1` of `demo.two` into `demo.one`; `n1` of `odd.plan2` into `odd.plan`; `name: "a/b"` into `plan.b`; step `nope`; step `5` (not a text); as `guest` | 422 `not_editable` (`kind: "demo"`, the reason); 422 `unknown_kind` (`kind: "plan"`); 422 `invalid` (`detail: "name"`); 404 `not_found` (`detail: "step"`); 422 `invalid` (`detail: "step and target"`); 403 `not_owner`; 0 versions written | exact |
| TC-API-100 | REQ-API-100 | component | 1 | the golden store plus `bad.step`, a workflow graph written around the Storage layer with the transform step `step.bad` whose data the workflow kind's rules refuse (TR-EDITPLUS-004); `owner` copies `step.bad` into `plan.b`; the same graph with that step sent to route 9 | route 14's status and body equal route 9's (`422 rules_broken` with the same `rules`); `plan.b` keeps its versions | exact |
| TC-API-101 | REQ-API-102, REQ-API-066 (changed) | component | 2 | `copy` set, no AutoSync; a files live store with a files copy, and a postgres:16 live store with a files copy (TR-EDITPLUS-005), both from AC-006; as `owner`: a save of `cp2.multi`, a restore of its version 2, an arrangement save, a copy of `step.write` into `plan.b` | after each write the answer has `copy: "moved"`; the answer's version is the copy's current version of that graph; its versions, record of changes and arrangement in the copy equal the live store's; every other graph of the copy unchanged; route 2 answers `lag: {"graphs": 0, "since": null}` | exact |
| TC-API-102 | REQ-API-103 | component | 2 | files live store and files copy as TC-API-101; the copy's lock held by a stand-in sync in a second process (TR-EDITPLUS-005); then released; then a backend without `copy` set | with the lock held: a save of `cp2.multi` answers 200 with its new version and `copy: "behind"`; the live store holds it, the copy not; route 2 counts the graph in `lag.graphs`; one log line names `cp2.multi` and the lock; after a sync the copy holds it; without the lock the same save answers `copy: "moved"`; without `copy` set the answer has no `copy` key | exact |
| TC-API-103 | REQ-API-104 | component | 2 | `copy` set to a files copy; the live store unreachable: a postgres address on a closed port, and a files live store whose folder is missing | routes 9, 10, 11 and 14 each answer 503 `store_unreachable`; the copy's graph group and arrangements unchanged entry by entry; routes 3 and 4 answer from the copy | exact |
| TC-API-066 (changed) | REQ-API-066 (changed) | component | 2 | AC-006 with `copy` set, no AutoSync; the move of REQ-API-102 replaced by a stand-in that records its calls (TR-EDITPLUS-005); the owner saves `cp2.multi` on version 6, restores version 2, saves an arrangement, copies `step.write` into `plan.b` | the save answers version 7 and the live store holds 7 versions, then 8 after the restore; the arrangement and the copied step are in the live store; the copy's graph group unchanged entry by entry; the stand-in called four times, once per write, each with the written graph | exact |
| TC-GA-057 (changed) | REQ-GA-043 (changed) (its own requirements are EDIT's, in N-5) | page | 1 | EDIT's check, the end changed (A-270): as before | as before, and right after the save one `PUT` arrangement; over the whole check only GET, `check`, that save, that arrangement and that restore were sent | exact |
| TC-GA-072 (changed) | REQ-GA-043 (changed) (its own requirements are EDIT's, in N-5) | browser | 2 | EDIT's check, one line changed (A-270): as before | as before, except "Keep sent one save" becomes "Keep sent one save and then one arrangement save" (`PUT`, `PUT`) | 0 differences |
| TC-GA-075 (changed) | REQ-GA-017 (changed) | page | 1 | EDIT's check with `ctx.one` replaced by `demo.one` (no profile) and one step added (A-270): at the end the wrapper answers route 2 `live_reachable: false` on `cp2.multi` version 4 as the owner | as before with `read-only` on `demo.one`; with `live_reachable: false` `read-only`; each time exactly one of the three words | exact |
| TC-GA-017 | REQ-GA-021 (changed) (its own requirements are VIEW's, in N-5) | page | 1 | VIEW's protected check, unchanged | as in N-5's test spec: choosing `cp2.multi` draws version 4 | exact |
| TC-GA-021 | REQ-GA-017 (changed) (its own requirements are VIEW's, in N-5) | page | 1 | VIEW's protected check, unchanged | as in N-5's test spec: VIEW's page shows `read-only` | exact |
| TC-GA-024 | REQ-GA-027 (changed) (its own requirements are VIEW's, in N-5) | page | 1 | VIEW's protected check, unchanged | as in N-5's test spec: the one-word marks only on the hostile step | exact |
| TC-GA-029 | REQ-GA-037 (changed) (its own requirements are VIEW's, in N-5) | page | 1 | VIEW's protected check, unchanged | as in N-5's test spec: the hostile step's five fields in words | exact |
| TC-GA-039 | REQ-GA-043 (changed) | browser | 2 | VIEW's check as changed by A-211, unchanged here | as in N-5's test spec: a session with Discard sends only GET and `check` | exact |
| SMOKE-EDITPLUS-001 | REQ-API-102, REQ-API-104, HR-017 (measured, no bound) | smoke | 2 | the owner's host, the installed release, the owner's running PostgreSQL server (started only with his yes); a new database `mia_smoke` as the live store, filled from the sample store; a new files folder as the copy, synced; a backend of the release image with `copy` set (TR-EDITPLUS-008) | a save, a restore, an arrangement save and a copy each in `mia_smoke` and in the copy when the write answers (`copy: "moved"`); the time of each write, median of five, written to the deployment record; with the database address changed to a closed port every write route answers 503 and the copy is unchanged; `mia_smoke` and the folder dropped by name; MIA's own data untouched | none (measured) |
| SMOKE-EDITPLUS-002 | REQ-OPR-013 | smoke | 2 | the living MVP after a refresh (TR-EDITPLUS-009); Firefox as the owner | route 2 answers `shown: "live"`; after one Keep of `cp2.multi` and one "Save arrangement" through the page the checksum of the release's data folder (as `deploy/deploy-current.sh` computes it) equals the one before, and the living MVP's volume holds the new version | exact |

**Protected checks of other goals that run unchanged with EDITPLUS** (named so Verify can tell): VIEW's TC-GA-017, 020, 021, 023, 024, 029 and TC-GA-039 (changed by A-211; it sends no Keep, so the arrangement save after Keep does not reach it, and a drop alone still saves nothing, REQ-GA-032); EDIT's TC-GA-059, 070, 073 (a refused Keep sends no arrangement; TC-GA-073 asserts no request list); TRANSFER's TC-API-060 to 065 and 067 (none writes through a write route; TC-API-062 writes the live store directly); REPLAY's checks (they keep versions through routes 9 and 10 or through the mock, not through the page's Keep). TC-GA-020 stays unchanged because the read-only notice of REQ-GA-154 carries its own marker, not `data-notice=store_unreachable` (TR-EDITPLUS-006). EDIT's checks that rely on `ctx.one` being not editable (TC-GA-064's kind note, golden 13) are changed by CONTEXT's A-230, not here.

**Protected checks this goal changes** (in A-270, step 4, written outside the implementing session; TR-EDITPLUS-012):
| Check | Owner goal | Why it changes |
|---|---|---|
| TC-GA-057 | EDIT | REQ-GA-043 (changed, D-798) and REQ-GA-143 (D-789): a successful Keep is now followed by one route 11 request; its last assertion lists every write of the check |
| TC-GA-072 | EDIT | the same: "Keep sent one save" (`["PUT"]`) becomes the save and the arrangement save (`["PUT", "PUT"]`) |
| TC-GA-075 | EDIT | REQ-GA-017 (changed): `ctx.one` becomes editable with CONTEXT's A-230 (D-785), so the kind the editor cannot change is `demo.one`; the case `live_reachable: false` is added |
| TC-API-066 | TRANSFER | REQ-API-066 (changed, D-787): the copy is no longer left unchanged after a write (REQ-API-102 moves the written graph), so the check replaces the move by a recording stand-in and adds the three other write routes |
| TC-IF-104-33, 34 (new in the v3 suites) | EDIT (the suites), consumers VIEW, EDIT, CONTEXT, REPLAY | golden 11 and 12 corrected (D-673, D-800); the suites' fixture `plan.b` with the one step `var.b`, as the page helper (D-803) |
| the v3 mocks (`if_104_v3_graph_api.py`, `.mjs`) | EDIT | route 14's refusal order: the kinds of both graphs before the name check, as IF-104 v3 "Kinds the editor cannot change" and REQ-API-098 say (D-804) |

TD-91 to TD-94 had "Target check: specified only" (no xfail exists); their target checks are TC-GA-160 (TD-91), TC-GA-162 and 163 (TD-92), TC-GA-164 (TD-93) and TC-GA-161 (TD-94). The records close at EDITPLUS's merge (D-783).

## Edge inputs
| Requirement | Edge | Test ID | Expected result |
|---|---|---|---|
| REQ-GA-141 | a step the solver placed and never dragged | TC-GA-141 (`step.write`, `var.out`) | sent at its drawn place |
| REQ-GA-141 and REQ-GA-032 | a drop without a press | TC-GA-159 (the drag before Edit) | nothing sent |
| REQ-GA-143 and REQ-GA-141 | the button pressed during an editing session, then Keep | TC-GA-140 (offered after Edit), TC-GA-143 | route 11 ignores the step not kept yet; Keep's save carries it |
| REQ-GA-143 | Keep refused (409) | TC-GA-143 | no route 11 request |
| REQ-GA-144 and REQ-GA-140 | the current version shown again after an earlier one | TC-GA-144 | the button back |
| REQ-GA-147 | a source of a kind the editor cannot change | TC-GA-147 (`demo.one`) | no target, button inactive |
| REQ-GA-147 | a graph of an unknown kind in the list | TC-GA-147 (`odd.plan`) | not a target |
| REQ-GA-148, REQ-GA-151 | the proposed name already a step of the target | TC-GA-151, TC-GA-152, TC-IF-104-34 | 409 `name_taken` named in words, choices kept |
| REQ-GA-149 | no target chosen | TC-GA-149 | button inactive, nothing sent |
| REQ-GA-146 | an earlier version shown | TC-GA-146 | form offered; the copy reads that version (TC-API-096) |
| REQ-API-098 | an empty name and a name with a slash with two kinds | TC-API-098, TC-IF-104-34 | `kinds_differ` first |
| REQ-API-099 | a step that is not a text | TC-API-099 | `invalid` `step and target` |
| REQ-API-100 | a step the target's rules refuse | TC-API-100 | as route 9, nothing written |
| REQ-API-103 | the copy's lock held by a sync | TC-API-102 | `copy: "behind"`, the write stands |
| REQ-API-103 | no copy set | TC-API-102, TC-IF-104-33 | no `copy` key |
| REQ-API-104 and REQ-API-050 | the live store missing (files) and closed (postgres) | TC-API-103 | 503 on every write route, reads from the copy |
| REQ-GA-155 and REQ-GA-156 | a store that comes back after a refused Keep | TC-GA-156 | Keep offered with the same working copy |
| REQ-GA-156 | no press for 60 s | TC-GA-156 | no route 2 request |
| REQ-GA-159 | the store still away after the press | TC-GA-157 | the try and its time named, still read-only |
| REQ-GA-045 | no answer at all (fetch rejected) | TC-GA-160 | "MIA does not answer", picture stays |
| REQ-GA-021 | the first choice answering last | TC-GA-161 | the last choice drawn |
| REQ-GA-037 | a step data without any trust field | TC-GA-164 | five fields, "none" where missing |
| REQ-GA-158 | an untrusted loop-controlling step (hexagon) | TC-GA-162 | solid `--danger` |

## Statistical checks (M19)
None: every check is exact; no model step and no noisy measurement.

## Benchmarks and baselines
None (no hard bound, D-792). SMOKE-EDITPLUS-001 measures the time of a write with the move into the copy as a number for ASM-EDITPLUS-1, nothing judged.

## Smoke tests (run in Phase 6, target environment)
SMOKE-EDITPLUS-001 (FR-95's path "live store, then the copy" on a throw-away database, D-781) and SMOKE-EDITPLUS-002 (the living MVP writes only its own data, REQ-OPR-013), above.

## Validation criteria
| ID | Criterion | How, by whom | Settles |
|---|---|---|---|
| VAL-EDITPLUS-01 | The owner arranges a graph he uses, saves it, and finds it as he left it some days later; he copies a step into another graph and later changes one of the two without the other following | the owner, in Validate of G-V5 (parked, D-386); descriptive (one user); notes where a place or a copy surprised him | OC-1, OC-2; ASM-EDITPLUS-1 |
| VAL-EDITPLUS-02 | After the owner's gate that moves the live store to the database (D-460 (1)), a kept change reaches MIA's copy when the write answers, and with the database stopped the editor says why it is read-only | the owner, at that gate's Validate; descriptive | OC-3; ASM-EDITPLUS-2 |

## Notes for step 4 (drafts, not installed)
- **A-270, the joint amendment** (D-673, D-794): drafted in `specs/mia/amendments/A-270-note.md` (path corrected 2026-11-29 from `A-270-draft-note.md`, renamed in Plan step 4, D-907); it carries the contract text of IF-104 v3 (golden 11 and 12, the key `copy`, the order of route 14's refusals), both v3 mocks, both v3 suites (TC-IF-104-33, 34; the fixture `plan.b`), the changed checks TC-GA-057, 072, 075 and TC-API-066, and the Trigger lines of TD-91 to TD-94 (D-783); the consumers named for their agreement.
- **Verified by** of the requirements is filled with the IDs above (History note "Verified by filled in step 3"; Status unchanged).

## Scenarios
<!-- one block per check, in plain language, approved before the check is built -->

### TC-GA-140 – The Save arrangement button for the owner
- Verifies: REQ-GA-140
- Given: the page on the JS mock with the golden store and `demo.one`; one page as the owner, one as the second account
- When: the owner shows `cp2.multi` version 4, chooses Edit, and then opens `demo.one`; the second account shows `cp2.multi` version 4
- Then: the owner sees "Save arrangement" in the actions row each time, also while editing and on the graph whose kind the editor cannot change
- And: the second account sees no such button

### TC-GA-141 – All drawn places in one request
- Verifies: REQ-GA-141
- Given: `cp2.multi` version 4 as the owner; `var.in` dragged to (120, −40); the other two steps where the solver put them
- When: the owner presses "Save arrangement"
- Then: exactly one arrangement request is sent, holding the places of all three steps, `var.in` at (120, −40) and the others at their drawn places
- And: the version list is the same before and after

### TC-GA-142 – The save is said
- Verifies: REQ-GA-142
- Given: as TC-GA-141; the backend answers that 3 places were saved
- When: the owner presses "Save arrangement"
- Then: the status band reads "Arrangement saved: 3 places."

### TC-GA-143 – Keep saves the places once, a refused Keep does not
- Verifies: REQ-GA-143
- Given: Edit on `cp2.multi` version 4; a new data step added and placed at (300, 80)
- When: the owner keeps, and in a second page keeps after another account has already kept version 5
- Then: after the first Keep is answered with version 5, exactly one arrangement request follows, with the new step at (300, 80) and the three old steps at their places
- And: the refused Keep is followed by no arrangement request

### TC-GA-144 – No save on an earlier version
- Verifies: REQ-GA-144
- Given: `cp2.multi` as the owner, the history open
- When: the owner shows version 2, then version 4 again
- Then: on version 2 there is no "Save arrangement"
- And: on version 4 it is there again

### TC-GA-145 – No save during a playback or a comparison
- Verifies: REQ-GA-145
- Given: REPLAY's replay part in the page; `cp2.multi` with a fifth version as the owner
- When: the owner plays versions 4 to 5 back, ends, then compares versions 3 and 5 and leaves the comparison
- Then: during the playback and during the comparison there is no "Save arrangement"
- And: after each it is there again

### TC-GA-146 – When the copy form is offered
- Verifies: REQ-GA-146
- Given: `cp2.multi` as the owner and as the second account
- When: the owner selects `step.write` on version 4, on version 2, and after choosing Edit; the second account selects it on version 4
- Then: the owner sees the copy form on versions 4 and 2
- And: not while editing, and the second account never

### TC-GA-147 – Only graphs a copy can go to
- Verifies: REQ-GA-147
- Given: the golden store with `ctx.one` (context), `odd.plan` (a kind from a newer program) and `demo.one` (a kind the editor cannot change)
- When: the owner opens the copy form for `step.write` of `cp2.multi`, then for `n1` of `demo.one`
- Then: the targets for `step.write` are exactly `plan.b`, `sample.broken` and `sample.code`
- And: for `n1` there is no target and the copy button stays inactive

### TC-GA-148 – The step's ID as the proposed name
- Verifies: REQ-GA-148
- Given: the copy form for `step.write` of `cp2.multi`
- When: it opens, and the owner types `step.copy`
- Then: the name field first holds `step.write`, then `step.copy`

### TC-GA-149 – One copy request
- Verifies: REQ-GA-149
- Given: the copy form for `step.write` of `cp2.multi` version 4
- When: the owner presses Copy with no target, then chooses `plan.b`, keeps the name `step.write` and presses Copy
- Then: without a target the button is inactive and nothing is sent
- And: with the target exactly one copy request is sent with the step, `plan.b`, the name and version 4

### TC-GA-150 – A copy made is said, the source stays
- Verifies: REQ-GA-150
- Given: as TC-GA-149; the backend answers that `plan.b` is now version 3
- When: the owner copies
- Then: the band reads `Copied "step.write" into plan.b as "step.write": plan.b is now version 3.`
- And: `cp2.multi` version 4 is still shown

### TC-GA-151 – A refused copy is named in words
- Verifies: REQ-GA-151
- Given: the copy form for `step.write`, target `plan.b`, name `step.write`
- When: the backend refuses the copy in turn as name taken, same graph, two kinds, and a kind the editor cannot change
- Then: each time the form names the refusal in one sentence (the name; the same graph; both kinds; the reason)
- And: the chosen target and the typed name stay, and nothing says a version was written

### TC-GA-152 – Copy form and refusal as text
- Verifies: REQ-GA-152
- Given: Firefox on a throw-away store; the hostile step of `sample.code` already copied once into `plan.b`
- When: the owner selects the hostile step and copies it into `plan.b` again
- Then: the target list, the name field and the refusal show the step's ID exactly as stored
- And: no `img`, `script` or `b` element is created and no dialog opens

### TC-GA-153 – No change offered while the live store does not answer
- Verifies: REQ-GA-153
- Given: `cp2.multi` version 4 as the owner with `step.write` selected; the store answer says MIA reads its copy and the live store does not answer
- When: the page shows the graph, and again with the live store answering
- Then: with the live store away the graph is drawn and there is no Edit, Restore, "Save arrangement" or copy form
- And: with the live store answering all four are there

### TC-GA-154 – The reason in the status band
- Verifies: REQ-GA-154
- Given: as TC-GA-153
- When: the page shows the graph
- Then: with the live store away the band holds the sentence "Changing is not possible now: the live store does not answer. What you see is MIA's copy." once, with a "Try again" button
- And: with the live store answering neither is there

### TC-GA-155 – A write refused for the store keeps the working copy
- Verifies: REQ-GA-155
- Given: Edit on `cp2.multi` version 4 with two changes
- When: the owner keeps and the backend answers that the store does not answer
- Then: the working copy and the places are exactly as before, the edit state says `read-only` and the band gives the reason
- And: no further write is sent

### TC-GA-156 – "Try again" asks the store once
- Verifies: REQ-GA-156
- Given: the state of TC-GA-155; a fake clock
- When: 60 s pass without a press; then the owner presses "Try again" and the store answers; then the owner keeps
- Then: during the 60 s the page asks nothing; the press asks the store exactly once
- And: Keep is offered again, the edit state says `editing`, the notice is gone, and the Keep sends the two changes of before

### TC-GA-157 – The store still does not answer
- Verifies: REQ-GA-159
- Given: the state of TC-GA-155; the clock at 12:00:05
- When: the owner presses "Try again" and the live store still does not answer
- Then: the notice adds "Tried again at 12:00:05: the live store still does not answer."
- And: "Try again" is still there, Keep is not, and the working copy is unchanged

### TC-GA-158 – A copy that lags is said
- Verifies: REQ-GA-157
- Given: Edit on `cp2.multi` version 4 with one change
- When: the owner keeps and the backend answers version 5 with `copy: "behind"`
- Then: the band reads "Kept in the live store as version 5; MIA's copy gets it at the next sync."

### TC-GA-159 – What the page writes, and when
- Verifies: REQ-GA-043 (changed)
- Given: `cp2.multi` as the owner; every request recorded from the start
- When: the owner opens, drags, looks at the history, edits ten changes with Undo, Redo and Discard; then keeps one change, restores version 2, saves the arrangement and copies `step.write` into `plan.b`
- Then: up to Discard only reads and checks are sent
- And: then exactly, in order: the save and one arrangement save, one restore, one arrangement save, one copy

### TC-GA-160 – Another failure is said, the picture stays
- Verifies: REQ-GA-045 (changed)
- Given: `cp2.multi` drawn, `var.in` moved
- When: opening `cp2.multi` again fails as not found, as a server error and with no answer; then "Save arrangement" fails the same three ways
- Then: each time one band line names what failed and why ("not_found", "500", "MIA does not answer")
- And: the picture and the places stay as they were

### TC-GA-161 – Only the graph chosen last is drawn
- Verifies: REQ-GA-021 (changed)
- Given: the list with `cp2.multi` and `plan.b`; `cp2.multi`'s answer held back 200 ms
- When: the owner chooses `cp2.multi` and then `plan.b`
- Then: `plan.b` is drawn and stays drawn when `cp2.multi`'s answer arrives
- And: the status bar names `plan.b`

### TC-GA-162 – Untrusted and missing steps differ by their border
- Verifies: REQ-GA-158, REQ-GA-027 (changed)
- Given: `sample.code` (a hostile, untrusted step) and `sample.broken` (a connection to the missing `var.gone`)
- When: both are opened, and the hexagon renderer draws an untrusted loop-controlling step
- Then: the untrusted step has a solid border, 2 px, in `--danger`; the missing step a dashed border in `--text-muted`
- And: the untrusted hexagon is stroked solid in `--danger`, and the one-word marks are as before

### TC-GA-163 – The two borders in the real browser, light and dark
- Verifies: REQ-GA-158
- Given: Firefox with `sample.code` and `sample.broken` on a throw-away store
- When: both graphs are shown in light, then in dark
- Then: in each theme the untrusted border has the colour of `--danger` and the missing border that of `--text-muted`, and the two differ
- And: the one is solid and the other dashed

### TC-GA-164 – Trust fields of every processing step
- Verifies: REQ-GA-037 (changed)
- Given: `sample.code` with its hostile step, and a transform step whose data carries no trust
- When: the owner selects each
- Then: both show trust, lifecycle, reason, changed since trusted and code in the left column
- And: the step without trust data says untrusted with its reason, and "none" where a field is missing

### TC-GA-165 – AC-3: the arrangement reopened (HR-015)
- Verifies: HR-015; REQ-GA-141, REQ-GA-143
- Given: Firefox on a throw-away store with `cp2.multi`; the owner logged in
- When: the owner drags the three steps, saves, closes and reopens; the second account opens it; a second owner page moves `var.out` again and saves; the first reopens; the owner adds and keeps a step and reopens
- Then: every step is where it was last saved, for both accounts, and the last save counts
- And: no new version and no entry of the record of changes came from the arrangement saves

### TC-GA-166 – An independent copy, and refusals that write nothing (HR-016)
- Verifies: HR-016; REQ-GA-149, REQ-GA-150, REQ-GA-151
- Given: Firefox on a throw-away store with the golden graphs, `demo.one` and `demo.two`; the owner logged in
- When: the owner copies `step.write` of `cp2.multi` into `plan.b`, changes the step in `cp2.multi` and keeps; then tries the copy again and three copies whose target the check changes on the way (the same graph, a context graph, a kind the editor cannot change)
- Then: `plan.b` has one new version with the copied step and one entry, and the change of the source did not reach it
- And: each refusal is named in the form, and none wrote a version

### TC-GA-167 – Live store first, read-only when it is gone (HR-017)
- Verifies: HR-017; REQ-GA-153, REQ-GA-154, REQ-GA-156, REQ-API-102, REQ-API-104
- Given: Firefox; the backend reading a files copy with a files live store; the owner logged in
- When: the owner keeps a change; then the live store's folder is taken away, the page reloaded, "Try again" pressed; then the folder is put back and "Try again" pressed
- Then: after Keep the kept version is shown at once; with the folder away the page is read-only with its reason and a write sent anyway is refused with nothing written
- And: after the folder is back and "Try again" the controls are offered again

### TC-IF-104-33 – Golden 11: a step copied (corrected)
- Verifies: REQ-API-096, REQ-API-097, REQ-API-101
- Given: the golden store of IF-104 v3 on both mocks and on the files and PostgreSQL backends; no copy set
- When: the owner copies `step.write` of `cp2.multi` into `plan.b`, and later changes `step.write` in `cp2.multi`
- Then: `plan.b` has a new version with `step.write`, the same data and no connection, recorded as one `add_step` entry of an editor's record; the answer carries no `copy` key
- And: `cp2.multi` kept its versions, and its later change did not reach `plan.b`

### TC-IF-104-34 – Golden 12: copy refusals (corrected)
- Verifies: REQ-API-098, REQ-API-099, REQ-API-101
- Given: the store after TC-IF-104-33
- When: the owner copies `step.write` into `plan.b` again, into `cp2.multi`, and into `ctx.one` (also with an empty name)
- Then: name taken, same graph, and two kinds (`workflow`, `context`) are refused with their signals
- And: no version is written

### TC-API-096 – An earlier version copied under another name
- Verifies: REQ-API-096
- Given: the golden store on files and on PostgreSQL
- When: the owner copies `step.write` of `cp2.multi` version 2 into `plan.b` as `step.copy`
- Then: `plan.b`'s new version holds `step.copy` with version 2's data, no connection, authored by the owner
- And: `cp2.multi` has no new version

### TC-API-097 – One add_step entry in the target's record
- Verifies: REQ-API-097
- Given: the store after TC-IF-104-33
- When: the records of `plan.b` and `cp2.multi` are read
- Then: `plan.b`'s new record is an editor's record from version 1 with exactly one `add_step` entry: target `step.write`, before none, after the step's data, no reason
- And: `cp2.multi`'s records are unchanged

### TC-API-098 – Two kinds refused first
- Verifies: REQ-API-098
- Given: the golden store
- When: the owner copies into the context graph `ctx.one` with an empty name, with a name holding a slash, and an unknown step
- Then: each is refused as two kinds, naming both
- And: no version is written

### TC-API-099 – The other refusals of a copy
- Verifies: REQ-API-099
- Given: the golden store with two graphs of a kind without a profile and two of an unknown kind
- When: the owner copies between the two `demo` graphs, between the two `plan` graphs, with a name holding a slash, an unknown step and a step that is not a text; the second account copies once
- Then: each answer is the row's status and signal (not editable, unknown kind, invalid name, step not found, invalid step and target, not the owner)
- And: no version is written

### TC-API-100 – The rules as on route 9
- Verifies: REQ-API-100
- Given: a graph holding a transform step whose data the workflow rules refuse, written around the Storage layer
- When: the owner copies that step into `plan.b`, and the check sends `plan.b` with the step to route 9
- Then: both answers are the same refusal with the same rules
- And: `plan.b` keeps its versions

### TC-API-101 – The written graph moved into the copy
- Verifies: REQ-API-102, REQ-API-066 (changed)
- Given: a backend reading a copy, with a files live store and once with a PostgreSQL live store
- When: the owner saves, restores, saves an arrangement and copies a step
- Then: each answer says `copy: "moved"`, and its version is the copy's current version, with the record of changes and the arrangement as in the live store
- And: no other graph of the copy changed, and the copy lags by no graph

### TC-API-102 – A move that does not run is said
- Verifies: REQ-API-103
- Given: a backend reading a copy whose lock a sync in another process holds
- When: the owner saves `cp2.multi`; then the lock is released and a sync runs; then the same save without the lock, and on a backend with no copy
- Then: the save answers its version with `copy: "behind"`, the live store holds it and the copy not, the lag counts the graph and one log line says why
- And: after the sync the copy holds it; without the lock the answer says `moved`; without a copy there is no `copy` key

### TC-API-103 – No write while the live store does not answer
- Verifies: REQ-API-104
- Given: a backend reading a copy; the live store a closed database port, and once a missing folder
- When: the owner calls save, restore, arrangement save and copy
- Then: each answers that the store does not answer, and neither store changes
- And: the list and a graph are still read from the copy

### TC-API-066 (changed) – Writes go to the live store
- Verifies: REQ-API-066 (changed)
- Given: AC-006 with a copy set and no AutoSync; the move into the copy replaced by a stand-in that records its calls
- When: the owner saves `cp2.multi` on version 6, restores version 2, saves an arrangement and copies `step.write` into `plan.b`
- Then: each write is in the live store (versions 7 and 8, the arrangement, the copied step)
- And: the copy is unchanged entry by entry, and the stand-in was called once per write with the written graph

### TC-GA-057 (changed) – Keep sends a save and then the arrangement
- Verifies: REQ-GA-043 (changed) (its own requirements are EDIT's, in N-5)
- Given: EDIT's check as written: `cp2.multi` version 4 in edit mode, two changes, a reason for the second
- When: the owner keeps, then restores version 2
- Then: as before one save with the opened version and the two entries, then exactly one arrangement save
- And: over the whole check only reads, checks, that save, that arrangement save and that restore were sent

### TC-GA-072 (changed) – AC-1 in the browser, with the arrangement after Keep
- Verifies: REQ-GA-043 (changed) (its own requirements are EDIT's, in N-5)
- Given: EDIT's check as written
- When: the owner walks AC-1 and keeps
- Then: as before, except that Keep sent the save and then one arrangement save

### TC-GA-075 (changed) – The edit state, with demo.one and the live store away
- Verifies: REQ-GA-017 (changed)
- Given: EDIT's check with `demo.one` in place of `ctx.one`
- When: the owner goes through the same steps, opens `demo.one`, and at the end the store answer says the live store does not answer
- Then: the status bar says `read-only` on `demo.one` and while the live store does not answer, otherwise as before
- And: each time exactly one of the three words

### TC-GA-017 – Choosing a graph draws it (VIEW's, unchanged)
- Verifies: REQ-GA-021 (changed) (its own requirements are VIEW's, in N-5)
- Given: VIEW's protected check, as written in N-5's test spec
- When: it runs on the page with EDITPLUS's controls and the fix of TD-94
- Then: it passes unchanged; a single choice still draws its current version

### TC-GA-021 – The status bar on VIEW's page (VIEW's, unchanged)
- Verifies: REQ-GA-017 (changed) (its own requirements are VIEW's, in N-5)
- Given: VIEW's protected check, as written in N-5's test spec
- When: it runs with EDITPLUS's read-only notice in the page
- Then: it passes unchanged; VIEW's page says `read-only`

### TC-GA-024 – Marks only where attention is needed (VIEW's, unchanged)
- Verifies: REQ-GA-027 (changed) (its own requirements are VIEW's, in N-5)
- Given: VIEW's protected check, as written in N-5's test spec
- When: it runs with the new borders of REQ-GA-158
- Then: it passes unchanged; the one-word marks are as before

### TC-GA-029 – The left column of the hostile step (VIEW's, unchanged)
- Verifies: REQ-GA-037 (changed) (its own requirements are VIEW's, in N-5)
- Given: VIEW's protected check, as written in N-5's test spec
- When: it runs with the fix of TD-93
- Then: it passes unchanged; the hostile step shows its five fields in words

### TC-GA-039 – A whole session writes nothing before Keep (VIEW's, as A-211 left it)
- Verifies: REQ-GA-043 (changed)
- Given: VIEW's browser check as changed by A-211
- When: it runs with the "Save arrangement" button and the copy form in the page
- Then: it passes unchanged; a drag, the history and an editing session ended by Discard send only reads and checks

### SMOKE-EDITPLUS-001 – Live store, then the copy, on a throw-away database
- Verifies: REQ-API-102, REQ-API-104, HR-017 (measured)
- Given: the owner's host, the installed release, the owner's PostgreSQL server with his yes; a new database `mia_smoke` as the live store and a new folder as the copy
- When: a save, a restore, an arrangement save and a copy are sent five times each; then the database address is changed to a closed port and each write sent once more
- Then: each write is in `mia_smoke` and in the copy when it answers; the median time of each write is written to the deployment record
- And: with the database away every write is refused and the copy is unchanged; `mia_smoke` and the folder are dropped by name; MIA's own data is untouched

### SMOKE-EDITPLUS-002 – The living MVP writes only its own data
- Verifies: REQ-OPR-013
- Given: the living MVP just refreshed; the checksum of the release's data folder taken
- When: the owner keeps one change of `cp2.multi` and saves the arrangement in Firefox
- Then: the store answer says `shown: live` and the living MVP's volume holds the new version
- And: the release's data folder has the same checksum as before
