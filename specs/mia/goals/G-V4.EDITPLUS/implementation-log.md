# Implementation log: G-V4.EDITPLUS

Goal: G-V4.EDITPLUS   Line of work: goal/v4.editplus   Supervision: supervised (plan gate signed by the owner, `17e45bd5`; A-270 installed at `26a396be`, tag `plan-baseline-editplus`)

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 Route 14 `copy-step` | done | see `git log` ("feat(api): T-01 route 14 copy-step") | TC-API-096 (files, postgres), 097 to 100; TC-IF-104-33, 34 (mock, files, postgres); `tests/test_graph_api_v2.py` 35/35 | TR-EDITPLUS-011 run logged; open questions 1, 2 |
| T-02 Writes to the live store, the move into the copy, the key `copy` | done | see `git log` ("feat(api): T-02 writes to the live store, the move into the copy") | TC-API-101 (files, postgres), 102, 103 (files, postgres); TC-API-066 (changed); `tests/test_web_app_live_store.py` 4/4 | TR-EDITPLUS-011 run logged; open questions 3, 4 |
| T-03 The viewer fixes | open | | | closes after REPLAY's merge (D-808) |
| T-04 Saving the arrangement | open | | | closes after REPLAY's merge (D-808) |
| T-05 The copy form | open | | | closes after REPLAY's merge (D-808) |
| T-06 Read-only, "Try again", the edit state, what the page writes | open | | | closes after REPLAY's merge (D-808) |
| T-07 AC walks in Firefox, packaging | open | | | |

## T-01: Route 14 `copy-step`

**What was done**
- `graph_api_v2.py`: `GraphWriter.copy_step` and the route `POST /api/v2/graphs/<id>/copy-step` (endpoint `copy_step`, a write: the guard's `Origin`, session, owner and store checks as for routes 9 to 11). Refusals in IF-104 v3's one order (A-270, D-804): `step`/`target` not texts, the two graphs (`not_found`; the source read at `version`, so an unknown version is `not_found` with `detail: version` here), `kinds_differ`, the target's `unknown_kind` / `not_editable` (route 9's guard `editable`), `name` (`invalid`), `same_graph`, the step (`not_found`, `step`), `name_taken`, then the rules and the record check through route 9's `_keep` (so TC-API-100's answer is route 9's by construction). The step is copied as `{id: name, data: deepcopy(data)}` with no connection; the record is kind `editor` with one `add_step` entry (`before` null, `after` the data, `reason` null).
- Reuse: no code of the prototype's copy-step route copied; the behaviour follows the v3 Python mock and the contract text, built on VIEW's and EDIT's `_keep`, `editable` and `read_graph`.
- `tests/test_graph_api_v2.py`: class `CopyStepRoute` (2 unit tests: the defaults name = step ID and version = current; an unknown target, an unknown source, an unknown version and a name that is no text, each writing nothing), written first and seen red (2 failures).
- `specs/mia/architecture.sysml`: `copyStepRoute` now `built`, module `graph_api_v2.py`. `bash tools/check_sysml.sh`: 4 files, 0 errors, 0 warnings; `python3 -I tools/check_sysml_model.py .`: OK.

