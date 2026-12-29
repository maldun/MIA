# Triage of FB-024 to FB-031 for G-V4.CTXQUALITY (2026-12-29)

Owner's answers of 2026-12-29 (questionnaire). D-numbers are pending: the goal's block D-1000 to D-1019 is used up (`id_registry.py next D` refuses); the log lines go into `review-log.md` once the owner gives a new block.

## Decisions (owner maldun)
1. **New slice S1b "app and API" inside CTXQUALITY** for FB-024, FB-027, FB-029, FB-031 (graph app and API only; the builder's proposals do not change, so S1's measure is not affected). FB-025, FB-026, FB-030 go into S2.
2. **FB-028 (source layer): a new FR now, built in S3.** The agent drafts the TLS amendment (new FR from the register, next free FR-152) and a note on the frozen read stage `code.read_context@1` (structural links are not facts; a change is a joint amendment at G-V4). The owner approves before S1b.
3. **FB-029: Shift-drag connects, plain drag moves and pans**, with a hint in the edit panel; the connection form stays. Amends REQ-GA-058 and EDIT's protected tests.
4. **FB-031: remove the EDIT and REPLAY "later" lines; TC-GA-033 asks for a line only in areas still empty.** One amendment; reverses the "line stays" part of D-677, D-695, D-703.

## Table
| FB | Falls under | TLS amendment | Slice | Priority | Protected material to amend |
|---|---|---|---|---|---|
| 024 create graph | G-V4 FR-22, FR-41/42 | yes (G-V4: FR or OC sentence); IF-104 route = joint amendment (D-368) | S1b | Should, first | `contracts/` IF-104 |
| 025 builder limits | REQ-CGB-022, FR-130, OC-9 | no | S2 | Should | – (core pin move D-1032) |
| 026 injection phrases | NFR-037, OC-12, REQ-CGB-027, D-874, D-886 | no | S2 (or hotfix) | Should | `eval/suites/rt_*` only through the owner |
| 027 names, state, relation labels | FR-131/132, G-V4 OC-8, REQ-GA-200/052/029 | probably no | S1b | Should | VIEW tests: `graph-view`, `graph-picture` |
| 028 source layer | new FR | yes | S3 | Could | possibly G-V4 joint amendment (read stage) |
| 029 edit gesture | G-V4.EDIT REQ-GA-058, FR-22 | no | S1b | Should | `graph-drawing-edit.test.mjs`, `graph_edit_page`, `context_edit_page` |
| 030 relation names | FR-131, OC-10 | no | S2 | Should | proposed cases only |
| 031 "later" lines | REQ-GA-013, TC-GA-033 | no | S1b | Could | `test_graph_view_browser.py` TC-GA-033 |

## Eval cases (proposed, the owner labels; nothing in `eval/suites/`)
FB-026: cases FB026-1 to 4 in `FB-026.md`. FB-030: the long relation names of `tester1` (to be drafted in `eval-drafts/` with `source:FB-030` when S2's suite is planned).

## Next steps
- New D block (and an A block check: A-340 to A-349) from the owner; then log the decisions.
- Draft: S1b requirements (REQ-GA-/REQ-API- from the register), the amendments (IF-104 route, REQ-GA-058, TC-GA-033), the FR for FB-028, the cross-goal list for the red run.
