# A-409: route 1 answers with `limits`; three whole-body checks tolerate the new key (G-V4.CTXQUALITY, slice S1b, 2026-12-29)

Status: installed, approved by maldun. Patch: `specs/mia/amendments/A-409.patch` (3 files); installer: `tools/apply_amendment_a409.sh`.

- From: IF-104 v4 (A-400) adds the key `limits` (with `label_chars`) to the body of route 1 (`GET /api/v2/me`, `api.me()`). The real backend with the create route (staged core patch `specs/mia/amendments/core-patches/create-route-core.patch`) answers `{"user", "owner", "limits": {...}}`. Checks that compare the whole old body fail on the real side.
- Change: only the assertion. The checks compare the body without the key `limits` (`{k: v for k, v in body.items() if k != "limits"}`), so `user` and `owner` stay exact and any other new key still fails. TC-IF-104-38 and TC-API-105 (label limit, `test_create_backend.py`) already check `limits`.
- Approver: a named person; `tools/apply_amendment_a409.sh --do --approved-by "<name>"` refuses to run without one.
- Joint amendments table of G-V4 (`specs/mia/goals/G-V4/goal.md`): one more row A-409 after A-403, Agreed by empty, State "staged 2026-12-29 on `goal/v4.ctxquality`; not installed". The row is already in the worktree (not in the patch).

## What it changes (three protected or pinned files)
1. `tests/acceptance/contract/test_if_104_v2_graph_api.py` (G-V4 contracts; IF-104 v2 suite, runs on mock, files, PostgreSQL): TC-IF-104-26 (line 478, ben) and TC-IF-104-27 (line 498, anna). The mock keeps its old body, so the check without `limits` serves both sides.
2. `tests/acceptance/test_view_backend.py` (VIEW): TC-API-020 (line 228, anna through the web application): status 200 and the body without `limits` are `[200, {"user": "anna", "owner": True}]`.
3. `tests/test_graph_web_characterization.py` (not protected; KOKORO.FOLDER T-17): three of its digests (`everyone_reads`, `owner_edits`, `store_down`) hash the body of route 1. They change with the new key. Checked: with `limits` removed from every answer, all seven digests equal the old ones, so `limits` is the only difference. The three digests are set to the new values.

## Cross-goal search (whole tests/ folder, protected and not)
- `grep -rnE '"owner": (True|False)|api/v2/me|\.me\(|/me\b' tests`
- `grep -rnE 'owner.{0,6}(True|False|true|false)|"me"|\bme\(' tests`
- `grep -rln 'graph_api_v2|create_app|WebAppProbe' tests` (every suite that runs the real side), then each of them for `owner`.
- Hits that assert the whole body against the real backend: the three above. Others, no change:
  - `tests/acceptance/contract/test_if_104_v2_graph_api.test.mjs` (lines 232, 247) and `test_if_104_v4_graph_api.test.mjs` (143): JS mocks only (the `[real]` cases skip there); the v4 one reads `owner` only.
  - `tests/acceptance/test_create_backend.py` (256, 257), `test_if_104_v4_graph_api.py` (175): already expect `limits`.
  - v3 suites (`test_if_104_v3_graph_api.py`, `.test.mjs`) and the v1 suites: no assertion on route 1. The v2 and v3 mocks keep their old body.
  - `tests/js/graph-viewer-list.test.mjs`, `graph-viewer-frame.test.mjs`: page tests with their own `me` stub; no backend.
  - `tests/test_graph_api_v2.py`: adapted by the core-route task, left alone. `test_graph_web_characterization.py:92` lists the route; see 3.
  - Other real-side suites (`test_edit_backend.py`, `test_context_api.py`, `test_editplus_backend.py`, `test_replay_contract.py`, `test_builder_*`, `test_graph_api_edit.py`, `test_graph_api_context.py`, `test_web_app_live_store.py`): no call of route 1.
  - `tests/smoke`, `tests/integration`, `eval`: no hit.

## Checks run (scratch copy of the tree with the patched core overlay, venv mia312, no model)
- `git apply --check` of the patch on the worktree: clean.
- With `PYTHONPATH=<scratchpad>/overlay` (the patched core): before the patch TC-IF-104-26 and 27 (file store), TC-API-020 and the characterization were red; after it `test_if_104_v2_graph_api.py` (33), `test_view_backend.py` (9), `test_graph_web_characterization.py` (1), `test_if_104_v4_graph_api.py` (9), `test_create_backend.py` (5) and `tests/test_graph_api_v2.py` (37) are green.
- Without the patched core these suites are as red as before (no create route); the patch does not change that.

## Open for the owner
- Whether the A-400 agreement row covers this follow-up (a consequence of A-400, no new contract text).
- The three checks drop `limits` instead of asserting it; the value is checked in TC-IF-104-38 and TC-API-105.

## Install
Look: `bash tools/apply_amendment_a409.sh`. Install: `bash tools/apply_amendment_a409.sh --do --approved-by "<name>"`. Copy the three files from `/tmp/claude-1000/s/606082594858/scratchpad/a409/` first (`A-409-note.md` and `A-409.patch` to `specs/mia/amendments/`, `apply_amendment_a409.sh` to `tools/`).
