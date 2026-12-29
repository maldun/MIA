# Page interface note: the builder's additions to the editor (G-V4.BUILDER, REQ-GA-200 to 208)

**Status:** Draft (2026-11-29, written by the agent with the red tests of part 2, A-293; for the owner's look with them)
**Builds on:** EDIT's `page-interface-note.md` (the editor's hooks, the fake DOM, `editorPageWith`) and VIEW's (the viewer, the recording drawing). Nothing of theirs changes.

The node checks run the page on the fake DOM over the IF-104 v3 JS mock and the IF-106 JS mock (`tests/helpers/builder_editor_page.mjs`). They read only the hooks below, visible text and the requests the mocks receive.

## 1. Proposed items (REQ-GA-200, 201, 207)
| Hook | What it is |
|---|---|
| drawing: the node of an item whose `data.proposed` is set carries `shapeProperties: {borderDashes: true}` in the data of the drawing's `show` | the dashed outline |
| `[data-proposed]` in the detail panel of such an item, text "proposed" | the word in the panel |
| `#confirm-selected` | removes the mark of the selected items in the working copy (offered in edit mode) |
| `#confirm-all-proposed` | asks first: `dialog[data-confirm-all]` with the text "Confirm all N proposed items?" and the buttons `[data-answer=yes]`, `[data-answer=no]` |
| `editor.select(ids)` | the editor's selection, as EDIT's API selects steps (the drag selection of the page calls the same) |

## 2. Build from file (REQ-GA-202, 203, 204, 208)
| Hook | What it is |
|---|---|
| `#build-from-file` | the build part in the editor's actions row, shown for the current version of a context graph, also without an open session, so its summary survives the reload that ends a session (A-303, D-942) |
| `#build-file` (file input), `#build-model` (select, values `light` and `full`, default `light`), `#build-start` (button) | the field, the model and "build" |
| `#build-start[disabled]` with `[data-build-hint]` "keep or discard first" | while the working copy has unkept changes |
| `[data-build-warning]` with one `li` per passage, button `[data-build-warning-close]` | the instruction-like-text warning; the graph reloads only after it is closed |
| `[data-build-summary]` with the text "saved N, refused M", `[data-build-reasons]`, `[data-build-limit]`, `[data-build-unmeasured]` | the summary |
| `[data-build-refused]` (a `details` element) with one `tr` per refused proposal: kind, text, passage, reason | the refused list, collapsed |
| request | `POST /api/builder/runs` with FormData `file`, `graph`, `model`; then `GET /api/builder/runs/<run>` until `done` |

## 3. Source, original and confirmation (REQ-GA-205, 206, 211)
The hooks of the first three rows are shown in the panel of an item and, since A-315, in the panel of a connection (REQ-GA-211), in the same order before the stored text; for a connection `[data-original-field]` can only be `relation`.

| Hook | What it is |
|---|---|
| `[data-source-document]`, `[data-source-passage]` | the document and passage of an item from a build |
| `[data-passage-changed]` after its `[data-source-passage]`, text `changed: <document> → <passage>, …` (an empty side shown as `(nothing)`) | a passage whose mark entry is `changed` (REQ-GA-210, A-314); none for `verbatim` or when the mark has no `passage_match` |
| `[data-original]` with `[data-original-field=<name>]` marked `data-changed` | the original proposal beside the item when a field differs |
| `[data-confirmed-by]` with the text "confirmed by <user>" and `[data-confirmed-at]` | from the record of changes: who removed the mark, and when |
