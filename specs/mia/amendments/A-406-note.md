# A-406: the red tests of slice S1b (G-V4.CTXQUALITY, 2026-12-29)

Status: proposed (the owner installs it; nothing is installed). Patch: `specs/mia/amendments/A-406.patch` (3 new files); installer: `tools/apply_amendment_a406.sh`.

- From: the red-test step of S1b: TC-API-104, TC-API-105, TC-GA-213 to 216 of `test-spec.md` under TR-CTQ-019 to 025. TC-IF-104-36 to 38 are A-400's.
- Adds only new files under `tests/acceptance/`; no existing file, helper or mock changes. The page checks use A-400's v4 mock and EDIT's and VIEW's helpers as they are.
- Approver: a named person; `tools/apply_amendment_a406.sh --do --approved-by "<name>"` refuses to run without one.

## What it adds
1. `tests/acceptance/test_create_backend.py`: TC-API-104 (real provider on the golden store, owner and guest: create, 409, IDs, race of two posts, guest, no session, foreign Origin, record of changes) and TC-API-105 (kinds `plan`, `nonsense`, test kind `strict`, `workflow`, `context`; route 1 limit 50 and 20, ID limit 20, the refused option values and 10). The options go only through a `setup_cfg.json` of a copy of the checkout that `web_app` reads in its own process (TR-CTQ-023, as VIEW's TC-API-018).
2. `tests/acceptance/graph_ctxquality_page.test.mjs`: TC-GA-213 (New graph button, form, create, refusals, guest) and TC-GA-214 (labels at limit 50 and 20, state and ID in the panel, workflow labels as before), on the fake DOM over the v4 JS mock. Holds the fixture `ctx.names` (all three connections).
3. `tests/acceptance/test_graph_ctxquality_browser.py`: TC-GA-215 (plain drag moves a step and the view; plain and Shift on the same two steps; Shift outside edit mode; the hint) at 1500 x 900, TC-GA-216 at 1280 x 800, Firefox on the real page and backend.

## Overlap with A-401 and A-402 (not repeated)
- TC-GA-215: the Shift-drag that opens the form, confirm and cancel, and the drag onto the same step are TC-GA-054 as changed by A-401. Here: what moves, that a Shift-drag does not move `var.in`, the Shift-drag outside edit mode, the hint.
- TC-GA-216: the areas by label, the lines RUN and SEARCH (one line, no control) and no `[data-later=EDIT]` or `[data-later=REPLAY]` are TC-GA-033 and TC-GA-097 as changed by A-402. Here: the editor and replay controls are there, no `.later` line and no text naming EDIT or REPLAY in the actions row and the replay part.

## Hooks the page must have (assumed; no S1b page-interface note exists)
`#new-graph` in `[data-area=graph-list]`; `form[data-new-graph]` with `[data-new-field=id]`, `[data-new-field=kind]`, `#new-graph-create`, `[data-new-graph-message]`; `[data-field=id]`, `[data-field=state]` ("State: proposed") and `[data-field=relation]` in the panel; `[data-hint=connect]` in the side panel; the page reads the limit from route 1 `limits.label_chars` (`api.me()`); a context step's label is "name\ncategory", a connection's `label` is its relation, shortened to limit - 1 characters and "…".

## Checks run (scratch copy of the tree with A-400 to A-403 and these files; no model)
- Python backend file: all cases red by assertion: route 15 answers 405 (TC-API-104, kinds), `limits` missing in route 1, the options are not refused at start (5, 9, 0, -1, "many", ID limit 9).
- Node page file: both cases red at the first missing thing: no `#new-graph`; the label of `n1` is "n1\nItem". The other node suites are as before; the only reds are the cases A-401, A-402 and A-403 change.
- Firefox 157 file: all six cases red: a plain drag in edit mode does not move; no hint; the actions row holds a later line; a Shift-drag does not move a step (also outside edit mode).
- The negative controls of TR-CTQ-024 (a create that saves a version over an existing graph; a label that shows the ID; a label that joins the state; a page that connects on a plain drag; a page that still draws the EDIT line) were not run. The last three of them are the red state itself.

## Open for the owner
- A Shift-drag on a step does not move it in the current page, also outside edit mode (Firefox 157 with vis-network, `multiselect: true`; observed in a probe). TC-GA-215's last bullet and TC-GA-054's outside-edit part (as in the spec) ask that it moves. The Implement phase has to change the drawing for that, or the bullet is dropped.
- `ctx.names` c3 (no relation) cannot be stored: the core's rule `relation` refuses a context connection without a listed relation. c3 is in the JS mock only; the browser store holds c1 and c2.
- TC-GA-214 says n6's label holds no word "proposed", but its name is "Proposed one". The check asserts the label is exactly "Proposed one\nItem" and its second line is "Item".
- `strict` is added to the real registry by patching the core's module attributes in the test (`graph_rule_set.KINDS`, `RULES`, `TEXTS`, `graph_profiles.PROFILES`); the Implement phase may need another seam if the create route reads the registry elsewhere.

## Install
Look: `bash tools/apply_amendment_a406.sh`. Install: `bash tools/apply_amendment_a406.sh --do --approved-by "<name>"`.
