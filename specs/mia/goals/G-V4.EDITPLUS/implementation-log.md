# Implementation log: G-V4.EDITPLUS

Goal: G-V4.EDITPLUS   Line of work: goal/v4.editplus   Supervision: supervised (plan gate signed by the owner, `17e45bd5`; A-270 installed at `26a396be`, tag `plan-baseline-editplus`)

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 Route 14 `copy-step` | done | see `git log` ("feat(api): T-01 route 14 copy-step") | TC-API-096 (files, postgres), 097 to 100; TC-IF-104-33, 34 (mock, files, postgres); `tests/test_graph_api_v2.py` 35/35 | TR-EDITPLUS-011 run logged; open questions 1, 2 |
| T-02 Writes to the live store, the move into the copy, the key `copy` | open | | | |
| T-03 The viewer fixes | open | | | closes after REPLAY's merge (D-808) |
| T-04 Saving the arrangement | open | | | closes after REPLAY's merge (D-808) |
| T-05 The copy form | open | | | closes after REPLAY's merge (D-808) |
| T-06 Read-only, "Try again", the edit state, what the page writes | open | | | closes after REPLAY's merge (D-808) |
| T-07 AC walks in Firefox, packaging | open | | | |

## T-01: Route 14 `copy-step`

**What was done**
- `graph_api_v2.py`: `GraphWriter.copy_step` and the route `POST /api/v2/graphs/<id>/copy-step` (endpoint `copy_step`, a write: the guard's `Origin`, session, owner and store checks as for routes 9 to 11). Refusals in IF-104 v3's one order (A-270, D-804): `step`/`target` not texts, the two graphs (`not_found`; the source read at `version`, so an unknown version is `not_found` with `detail: version` here), `kinds_differ`, the target's `unknown_kind` / `not_editable` (route 9's guard `editable`), `name` (`invalid`), `same_graph`, the step (`not_found`, `step`), `name_taken`, then the rules and the record check through route 9's `_keep` (so TC-API-100's answer is route 9's by construction). The step is copied as `{id: name, data: deepcopy(data)}` with no connection; the record is kind `editor` with one `add_step` entry (`before` null, `after` the data, `reason` null).
- Reuse: no code of the prototype's copy-step route copied; the behaviour follows the v3 Python mock and the contract text, built on VIEW's and EDIT's `_keep`, `editable` and `read_graph`.
- `tests/test_graph_api_v2.py`: class `CopyStepRoute` (2 unit tests: the defaults name = step ID and version = current; an unknown target, an unknown source, an unknown version and a name that is no text, each writing nothing), written first and seen red (2 failures).
- `specs/mia/architecture.sysml`: `copyStepRoute` now `built`, module `graph_api_v2.py`. `bash tools/check_sysml.sh`: 4 files, 0 errors, 0 warnings; `python3 -I tools/check_sysml_model.py .`: OK.

**Tests green (my runs, feedback only, 2026-11-30, venv `mia312`, podman postgres:16 local):** `test_editplus_backend.py` class `CopyStep` 6/6 (PostgreSQL case ran, not skipped); `contract/test_if_104_v3_graph_api.py` 21/21 (TC-IF-104-33, 34 on mock, files, postgres); IF-104 v1 suite 10/10, v2 suite 33/33; `test_view_backend.py` 9/9; `test_edit_backend.py` 11/11; `test_graph_api_v2.py` 35/35; `node --test contract/test_if_104_v3_graph_api.test.mjs` 7 pass, 7 skipped (`[real]`), as at the red commit.
Regression: unit suite `discover -s tests` 2717 tests OK (5 skipped, 2 expected failures). `trace_check.py`: 594 ERROR lines, the known ones (EDITPLUS's and other goals' requirements reach the node files only at their merges, `plan.md` "At the merge"; BM-MIA-001, 002 without a TR); the new unit tests mark only REQ-API-096 and 099, which the protected checks mark already.
Still red, as expected (T-02's): TC-API-101 (files, postgres), 102, 103 (files) in `test_editplus_backend.py`; TC-API-066 (changed) in `test_transfer_backend.py`. TC-API-103's PostgreSQL case passes already.

**Deliberate defects (TR-EDITPLUS-011), `python tools/plant_defects.py specs/mia/goals/G-V4.EDITPLUS/defects/T-01.json --python <venv python>`, exit 0:**

| Defect | Failing checks | Result |
|---|---|---|
| the name checked before the kinds | `test_copy_refusals_write_nothing_files`, `_postgres` (TC-IF-104-34), `test_TC_API_098_two_kinds_refused_first` (TC-API-098); plus TC-API-101 (files, postgres), 102, 103 (files), which fail without the defect too (T-02's, see above) | CAUGHT, both named checks among the failing ones |

The tool has no baseline on this branch (REPLAY's baseline comes with its merge, D-808), so the four T-02 failures of the same file show in the row; the named checks are what count, and the v3 suite is green without the defect.

**Merge of `goal/v4`:** not needed for T-01.

**Open questions for the owner (recommended option first)**
(1 and 2 answered by D-910, owner 2026-11-30: both (a), as built.)
1. Route 14 with an unknown or non-integer `version` of the source: IF-104 v3 has no error row for it. Built: 404 `not_found` with `"detail": "version"` (as routes 4 and 10), checked with "the two graphs", before the kinds (as the v3 Python mock reads it). Options: (a) keep it and add the row to IF-104 v3 at a later joint amendment (recommended); (b) keep it unwritten (behaviour only in the code).
2. Route 14 while a copy is set reads the source step from the live store (the writer's store), not from the copy the read routes show. Options: (a) the live store, the master, so the copied data is what is kept there (recommended; T-02's write path names it); (b) the copy, as the page shows it.
