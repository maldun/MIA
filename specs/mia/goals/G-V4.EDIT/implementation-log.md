# Implementation log: G-V4.EDIT

Goal: G-V4.EDIT   Line of work: goal/v4.edit   Supervision: supervised (plan gate ticked by the owner)

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 Kinds and toolbox | done | see `git log` ("feat: T-01 kinds and toolbox") | TC-IF-104-28, 29 (mock, files, postgres); TC-API-071 to 074; `tests/test_graph_profiles.py` (3 unit tests) | TC-IF-104-30 to 32 stay red until T-02 |
| T-02 Guard, header fields, `change_header`, read path | done | see `git log` ("feat: T-02 guard, header fields, change_header, read path") | TC-IF-104-30 to 32 (mock, files, postgres); TC-API-075 to 078; TC-WFM-192 (files, postgres); TC-API-071 to 074, 079, 080 still green; `tests/test_graph_api_edit.py` (11 unit tests) | one VIEW unit test changed (deviation 1) |
| T-03 Viewer's editor interface, drawing | done | see `git log` ("feat: T-03 viewer's editor interface and drawing") | TC-GA-058 (3 runs); VIEW's node checks 15/15; VIEW's browser checks TC-GA-033 to 040 with TC-GA-039 before A-211 (3 runs); `tests/js` 244/244 | ran in parallel with T-02 on its own branch `goal/v4.edit.t03`; one addition to the interface, see open questions |
| T-04 Editor core | done | see `git log` ("feat: T-04 editor core") | TC-GA-052, 053, 055, 056, 057, 059 (page); TC-GA-054, 060 (3 runs); TC-GA-039 changed and VIEW's browser checks 8/8 (3 runs); TC-GA-058 (3 runs); VIEW's node checks 15/15; `tests/js` 262/262 | TR-EDIT-006 runs for TC-GA-055, 057, 059, 060 logged; two open questions need the owner (1, 2) |
| T-05 Restore, forms from the profile, kinds the editor cannot change | done | see `git log` ("feat: T-05 restore, forms from the profile, kinds the editor cannot change") | TC-GA-061 to 065 (page); T-04's page checks still green (11/11); TC-GA-054, 058, 060, 073 and now TC-GA-072 (4 runs); VIEW's node checks 15/15, browser checks 8/8 (3 runs); `tests/js` 270/270 | TR-EDIT-006 run for TC-GA-064 logged; open questions 1 to 8 |
| T-06 Layout B, look, keyboard, owner only, text | done except two checks blocked (stop condition, see T-06) | see `git log` ("feat: T-06 layout B, look, keyboard, owner only, text") | TC-GA-066, 068, 070, 071 (3 runs); TC-GA-067's in-view part; TC-GA-054, 058, 060, 072, 073 still green; page checks 11/11; VIEW's browser checks 8/8 (3 runs), node checks 15/15; `tests/js` 276/276 | TC-GA-067 (Tab part) and TC-GA-069 red: the protected checks expect Tab to wrap past the page's end, headless Firefox does not (proposed A-212); TR-EDIT-006 (TC-GA-070) and TR-EDIT-008 (TC-GA-071) runs logged; open questions 1 to 7 |
| T-07 AC-1 and AC-2 end to end, smoke check, packaging | done | see `git log` ("feat: T-07 walks, smoke check, packaging") | TC-GA-072, 073 (3 runs before A-212, 3 after); `test_graph_edit_browser.py` 11/11 in 3 of 3 runs after A-212 (`0dc5bc6e`), TC-GA-067 and 069 included; TC-API-079, 080 still green; SMOKE-EDIT-001 green on a local throw-away server; unit suite 2667 tests; `tests/js` 276/276 | no product change (the walks found no difference); TR-EDIT-006 run for TC-GA-072 logged; the release image holds the new modules |
| T-08 One check at Edit, the status bar's edit state (A-213) | done | see `git log` ("feat(graph-app): T-08 one check at Edit, the status bar's edit state") | TC-GA-074, 075 (page); page checks 13/13; `test_graph_edit_browser.py` 11/11 (3 runs); VIEW's browser checks 8/8 (3 runs), node checks 15/15; IF-104 v1 10/10, v2 33/33, v3 15/15; `tests/js` 279/279; unit suite 2667 tests OK | TR-EDIT-006 runs for TC-GA-074 and 075 logged; open questions 1 to 4 |

## T-01: Kinds and toolbox

**What was done**
- `graph_profiles.py`: the profile table (workflow entry of TR-EDIT-001 with the `master` tool message corrected, D-663; `context` fixed as REQ-API-072, D-602; a kind without a profile not editable, REQ-API-071, ASM-11). `kinds_answer()` reads `graph_rule_set.kinds()` on every call and hands out deep copies of the profiles.
- `graph_api_v2.py`: route 12 answers `graph_profiles.kinds_answer()` (already an open route, so it answers while the store is down); route 13 `GraphReader.toolbox_entries()` from the Toolbox's `offer()` (retired left out) and `look_up()` (trust, lifecycle), `controller` for IDs starting with `control.`. The 501 stubs are gone.
- `tests/test_graph_profiles.py` written first and seen red (3 errors): the registry read at call time, a caller cannot change the table, the two tool fields' filter and message.
- `specs/mia/architecture.sysml`: `graphApiV2` modules now `graph_api_v2.py`, `graph_profiles.py`; doc notes T-01's part. `check_sysml.sh` and `check_sysml_model.py` OK.

