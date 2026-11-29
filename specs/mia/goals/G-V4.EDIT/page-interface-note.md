# Interface note: the editor in the graph app for the node and browser checks (proposal for Plan step 4, G-V4.EDIT)

Status: **approved** by the owner (2026-11-28, D-668; open question 2 decided by D-669). Inside the node N-5 (page code and test hooks); no contract in `contracts/`. It fixes the names the red tests TC-GA-052 to 073 use; a change after approval is a plan amendment. Pattern: `../G-V4.VIEW/page-interface-note.md` (D-443), which stays in force; this note adds to it.

## Why
The scenarios say what the page shows; the checks need the module a node test calls, how the editor reaches the viewer (finding 19, D-616 F19: one viewer with an editor interface), which elements a check reads, and how a browser check reads the working copy. TR-EDIT-004: node checks read DOM text and what the page hands to the drawing; TR-EDIT-005: browser checks wait on page state.

## 1. Modules (`graph_app/`, plain ES modules, no build step, REQ-GA-009)
| Module | Export | What it does |
|---|---|---|
| `editor.js` (new) | `createEditor({document, viewer, api})` | adds the editor to a viewer: Edit in the actions row, the side panel, Restore in the history; returns the controller below |
| `edit-model.js` (new; from round 05, re-written test-first) | pure functions | the working copy, its entries, forms and checks from a profile; unit tests in `tests/js/` (not protected) |
| `undo-stack.js` (new) | pure functions | undo and redo over working copies |
| `api.js` (changed) | `httpApi(fetchFn, base)` | adds `kinds()`, `toolbox()` (GET), `check(id, graph)` (POST), `save(id, {graph, expected_version, changes})` (PUT), `restore(id, version, reason)` (POST); a write sends `credentials: 'same-origin'` and `Content-Type: application/json`; a non-200 answer rejects with `{status, code, detail}` as before |
| `viewer.js` (changed) | `createViewer(...)` | unchanged arguments; the controller gets the editor interface (section 2) |
| `drawing.js` (changed) | `visDrawing(container, vis)` | adds `setConnecting(on)` and `onConnect(fn)` (section 4); a step handed with `fixed: true` (a saved place, REQ-GA-030) is released once the picture has settled, and a dropped step is not fixed, so both can be dragged again while physics is off (REQ-GA-064, D-618); what the viewer hands to `show` is unchanged (VIEW's TC-GA-026 stays) |
| `app.js` (changed) | – | `const viewer = createViewer(...); createEditor({document, viewer, api}); viewer.start()` |

### Editor controller (returned by `createEditor`)
| Method | Effect |
|---|---|
| `edit()` | opens an editing session on the shown current version (REQ-GA-056) and sends its one start check (REQ-GA-090, A-213); resolves after that check answered |
| `addStep(type)` | adds a step of that profile type; resolves to its new ID (REQ-GA-057) |
| `removeStep(id)`, `removeConnection(id)` | REQ-GA-058 |
| `connect(from, to)` | opens the connection form with both ends filled, as a drag does (REQ-GA-059); the form's own add or cancel finishes it |
| `undo()`, `redo()` | REQ-GA-063 |
| `keep()` | REQ-GA-065 to 067 |
| `discard()` | REQ-GA-068; resolves when the session is left or the owner said No |
| `restore(version)` | REQ-GA-070, 071 |
| `state()` | read-only: `{editing, working, entries, canUndo, canRedo}` (`working` the working copy `{description, nodes, edges}`, `entries` as sent with Keep) |

All methods that act return a promise that settles when the page has drawn the result and the check route has answered.

## 2. The viewer's editor interface (added to the viewer controller; finding 19)
| Method | Used for |
|---|---|
| `onOpened(fn)` | `fn(answer)` after `open` and `showVersion` with the read answer (route 4) |
| `onSelection(fn)` | `fn({step} or {connection} or {})` on every selection; the left column keeps its read-only content (REQ-GA-080) |
| `drawWorking(graph or null)` | draws a working copy in place of the stored version; `null` draws the stored version again |
| `positions()` | the drawing's places (for G-V4.EDITPLUS's arrangement save) |
| `reopen()` | reads the open graph's current version again (after Keep and Restore) |
| `guardLeaving(fn)` | `fn()` resolves to true or false; `open` and `showVersion` ask it first and do nothing on false (REQ-GA-069) |
| `decorateHistory(fn)` | `fn(item, version, current)` for every history entry after it is drawn (Restore beside it, REQ-GA-070) |
| `areas()` | `{actionsRow, leftColumn, picture}`: the elements the editor adds to |
| `onConnect(fn)` | `fn({from, to})` when a connecting drag of the drawing ends on another step (section 4, passed through; added by D-676) |
| `showEditState(word)` | writes the edit state `editing`, `editable` or `read-only` at the end of the status bar until another version is drawn (REQ-GA-017 changed, A-213; added by D-685) |

VIEW's checks stay green: none of these changes what the viewer shows without an editor.

