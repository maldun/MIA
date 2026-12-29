# S1b (app and API) – plan notes, drafted 2026-12-29

Draft for the owner. S1b = FB-024, FB-027, FB-029, FB-031 (decided 2026-12-29, `triage-fb-024-031.md`). Requirements: `requirements.md`, groups NG, LB, ED (REQ-API-105 to 110, REQ-GA-212 to 223; all Draft). Test IDs reserved: TC-API-104, 105; TC-GA-213 to 216 (scenarios not written yet).

## Corrections to the feedback items
- FB-029 names REQ-GA-058; the connect-by-drag requirement is **REQ-GA-059** (TC-GA-054; REQ-GA-058 is remove a step). Amended: REQ-GA-059.
- FB-024 says "IF-104 gets the route": IF-104 is at v3; the route is row 15 of a **v4**.

## Amendments needed (each by a named approver; the owner installs)
| Change | Protected material | Frozen? |
|---|---|---|
| **A-400 (staged, `specs/mia/amendments/A-400.patch`)** IF-104 v4: route 15 `create` (`POST /api/v2/graphs`), errors `graph_exists`, `invalid` (id), golden examples; mock and contract suites | `contracts/IF-104-graph-api.md`, `tests/acceptance/contract/test_if_104_v3_graph_api*` (new v4 suite) | IF-104 frozen at G-V4 (D-368): **joint amendment** at G-V4, EDIT, VIEW, REPLAY, EDITPLUS agree |
| REQ-GA-059 superseded by REQ-GA-219/220 (plain drag moves, Shift-drag connects); TC-GA-054 changed | G-V4.EDIT `requirements.md`, `test-spec.md`; `tests/js/graph-drawing-edit.test.mjs` (line 81 "while connecting a drag … moves nothing"), `tests/acceptance/graph_edit_page.test.mjs`, `context_edit_page.test.mjs`, `tests/js/graph-view.test.mjs:71` (`dragNodes`) | EDIT finished and merged |
| REQ-GA-013 superseded by REQ-GA-222; TC-GA-033 asks a line only in empty areas | `tests/acceptance/test_graph_view_browser.py` (LATER loop, lines 24, 119-128), `tests/js/graph-viewer-frame.test.mjs:35-42`, `tests/acceptance/test_graph_replay_browser.py:305-317`, `tests/js/graph-replay-list.test.mjs:51-59`; EDIT's TC-GA-039 | reverses D-677, D-695 (D-703 foresaw it) |
| Labels: REQ-GA-052 (words per category) and REQ-GA-200 (state word) refined by REQ-GA-215/216 | `tests/js/graph-picture.test.mjs`, `graph-view.test.mjs`, `graph-theme.test.mjs`, G-V4.CONTEXT and BUILDER label checks (TC-GA-048, TC-GA-200) | no |
| TLS of G-V4: an outcome for creating a graph (FR-22 / FR-41); new FR for FB-028 (next free FR-152) | `goals/G-V4/…`, `specs/mia` TLS | owner approves |
Counts: four amendments (IF-104, EDIT gesture, VIEW/REPLAY lines, labels) plus two TLS ones. Amendment numbers: new block A-400 to A-409 (owner, 2026-12-29); the D block for the review log is still to come.

## Cross-goal check (lesson G-V4.EDITPLUS)
Hits listed above come from searching the protected tests of VIEW, EDIT, REPLAY, EDITPLUS for `data-later`, `labelOf`, `dragNodes`, `setConnecting`. Still to do before the red run: search for assertions on edge labels in REPLAY's compare view (REQ-GA-217 keeps them), on the graph list's markup (REQ-GA-212), and run VIEW, EDIT, EDITPLUS, REPLAY, CONTEXT page suites as part of the red run.

## Open points for the owner
- **Q-1** (answered 2026-12-29) any kind the editor may change can be created; an empty graph that breaks a rule of its kind is refused (REQ-API-109).
- **Q-2** (answered) label limit 50 characters as the default of the option graph_label_max_chars (REQ-API-111, 112); likewise the ID limit 64 (graph_id_max_chars).
- **Q-3** ID limit 64 characters and no slash or `..` (REQ-API-107): proposal; the core's own limit is to be checked in the core repo (`MIA-Kokoro`, not in this worktree).
- **Q-4** "Into a new context graph" option on the build form (FB-024 proposed change, Could): not drafted; ask if wanted.
- **Q-5** (answered) controls of the editors for touch devices are out of scope for now.
- **Q-6** FB-025 (limits), FB-026, FB-030 go into S2 as decided; FB-026 may be a hotfix earlier if the owner says so.

## Next
Group review of NG, LB, ED (18 items) -> scenarios and test requirements (TC-API-104, 105, TC-GA-213 to 216, one TR for fake fidelity of the create route) -> amendment scripts -> red tests -> plan.md tasks.
