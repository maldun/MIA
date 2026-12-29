# A-210: IF-104 v3, the editor's routes and the header of a context graph (G-V4.EDIT Plan, 2026-11-28)

Status: **draft, review points decided (D-611); agreed by VIEW, REPLAY, CONTEXT and EDITPLUS (D-612); a joint amendment of IF-104, which is frozen at G-V4 (D-368).** Consumers to agree: G-V4.VIEW, G-V4.REPLAY, G-V4.CONTEXT (its part A-226 is merged in here, D-643), G-V4.EDITPLUS (builds `copy-step`, D-608). Applied by the parent before EDIT's red tests; the v3 mocks and suites are written in EDIT's Plan step 4.

- Text: `A-210/IF-104-graph-api.md`, a full copy of IF-104 v2 (`contracts/IF-104-graph-api.md` on `goal/v4.edit` at `22b857eb`) with a section "v3" of the changes, the header, the "Not in v2" line and the version history updated; v1 and v2 text unchanged.
- From: D-471 (2) (`copy-step`, `kinds`, `toolbox`), D-602 (context read-only in EDIT), D-605 (REQ-API-048 stays), D-631, D-643, D-646 (1); prototype round 05 (CP21 to CP23, findings 5 to 10) and round 06 (A-226: CP27 to CP29, findings 5, 7, 11).
- What changes: routes 12 `kinds`, 13 `toolbox`, 14 `copy-step`; the context header fields in the graph body of routes 4, 8, 9 (A-226 §2); the entry `change_header` (A-226 §3); the refusals of a kind the editor cannot change (`unknown_kind`, `not_editable`), `kinds_differ`, the copy's own refusals, `bad_request` for header fields on another kind; golden 9 to 16.
- A-226 §4 (restore answers the rule report) is **no change**: v2's error table already names `rules_broken` for route 10, and VIEW's backend answers so (`graph_api_v2.py` `_keep`). `refused` was the prototype's answer (round 06 finding 5). A-226's §4 text was corrected to say so (D-613).
- Not in IF-104, but needed for golden 14: VIEW's read path crashes on a stored graph of an unknown kind (`graph_model.read_graph` raises `KeyError`, round 05 finding 7). The fix is a requirement of the Workflow management (N-2.3) in EDIT's `requirements.md` (REQ-WFM from 172).

## Points for the owner's review (decided as written, D-611, 2026-11-28)
1. **`kinds` and `toolbox` are read routes (session), not owner routes** (round 05 finding 5): a guest's viewer may use the words and shapes; the editor itself stays the owner's.
2. **Route 8 (`check`) stays open for a kind the editor cannot change:** it stores nothing, and a rule report of a context graph is useful while looking. Only 9, 10 and 14 refuse.
3. **The arrangement of a graph the editor cannot change can still be saved** (round 05 finding 9): the arrangement is not a version and is the same for everyone (FR-74); the owner can tidy a context graph's picture before CONTEXT.
4. **The context entry is fixed until CONTEXT's merge** (`editable: false` with the reason of D-602) and CONTEXT fills it without a new version, as v2 did with the live-store fields.
5. **`copy-step` answers 409 `name_taken`** rather than choosing a free name itself; the page proposes a free name (`name`), as the prototype did.
6. **The order of the refusals of a copy:** owner, body shape, `same_graph`, unknown graph or step, `kinds_differ`, `unknown_kind` / `not_editable`, `name`, `name_taken`, then rules and record check; one answer per request.

## Next
- Done: review points decided (D-611); VIEW, REPLAY, CONTEXT and EDITPLUS agree (D-612; row in the Joint amendments table of `goals/G-V4/goal.md`).
- The parent applies v3 to `contracts/IF-104-graph-api.md` by the owner-run script `tools/apply_amendment_a210.sh` (look first, then `--do`; it stops if v1 or v2 text changed beyond the two intended lines); the draft's title and history row say agreed (D-612). EDIT's step 4 writes the v3 mocks and suites red.