## 3. Hooks in the page (attributes; the checks read only these and visible text)
- Actions row: `#edit-start` (Edit; `disabled` with the reason in `[data-kind-note]` beside it when the kind cannot be edited, REQ-GA-078), `#edit-undo`, `#edit-redo` (REQ-GA-081), `#restore-shown` ("Restore this version", REQ-GA-071). The `[data-later=EDIT]` line stays (VIEW's protected TC-GA-033 requires it; D-677), beside Edit.
- History: in each entry that is not current, `button[data-restore="<n>"]` (REQ-GA-070).
- Side panel: `[data-area=side-panel]` (aside, visible label "Editing") right of the picture, present only while editing; its parts in this order, each `[data-part=<name>]`: `rules`, `add-step`, `connect`, `form`, `changes`, `keep`, `discard` (REQ-GA-079).
  - `rules`: one `[data-rule="<rule>"]` per broken rule, its text holding the rule's text and its parts; `[data-rules-ok]` when none; `[data-rules-unchecked]` ("Not checked yet.") while the start check runs or after it failed (REQ-GA-090, added by D-685).
  - `add-step`: `select[data-add-type]` (one option per profile type, value the type, text its name) and `#add-step`.
  - `connect`: `select[data-connect=from]`, `select[data-connect=to]` (one option per working-copy step), one `[data-connect-field="<name>"]` per connection field, `#connect-add`, `#connect-cancel`.
  - `form`: heading naming the selection; one `[data-form-field="<name>"]` per field of its type (input for `text` and `number`, select for `choice`, textarea for `json`), inside a `label` whose text is the field's label; `textarea[data-other-fields]`; `[data-form-error="<name>"]`, `[data-form-error=need_one_of]`, `[data-form-error=other]` when a value is refused. A field is applied on its `change` event. A tool choice's option text is `<id> (<trust>, <lifecycle>)`.
  - `changes`: one `[data-change="<n>"]` per entry, with `input[data-reason="<n>"]`.
  - `keep`: `#edit-keep`, with `[data-keep-note]` ("Fix the rules above to keep") while disabled for a broken rule; `discard`: `#edit-discard`.
  - `[data-edit-message]` in the side panel: the conflict and refusals (REQ-GA-066, 067).
- Status bar (VIEW's `[data-area=status-bar]`; REQ-GA-017 changed, A-213): its text holds exactly one edit-state word, `editing`, `editable` or `read-only` (Terms of `requirements.md`).
- Left column while editing: `[data-edit-hint]` ("The form is in the side panel on the right.").
- Confirmation (REQ-GA-068, 069): an in-page `dialog[data-confirm]` with its question as text, `[data-confirm-yes]` and `[data-confirm-no]`; in-page so it takes the theme's tokens (REQ-GA-084). Leaving the page uses the browser's `beforeunload` while changes are not kept.
- Test hook (browser only, read-only): `window.graphEditTest = {working(), entries()}` beside VIEW's `window.graphViewTest`.

## 4. The drawing (additions to VIEW's section 3)
- `setConnecting(on)`: in edit mode a drag from one step to another is a connection, not a move.
- `onConnect(fn)`: `fn({from, to})` when such a drag ends on another step; a drag onto the same step calls nothing.
- The viewer calls both with `?.`, so VIEW's recording drawing keeps working; EDIT's helper extends it with `connect(from, to)`.

## 5. Stand-ins and runners
- `tests/helpers/graph_edit_page.mjs` (protected, new): `editorPageWith({mock, storage})` (VIEW's `pageWith` plus `createEditor`), `seededV3Mock(ids, {login})` (the v3 JS mock with VIEW's fixture graphs and the golden additions), `connectingDrawing()` (VIEW's recording drawing plus `connect`), `answerConfirm(root, yes)`, `setField(root, name, value)` (sets the value and dispatches `change`).
- `tests/helpers/edit_fixtures.py` (protected, new): the golden store additions `ctx.one`, `plan.b` and `put_unknown` (TR-EDIT-002); `tests/helpers/edit_demo_kind.mjs`: the kind `demo` (TR-EDIT-009).
- Node checks: `tests/acceptance/graph_edit_page.test.mjs`. Browser checks: `tests/acceptance/test_graph_edit_browser.py` with VIEW's server helper. Backend checks: `tests/acceptance/test_edit_backend.py`.

## Stub for step 4
`graph_app/editor.js` with `createEditor` throwing `Error('not written')`; `api.js`'s new methods throwing the same; route stubs in `graph_api_v2.py` for `kinds` and `toolbox` answering 501; `graph_profiles.py` (the profile table of N-2.1) with `kinds_answer()` raising `NotImplementedError`. Every node check then fails at its first call, the backend checks on the 501 or the missing guard, the browser checks at their first hook lookup.

## Open questions (with my proposal)
1. Names of modules, controller methods, viewer interface and hooks as above? Proposal: yes; Implement writes the page against them.
2. TR-EDIT-004 says the JS mock's `check` and refusals give "the reports of the real rule set". The v2 JS mock implements three of the eight workflow rules (`step_identity`, `connection_endpoints`, `cycle`), and a JS mock cannot run the Python rule set. Proposal: the v3 JS mock keeps those three; the page checks use only them (the cycle of TC-GA-055); the contract suite shows that the mock's report equals the real one for its golden graphs. TR-EDIT-004's text changes accordingly (comes back for the owner).

## History
- 2026-11-29: amendment A-213 (installed and approved (20974169, 6cab4776).) adds the start check to `edit()` and the edit-state word of the status bar; for the owner's review with A-213. Installed and approved  (20974169, 6cab4776).
- 2026-11-29 (Commit of G-V4.EDIT, D-685, Verify V-10 and V-11): `showEditState(word)` added to section 2 and the hook `[data-rules-unchecked]` to the `rules` part of section 3, as built in T-08; Approved by owner. 
