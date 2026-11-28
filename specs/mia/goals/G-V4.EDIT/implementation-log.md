# Implementation log: G-V4.EDIT

Goal: G-V4.EDIT   Line of work: goal/v4.edit   Supervision: supervised (plan gate ticked by the owner)

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 Kinds and toolbox | done | see `git log` ("feat: T-01 kinds and toolbox") | TC-IF-104-28, 29 (mock, files, postgres); TC-API-071 to 074; `tests/test_graph_profiles.py` (3 unit tests) | TC-IF-104-30 to 32 stay red until T-02 |
| T-02 Guard, header fields, `change_header`, read path | done | see `git log` ("feat: T-02 guard, header fields, change_header, read path") | TC-IF-104-30 to 32 (mock, files, postgres); TC-API-075 to 078; TC-WFM-192 (files, postgres); TC-API-071 to 074, 079, 080 still green; `tests/test_graph_api_edit.py` (11 unit tests) | one VIEW unit test changed (deviation 1) |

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

## T-02: The guard, header fields, `change_header`, the read path

**What was done**
- `graph_api_v2.py`:
  - `GraphWriter.editable()`: the one guard of save and restore. It runs first in both, so the body is not looked at yet (after session, `Origin` and owner, which the blueprint's guard checks). It reads the stored header's kind and looks it up in `graph_profiles.kinds_answer()` (ASM-12: the same answer as route 12). A kind not in the answer is 422 `unknown_kind` with `kind`; a kind that is not editable is 422 `not_editable` with `kind` and `reason` (REQ-API-074, 075). A graph that is not stored stays 404.
  - `sent_graph()`: after the shape check, a sent `categories`, `relations` or `budget` for a kind without header fields is 400 `bad_request` with the first such `field` in contract order. Only `context` has header fields (`KIND_HEADER_FIELDS`, as in the v3 mock). For a context graph a sent header field is taken (REQ-API-076). This applies to check and save.
  - `header_of()` / `content()`: the description and the kind's header fields count as content.
  - `derive()`: one `change_header` per changed field after the step and connection entries, description first, `null` for an absent side (REQ-API-077).
  - `apply_change()`: plays back `change_header`, but only for a header target of the graph's kind and only from its stored `before` (as V-4 for steps). `editor_entries()` now compares the description and header too (REQ-API-078). `change_header` is in `EDITOR_OPS`.
- `graph_model.py`: `read_graph` of a kind outside `MEMBER_TABLES` takes each pinned member from the first known table that holds it (`graph_nodes`/`context_nodes`, `graph_edges`/`context_edges`) and returns the stored kind. Every kind other than `workflow` now carries `kind` (before, only `context` did). A pin found in no table is `StorageError("not_found", detail=<record ID>)` (REQ-WFM-172). Known kinds read as before.
- `tests/test_graph_api_edit.py` (new, 11 unit tests) was written first and seen red (4 failures, 2 errors): the guard before a broken restore body, 404 kept, header field on check of another kind, shape before header field, the order and `null` of derived header entries, a false `before` of a header entry, a header entry for a field the kind lacks, a header entry without the change, a member in `context_nodes`, a member in no table.
- `specs/mia/architecture.sysml`: the docs of `graphApiV2` and `workflowGraph` updated to say what T-02 built.

**Tests green (my runs, feedback only):** `test_edit_backend.py` 11/11 (TC-API-071 to 080, TC-WFM-192 on files and postgres); `test_if_104_v3_graph_api.py` 15/15 (TC-IF-104-28 to 32 on mock, files and postgres); `test_view_backend.py` 9/9; IF-104 v1 suite 10/10; IF-104 v2 suite 33/33; `tests/test_graph_api_v2.py` 33/33; `tests/test_graph_model_{context,read,rule_set,save}.py` 7, 5, 9, 7 OK; `tests/test_graph_profiles.py` 3/3; `tests/test_graph_api_edit.py` 11/11.

**Regression set (2026-11-28):** unit suite `discover -s tests`: 2663 tests, 5 skipped, 2 expected failures, 1 failure: `test_checkout_untouched` (D-169) found `implementation-log.md` changed. That was this log, which I edited while the suite ran, not a test leaving a file. `tests/test_checkout_untouched.py` re-run alone with the tree untouched: OK. `node --test` not run: T-02 touches no JS (`graph_app/`, `tests/js/` belong to T-03).

**TR-EDIT-006 runs (once each, on a copy of `graph_api_v2.py`, restored from that copy afterwards; `diff` empty, the file passed 11/11 again):**

| Defect | Check | Result |
|---|---|---|
| guard removed (`editable()` returns at once) | TC-API-075 | fails: odd.plan and ctx.one give 422 `invalid` / 409 `conflict` / a restore instead of `unknown_kind` / `not_editable` (2 subtests) |
| header entries not compared (play-back result takes the sent description and header) | TC-API-078 | fails: the list without `change_header` is kept as version 5 with 0 entries instead of 422 `changes_do_not_match` |
| route 9 checks the rules of another kind (`context`) than the stored one | TC-API-080 | fails: save answers 422 `refused` instead of `rules_broken` for step_kind, adjacency, single_writer, stop_limit (4 subtests) |

**Findings**
- F-1 (planned, round 05 finding 7): `read_graph` of an unknown kind raised `KeyError`. Covered by TC-WFM-192 and the unit tests `test_a_member_is_taken_from_the_known_table_that_holds_it` and `test_a_member_in_no_known_table_is_refused_naming_it`.
- No new finding outside the plan.

**Deviations**
1. `tests/test_graph_api_v2.py` (unit, not protected): `test_a_new_description_is_a_version_without_entries` asserted VIEW's `entries: 0` for a description-only save. REQ-API-077 replaces that behaviour (A-226 §3, golden 15). The test is renamed `test_a_new_description_is_a_version_with_one_header_entry`, expects `entries: 1` and carries REQ-API-077 as well. No protected check expected 0.
2. A `change_header` entry is checked against its stored `before`, and its target must be the description or a header field of the stored kind. The contract does not say this; the v3 mock does not check `before`. The real backend follows v2's V-4 rule for steps. Stricter than the mock: an editor list with a wrong `before` is `changes_do_not_match`.

**Open questions for Verify**
- The real backend gives `kind` for every kind other than `workflow` in `read_graph`, as IF-104 v2's graph shape says (`kind` present only for a kind other than `workflow`). Before T-02 it gave `kind` for `context` only. Nothing else read it.
- When several header fields are sent for a kind without them, the first in contract order (`categories`, `relations`, `budget`) is named. The requirement names "the field" only.
- The header fields of a context graph are taken by check and save, but the Storage layer cannot keep them until G-V4.CONTEXT (IF-301 v6). Save of `context` is refused by the guard until then, so this is not reachable through route 9 yet.

**Traceability:** as at T-01, `trace_check.py` reports EDIT's REQ IDs (now also REQ-API-074 to 078, REQ-WFM-172 in `tests/test_graph_api_edit.py`) as unknown until the merge moves them into the node files.

