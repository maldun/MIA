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
- **Q-2** (answered) label limit 50 characters as the default of the option char_limit_ctx_name (REQ-API-111, 112); likewise the ID limit 64 (graph_id_max_chars).
- **Q-3** ID limit 64 characters and no slash or `..` (REQ-API-107): proposal; the core's own limit is to be checked in the core repo (`MIA-Kokoro`, not in this worktree).
- **Q-4** "Into a new context graph" option on the build form (FB-024 proposed change, Could): not drafted; ask if wanted.
- **Q-5** (answered) controls of the editors for touch devices are out of scope for now.
- **Q-6** FB-025 (limits), FB-026, FB-030 go into S2 as decided; FB-026 may be a hotfix earlier if the owner says so.

## Next
Group review of NG, LB, ED (18 items) -> scenarios and test requirements (TC-API-104, 105, TC-GA-213 to 216, one TR for fake fidelity of the create route) -> amendment scripts -> red tests -> plan.md tasks.

## Numbers in code: options, constants, fixed (checked 2026-12-29)
Owner's rule: a number that depends on the machine or the owner's taste is an option of `setup_cfg.json` with a default; any other number has a name in one place. `constants.py` (root) holds config key names and shared names of the app, not tuning numbers.

| Number | Today | Decision |
|---|---|---|
| Docling time limit 120 s (REQ-CTQ-044) | the literal `120` as a default argument three times (`paper_reader.py` lines 153, 168, 183) | **option** `reader_docling_seconds`, default 120 (REQ-CTQ-055, 056); amendment A-407 (not A-401, taken by Shift-drag) for the protected `tests/acceptance/test_read_step.py` (TC-CTQ-026), to draft |
| Docling health check 2 s | literal (`paper_reader.py:143`) | named constant |
| chars per token 3, a quarter of the context (`paper_reader.py:111, 116`) | literals | named constants |
| OpenAlex result counts 50 and 200 (REQ-CTQ-035) | `MODES` in `review_steps_core.py` (named) | **fixed** (owner 2026-12-29): the measure HR-030 is pinned to them |
| `CITING_PAGE` 200, `BATCH` 100 | named in `review_steps_core.py` | stay: OpenAlex's own limits |
| order weights: 2 per query, 5 for the title (REQ-CTQ-040) | literals in `_score` | **fixed**, but named constants; `VENUE_CAP` 10 is named already |
| core term at most 2 words (REQ-CTQ-054) | `MAX_CORE_WORDS` (named) | stays |
| S1's sample 20, "more than 2 of 20", alpha 0.05, 80 %, 10 %, repeats | not coded yet | **fixed by statistics (M19)**, never options; one named block when coded |
| graph label limit 50, ID limit 64 (REQ-API-111) | not coded yet | **options** `char_limit_ctx_name`, `graph_id_max_chars` |
| builder limits 300 proposals, 600 s (FB-025, REQ-CGB-022) | `DEFAULTS` in the core (`context_builder_constants.py`) | **options** in S2 |

**Decided (owner, 2026-12-29): `review_constants.py` beside `review_steps_core.py` and `paper_reader.py`** (not the root `constants.py`). It holds the named numbers of the search and reading steps (`MODES`, `CITING_PAGE`, `BATCH`, `VENUE_CAP`, the order weights, the Docling health-check time, characters per token, the share of the context, `MAX_CORE_WORDS`) and the defaults of the options (`reader_docling_seconds` 120). It is a structure-only refactoring task in its own commit (M31, no check file touched); it goes into `plan.md` as the first task of the S1a follow-up, before the option of REQ-CTQ-055 is built. The S1 statistics get their own named block in the same file when the comparison is coded, never as options.
