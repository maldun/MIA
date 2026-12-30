# Implementation log: G-V4.GRAPHAPI.CODE

Goal: G-V4.GRAPHAPI.CODE   Line of work: goal/v4.graphapi.code   Supervision: supervised

Core changes are made in the worktree `/home/maldun/prog/Python/MIA-Kokoro-worktrees/code-step-trust`, branch `goal/v4.graphapi.code` of MIA-Kokoro, on this line's pin `7cf20eb` (D-733). The pin of MIA is not moved: with the installed core the CODE checks of a finished task stay red until the owner moves it.

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 Step trust records and services | done, waits for the pin | core `2e2f5e3` (local); MIA: this commit | TC-CODE-001 to 004, 014, 019 (files and PostgreSQL); TC-IF-203-023, 024 and TC-IF-302-016, 017 (real side); core `tests/test_step_trust.py` (13) | F-1, F-2: A-269 |

## T-01: Step trust records and services (2026-12-30)

**What was done (core)**
- `code_steps.py` (new, pure functions on a graph value): which steps are code steps, well formed, the fingerprint. `toolbox.py`: `fingerprint`, `trust_step`, `untrust_step`, `step_trust`, `step_trust_history`, `changed_since_trusted`, `run_check`; `ToolboxError` has `rule` and `detail` (default None). `workflow_library.py`: `put_step_trust`, `step_trust_history`. Core tables: `step_trust`. No signature of `Toolbox` or `WorkflowLibrary` changed.
- `run_check` is in T-01 because TC-IF-203-024 is on its list. `sandbox_available` and the reason `no_sandbox` (REQ-CODE-009) are left to T-03.
- The fingerprint hashes one JSON list of the five parts. Its known answer in `tests/test_step_trust.py` was computed with `sha256sum` (TR-CODE-001).
- Eight digests of the core's `tests/test_storage_characterization.py` changed. They are lists of the tables; a comparison with the installed core showed `step_trust` as the only difference.

**What was done (MIA):** `tests/test_record_tables.py` names the table `step_trust`; it is red with the installed core until the pin moves.

**Planted defects (each in a copy of the core)**
| Defect | Turned red |
|---|---|
| fingerprint over the whole step data | TC-CODE-003, TC-CODE-014, unit tests |
| settings left out of the fingerprint | TC-CODE-003, TC-CODE-014, unit tests |
| earlier records lost after a take-back | TC-CODE-001, TC-CODE-004, TC-IF-203-023, unit test |
| any account may trust or take back | TC-CODE-002, TC-IF-203-023, unit test |
| a `trusted` in the graph is believed | TC-IF-203-024, unit test |

**Regression (my runs, feedback only)**
- Core: 49 test files and the quality gate green on `2e2f5e3`.
- MIA: 270 unit files, 148 acceptance files and the JavaScript tests, in separate checkouts of `f446d859`, against core `047b355` plus T-01. Every red file was run again on installed copies of `7cf20eb` with and without T-01.
- Red on both sides, so not from T-01: later CODE tasks (`test_code_step_run`, `test_code_tool`, IF-104 v4 real side, two JavaScript tests of TC-CODE-018); tests whose server in a container did not answer (`test_chat_views_browser`, `test_run_line_browser`, `test_speak_again_browser`, `test_task_files_browser`, `test_skill_run_view_browser`, `test_skill_run_view_restart`; cause not looked into); `test_skill_path_doc` (its bash block does not find `mia_kokoro`).
- Red only through the way of running, green when run properly: `test_shutdown*` (background jobs ignore Ctrl-C), `test_deps_flaw_check` and `test_mia_kokoro_package` (core given by path).
- `test_checkout_untouched`: red in a fresh checkout with and without T-01, both times only for `ui/certs/mia.crt` and `mia.key`, which a fresh checkout does not have yet.

**Findings**
- **F-1 (blocks T-04; closed by A-269, D-744):** IF-104 v4 exists twice. Here (A-260) route 15 is `trust_step` and 16 `untrust_step`; on `goal/v4.ctxquality` (A-400) route 15 is `create`, already in the core's `main` (`047b355`). Golden numbers from 18 on clash too. One side needs a new version and new numbers, by a joint amendment.
- **F-2 (before T-03; closed by A-269, D-744):** the text of IF-203 v6 gives `run_check(graph)` and three reasons; `plan.md` and the protected tests also use `sandbox_available` and `no_sandbox`. The contract text needs both.
- **F-3:** the shared venv has core `047b355`, this line pins `7cf20eb`. With the venv's core, suites of this line that compare the whole answer of route 1 are red (`limits`, A-409 is not on this line).

**Open for Verify:** TC-CODE-010 (the list part, in `test_code_step_trust.py`) is red until T-02 adds `seed_code_tool`.

## Plan amendments
| ID | Status | What |
|---|---|---|
| A-269 | installed 2026-12-30, approved by maldun, commit `6d3b2c3e`; joint table ticked by the owner | IF-104 v5 for the trust routes (16, 17, golden 21 to 23); IF-203 `run_check` with `sandbox_available` and `no_sandbox`, TC-IF-203-025 (real side red until T-03) |
