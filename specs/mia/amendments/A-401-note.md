# A-401: plain drag moves, Shift-drag connects in edit mode (G-V4.CTXQUALITY, slice S1b, 2026-12-29)

Status: proposed (the owner installs it; nothing is installed). Patch: `specs/mia/amendments/A-401.patch` (5 files); installer: `tools/apply_amendment_a401.sh`.

- From: FB-029 (nothing could be moved or found in edit mode on a built graph) and the owner's decision in the S1b group review of 2026-12-29: REQ-GA-219 (plain drag moves), REQ-GA-220 (Shift-drag connects), REQ-GA-221 (the hint).
- Changes finished and merged G-V4.EDIT: REQ-GA-059 (D-617) is superseded by REQ-GA-219 and REQ-GA-220; TC-GA-054 changes.
- Approver: a named person; `tools/apply_amendment_a401.sh --do --approved-by "<name>"` refuses to run without one.

## What it changes
1. `tests/js/graph-drawing-edit.test.mjs`: the case "while connecting a drag from one step to another calls onConnect and moves nothing" (about line 81) now says: with connecting on, a Shift-drag calls `onConnect` and moves nothing; a plain drag is a move, no `onConnect`, and the library drags steps and view (`dragNodes`, `dragView` true). The test's `drag` helper takes `shiftKey` (the library's event as `event.srcEvent.shiftKey`). The case "with connecting off" stays.
2. `tests/acceptance/test_graph_edit_browser.py`: TC-GA-054 drags with Shift held (`drag(..., shift=True)` presses Shift for the whole drag); the outside-edit-mode part is unchanged; the marker names REQ-GA-220 and REQ-GA-060 in place of REQ-GA-059.
3. `tests/helpers/graph_edit_page.mjs`: the mock's `connect(from, to, shiftKey = true)`. The default keeps every caller of the one-argument form as it was; no suite calls `connect` of the drawing mock today. `setConnecting(on)` and `onConnect(fn)` keep their names and meaning, so the other suites that stub them (`replay_*`, `graph-replay-*`, `graph-viewer-editor`) need no change.
4. `specs/mia/goals/G-V4.EDIT/requirements.md`: History line of REQ-GA-059 (superseded; its Status is the owner's to set). `test-spec.md`: TC-GA-054 row and case (changed).

## Searched and not changed (no assertion conflicts)
- `tests/js/graph-view.test.mjs:71`: `dragNodes` true is the default of `visOptions` and stays true in the new design.
- `tests/acceptance/graph_edit_page.test.mjs`, `context_edit_page.test.mjs`: they call the editor's `connect(from, to)` (the page's own way), never the drag; no assertion on `connecting` or `dragNodes`.
- `tests/js/graph-viewer-editor.test.mjs:90`: expects `setConnecting` calls `[false, true, false]`; holds if the API keeps its calls.
- `tests/js/graph-edit-model.test.mjs:89` names REQ-GA-059 in its title (an added connection gets a free ID): not about the gesture; marker left.
- TC-GA-058 and the EDITPLUS drags (`test_editplus_browser.py`) drag steps in the viewer or onto empty ground, not onto a step in edit mode.

## Checks run before this proposal (scratch copy of the tree, no model)
- `git apply --check` of the patch on the worktree: clean.
- Node: `graph-viewer-editor`, `graph-view`, `graph_edit_page`, `context_edit_page`, `builder_edit_page`, `graph_editplus_page`, `graph-replay-list` pass (79 tests: 77 pass, 1 skipped, 1 red, the one below).
- `graph-drawing-edit.test.mjs`: the changed case fails red (the drawing still connects on a plain drag): the state the Implement phase turns green.
- Browser file: Python syntax only; Firefox was not run.

## Not in it (comes next)
- The new S1b red tests (TC-GA-215: plain drag moves, no form; the same without Shift opens no form; the hint of REQ-GA-221).
- The drawing (`graph_app/drawing.js`), the hint, REQ-GA-219 to 221 in the page: Implement phase.

## Open for the owner
- REQ-GA-220's "Verified by" names TC-GA-215 only; the changed TC-GA-054 also verifies it (CTXQUALITY's `requirements.md` is not in this patch).
- Which key event the drawing reads (`event.srcEvent.shiftKey` of vis-network's `dragStart`) is the test's assumption; the Implement phase may use another if the test is changed with it.

## Install
Look: `bash tools/apply_amendment_a401.sh`. Install: `bash tools/apply_amendment_a401.sh --do --approved-by "<name>"`.
