# A-260: IF-104 v4, trusted code steps (G-V4.GRAPHAPI.CODE, 2026-12-29)

Status: **Proposed** (Plan step 3/4, written by the agent outside any implementing session; nothing installed). Patch: `amendments/A-260.patch`; the owner reviews and installs with `amendments.sh --report` then `amendments.sh --do --approved-by "<name>"`, and commits with `amendments-commit.sh`.

- From: D-720 to D-737 (D-723 the owner's trust route and page action; D-737 the wire form), REQ-CODE-001, 002, 004, 014, 017, 020, TD-95.
- Joint amendment (M35): IF-104 is shared and frozen at G-V4; EDIT, REPLAY and CONTEXT agree in G-V4's Joint amendments table (the owner's tick).

## What the patch adds (five new or changed files, nothing existing is edited except the contract text)
| File | Change |
|---|---|
| `contracts/IF-104-graph-api.md` | version v4: routes 15 `trust-step` and 16 `untrust-step`; `step_trust` and a real `changed_since_trusted` in `steps`; `reason` as stored; refusals `not_code_step`, `not_trusted`; golden 18 to 20; version-history row; the v4 files in the Suites and Mocks lines |
| `tests/helpers/mocks/if_104_v4_graph_api.py`, `.mjs` | the v3 mocks plus the above (v3 and v2 mocks unchanged) |
| `tests/acceptance/contract/test_if_104_v4_graph_api.py`, `.test.mjs` | TC-IF-104-039, 040, 041, each on the mock, the real provider on files and on PostgreSQL (Python), and on the JavaScript mock |

## Checked before handing over
Run in a scratch copy of the tree (nothing written to a protected path): the three Python mock cases and the three JavaScript mock cases pass; the six real-side cases fail for the right reason (files and PostgreSQL: no route `trust-step` for 039 and 040; `reason` "it is in the toolbox" instead of the empty text for 041). The v2 and v3 suites are not touched. Cross-goal check: `../cross-goal-check.md`.

## Requirement changes that go with it (applied at the merge, with requirement-mode; not edited here)
- REQ-API-027 (node N-2.1): text and criterion extended by `step_trust` for a code step and the reason as stored; `Relaxed: TD-95` and `Target` removed at CODE's merge; `Verified by` adds TC-IF-104-041.
- REQ-API-028: superseded by REQ-CODE-014 (the mark is real); its check TC-IF-104-19 keeps asserting `false` for an untrusted step, which stays true.
- TD-95 closes at CODE's merge.

## Not in this amendment
A-261 (REQ-RUN-017, step trust beside tool trust), A-262 (IF-203 operations) and A-263 (IF-302 table `step_trust`) follow; the red tests of the runner, the storage and the page (TC-CODE-001 to 019) are step 4.

- Decided by:
- Date:
