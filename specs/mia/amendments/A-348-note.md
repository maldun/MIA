# A-348: a context step without a name is labelled with its title (G-V4.CTXQUALITY, slice S1b, 2026-12-30)

Status: proposed (the owner installs it; nothing is installed).
Patch: `specs/mia/amendments/A-348.patch` (5 files); installer: `tools/apply_amendment_a348.sh`.

- From: the owner's answer of 2026-12-30 (D-1087) to the point A-403 left open: topics keep their name in the field `title`, so they would show their ID.
- Change: the label's first line is the item's `name`, else its `title`, else its ID; an empty text counts as missing. Shortening, plain text and the category line stay as they are.
- Kind of change: reclassifies nothing; it changes one expected value of TC-GA-048 (`t.water`: "water" instead of "t.water").
- Joint: CONTEXT's protected check changes, as with A-403; row A-348 in the Joint amendments table of G-V4.

## What it changes
1. `tests/acceptance/context_edit_page.test.mjs` (TC-GA-048): `t.water` (title "water", no name) is labelled "water\ntopic". The claims and the source have neither field and keep their ID.
2. `specs/mia/goals/G-V4.CONTEXT/test-spec.md` (TC-GA-048) and `requirements.md` (History of REQ-GA-052).
3. `specs/mia/goals/G-V4.CTXQUALITY/requirements.md`: Text, Acceptance criterion, Verified by and History of REQ-GA-215. Its Status line is not touched.
4. `specs/mia/goals/G-V4.CTXQUALITY/test-spec.md`: the edge row "Label limit". Name before title and empty texts get unit tests in T-S1b-05.

## Not in it
- A choice of the label's field per category: FB-032, for a later slice.

## Install
Look: `bash tools/apply_amendment_a348.sh`. Install: `bash tools/apply_amendment_a348.sh --do --approved-by "<name>"`.