**Tests green (my runs, feedback only, 2026-11-30, venv `mia312`, podman postgres:16 local):** `test_editplus_backend.py` class `CopyStep` 6/6 (PostgreSQL case ran, not skipped); `contract/test_if_104_v3_graph_api.py` 21/21 (TC-IF-104-33, 34 on mock, files, postgres); IF-104 v1 suite 10/10, v2 suite 33/33; `test_view_backend.py` 9/9; `test_edit_backend.py` 11/11; `test_graph_api_v2.py` 35/35; `node --test contract/test_if_104_v3_graph_api.test.mjs` 7 pass, 7 skipped (`[real]`), as at the red commit.
Regression: unit suite `discover -s tests` 2717 tests OK (5 skipped, 2 expected failures). `trace_check.py`: 594 ERROR lines, the known ones (EDITPLUS's and other goals' requirements reach the node files only at their merges, `plan.md` "At the merge"; BM-MIA-001, 002 without a TR); the new unit tests mark only REQ-API-096 and 099, which the protected checks mark already.
Still red, as expected (T-02's): TC-API-101 (files, postgres), 102, 103 (files) in `test_editplus_backend.py`; TC-API-066 (changed) in `test_transfer_backend.py`. TC-API-103's PostgreSQL case passes already.

**Deliberate defects (TR-EDITPLUS-011), `python tools/plant_defects.py specs/mia/goals/G-V4.EDITPLUS/defects/T-01.json --python <venv python>`, exit 0:**

| Defect | Failing checks | Result |
|---|---|---|
| the name checked before the kinds | `test_copy_refusals_write_nothing_files`, `_postgres` (TC-IF-104-34), `test_TC_API_098_two_kinds_refused_first` (TC-API-098); plus TC-API-101 (files, postgres), 102, 103 (files), which fail without the defect too (T-02's, see above) | CAUGHT, both named checks among the failing ones |

The tool has no baseline on this branch (REPLAY's baseline comes with its merge, D-808), so the four T-02 failures of the same file show in the row; the named checks are what count, and the v3 suite is green without the defect.

**Merge of `goal/v4`:** not needed for T-01.

**Open questions for the owner (recommended option first)**
(1 and 2 answered by D-910, owner 2026-11-30: both (a), as built.)
1. Route 14 with an unknown or non-integer `version` of the source: IF-104 v3 has no error row for it. Built: 404 `not_found` with `"detail": "version"` (as routes 4 and 10), checked with "the two graphs", before the kinds (as the v3 Python mock reads it). Options: (a) keep it and add the row to IF-104 v3 at a later joint amendment (recommended); (b) keep it unwritten (behaviour only in the code).
2. Route 14 while a copy is set reads the source step from the live store (the writer's store), not from the copy the read routes show. Options: (a) the live store, the master, so the copied data is what is kept there (recommended; T-02's write path names it); (b) the copy, as the page shows it.

## T-02: Writes to the live store, the move into the copy, the key `copy`

**What was done**
- `graph_api_v2.py`: the write routes 9, 10, 11 and 14 answer through `kept(action, graph_id)`: the write on the store the writes go to (as before: the live store while a copy is set); with a copy set the written graph (route 14: the target, the answer's `graph`) is then moved into the copy by `_moved`, which calls `graph_store_transfer.move_graph` looked up in the module when called (TR-EDITPLUS-005, page-interface note §3), and the answer gets `copy: "moved"`; a move that raises (the copy's lock, own versions in the copy, any other error) gives `copy: "behind"` and one log line naming the graph and why (REQ-API-103). A refusal raises before any move; without a copy no key. Route 13 `check` writes nothing and gets no key.
- `_opened` (the live store if it answers): a backend with a `root` folder that does not exist answers as not reachable (REQ-API-104, note §3), so routes 9, 10, 11, 14 answer 503 `store_unreachable` and the folder is not made; route 2 then says `live_reachable: false` too. `storage.py` and `storage_files.py` untouched.
- `create_graph_v2_blueprint` / `create_app`: keyword `log` (the line of a move that did not run; default the module's logger). `web_app.py` (one line, the copy branch of the blueprint) passes MIA's `logger.warning`, so the line lands in `mia.log` (TC-API-102); outside the "Touches" list by its letter, but it is the wiring of the copy's write path named there.
- REQ-OPR-013: `deploy/setup_cfg.compose.json` sets `"copy": ""` (no copy) and the main checkout's `deploy/setup_cfg.local.json`, which `deploy/deploy-current.sh` copies in, has no `copy` key: the living MVP runs without a copy; no change to `deploy/`.
- Reuse: no prototype code copied; the behaviour follows the requirements and A-270's checks, built on TRANSFER's `move_graph` unchanged.
- Unit tests: `tests/test_web_app_live_store.py` class `WritesWithACopy` (3: a refused write moves nothing; a refused move answers `behind` with one log line; a missing live folder is not reachable, nothing written), written first: 2 of 3 red (the `log` keyword missing; `live_reachable` true), the refusal case green from the start (no move existed). `tests/test_graph_api_v2.py` `CopySet.test_a_save_goes_to_the_live_store` changed: it held the approved text of REQ-API-066 before A-270 ("the copy stays at 1"); now the copy follows (3, 3) and the answer says `moved` (REQ-API-066 changed, REQ-API-102). Unprotected unit test.
- `specs/mia/architecture.sysml`: `liveStoreWrites` now `built`, modules `graph_api_v2.py`, `web_app.py`. `bash tools/check_sysml.sh`: 4 files, 0 errors, 0 warnings; `python3 -I tools/check_sysml_model.py .`: OK.

**Tests green (my runs, feedback only, 2026-11-30, venv `mia312`, podman postgres:16 local):** `test_editplus_backend.py` 11/11 (both classes; the PostgreSQL cases ran); `test_transfer_backend.py` 8/8 (TC-API-066 changed among them); `contract/test_if_104_graph_api.py`, `_v2_`, `_v3_` OK (TC-IF-104-33's answer without `copy` green); `test_view_backend.py`, `test_edit_backend.py` OK; `test_graph_api_v2.py` 35/35; `test_web_app_live_store.py` 4/4; `node --test contract/test_if_104_v3_graph_api.test.mjs` 7 pass, 7 skipped (`[real]`), as before.
Regression: unit suite `discover -s tests` 2720 tests, 1 failure: `test_checkout_untouched` saw `graph_api_v2.py` and `defects/T-02.json` change, because the defect run and the defects file were written while the suite ran (my overlap, not a product fault); re-run alone afterwards: OK. Otherwise green (5 skipped, 2 expected failures). `trace_check.py`: 594 ERROR lines, the same count as at T-01 (the known ones).
Smoke: `tests/smoke/smoke_editplus.py` without a target: exit 2, "cannot run: no server URL: give --server, MIA_SMOKE_DATABASE_URL or MIA_DATABASE_URL"; `tests/smoke/smoke_editplus_mvp.py` without arguments: exit 2, argparse's "the following arguments are required: --image, --live-volume" (TR-EDITPLUS-008, 009). Neither run against a target.

**Deliberate defects (TR-EDITPLUS-011), `python tools/plant_defects.py specs/mia/goals/G-V4.EDITPLUS/defects/T-02.json --python <venv python>`, every defect CAUGHT:**

| Defect | Failing checks | Result |
|---|---|---|
| the move skipped | TC-API-101 (files, postgres), TC-API-102 | CAUGHT, TC-API-101 among them |
| `copy: "moved"` without a move (a refused move answered `moved`) | TC-API-102 | CAUGHT |
| a write to the copy while the live store is away | TC-API-103 (files, postgres) | CAUGHT, both cases |

No baseline on this branch (REPLAY's comes with its merge, D-808); without a defect `test_editplus_backend.py` is all green, so no failure in the table fails without its defect.

**Merge of `goal/v4`:** not needed for T-02.

**Open questions for the owner (recommended option first)**
(3 and 4 answered by D-911, owner 2026-11-30: both (a), as built.)
3. A write that changes nothing (route 9 with the same content, `changed: false`; the same for 10) still runs the move and answers `copy: "moved"` (or `"behind"`). REQ-API-102 speaks of "a write that succeeds", REQ-API-103 of the key in every answer of the four routes while a copy is set. Options: (a) keep it: the answer always carries the key, and the move then also carries an earlier `behind` write of that graph (recommended); (b) no move and no key when nothing was written.
4. With a copy set and a files live store whose folder is missing, route 2 now answers `live_reachable: false` (the same `_opened` serves route 2 and the writes), as REQ-API-104's case needs for the page (TC-GA-167). Options: (a) keep it, the same answer as for a database that does not answer (recommended); (b) route 2 unchanged (`true`) and only the writes refused.

## T-03: The viewer fixes (TD-91 to TD-94), built 2026-12-11 (open: owner's look, TC-GA-160)
- Code: `graph_app/viewer.js` (status band `[data-status-band]` with one `[data-band-line]`, `say`/`fail`; a ticket `latestAsked` so only the graph or version chosen last is drawn, REQ-GA-021, REQ-GA-045), `graph_app/drawing.js` (untrusted: solid 2 px `--danger`; missing: dashed `--text-muted`; `graphViewTest.border(id)`, REQ-GA-158, 027), `graph_app/panel.js` (five trust fields for every processing or loop-controlling step, `untrusted` / "it is not in the toolbox" where trust data is missing, REQ-GA-037), `graph_app/graph.css` (band rule). Unit tests: `tests/js/graph-viewer-editplus-fixes.test.mjs`; `tests/js/graph-viewer-list.test.mjs` (REQ-GA-022 test changed to the band line, REQ-GA-045; a leftover of the first edit that broke the file was removed).
- Green (my runs, feedback only, 2026-12-11): TC-GA-161, 162, 164 (page); TC-GA-163 (browser); `tests/js` 390/390; VIEW's `graph_view_page.test.mjs` 15/15 and `test_graph_view_browser.py` 8/8.
- **Finding: TC-GA-160 cannot go green in T-03.** Its second half presses `#arrangement-save` (route 11), which is T-04's button (page-interface-note.md). The first half (route 4 failure named in the band) is covered by the unit test. TC-GA-160 and its defect "a failure leaving the band empty" therefore close in T-04; the plan's T-03 row lists it too early.
- Defects (`defects/T-03.json`, `plant_defects.py`, baseline = the 19 reds of T-04..T-06): "the last answer drawn instead of the last choice" → TC-GA-161 CAUGHT; "the untrusted border dashed" → TC-GA-162 CAUGHT; "the trust fields hidden without trust data" → TC-GA-164 CAUGHT. Runs without REPLAY's baseline file; the .mjs runner is in the tool already (merged).
- Open: the owner's Firefox look at REQ-GA-158 (light and dark, D-797); TC-GA-160 in T-04.

## T-04: Saving the arrangement, built 2026-12-11
- Code: `graph_app/api.js` (`saveArrangement(id, positions)`, route 11 PUT), `graph_app/editor.js` (`#arrangement-save` in the actions row for the owner on the current version, also while editing and for a kind the editor cannot change, hidden on an earlier version and during a playback or comparison; one request with `viewer.positions()`; band line "Arrangement saved: N places." only for the button; after a successful Keep one save with the places read before the graph is read again, sent after route 9 answered, none after a refused Keep; a failure says "The arrangement could not be saved: <reason>." through `viewer.fail`, after the re-reading that empties the band), `graph_app/viewer.js` (`playing()` and `onPlayed(fn)` so the editor reads REPLAY's state without touching `replay.js`). `arrangement.js` unchanged. Unit tests: `tests/js/graph-arrangement-save.test.mjs`.
- REQ-GA-145: the code is there (the button follows the viewer's played-graph state, which REPLAY's `drawPlayed` sets in a playback and a comparison); TC-GA-145 stays skipped per TR-EDITPLUS-010.
- Green (my runs, feedback only, 2026-12-11): TC-GA-140 to 144 and TC-GA-160 (`graph_editplus_page.test.mjs`); TC-GA-057 (`graph_edit_page.test.mjs`); TC-GA-072 (`test_graph_edit_browser.py`, 11/11); `tests/js` 392/392; `graph_view_page.test.mjs` 15/15, `graph_replay_page.test.mjs` 23/23, `test_graph_view_browser.py` 8/8, `test_graph_replay_browser.py` 9/9.
- Still red (T-05, T-06): `graph_editplus_page.test.mjs` TC-GA-146 to 151, 153 to 159 (13); `graph_edit_page.test.mjs` TC-GA-075.
- Defects (`defects/T-04.json`, `plant_defects.py`, baseline = those 13 reds): "only the dragged steps sent" -> TC-GA-141, "the arrangement sent before route 9 answers" -> TC-GA-143, "after a refused Keep" -> TC-GA-143, "the button on an earlier version" -> TC-GA-144, "a failure leaving the band empty" -> TC-GA-160; all CAUGHT with the named check.
- Finding: after Keep the save must go before the graph is read again, else the reading would draw the new steps at the solver's places and the saved arrangement would miss their drop places (the demonstrator "a step added and kept keeps its place"). Covered by TC-GA-143.

## T-05: The copy form, built 2026-12-11
- Code: `graph_app/editor.js` (`[data-copy-form]` in the left column after the selection, for the owner outside an editing session on a selected step of the shown stored version, current or earlier; `select[data-copy-target]` with the first option "no target" (value ""), then the other graphs of the source's kind when that kind is editable (route 3's list, route 12's `editable`); `input[data-copy-name]` with the step's ID; `#copy-step` inactive until a target is chosen; one route 14 request with step, target, name and the shown version; the band line `Copied "x" into t as "y": t is now version n.` through `viewer.say`, the source graph stays shown; a refusal in words in `[data-copy-message]`, target and name stay; exports `copyDone`, `copyRefusal`; all as `textContent` and field values), `graph_app/api.js` (`copyStep`, route 14 POST). `panel.js` and `viewer.js` unchanged (the form is put after the viewer's `.selection` element by the editor). Unit tests: `tests/js/graph-copy-form.test.mjs` (4), written first (red: no export).
- Route 3's list is read when another graph is opened, not for each version shown: a read per version broke VIEW/REPLAY's TC-GA-103 ("the replay part only reads" lists the routes allowed).
- Green (my runs, feedback only, 2026-12-11): TC-GA-146 to 151 (`graph_editplus_page.test.mjs`); TC-GA-152 (`test_editplus_browser.py`); `tests/js` 396/396; `graph_edit_page.test.mjs` all but TC-GA-075 (T-06, red as before); `graph_view_page.test.mjs`, `graph_replay_page.test.mjs` green; `test_graph_edit_browser.py` 11, `test_graph_view_browser.py` 8, `test_graph_replay_browser.py` 9 all OK.
- Still red: TC-GA-153 to 158 (T-06), TC-GA-075 (T-06), browser TC-GA-166 and 167 (T-07). 
- Findings: (1) `test_context_browser.py` TC-GA-051 AC 1 fails: it expects one PUT after Keep, now two (route 9, then T-04's arrangement save, REQ-GA-143); not caused by T-05 (the form sends nothing on Keep); the protected test needs a decision. (2) TC-GA-166 (T-07) stops at its third rewritten refusal (demo.two `n1` into demo.one, `not_editable`): the message did not hold the reason `NO_PROFILE`; `copyRefusal` prints `detail.reason` for `not_editable`, so the answer of the real backend for that rewritten request is to be looked at in T-07 (not examined here).
- Defects (`defects/T-05.json`, `plant_defects.py`): "a step ID set as HTML" -> TC-GA-152 CAUGHT (Python); "targets not filtered by editability" -> TC-GA-147 CAUGHT (Node). Baseline = the reds above.
