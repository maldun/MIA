# A-403: the label of a context step is its name (G-V4.CTXQUALITY, slice S1b, 2026-12-29)

Status: proposed (the owner installs it; nothing is installed). Patch: `specs/mia/amendments/A-403.patch` (3 files); installer: `tools/apply_amendment_a403.sh`.

- From: FB-027 and the owner's decision in the S1b group review of 2026-12-29: REQ-GA-215 (name over category), REQ-GA-216 (state apart), REQ-GA-217 (relation on the connection), REQ-GA-218 (ID in the panel).
- REQ-GA-052 (G-V4.CONTEXT) is refined, not replaced: shape and colour stay, the name replaces the ID in the label. REQ-GA-200 (G-V4.BUILDER) is not changed: it already puts the word proposed in the panel and keeps the dashed outline (REQ-GA-216 adds the "State" line there).
- Approver: a named person; `tools/apply_amendment_a403.sh --do --approved-by "<name>"` refuses to run without one.

## What it changes
1. `tests/acceptance/context_edit_page.test.mjs` (TC-GA-048): the step `p.ada` has the name "Ada"; its label is now "Ada\nperson" (was "p.ada\nperson"). The other four steps have no name, so their ID is the name and their labels stay. Comments say so.
2. `specs/mia/goals/G-V4.CONTEXT/requirements.md`: History line of REQ-GA-052 (refined by REQ-GA-215 and 216). `test-spec.md`: the Then and And lines of TC-GA-048.

## Searched and not changed (no assertion conflicts)
- `tests/js/graph-picture.test.mjs` (`labelOf`, workflow labels), `graph-view.test.mjs:21, 105` (workflow labels are the IDs): REQ-GA-215 keeps workflow labels.
- `tests/js/graph-theme.test.mjs`: draws a label of its own, not the adapter's.
- `tests/js/graph-context-look.test.mjs`: the steps carry no name, so "k\nclaim" etc. hold; only the test's title still says `<ID>`.
- TC-GA-200 (`builder_edit_page.test.mjs:68`) and the other proposed tests: they read the panel and the outline, never the label; the word proposed in the panel stays (REQ-GA-216).
- `tests/js/graph-drawing-marks.test.mjs:37, 49` and the replay compare checks: the compare view's labels are kept (REQ-GA-217).
- TC-GA-048 of `test_context_browser.py:260` (the hostile category name as label "n1\n<payload>"): n1 has no name, so no conflict today; it would conflict if the category line were shortened too (not what REQ-GA-215 says).

## Checks run before this proposal (scratch copy of the tree, no model)
- `git apply --check` of the patch on the worktree: clean.
- Node: `graph-context-look`, `graph-picture`, `graph-view`, `graph-theme`, `builder_edit_page` pass; in `context_edit_page` the changed TC-GA-048 fails red (the adapter still labels with the ID): the state the Implement phase turns green; its other cases pass.

## Not in it (comes next)
- TC-GA-214 and its new red tests; the adapter, the limit and the panel lines: Implement phase.

## Open for the owner
- Which field is "the name" of an item. The patch assumes `data.name` (the person category's field, `ctx.names` of TC-GA-214). Other categories name theirs otherwise (`title` of topic); if the picture is to read a profile field, say which.

## Install
Look: `bash tools/apply_amendment_a403.sh`. Install: `bash tools/apply_amendment_a403.sh --do --approved-by "<name>"`.
