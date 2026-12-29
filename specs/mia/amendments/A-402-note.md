# A-402: a later line only where an area is empty (G-V4.CTXQUALITY, slice S1b, 2026-12-29)

Status: proposed (the owner installs it; nothing is installed). Patch: `specs/mia/amendments/A-402.patch` (8 files); installer: `tools/apply_amendment_a402.sh`.

- From: FB-031 (the line "comes with G-V4.EDIT" beside a working editor misleads) and the owner's decision in the S1b group review of 2026-12-29: REQ-GA-222.
- Changes finished and merged G-V4.VIEW, G-V4.EDIT and G-V4.REPLAY: REQ-GA-013 is superseded by REQ-GA-222 (as REQ-GA-123 of REPLAY); TC-GA-033 changes. It reverses D-677 and D-695, as D-703 foresaw.
- Approver: a named person; `tools/apply_amendment_a402.sh --do --approved-by "<name>"` refuses to run without one.

## What it changes
1. `tests/acceptance/test_graph_view_browser.py` (TC-GA-033): `LATER` keeps `RUN` and `SEARCH` (the areas no subgoal fills yet), each one line and no control; the line that counted `[data-later=EDIT]` in the actions row becomes a check that no `[data-later=EDIT]` or `[data-later=REPLAY]` is in the page; the marker names REQ-GA-222 in place of REQ-GA-013.
2. `tests/js/graph-viewer-frame.test.mjs` (lines 34 to 46): the same on the fake DOM (EDIT and REPLAY leave the table; both are `null`).
3. `tests/acceptance/test_graph_replay_browser.py` (TC-GA-097, about line 305): "exactly one REPLAY line" becomes "no REPLAY line"; the header comment names the change; the marker names REQ-GA-222 in place of REQ-GA-123.
4. `tests/js/graph-replay-list.test.mjs` (line 51): the replay part still sits before the later lines (now `[data-later=RUN]`); the REPLAY words assertion becomes "no `[data-later=REPLAY]`".
5. Documents: VIEW `requirements.md` (History of REQ-GA-013) and `test-spec.md` (TC-GA-033 row and case); REPLAY `requirements.md` (History of REQ-GA-123) and `test-spec.md` (TC-GA-097 and TC-GA-033 rows and cases). The Status lines are the owner's to set.

## Searched and not changed
- EDIT's TC-GA-039 (and VIEW's, EDITPLUS's): no assertion or text names a later line; nothing to change. The brief listed it; I found no conflict.
- No other test names `data-later` or `later-parts` (searched `tests/`).

## Checks run before this proposal (scratch copy of the tree, no model)
- `git apply --check` of the patch on the worktree: clean.
- Node: `graph-viewer-frame` and `graph-replay-list`: 8 of 10 pass, the two changed cases fail red (the page still draws the EDIT and REPLAY lines): the state the Implement phase turns green.
- Browser files: Python syntax only; Firefox was not run.

## Not in it (comes next)
- TC-GA-216 (the new red test) and the page change in `graph_app/viewer.js`.
- `[data-later=RUN]` keeps its place in the history row, beside the replay part (`.later-parts`).

## Install
Look: `bash tools/apply_amendment_a402.sh`. Install: `bash tools/apply_amendment_a402.sh --do --approved-by "<name>"`.
