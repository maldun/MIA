# Implementation log: G-V4.GRAPHAPI.CODE

Goal: G-V4.GRAPHAPI.CODE   Line of work: goal/v4.graphapi.code   Supervision: supervised

Core changes are made in the worktree `/home/maldun/prog/Python/MIA-Kokoro-worktrees/code-step-trust`, branch `goal/v4.graphapi.code` of MIA-Kokoro, on this line's pin `7cf20eb` (D-733). The pin of MIA is not moved: with the installed core the CODE checks of a finished task stay red until the owner moves it.

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 Step trust records and services | done, waits for the pin | core `2e2f5e3` (local); MIA: this commit | TC-CODE-001 to 004, 014, 019 (files and PostgreSQL); TC-IF-203-023, 024 and TC-IF-302-016, 017 (real side); core `tests/test_step_trust.py` (13) | F-1, F-2: A-269 |
| T-02 The code tool in the sandbox | core done, waits for the pin; A-420 installed, green with this core | core `b3b5e79`, `e5c8df7` (local) | on a copy with A-420: TC-CODE-010 to 013; core `tests/test_code_tool.py` (14) | F-4 to F-7 |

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

**Open for Verify:** TC-CODE-010 (the list part, in `test_code_step_trust.py`) is red until T-02 adds `seed_code_tool` (F-4 is corrected by A-420).

## T-02: The code tool in the sandbox (2026-12-30)

**What was done (core)**
- `toolbox.py`: option `sandbox`; `seed_code_tool` (entry `code.python`, shipped, untrusted, its own text only refuses); `run_code_step(graph, step_id, inputs)`: the refusals of `run_check` again, then the code text and the other inputs by name go to `sandbox.run` with its default limits; any status but `ok` raises, so the runner fails the step.
- `converted_run.stages_from_toolbox`: a step of `code.python` gets that stage. `sandbox.py` and its policy are unchanged.
- **Taken from T-03**, because the checks of T-02 call it (D-739, A-269): `GraphRunner(trust, code_check=None)` with its refusal, and `run_check(graph, sandbox_available=True)` with `no_sandbox`. It is asked before the trust of the nodes, so the reason is `tool_untrusted` and not only `untrusted`. Left for T-03: `RunResult.code_steps`, the run record, and handing `code_check` and the sandbox to `Core`. Nothing in the app calls `seed_code_tool` yet.

**Decided by the owner after the first commit (D-745), core `e5c8df7`**
- Only the code text stored in the graph runs. The fingerprint is of that text; the run's inputs or an earlier step could bring another one for the same data step. Then the step fails and the sandbox is not called.
- The settings reach the code as `data["settings"]` when the step has a settings connection, under the same rule: the run may not bring others than the stored ones. An input named `settings` beside them fails the step.
- After this change: core tests and quality gate green; of MIA the four CODE suites and 19 files around toolbox, runner and conversion again (not the whole regression below, which ran on `b3b5e79`).

**Shown able to fail**
| Defect or stand-in | Turned red |
|---|---|
| the stage doubles the input itself, no sandbox | TC-CODE-011 |
| stand-in sandbox that answers `ok` for every case | TC-CODE-012, all five cases |
| stand-in that leaves the marker file | TC-CODE-012 from the case `write` on |
| stand-in that takes 16 s for the loop | TC-CODE-012, case `loop` |
| stand-in that connects to the listening socket (drafted test) | TC-CODE-012, case `socket` |
| entry seeded as trusted | TC-CODE-010 (both parts), unit test |
| status of the sandbox ignored | TC-CODE-012, unit test |
| code text among the data | TC-CODE-011, unit test |
| `no_sandbox` left out | TC-CODE-009, unit test |
| `code_check` not asked | TC-CODE-005 to 009, unit tests |
| text of the run not compared with the stored one | unit tests only |

**Not done:** TR-CODE-003 asks for each hostile case once with the sandbox replaced by a plain subprocess, and the plan for TC-CODE-012 with the code run in the MIA process. That runs the hostile code outside the sandbox and was not permitted in this session. The stand-ins above run no hostile code; they show that the checks notice a leak, not that the hostile code would leak without the wall.

**Regression (my runs, feedback only):** core: all test files and the quality gate green. MIA: 270 unit files, 148 acceptance files and the JavaScript tests in a fresh clone, against an installed copy of the core with the drafted correction of F-4. Every red file was run again with the core of T-01: the same reds on both sides, except `test_code_step_run`, from 8 to 1 (TC-CODE-015/016, T-03).
- Later tasks: IF-104 v5 real side (T-04), two JavaScript tests of TC-CODE-018 (T-05).
- Core given by path: `test_deps_files`, `test_deps_flaw_check`, `test_kokoro_version`, `test_mia_kokoro_package`, `test_skill_path_doc`.
- Server in a container did not answer, so these say nothing about T-02: `test_chat_views_browser`, `test_run_line_browser`, `test_speak_again_browser`, `test_task_files_browser`, `test_skill_run_view_browser`, `test_skill_run_view_restart`.
- `test_rules_rule_set`: red only while the clone had no branch `goal/v4`; green with it.
- `test_checkout_untouched`: red on both sides only for `ui/certs/mia.crt` and `mia.key`, as in T-01; in the parallel run it also saw `mia.log` of another test.

**Findings**
- **F-4 (closed by A-420):** two protected tests cannot pass as written. `test_code_tool.py` imports `converted_run`, which MIA has only as `mia_kokoro.converted_run`; `test_code_step_trust.py` calls `Toolbox.list_ids`, which no contract has (`offer()` gives the list).
- **F-5 (closed by A-420):** the case `socket` of TC-CODE-012 connects to a closed port and would fail without any sandbox. A-420 opens a listening socket and looks for a connection, as the scenario says.
- **F-6 (open, for Verify):** "no process left" of TC-CODE-012 is not checked by the test, and the five cases are subtests of one test, not tests of their own (TR-CODE-003).
- **F-7 (for T-03):** the runner drops the text of an exception, so the owner sees that C1 failed but not why (timeout, rejected).

**Before the pin moves (after T-03, D-744):** the core's `main` is at `b753f19` (README only, against `047b355`; reported by the session of G-V4.CTXQUALITY). It has to be merged into the core branch `goal/v4.graphapi.code` first.

## Plan amendments
| ID | Status | What |
|---|---|---|
| A-269 | installed 2026-12-30, approved by maldun, commit `6d3b2c3e`; joint table ticked by the owner | IF-104 v5 for the trust routes (16, 17, golden 21 to 23); IF-203 `run_check` with `sandbox_available` and `no_sandbox`, TC-IF-203-025 (real side red until T-03) |
| A-420 | installed 2026-12-30, approved by maldun, commit `67c9ff94` | tests of T-02 corrected (F-4), the socket case can fail (F-5), settings of a code step reach its code: REQ-CODE-011, TC-CODE-011 (D-745) |
