# Implementation log: G-V4.EDIT

Goal: G-V4.EDIT   Line of work: goal/v4.edit   Supervision: supervised (plan gate ticked by the owner)

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 Kinds and toolbox | done | see `git log` ("feat: T-01 kinds and toolbox") | TC-IF-104-28, 29 (mock, files, postgres); TC-API-071 to 074; `tests/test_graph_profiles.py` (3 unit tests) | TC-IF-104-30 to 32 stay red until T-02 |
| T-02 Guard, header fields, `change_header`, read path | done | see `git log` ("feat: T-02 guard, header fields, change_header, read path") | TC-IF-104-30 to 32 (mock, files, postgres); TC-API-075 to 078; TC-WFM-192 (files, postgres); TC-API-071 to 074, 079, 080 still green; `tests/test_graph_api_edit.py` (11 unit tests) | one VIEW unit test changed (deviation 1) |
| T-03 Viewer's editor interface, drawing | done | see `git log` ("feat: T-03 viewer's editor interface and drawing") | TC-GA-058 (3 runs); VIEW's node checks 15/15; VIEW's browser checks TC-GA-033 to 040 with TC-GA-039 before A-211 (3 runs); `tests/js` 244/244 | ran in parallel with T-02 on its own branch `goal/v4.edit.t03`; one addition to the interface, see open questions |
| T-04 Editor core | done | see `git log` ("feat: T-04 editor core") | TC-GA-052, 053, 055, 056, 057, 059 (page); TC-GA-054, 060 (3 runs); TC-GA-039 changed and VIEW's browser checks 8/8 (3 runs); TC-GA-058 (3 runs); VIEW's node checks 15/15; `tests/js` 262/262 | TR-EDIT-006 runs for TC-GA-055, 057, 059, 060 logged; two open questions need the owner (1, 2) |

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
