# A-400: IF-104 v4, create a graph and the label limit (G-V4.CTXQUALITY, slice S1b, 2026-12-29)

Status: proposed (the owner installs it; nothing is installed). Patch: `specs/mia/amendments/A-400.patch` (5 files); installer: `tools/apply_amendment_a400.sh`.

- From: FB-024 (no way to create a graph; owner's request for a "create new graph" button), FB-027 and the owner's answer in the S1b group review of 2026-12-29 (limits are settings with defaults, not numbers in code).
- Joint amendment (M35): IF-104 is frozen at G-V4 (D-368); VIEW, EDIT, EDITPLUS, REPLAY and CONTEXT agree (G-V4's Joint amendments table, row A-400, to be ticked by the owner).
- Approver: a named person; `tools/apply_amendment_a400.sh --do --approved-by "<name>"` refuses to run without one.

## What it changes
1. `contracts/IF-104-graph-api.md` v3 to v4: route 15 `create` (`POST /api/v2/graphs`, owner), the refusals in a fixed order, the key `limits.label_chars` of route 1, golden 18 to 20, the version row. Nothing of v3 changes.
2. Mocks: `tests/helpers/mocks/if_104_v4_graph_api.py` and `.mjs` (new, extend the v3 mocks; the v3 mocks stay).
3. Contract suites: `tests/acceptance/contract/test_if_104_v4_graph_api.py` and `.test.mjs` (new; TC-IF-104-36 to 38; the v3 suites stay). The Python suite loads the v3 suite for its store, accounts and real-provider wiring.

## Checks run before this proposal (scratch copy of the tree, no model)
- JavaScript suite: 4 mock cases pass, 3 real cases skipped with the reason (as v3's).
- Python suite: the 3 mock cases pass; the 6 real cases (files, PostgreSQL 16 on podman) fail red: 405 for the missing route, the missing key `limits`. That is the red state the backend's task turns green.
- `git apply --check` of the patch on the worktree: clean.

## Not in it (comes next, own amendments)
- The page's tests (TC-GA-213 to 216) and the backend's TC-API-104 and 105 (`tests/acceptance/`), written in the red-test step.
- REQ-GA-059 and TC-GA-054 (Shift-drag), REQ-GA-013 and TC-GA-033 (the later lines), the label checks, the TLS outcome for creating a graph, FB-028's FR.
- The backend (`graph_api_v2.py`, the options `graph_label_max_chars` and `graph_id_max_chars`, the core in MIA-Kokoro): Implement phase.

## Open for the owner
- The ID rule (not a text, empty, longer than 64, a slash, `.` or `..`) adds the single dot and non-text IDs to REQ-API-107 as drafted at the group review; REQ-API-107 is back in review.
- `from_version` is absent in the record of a created graph (as for a version kept without a record); the alternative is `null`.

## Install
Look: `bash tools/apply_amendment_a400.sh`. Install: `bash tools/apply_amendment_a400.sh --do --approved-by "<name>"`.
