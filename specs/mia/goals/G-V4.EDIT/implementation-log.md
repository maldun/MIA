# Implementation log: G-V4.EDIT

Goal: G-V4.EDIT   Line of work: goal/v4.edit   Supervision: supervised (plan gate ticked by the owner)

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 Kinds and toolbox | done | see `git log` ("feat: T-01 kinds and toolbox") | TC-IF-104-28, 29 (mock, files, postgres); TC-API-071 to 074; `tests/test_graph_profiles.py` (3 unit tests) | TC-IF-104-30 to 32 stay red until T-02 |

## T-01: Kinds and toolbox

**What was done**
- `graph_profiles.py`: the profile table (workflow entry of TR-EDIT-001 with the `master` tool message corrected, D-663; `context` fixed as REQ-API-072, D-602; a kind without a profile not editable, REQ-API-071, ASM-11). `kinds_answer()` reads `graph_rule_set.kinds()` on every call and hands out deep copies of the profiles.
- `graph_api_v2.py`: route 12 answers `graph_profiles.kinds_answer()` (already an open route, so it answers while the store is down); route 13 `GraphReader.toolbox_entries()` from the Toolbox's `offer()` (retired left out) and `look_up()` (trust, lifecycle), `controller` for IDs starting with `control.`. The 501 stubs are gone.
- `tests/test_graph_profiles.py` written first and seen red (3 errors): the registry read at call time, a caller cannot change the table, the two tool fields' filter and message.
- `specs/mia/architecture.sysml`: `graphApiV2` modules now `graph_api_v2.py`, `graph_profiles.py`; doc notes T-01's part. `check_sysml.sh` and `check_sysml_model.py` OK.

**Tests green (my runs, feedback only):** `test_edit_backend.py` Kinds, ToolboxRoute 4/4; `test_if_104_v3_graph_api.py` TC-IF-104-28, 29 on mock, files and postgres (6/6; the other 9 cases are T-02's and fail as expected); IF-104 v1 suite OK; IF-104 v2 suite 33/33; `tests/test_graph_api_v2.py` OK; `test_graph_view_files.py` 2/2; `test_view_backend.py` 9/9 (second run, see below).

**Regression set (2026-11-28):** unit suite `discover -s tests` OK (2652 tests, 5 skipped, 2 expected failures); `node --test "tests/js/*.test.mjs"` 233 pass, 0 fail.

**Deliberate defects (TR-EDIT-006 names no T-01 check; run once each, then restored):**

| Defect | Check | Result |
|---|---|---|
| route 13 lists every transform, retired ones too | TC-API-074 | fails |
| a kind without a profile gets the workflow profile | TC-API-073 | fails |
| the registry read once at import time | TC-API-073 | fails (error: `KeyError: 'demo'`) |

**Environment notes**
- The first run of the IF-104 v2 suite reported `FAILED (errors=1)` (only the summary line was kept); the second run was 33/33 OK. Cause not known; probably the podman lock below.
- `test_view_backend.py`: 8/9, the PostgreSQL case of TC-API-021 errored in `core_stores._server_url` because `podman image exists` timed out after 120 s. Another project's session was running a `podman build` (sagemath) at that time and held podman's image lock. Not caused by T-01 (no store code changed); after the lock was gone the re-run was 9/9 OK.

**Traceability:** `trace_check.py` reports REQ-API-069 to 073 as unknown for the test markers of `test_edit_backend.py` and `test_graph_profiles.py`: EDIT's requirements move into the node files at the merge (`plan.md`, "At the merge"). No other new finding.