**Tests green (my runs, feedback only):** `test_edit_backend.py` Kinds, ToolboxRoute 4/4; `test_if_104_v3_graph_api.py` TC-IF-104-28, 29 on mock, files and postgres (6/6; the other 9 cases are T-02's and fail as expected); IF-104 v1 suite OK; IF-104 v2 suite 33/33; `tests/test_graph_api_v2.py` OK; `test_graph_view_files.py` 2/2; `test_view_backend.py` 9/9 (second run, see below).

**Regression set (2026-11-28):** unit suite `discover -s tests` OK (2652 tests, 5 skipped, 2 expected failures); `node --test "tests/js/*.test.mjs"` 233 pass, 0 fail.

**Deliberate defects (TR-EDIT-006 names no T-01 check; run once each, then restored):**

| Defect | Check | Result |
|---|---|---|
| route 13 lists every transform, retired ones too | TC-API-074 | fails |
| a kind without a profile gets the workflow profile | TC-API-073 | fails |
| the registry read once at import time | TC-API-073 | fails (error: `KeyError: 'demo'`) |

**Environment notes**
- The first run of the IF-104 v2 suite reported `FAILED (errors=1)` (only the summary line was kept); the second run was 33/33 OK. Cause not known; probably the podman lock below.
- `test_view_backend.py`: 8/9, the PostgreSQL case of TC-API-021 errored in `core_stores._server_url` because `podman image exists` timed out after 120 s. Another project's session was running a `podman build` (sagemath) at that time and held podman's image lock. Not caused by T-01 (no store code changed); after the lock was gone the re-run was 9/9 OK.

**Traceability:** `trace_check.py` reports REQ-API-069 to 073 as unknown for the test markers of `test_edit_backend.py` and `test_graph_profiles.py`: EDIT's requirements move into the node files at the merge (`plan.md`, "At the merge"). No other new finding.

## T-02: The guard, header fields, `change_header`, the read path

**What was done**
- `graph_api_v2.py`:
  - `GraphWriter.editable()`: the one guard of save and restore. It runs first in both, so the body is not looked at yet (after session, `Origin` and owner, which the blueprint's guard checks). It reads the stored header's kind and looks it up in `graph_profiles.kinds_answer()` (ASM-12: the same answer as route 12). A kind not in the answer is 422 `unknown_kind` with `kind`; a kind that is not editable is 422 `not_editable` with `kind` and `reason` (REQ-API-074, 075). A graph that is not stored stays 404.
  - `sent_graph()`: after the shape check, a sent `categories`, `relations` or `budget` for a kind without header fields is 400 `bad_request` with the first such `field` in contract order. Only `context` has header fields (`KIND_HEADER_FIELDS`, as in the v3 mock). For a context graph a sent header field is taken (REQ-API-076). This applies to check and save.
  - `header_of()` / `content()`: the description and the kind's header fields count as content.
  - `derive()`: one `change_header` per changed field after the step and connection entries, description first, `null` for an absent side (REQ-API-077).
  - `apply_change()`: plays back `change_header`, but only for a header target of the graph's kind and only from its stored `before` (as V-4 for steps). `editor_entries()` now compares the description and header too (REQ-API-078). `change_header` is in `EDITOR_OPS`.
- `graph_model.py`: `read_graph` of a kind outside `MEMBER_TABLES` takes each pinned member from the first known table that holds it (`graph_nodes`/`context_nodes`, `graph_edges`/`context_edges`) and returns the stored kind. Every kind other than `workflow` now carries `kind` (before, only `context` did). A pin found in no table is `StorageError("not_found", detail=<record ID>)` (REQ-WFM-172). Known kinds read as before.
- `tests/test_graph_api_edit.py` (new, 11 unit tests) was written first and seen red (4 failures, 2 errors): the guard before a broken restore body, 404 kept, header field on check of another kind, shape before header field, the order and `null` of derived header entries, a false `before` of a header entry, a header entry for a field the kind lacks, a header entry without the change, a member in `context_nodes`, a member in no table.
- `specs/mia/architecture.sysml`: the docs of `graphApiV2` and `workflowGraph` updated to say what T-02 built.

**Tests green (my runs, feedback only):** `test_edit_backend.py` 11/11 (TC-API-071 to 080, TC-WFM-192 on files and postgres); `test_if_104_v3_graph_api.py` 15/15 (TC-IF-104-28 to 32 on mock, files and postgres); `test_view_backend.py` 9/9; IF-104 v1 suite 10/10; IF-104 v2 suite 33/33; `tests/test_graph_api_v2.py` 33/33; `tests/test_graph_model_{context,read,rule_set,save}.py` 7, 5, 9, 7 OK; `tests/test_graph_profiles.py` 3/3; `tests/test_graph_api_edit.py` 11/11.

**Regression set (2026-11-28):** unit suite `discover -s tests`: 2663 tests, 5 skipped, 2 expected failures, 1 failure: `test_checkout_untouched` (D-169) found `implementation-log.md` changed. That was this log, which I edited while the suite ran, not a test leaving a file. `tests/test_checkout_untouched.py` re-run alone with the tree untouched: OK. `node --test` not run: T-02 touches no JS (`graph_app/`, `tests/js/` belong to T-03).

**TR-EDIT-006 runs (once each, on a copy of `graph_api_v2.py`, restored from that copy afterwards; `diff` empty, the file passed 11/11 again):**

| Defect | Check | Result |
|---|---|---|
| guard removed (`editable()` returns at once) | TC-API-075 | fails: odd.plan and ctx.one give 422 `invalid` / 409 `conflict` / a restore instead of `unknown_kind` / `not_editable` (2 subtests) |
| header entries not compared (play-back result takes the sent description and header) | TC-API-078 | fails: the list without `change_header` is kept as version 5 with 0 entries instead of 422 `changes_do_not_match` |
| route 9 checks the rules of another kind (`context`) than the stored one | TC-API-080 | fails: save answers 422 `refused` instead of `rules_broken` for step_kind, adjacency, single_writer, stop_limit (4 subtests) |

**Findings**
- F-1 (planned, round 05 finding 7): `read_graph` of an unknown kind raised `KeyError`. Covered by TC-WFM-192 and the unit tests `test_a_member_is_taken_from_the_known_table_that_holds_it` and `test_a_member_in_no_known_table_is_refused_naming_it`.
- No new finding outside the plan.

**Deviations**
1. `tests/test_graph_api_v2.py` (unit, not protected): `test_a_new_description_is_a_version_without_entries` asserted VIEW's `entries: 0` for a description-only save. REQ-API-077 replaces that behaviour (A-226 §3, golden 15). The test is renamed `test_a_new_description_is_a_version_with_one_header_entry`, expects `entries: 1` and carries REQ-API-077 as well. No protected check expected 0.
2. A `change_header` entry is checked against its stored `before`, and its target must be the description or a header field of the stored kind. The contract does not say this; the v3 mock does not check `before`. The real backend follows v2's V-4 rule for steps. Stricter than the mock: an editor list with a wrong `before` is `changes_do_not_match`.

**Open questions for Verify**
- The real backend gives `kind` for every kind other than `workflow` in `read_graph`, as IF-104 v2's graph shape says (`kind` present only for a kind other than `workflow`). Before T-02 it gave `kind` for `context` only. Nothing else read it.
- When several header fields are sent for a kind without them, the first in contract order (`categories`, `relations`, `budget`) is named. The requirement names "the field" only.
- The header fields of a context graph are taken by check and save, but the Storage layer cannot keep them until G-V4.CONTEXT (IF-301 v6). Save of `context` is refused by the guard until then, so this is not reachable through route 9 yet.

**Traceability:** as at T-01, `trace_check.py` reports EDIT's REQ IDs (now also REQ-API-074 to 078, REQ-WFM-172 in `tests/test_graph_api_edit.py`) as unknown until the merge moves them into the node files.

## T-03: The viewer's editor interface and the drawing

Branch `goal/v4.edit.t03` (from `goal/v4.edit` at `c3c676ba`), in parallel with T-02; only page files, no Python file.

**What was done**
- `graph_app/drawing.js` (REQ-GA-064, D-670): a dropped step is no longer given `fixed`; the steps handed with `fixed: true` (a saved place) and the dropped ones are "held": fixed only while the solver runs and released once the picture has settled (the solver is off then, so they stay). Switching the arrangement on holds them again while it settles, so REQ-GA-032 still holds with the arrangement on. What the viewer hands to `show` is unchanged (TC-GA-026 stays).
- `drawing.js`: `setConnecting(on)` (the library then drags neither steps nor the view) and `onConnect(fn)`: the ends are the steps under the pointer at the drag's start and end (`getNodeAt`); a drag onto its own step or onto empty space calls nothing, and a connecting drag is not reported as a drop. Checked once on the real vendored vis-network in Firefox with a throw-away probe (not kept): a -> b reported once, the self-drag nothing, a not moved; with connecting off the same drag moved a by 80 px.
- `graph_app/viewer.js`: the editor interface of `page-interface-note.md` section 2: `onOpened` (after open, showVersion and reopen), `onSelection` (selectStep, selectConnection, selectNothing, so also picture clicks and the step list), `drawWorking(graph | null)` (the working copy at the places the picture shows, new steps placed by the solver, missing ends drawn as missing steps, the step list from the working copy, selection of its steps through VIEW's `selectStep`; connecting on; `null` draws the stored version, connecting off), `positions`, `reopen` (asks no guard), `guardLeaving` (asked by open and showVersion, so also by previous and next), `decorateHistory`, `areas`. Listeners are lists; without an editor nothing is called and the page is VIEW's.
- `tests/js/graph-drawing-scheme.test.mjs` line 54 changed test-first (D-670, A-211 note): a dropped step is held without `fixed` (title names REQ-GA-064).
- New unit tests, written first and seen red (11 of 11 failing, line 54 failing too): `tests/js/graph-drawing-edit.test.mjs` (4: saved place released after settling; dropped step not fixed and held while the arrangement settles; connecting drag; connecting off is a move), `tests/js/graph-viewer-editor.test.mjs` (7: one per interface method group, plus the connect hand-over).
- `specs/mia/architecture.sysml`: `editorCore` doc names what T-03 built, status `partly`. `check_sysml.sh` and `check_sysml_model.py` OK.

**Tests green (my runs, feedback only):** TC-GA-058 (`test_graph_edit_browser.py`, only its case) red before (second drag ended 100 px short: "a dropped step must not stay fixed"), then green in 3 of 3 runs, and once more after the tidy; `node --test tests/acceptance/graph_view_page.test.mjs` 15/15; VIEW's browser checks in their pre-A-211 form (`goal/v4`'s `test_graph_view_browser.py`, run unchanged from a temporary copy with its `__file__` set to the repository's path so the helpers resolve) 8/8 (TC-GA-033 to 040) in 3 of 3 runs; the current file's TC-GA-033 to 038 and 040 7/7 once; the current TC-GA-039 (A-211) fails at `#edit-start`, as expected until T-04; `node --test "tests/js/*.test.mjs"` 244/244.

**Findings:** none beyond what the task names (REQ-GA-064's defect reproduced by TC-GA-058 and by line 54 before the fix).

**Deviations**
- The viewer controller has one method more than section 2's table: `onConnect(fn)`, `fn({from, to})` when the owner drags from one step to another while a working copy is drawn. Section 4 says the viewer calls the drawing's `setConnecting` and `onConnect`, but `createEditor` gets only `{document, viewer, api}`, so the editor can hear a connecting drag only through the viewer; section 2 names no method for it. I chose the drawing's own name; connecting is switched by `drawWorking` (on with a working copy, off with `null` and on every stored drawing), which matches section 4's "in edit mode".

**Open questions for Verify**
1. The added `onConnect` of the viewer (above): the owner to confirm the name, or a plan amendment to section 2 (D-668 fixed the names). No protected check uses it; T-04's editor will. **Settled: the owner kept the name (D-676, 2026-11-28); section 2 of `page-interface-note.md` lists it.**
2. TR-EDIT-006 names no T-03 check, so no deliberate-defect run was due; TC-GA-058 was seen failing on the unfixed drawing (above).

## T-04: The editor core

**What was done**
- `graph_app/undo-stack.js` (new): undo and redo over the session's states (`start`, `push`, `undo`, `redo`, `canUndo`, `canRedo`), pure; a new state drops what could be redone (REQ-GA-063).
- `graph_app/edit-model.js` (new, round 05's module rewritten): `profileOf` (the kinds answer), `workingCopy`, `addStep` (free ID, the type's start content), `removeStep` (its connections' entries first, then the step), `removeConnection`, `addConnection` (only filled fields), `changeData` (step or connection), `fieldText` / `fieldValue` (a field's path into `data`, ASM-10). Entries are IF-104 v2's `{op, target, before, after, reason}` without `n`.
- `graph_app/editor.js`: `createEditor({document, viewer, api})` with the controller of section 1 (`edit`, `addStep`, `removeStep`, `removeConnection`, `connect`, `undo`, `redo`, `keep`, `discard`, `restore`, `state`). Edit, Undo, Redo in the actions row; the side panel with its seven parts and `[data-edit-message]`; the left column's `[data-edit-hint]`; a check (route 8) after every change, undo and redo, an older answer never replacing a newer one; Keep offered after the session's first change while the last check answered with no broken rule, else `[data-keep-note]`; Keep with `expected_version` and the entries with their reasons, then `reopen`; conflict and refusals said, the session unchanged; Discard and the viewer's `guardLeaving` ask through the in-page `dialog[data-confirm]`; `beforeunload` while changes are not kept. Drag connect through the viewer's `onConnect` (D-676).
- `graph_app/api.js`: `kinds` (GET route 12), `check`, `save`, `restore` (JSON with `credentials: 'same-origin'`); `toolbox` stays T-05's stub.
- `graph_app/app.js`: the editor added to the viewer; `window.graphEditTest = {working(), entries()}`.
- Unit tests in `tests/js/`: `graph-undo-stack.test.mjs` (2, written with the module), `graph-edit-model.test.mjs` (8, seen red: module missing), `graph-api-edit.test.mjs` (3, seen red 3 of 3 on the stubs), `graph-editor.test.mjs` (5: Edit only on the current version of an editable kind; an older check answer does not win; `keep()` with a broken rule sends nothing; a check that does not answer is said; `beforeunload`; written before `editor.js`, first run after it: 4 failed on a missing `after` of the fake DOM, then green); `graph-app-files.test.mjs` lists the two new modules.
- `specs/mia/architecture.sysml`: `editorCore` doc and modules name T-04's files. `check_sysml.sh` and `check_sysml_model.py` OK.

**Tests green (my runs, feedback only):** `graph_edit_page.test.mjs` TC-GA-052, 053, 055, 056, 057, 059 (6/6); still red, later tasks': TC-GA-061 to 065 (T-05: Restore buttons, forms with other fields, checks, toolbox choice, kind note). `test_graph_edit_browser.py` TC-GA-054, 058, 060 in 3 of 3 runs; the whole file once: TC-GA-073 also green; red: TC-GA-066 to 071 (T-06: layout B, sticky Keep, colours, keyboard, owner only, text of the changes list) and TC-GA-072 (needs T-05's `textarea[data-other-fields]`). `test_graph_view_browser.py` 8/8 (TC-GA-033 to 040, TC-GA-039 changed) in 3 of 3 runs; `graph_view_page.test.mjs` 15/15; `node --test "tests/js/*.test.mjs"` 262/262.

**TR-EDIT-006 (each guard taken out once; the check must fail)** — `editor.js` copied before, restored after each run, sha256 equal before and after (`ef788412…`), then tidied once (`keep()` catch, no change of behaviour) and all checks re-run.

| Check | Guard taken out (one edit in `editor.js`) | Result |
|---|---|---|
| TC-GA-055 | Keep never disabled: `offer(panel.keep, true)` | failed: Keep offered before the first change (expected false, actual true) |
| TC-GA-057 | a save sent on every change: `api.save(...)` in `apply()` | failed: 3 saves instead of 1 |
| TC-GA-059 | the working copy cleared on a refusal: history reset to the stored version in `keep()`'s catch | failed: `state()` after the conflict not deep-equal to before |
| TC-GA-060 | Discard and leaving without confirmation: `mayDrop()` returns true (used by Discard and `guardLeaving`; `beforeunload` left in) | failed: `dialog[data-confirm]` not found at the first Discard |

**Findings**
1. Contradiction (stop condition, owner to decide): `page-interface-note.md` section 3 says "The `[data-later=EDIT]` line goes", but VIEW's protected TC-GA-033 (not changed by A-211) asks for exactly one `[data-area=actions-row] [data-later=EDIT]` line. Removing it turned TC-GA-033 red in 3 of 3 runs; the line stays (comment in `editor.js`), so it now stands beside Edit and reads "Adding and changing steps and connections comes with G-V4.EDIT." Proposal: an amendment of TC-GA-033 (written outside the implementing session, TR-EDIT-007), then the editor removes the line. **Settled: the line stays, the note is corrected (D-677, 2026-11-28).**
2. Ambiguity (owner to decide): REQ-GA-067 says a refused restore is named "in the side panel", but Restore is offered only outside an editing session (REQ-GA-070, 071), when there is no side panel. The refusal is shown in the actions row (`p.edit-message`, `role=alert`); TC-GA-059 reads the page's text, so it passes either way. **Settled: T-04's behaviour kept, REQ-GA-067's text corrected and back to Draft (D-678, 2026-11-28).**

**Deviations**
- T-04 does parts the plan gives T-05 or T-06, because T-04's checks need them: `api.kinds()` (REQ-GA-057 needs the profile); a minimal form of the selected step or connection (the profile's fields as input, select or textarea, applied on `change`, "not JSON" and "not a number" beside the field) because TC-GA-039 changes `var.in`'s value through `[data-form-field="value"]`; T-05 adds the other-fields text, `need_one_of`, `above`, `whole`, `required` and the toolbox choice. The controller's `restore(version)` (TC-GA-057 and 059 call it; the buttons are T-05's). `[data-edit-hint]` (REQ-GA-080) at no cost.
- A "Remove step" / "Remove connection" button in the form part: REQ-GA-058 removes "the selected" item, the interface note names no hook for it.
- The side panel is placed after the picture in the grid without a rule of its own (`graph.css` is T-06's): it takes an implicit row below, and the picture is lower while editing.

**Open questions for Verify** (behaviour users see that no requirement states)
1. Findings 1 and 2 above.
2. Texts: "No rule is broken."; a rule as `<rule>: <text> (<parts>)`; conflict "The graph changed to version N meanwhile. Nothing was kept; your changes are still here."; "<Keep|Restore> was refused: …" with the rules, the reason or the record check; "The rules could not be checked (<code>); Keep waits for a check."; the changes list as "added step data.1" and so on; buttons "Edit", "Undo", "Redo", "Add step", "Add connection", "Cancel", "Keep", "Discard", "Remove step", "Yes", "No"; labels "Type", "From", "To"; "Select a step or a connection to change it."; placeholder "reason (optional)".
3. A new step's ID is `<type>.<n>` (the smallest free n from 1), a new connection's `e<n>`.
4. Keep stays offered after the session's first change even when every change is undone (REQ-GA-062's criterion: "after Undo Keep is enabled"); such a Keep sends a save that the backend answers `changed: false`, and the page leaves edit mode.
5. Keep is also disabled while the check of the last change has not answered, or when it failed.
6. Edit sends no check: the session starts with an empty report (REQ-GA-056's "empty rule report").
7. Undo and Redo are hidden outside an editing session; Edit is disabled during one.
8. TR-EDIT-006's TC-GA-060 run took out both confirmations at once (one function); `beforeunload` was left in, the check failed before reaching it.

## T-05: Restore, forms from the profile, kinds the editor cannot change

**What was done**
- `graph_app/edit-model.js`: `kindOf` (a read graph without `kind` is a workflow graph, as IF-104 v2 says; `profileOf` already defaulted so in T-04); `fieldValue` now also refuses a value against its field's `required`, `above`, `whole` and `object`, with the field's `message` when the profile gives one (REQ-GA-074); `groupProblem` (a `need_one_of` group with none of its fields, asked only when a field of that group was typed); `otherFields` / `withOtherFields` (the keys no field names, a nested key that no path names stays; typed back, the form's fields are kept at their paths, so `type` changed there switches the form, D-662); `choiceOptions` (fixed `options`, or the entries of the `list` answer matching every key of `filter`, as `<id> (<trust>, <lifecycle>)` after an empty one; a stored value outside them stays choosable, REQ-GA-075); `changeData` compares contents independent of key order.
- `graph_app/edit-panel.js` (new; round 05's module rewritten): `fieldControl` (T-04's control moved here, choices from `choiceOptions`), `itemForm` (heading, one field per field of the type or of the connection, the other-fields text for a step, `[data-form-error=<name>|need_one_of|other]`, Remove), `option` (sets an option's value as the property: the fake DOM does not reflect the attribute, the browser does both). It names no kind, type or field.
- `graph_app/editor.js`: `button[data-restore]` in each history entry but the current one (through `decorateHistory`), `#restore-shown` for an older version, both only outside a session and for an editable kind (REQ-GA-070, 071); Edit takes the buttons out of a history already open and Discard or Keep brings them back; the kind note `[data-kind-note]` beside Edit for a kind that is not editable or not in the kinds answer (REQ-GA-078); the lists a profile's fields name are read when a session starts (`LIST_SOURCES`: `toolbox` -> `api.toolbox()`); the form is built again only when the selection or the working copy changes, so a refused value stays visible with its reason; while a restore is written the viewer's guard answers false (see finding 1).
- `graph_app/api.js`: `toolbox()` reads route 13 (the stub is gone).
- Unit tests in `tests/js/`, written first and seen red (module export missing; toolbox stub throwing): `graph-edit-forms.test.mjs` (5: field checks with and without message, `need_one_of`, other fields and the merge, choice options from a list with filter, key order); `graph-api-edit.test.mjs` +1 (route 13). `graph-editor.test.mjs` +2 written after the code (a history Restore click restores only and Edit takes the buttons out of an open history; lists read once per session, an unreadable toolbox leaves the stored value); each seen failing once against a build without its guard (the `restoring` guard taken out; Restore buttons kept in edit mode), then restored (`cmp` equal). `graph-app-files.test.mjs` lists `edit-panel.js`.
- `specs/mia/architecture.sysml`: `editorCore` doc names T-05's part, modules add `graph_app/edit-panel.js`. `check_sysml.sh` and `check_sysml_model.py` OK.

**Tests green (my runs, feedback only):** `graph_edit_page.test.mjs` 11/11 (TC-GA-052, 053, 055 to 057, 059, 061 to 065). `test_graph_edit_browser.py`: whole file twice, then TC-GA-054, 058, 060, 072, 073 twice more (4 of 4 runs green); TC-GA-072 turned green with the other-fields text. Still red, T-06's: TC-GA-066 (layout B: the side panel is not right of the picture), 067 (Keep not in view, tab order), 068 (form field colours in dark), 069 (keyboard path), 070 (Edit shown to the second account), 071 (the changes list does not show the step's name). `test_graph_view_browser.py` 8/8 in 3 of 3 runs; `graph_view_page.test.mjs` 15/15; `node --test "tests/js/*.test.mjs"` 270/270.

**TR-EDIT-006 (TC-GA-064, one workflow word in the panel's code path)** — `edit-panel.js` copied before (sha256 `7be6fda9…`), the other-fields label changed to "other fields of the data step (JSON) ", TC-GA-064 run once: **failed** (`"data step" in the side panel`); the copy put back, sha256 equal, `diff` empty.

**Findings**
1. The fake DOM has no `stopPropagation`, so the click on a history entry's Restore button also reaches the entry's own click (show that version). In the browser `stopPropagation` stops it; on the fake DOM the restore and the read of version 2 raced. The editor's leaving guard answers false while a restore is being written, which is right in the browser as well (nothing else is shown while a version is written). Covered by `graph-editor.test.mjs` "Restore beside a history entry restores only".
2. The fake DOM does not reflect an option's `value` attribute into the property; T-04's options were built with the attribute, so their `.value` was `''` on the fake DOM. Now set as the property (`option()`); covered by TC-GA-063, 064.

**Deviations:** none from the plan's Touches. `tests/js/fake-dom.mjs` was not changed (finding 1, 2 solved in the page code).

**Open questions for Verify** (behaviour users see that no requirement states)
1. Texts: the kind note "Kind: <kind>. <reason>" (and "The kinds of graphs could not be read." when the kinds answer failed); "Restore" beside a history entry; "<label> is needed.", "<label> must be above <n>.", "<label> must be a whole number.", "<label> must be a JSON object.", "The other fields must be a JSON object.", a group without message "One of <paths> is needed."; the other-fields label "other fields (JSON)"; the form heading "step <id>" / "connection <id>".
2. `required`, `above`, `whole` are asked only of the field typed; `need_one_of` only when a field of the group was typed. A type change through the other-fields text is taken even when the new type's required fields are empty (TC-GA-062 needs the processing form to appear); the rule report and the backend's closed-type check then name what is missing.
3. Changing `type` in the other-fields text keeps the old type's form values at their paths (a data step's `value` then shows in the processing step's other fields).
4. A text field with only spaces counts as empty for `required`; without `required` it is stored as typed.
5. The connection form of the Connect part does not apply the field checks (`required`, a choice) before adding; the connection's own form does after selection.
6. A stored choice value outside the offered options stays choosable whether or not the field says `keep_unknown`.
7. The lists (toolbox) are read when a session starts, once per session; a list that cannot be read leaves only the empty and the stored value, without saying why.
8. `LIST_SOURCES` maps the profile's `list: "toolbox"` to route 13: the only list name the page knows, as an interface name (IF-104's route), not a kind, type or field; a list name it does not know gives a choice with only the stored value.

## T-06: Layout B, look, keyboard, owner only, text

**What was done**
- `graph_app/editor.js`: the editor's controls (Edit, Undo, Redo, the kind note, "Restore this version", the history's Restore buttons, the in-page confirmation) go into the page only when route 1 answers `owner: true` (`api.me()`, read once when the editor is made; a failed answer counts as not the owner); `edit()` and `restore()` do nothing otherwise (REQ-GA-086). The backend's own refusal of a non-owner (REQ-API-032 to 034) is unchanged and stays the guard for writes. For the owner the actions row is moved in the document before the left column, so Tab goes Edit, Undo, Redo, the step list, the picture, the side panel (REQ-GA-083, D-672); the grid still places it under the picture, so nothing moves on screen. During a session Edit is no longer `disabled` (that took it out of the Tab order) but `aria-disabled="true"` and does nothing. The side panel is placed after the picture with the class `editing` on the root (the grid's third column) and has `tabindex="-1"`: Firefox otherwise makes the scrolling panel itself a tab stop before its first control. Keep and Discard sit in one footer (`.edit-buttons`) so both stay in view (REQ-GA-082). A connection's entry in the changes names its ends: "added connection e7 from <from> to <to>", as text (REQ-GA-087; TC-GA-071 needs the step's name there).
- `graph_app/graph.css`: layout B (`#app.editing`: a third column `minmax(20rem, 26rem)` right of the picture spanning band to actions row, as the prototype's CP24 layout B); the rule report sticky at the panel's top and the Keep/Discard footer sticky at its bottom (F14, the prototype's values); the side panel's fields, buttons, the actions row's buttons and the confirmation styled from the tokens only (REQ-GA-084: before, Firefox's own dark field colour `rgb(43, 42, 51)` showed in the form fields). No colour literal (TC-GA-068's pattern).
- `graph_app/index.html`, `edit-panel.js`: unchanged (the grid needed no new element; the form part needed nothing for T-06).
- `tests/js/graph-editor-layout.test.mjs` (6 tests), written first and seen red (4 of 6; the source check and the owner's Edit were green from the start): the second account gets no editing control and `edit()` opens nothing; the owner gets Edit and the history's Restore buttons; the document order of the areas without and with a session and the `editing` mark; a connection's ends in the changes as text; the editor modules name no `innerHTML`, `outerHTML`, `insertAdjacentHTML` or `document.write`; Edit stays a tab stop during a session (`aria-disabled`) and choosing it again changes nothing.
- `specs/mia/architecture.sysml`: `editorCore` doc names T-06's part, modules add `graph_app/graph.css`. `check_sysml.sh` and `check_sysml_model.py` OK.

**Tests (my runs, feedback only):** `test_graph_edit_browser.py`, three whole runs: 9 of 11 green each time (TC-GA-054, 058, 060, 066, 068, 070, 071, 072, 073); TC-GA-067 passes its in-view part (rule report and Keep inside the scrolled panel) and fails at the Tab part, TC-GA-069 fails, both for the reason below. `graph_edit_page.test.mjs` 11/11; `test_graph_view_browser.py` 8/8 in 3 of 3 runs; `graph_view_page.test.mjs` 15/15; `node --test "tests/js/*.test.mjs"` 276/276.

**Stop condition: TC-GA-067 (Tab part) and TC-GA-069 assume that Tab wraps (protected check, not changed).** Both checks walk the page with Tab only and need to get from the side panel back to the start of the page: `focus_trail` waits for the focus to return to `body` ("from the address bar"), `reach` Tabs forward to the step list and to Undo after working in the side panel, which come before it (REQ-GA-079, 083 fix that order). In headed Firefox a Tab past the last control goes to the browser's toolbar and the next one to the page's start. In Playwright 1.64.1's headless Firefox 157 it does not: the focus stays on the last control (probe: a data-URL page with three controls, Tab six times gives `x a b b b b`; on the graph page the focus stays on `#history-open`). So the checks cannot pass on any page that keeps REQ-GA-079's and 083's order, short of a focus trap in the page, which I did not build (it would keep keyboard users from the browser's toolbar). Feedback run with the emulation proposed below (a throw-away runner outside the repository that patches only `page.keyboard.press`; the protected file unchanged): TC-GA-067 and 069 green in 3 of 3 runs.
- Proposed amendment A-212 (for the owner; the change of a protected check is written outside this session, TR-EDIT-007): in `test_graph_edit_browser.py`, a Tab that leaves the focus on the same element (outside a list) counts as reaching the address bar: the check then puts the focus on the body (`body.tabIndex = -1; body.focus(); body.removeAttribute('tabindex')`), so the next Tab starts at the page's beginning, as headed Firefox does; `focus_trail` records that as `body`. Seen in a probe: after this, Tab goes to the page's first control.

**TR-EDIT-006 (TC-GA-070, Edit shown to every account)** — `editor.js` copied before (sha256 `965451075e05…`), `if (!me?.owner) return;` changed to `if (!me) return;`, TC-GA-070 run once: **failed** (`{'#edit-start': 1, '#edit-undo': 1, ...} != {}`); the copy put back, `cmp` equal, sha256 equal.

**TR-EDIT-008 (TC-GA-071, `innerHTML` from one field)** — the change entry's text set with `li.innerHTML` (the step and connection names), TC-GA-071 run once: **failed** (`'<img src=x onerror=alert(1)> step "quoted" & more' not found in 'Changes\nadded connection e7 from  step "quoted" & more to var.out'`: the `img` became an element); the copy put back, `cmp` equal, sha256 equal.

**Findings**
1. Firefox makes a scrolling box a tab stop of its own; the side panel took the focus before its first control (TC-GA-067's `panel-first`). Covered by `tabindex="-1"` on the panel; the check itself (TC-GA-067, with the wrap emulation) covers it, no node test (the fake DOM has no focus order).
2. A `disabled` Edit leaves the Tab order, so REQ-GA-083's "Edit, Undo, Redo" in edit mode needs Edit focusable during the session. Covered by `graph-editor-layout.test.mjs` "during a session Edit stays a tab stop".
3. In headless Firefox, Tab does not wrap (the stop condition above); removing the focused element makes the next Tab start at the page's beginning (seen in the probe, not used by the page).

**Deviations:** none from the plan's Touches (`editor.js`, `graph.css`; `index.html` and `edit-panel.js` not needed). The editor reads route 1 itself (a second GET `/api/v2/me` beside the viewer's): the viewer does not keep the answer and has no interface method for it; adding one would be a new interface name (page-interface-note.md section 2), so I did not.

**Open questions for Verify** (behaviour users see that no requirement states)
1. During a session Edit stays visible and focusable, marked `aria-disabled`, greyed, and does nothing.
2. The changes name a connection's ends: "added connection <id> from <a> to <b>" (also for removed and changed connections).
3. Layout B's widths: the side panel column 20 to 26 rem; in edit mode the picture gets narrower (REQ-GA-079 fixes only the width outside edit mode); the side panel spans the rows from the band to the actions row.
4. When route 1 cannot be read the page shows no editing control (as for another account), without saying why.
5. The side panel is not a tab stop of its own: it scrolls with the focus moving through its controls, or with the mouse.
6. The status bar still says "read-only" while a session runs (VIEW's text, REQ-GA-017); the `[data-later=EDIT]` line still says that editing comes with G-V4.EDIT beside a working Edit (D-677).
7. Undo and Redo are disabled (not `aria-disabled`) when there is nothing to undo or redo (REQ-GA-081), so Tab skips them then; REQ-GA-083's order holds with both enabled, as TC-GA-067 arranges.

**Optional feedback slice (the owner, not a gate):** open the branch's page in Firefox on a throw-away store with the fixture graphs (anna is the owner, ben the second account):

    cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit && /home/maldun/prog/Python/venvs/mia312/bin/python -c 'import sys; sys.path.insert(0, "tests/helpers"); import graph_view_server as g; s = g.start(); print(s.url + "/graph/"); input("Enter stops the server ")'

Open the printed address; the page says "Not logged in": in the browser console (F12) run `fetch("/api/login", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({user: "anna", password: "pw-anna"})}).then(() => location.reload())`. Open `cp2.multi`, choose Edit; dark and light follow the system, or set `localStorage.setItem("mia.theme", "dark")` (or `"light"`) in the console and reload. Logging in as `ben` / `pw-ben` shows the page without editing controls.

## T-07: AC-1 and AC-2 end to end, the smoke check, packaging

**What was done**
- No product file changed: the walks of TC-GA-072 (AC-1) and TC-GA-073 (AC-2) found no difference, so there was no finding to cover.
- Walks (my runs, feedback only): `test_graph_edit_browser.py` three whole runs at `ba7bb976`: TC-GA-072 and 073 green in 3 of 3, 9 of 11 each time, the two reds TC-GA-067 (Tab part) and 069, as in T-06. A-212 was then installed by the owner (`0dc5bc6e`, the test file's Tab emulation); three more whole runs: 11 of 11 in 3 of 3. `test_edit_backend.py` 11/11 (TC-API-079, 080 included), before and after A-212.

**TR-EDIT-006 (TC-GA-072, a save on every change)** — `editor.js` copied before (sha256 `965451075e05…`); in `redrawAndCheck` (the check after each change, undo and redo) a line added after the check: `api.save(s.id, {graph: present().working, expected_version: s.version, changes: entriesSent()})`, its refusal ignored. TC-GA-072 run once: **failed** (`[data-area=side-panel] is still shown` after Keep: the saves sent during the walk had already written versions, so the page's own Keep met a changed graph). The copy put back, `sha256sum -c` OK, `git diff -- graph_app/` empty.

**SMOKE-EDIT-001 (TR-EDIT-010)** — on a local throw-away server, never the live store: a runner outside the repository (`/tmp/t07_smoke/run_smoke.py`, not kept) started `tests/helpers/graph_view_server.py` (real provider `graph_api_v2.create_app` and `graph_app/` on a throw-away files store with the fixture graphs; anna the owner, ben the second account; plain HTTP on 127.0.0.1 at a free port). The two cookies were made in the browser: for each account a fresh headless Firefox context (Playwright) opened `/graph/` and sent `POST /api/login` from the page (`fetch` with `{user, password}`, as the T-06 feedback slice describes), both answered 200; the `mia_session` value was read from that context's cookie jar and given to the smoke script as `MIA_SMOKE_OWNER_COOKIE` (anna) and `MIA_SMOKE_GUEST_COOKIE` (ben), never printed. Then `python tests/smoke/smoke_edit.py --url http://127.0.0.1:<port> --page /graph/` (the protected script unchanged): `GET /api/v2/kinds as the owner: 200, editable {"workflow": true, "context": false}`; `page as the second account: editor controls []; requests other than GET []`; **`SMOKE-EDIT-001 green`**, exit 0. The server and its folders removed afterwards. On the target (Deploy) the operator logs in through the browser instead, as TR-EDIT-010 says.

**Packaging** — no other `podman build` running (`pgrep`; only shell wait loops matched). `podman build --pull=never -f deploy/Containerfile -t localhost/mia:g-v4-edit-check .` from the worktree at `ba7bb976` (the command of `deploy/build.sh` with a check tag; `build.sh` itself needs a release tag). Inside the image, `/opt/mia/MIA/graph_app/`: adapter.js, api.js, app.js, arrangement.js, drawing.js, edit-model.js, edit-panel.js, editor.js, graph-view.js, graph.css, history.js, index.html, list-filter.js, panel.js, problems.js, settings.js, step-marks.js, store-note.js, theme.js, tokens.css, undo-stack.js, vendor, viewer.js; `/opt/mia/MIA/graph_profiles.py` present. sha256 of `editor.js`, `edit-model.js`, `undo-stack.js`, `edit-panel.js`, `graph_profiles.py` in the image equal to the worktree's. `deploy/compose.yaml` serves `/opt/mia/MIA/graph_app` as a folder, so the page modules come with it. The check image removed (`podman rmi`), no release tag touched.

**Whole suite (my runs, feedback only)**
- `python -m unittest discover -s tests` (venv `mia312`): 2667 tests, 5 skipped, 2 expected failures, 1 failure: `test_checkout_untouched` saw `specs/mia/amendments/A-212-note.md` and `tests/acceptance/test_graph_edit_browser.py` change during the run, which was the owner's A-212 commit landing in the worktree meanwhile, not a test's leftover; that module re-run alone on the clean tree: OK.
- `node --test "tests/js/*.test.mjs"` 276/276; `node --test tests/acceptance/*.test.mjs` 26/26; `node --test tests/acceptance/contract/*.test.mjs` 39 pass, 0 fail, 29 skipped (by design: their real sides run in the Python contract suites, in the image, or in Godot).
- Python acceptance after A-212: `test_graph_edit_browser.py` 11/11 (3 runs); `test_edit_backend.py` 11/11; `test_graph_view_browser.py` 8/8; `test_view_backend.py` 9/9; IF-104 v1 10/10, v2 33/33, v3 15/15 (files and PostgreSQL, nothing skipped).
- The two reds expected while A-212 was pending (TC-GA-067's Tab part, TC-GA-069) are green since `0dc5bc6e`; no red left.

**Findings:** none.

**Deviations:** none. Implement is not marked done in the goal's Phases table (left to the hand-over after the owner has seen T-07).

**Open questions for Verify:** none new.

## T-08: One check at Edit, the status bar's edit state (A-213, D-681, D-682)

**What was done**
- `graph_app/editor.js`: `edit()` ends with `redrawAndCheck()`, so the stored graph goes once to route 8 through REQ-GA-061's path (the same newest-answer guard) and `edit()` resolves after its answer (REQ-GA-090). A session has `checked`: until a check answered, the rules list holds neither a `[data-rule]` nor `[data-rules-ok]` but `[data-rules-unchecked]` "Not checked yet." (open question 1). `showOffers()` hands the edit state to the viewer: `editing` during a session, `editable` for the owner where Edit is offered (the current version of an editable kind), `read-only` otherwise (REQ-GA-017 changed). It now awaits the kinds only while they are not known, so the word follows a newly drawn version in the same turn (open question 3).
- `graph_app/store-note.js`: `graphStatus(shown, editState = 'read-only')` ends in the word it is given; VIEW's page without an editor still says `read-only` (TC-GA-021).
- `graph_app/viewer.js`: editor interface method `showEditState(word)` (open question 2); every newly drawn version (`draw()`) writes `read-only` until the editor says otherwise.
- Unit tests written first and seen red: `tests/js/store-note.test.mjs` (the word at the end, `read-only` by default), `tests/js/graph-viewer-editor.test.mjs` (`showEditState`, a newly drawn version says `read-only` again), `tests/js/graph-editor.test.mjs` (a start check that does not answer: session open, no `[data-rules-ok]`, no `[data-rule]`, "could not be checked", Keep disabled).
- Before starting: A-213's install commit `20974169` present; TC-GA-074, 075 red, the other 11 page checks green.

**TR-EDIT-006 (TC-GA-074, 075)** — `sha1sum` of `editor.js` and `store-note.js` taken; each defect planted from a copy, `node --test tests/acceptance/graph_edit_page.test.mjs` run once, the copy put back.
- Start check removed (`edit()` drew and rendered without `redrawAndCheck()`, the T-07 code): TC-GA-074 **failed**; TC-GA-052 failed too (it expects `[data-rules-ok]` right after `edit()`, which without a check now says "Not checked yet."); 11 pass.
- Status word fixed to `read-only` in `graphStatus`: TC-GA-075 **failed**; 12 pass.
- Restored: `sha1sum -c` OK for both files; the page checks 13/13 again.

**Tests green (my runs, feedback only, not verification)**
- `graph_edit_page.test.mjs` 13/13 (TC-GA-074, 075 included); `graph_view_page.test.mjs` 15/15 (TC-GA-021 unchanged).
- Node suite: `tests/js/*.test.mjs` 279/279; `tests/acceptance/*.test.mjs` 28/28; `tests/acceptance/contract/*.test.mjs` 39 pass, 0 fail, 29 skipped (by design, as in T-07); all together 375 tests, 346 pass, 0 fail, 29 skipped.
- IF-104 v1 10/10, v2 33/33, v3 15/15 (TC-IF-104-32 included; mock, files and PostgreSQL, nothing skipped).
- `test_graph_edit_browser.py` (Firefox) 11/11 in 3 of 3 runs; `test_graph_view_browser.py` 8/8 in 3 of 3 runs.
- Unit suite `python -m unittest discover -s tests` (venv `mia312`), after the browser runs, not at the same time: 2667 tests OK (4 skipped, 2 expected failures), no failure or error.

**Findings:** none in the code beyond the task; the failing start check is covered by the new unit test in `graph-editor.test.mjs`.

**Deviations:** none from T-08's bounds; no protected file, backend file or Status line touched.

**Open questions for the re-verify**
1. The text before a check answered (and after a start check that did not answer) is "Not checked yet." with `[data-rules-unchecked]`; REQ-GA-090 says only what the panel must not say. Behaviour only in the code (P25): the owner may want the words in REQ-GA-090 or the panel part of `page-interface-note.md`. A failing start check uses REQ-GA-061's message ("The rules could not be checked (...); Keep waits for a check.") and Keep stays disabled.
2. The viewer's editor interface has a new method `showEditState(word)`; `page-interface-note.md` section 2 (outside T-08's files) does not list it yet, as with T-03's `onConnect`.
3. `showOffers()` no longer waits a turn when the kinds are known; Edit, Restore and the kind note thus follow a newly drawn version at once too (all page and browser checks green).
4. A-213's note still shows `Approval: [ ]`, and REQ-GA-090, REQ-GA-017 (changed), TR-EDIT-001, 004, 007 still say `Status: Draft`; the install commit `20974169` is the owner's, so T-08 went ahead as the start prompt says. The Status lines and the box are the owner's.
