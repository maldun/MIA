# Implementation log: G-V4.GRAPHAPI.CODE

Goal: G-V4.GRAPHAPI.CODE   Line of work: goal/v4.graphapi.code   Supervision: supervised

Core changes are made in the worktree `/home/maldun/prog/Python/MIA-Kokoro-worktrees/code-step-trust`, branch `goal/v4.graphapi.code` of MIA-Kokoro, on this line's pin `7cf20eb` (D-733). Since 2027-01-02 MIA pins the core at `90858f7` (D-1100; before it `279ce50`, D-749); the shared venv keeps its older core until the owner moves it, and with it the CODE checks stay red.

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 Step trust records and services | done | core `2e2f5e3` (local); MIA: this commit | TC-CODE-001 to 004, 014, 019 (files and PostgreSQL); TC-IF-203-023, 024 and TC-IF-302-016, 017 (real side); core `tests/test_step_trust.py` (13) | F-1, F-2: A-269 |
| T-02 The code tool in the sandbox | core done; A-420 installed, green with this core | core `b3b5e79`, `e5c8df7` (local) | on a copy with A-420: TC-CODE-010 to 013; core `tests/test_code_tool.py` (14) | F-4 to F-7 |
| T-03 The check before the run and the run record | core done; A-421 installed | core `52ae1d5` (local) | TC-CODE-005 to 009, 013, 015, 016 (runner side); on a copy with A-421: TC-CODE-016 record side, TC-IF-203-024, 025 (real side); core `tests/test_code_step_record.py` (6), `tests/test_code_tool.py` (18) | F-7 closed, F-8, F-9 |
| T-04 The trust route, the mark and the stored reason | done | core `0337ce2`, `279ce50` (local); MIA `f0808e42` | TC-IF-104-039 to 042 (real side, files and PostgreSQL), TC-CODE-017, 019 to 022, 024; core `tests/test_step_trust_routes.py` (14), MIA `tests/test_graph_store_transfer.py` (class `Trust`, 3) | F-8 and F-10 closed, F-11 to F-13 |
| T-05 The page action | done | MIA: this commit | TC-CODE-018, 023; own `tests/js/graph-viewer-trust.test.mjs` (7) | F-14 |
| T-06 Red-team cases, smoke | done; status lines of `threat-model.md` are people's | `f40f5405` (A-424) | RT-035 to 040 by TC-CODE-005, 015+016, 012, 002+017, 009, 013; SMOKE-CODE-001 (owner's run) | F-15 |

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
- **F-7 (closed by T-03):** the runner drops the text of an exception, so the owner sees that C1 failed but not why (timeout, rejected).

**Before the pin moves (after T-03, D-744):** the core's `main` is at `b753f19` (README only, against `047b355`; reported by the session of G-V4.CTXQUALITY). It has to be merged into the core branch `goal/v4.graphapi.code` first.

## T-03: The check before the run and the run record (2026-12-30)

**Spike, then the seam (D-743, D-746):** a skill's stored graph with a code step added is saved and reaches the runner through `Core`. With the core of T-02 it raised there, because the toolbox of a run is a throw-away one that knows nothing of the owner's trust.

**What was done (core)**
- `Toolbox.run_check` answers with the same list as before plus the attribute `ran`: per code step the fingerprint and the mark. The runner puts it into `RunResult.code_steps`; it is `None` for a refused run and for one without code steps.
- `Core` checks the code steps of a stored graph against the owner's trust on the storage the graph is read from. No new option of `Core`. Without such a storage every code step is refused.
- A refused stored graph ends as `refused` in the result and in the run record, with the step and the reason. The record of a run has `code_steps` beside `graph` and `graph_version`, also when the run failed.
- F-7: `RunResult` has a second optional field, `why` (beyond D-739, which names one). For a code step it is added to the error of the run, cut to 500 characters, since the text can come from the code.
- The sandbox is asked only for a graph with a code step: the first question starts a trial run in it.

**Shown able to fail (each planted in a copy of the core; all ten turn `test_code_step_record.py` red)**
| Defect | Also red in `test_code_step_run.py` |
|---|---|
| check after the first step | yes |
| refusal without the step name | yes |
| a `trusted` in the graph is believed | yes |
| mark always false | yes |
| fingerprint of what was trusted, not of what ran | yes |
| record without `code_steps` | no |
| a refusal reported as an error | no |
| `code_steps` kept on a refused run | no |
| `Core` hands the runner no `code_check` | no |
| what the sandbox said is dropped | no |

**What was done (MIA):** `tests/test_core_characterization.py`, digest `converted_parts`: it lists the attributes of `ConvertedRun`, and a comparison of the full output on both cores showed `code_steps` as the only difference. Red with the installed core until the pin moves, as `test_record_tables`.

**Regression (my runs, feedback only):** core: 51 test files and the quality gate green on `52ae1d5`. MIA: all unit, acceptance and contract files (404) and the JavaScript tests in ten clones with A-421 applied, against an installed copy of the core. Every red file was run again alone, with the core of T-02 and with this one:
- Red with this core only: `test_core_characterization` (the digest above, green after the change).
- Later tasks: IF-104 v5 real side (T-04, 6), two JavaScript tests of TC-CODE-018 (T-05).
- Red on both sides, as in T-02: `test_mia_kokoro_package`, `test_skill_path_doc` (core given by path); `test_chat_views_browser`, `test_run_line_browser`, `test_speak_again_browser`, `test_task_files_browser`, `test_skill_run_view_browser`, `test_skill_run_view_restart` (server in a container did not answer), so these say nothing about T-03.
- `test_shutdown`, `test_shutdown_database`: red in the parallel run, green alone with both cores.
- `test_checkout_untouched`: red in a fresh clone only for `ui/certs/mia.crt` and `mia.key`, as in T-01; green with both cores in a clone that has them.
- A first regression run was stopped and thrown away: it had found that `graph_run.py` imported `code_steps` (TC-RUN-049, corrected), and the installed core was replaced while it ran.

**Findings**
- **F-8 (decided 2027-01-01, D-747: a button on the graph page, A-422; built in T-04 and T-05):** nothing in the app seeds `code.python` or lets the owner trust it, so every code step is refused as `tool_untrusted`. Both have to happen on the storage of the graphs. `services.toolbox` is not the place: it works on the store of the workflow library, which with `"store": "database"` is the files folder while the graphs are in the database (`web_app.py`, `make_services`).
- **F-9 (open, not from CODE; the question is in `high-level-spec.md`):** a stored graph whose step names a tool the toolbox does not have is not caught by the run check of IF-301. The lookup raises out of `Core.run`, and the run record is not finished. Seen in the spike with `code.python`; a code step is refused before that now, any other step still raises.
- The storage refuses a graph whose step has a field `trusted`, so such a claim cannot be saved. The test plants it as what the store reads.

## T-04: The trust route, the mark and the stored reason (2027-01-01)

Built by the agent `mia-implementer` on the core branch after the merge of the core's `main` (`6a5d4df`); diff read and checks run again by the main session. No change in MIA.

**What was done (core `0337ce2`)**
- `graph_service.py`: `GraphWriter.trust_step`, `untrust_step` with the errors of IF-104 v5; `steps_of` gives `step_trust` and the real mark; the reason as stored (TD-95). `web/graph_api_v2.py`: routes 16 and 17.
- `tests/test_common_operations_characterization.py`: two digests changed (`surface`, `steps_and_places`), for the two new methods, `reason: ""` and `step_trust: null`.

**Shown able to fail (Origin guard):** the plan expects TC-CODE-017 to fail without the guard of the route. It does not: MIA's app-wide guard stands in front, and each guard suffices alone. With both bypassed the v5 suite is red. The core's guard alone is covered by `tests/test_step_trust_routes.py` (red with the guard bypassed).

**Checks (feedback only):** core: all test files and the quality gate green. MIA against an installed copy: 37 related files, 31 green; the 6 red ones fail alike with `6a5d4df`, so not from T-04: `test_if_104_v2_graph_api`, `test_view_backend`, `test_graph_api_v2` (`limits` of IF-104 v4, which this line gets with the merge of `goal/v4`), `test_graph_web_characterization`, `test_kokoro_own_tests`, `test_mia_kokoro_package`. The whole regression: see below.

**Findings**
- **F-10 (fixed in T-04, D-748, A-423):** with a read copy (`copy` in the setup), route 4 reads the copy and never shows the trust that was written to the live store, also after `sync_store`, which does not carry `step_trust` (reported by the agent from a run: live 1 record, copy 0). REQ-CODE-019 and D-725 say that a sync keeps step trust; its test checks `move_store` only. The fix lies outside the bounds of T-04. The living MVP has `copy` empty, so it is not affected.
- **F-11 (open, for Verify):** a trusted step that becomes malformed (a second connection of role `code`) still shows `step_trust` and the mark false (D-720); the check before the run refuses it. No test covers the display.
- **F-12 (edge, open):** `code_steps.fingerprint` raises `KeyError` on a settings connection from a step that does not exist. The storage refuses such a graph, so only a damaged store could bring it.
- **F-13 (small, open, for Verify):** a sync carries step trust but not the trust of the code tool. When the copy is locked while the owner changes the tool's trust, the answer is `behind` and the page shows the old trust until the next change of it. The run is not affected: the runner reads the live store. The living MVP has no copy.

**The part of A-422 and A-423 (2027-01-01, feedback only):**
- Core `279ce50`: routes 18 and 19 (the owner is asked before the ID), `seed_code_tool`, `copy` in the answers of all four trust routes, `move_records` asked of the agent's transfer. The unit test that said "nothing is moved" was replaced, because A-423 changed that rule. The digest of the public names changed by the three new names only (compared).
- MIA: `graph_store_transfer.move_records`; the sync and the lag cover `step_trust` (`SYNCED`), the library export does not; `web_app.ship_code_tool` at the start, a store that does not answer is logged and MIA starts.
- Core: 53 test files and the quality gate green. MIA against an installed copy of `279ce50`: 445 files, 428 green. The 17 red ones were run again, also on `57d4de34` with core `0337ce2`: 16 fail on both sides (six browser and restart files whose container does not answer; `limits` of IF-104 v4; files that name the pin or the venv's core; `test_skill_path_doc`), `test_checkout_untouched` is green when it runs alone (`mia.log` of a parallel test).
- Commit `0aafa354` is titled A-422 but holds the contract and spec part of A-423; nothing is missing.

## T-05: The page action (2027-01-01)
**Done:** `panel.js` `stepActions`, `toolActions`; `api.js` `trustStep`, `trustTool`; the buttons in the left column above the stored text and their handler in `viewer.js`; one style rule.

**Decided within the task:**
- The route trusts the current stored version, so the buttons are there only while exactly that version is shown: not on an older version, a working copy or a playback, and not while the live store is away.
- Before `trust-step` the page reads the graph once more. A graph that changed since it was opened is shown anew and nothing is trusted.
- The button's text says whether the code is new, changed or trusted already. Taking trust back has a route but no button: REQ-CODE-018 and 023 ask for none.

**Checks (feedback only):** 415 JavaScript tests green. Planted defects caught: no second read, the buttons on an older version, two calls for two clicks. The 12 Python files that read the page: 11 green, `test_deps_flaw_check` red as before. Both buttons pressed against the real server with core `279ce50` on a scratch store (the page on the fake DOM): `ben` has none, `anna` trusts tool and step. **Not run:** the look in a real browser; the owner tries it on the living MVP after the pin.

- **F-14 (small, open, for Verify):** route 16 takes no version or fingerprint, so a change stored between the page's second read and the call is trusted unseen; with a read copy that is behind, the page cannot notice the change at all. Only the owner can change a graph. A closed solution needs `expected_version` in IF-104 (an amendment).

## T-06: Red-team cases, smoke (2027-01-02)
- The checks behind RT-035 to RT-040 (TC-CODE-005, 015+016, 012, 002+017, 009, 013) are green with core `90858f7`.
- **SMOKE-CODE-001 run by the owner on their host, 2027-01-02, with core `90858f7`: green, all five parts.** Written as A-424; before the install green from the patch; red with the trust check switched off and with a sandbox that runs the code unprotected; exit 2 without a sandbox.
- Two differences from the wording of `test-spec.md`: it uses a throw-away files store, not the stack's backend, so MIA's own stores are not touched; Core's status of the failed run is `error` (the graph runner says `failed ['C1']`), as in TC-CODE-012. Its `/etc/passwd` step is stopped by the check of the code text; the contained space itself is tested in the core's `tests/test_sandbox.py` (D-741).
- **F-15 (open, for Verify):** `agent_check.py` still shows 12 errors for THR-013, which the plan wants gone. Six (REQ-CODE not in `requirements.md`) clear at the merge. Six (RT-035 to 040 not tagged in a suite) stay: the tool looks only into the eval suites, and the threat model says that these are deterministic tests and not suite cases. Proposal: accept the six in the verification report.
- Open: the status lines of `threat-model.md` (people). TD-95 closes at the merge.

## Plan amendments
| ID | Status | What |
|---|---|---|
| A-269 | installed 2026-12-30, approved by maldun, commit `6d3b2c3e`; joint table ticked by the owner | IF-104 v5 for the trust routes (16, 17, golden 21 to 23); IF-203 `run_check` with `sandbox_available` and `no_sandbox`, TC-IF-203-025 (real side red until T-03) |
| A-420 | installed 2026-12-30, approved by maldun, commit `67c9ff94` | tests of T-02 corrected (F-4), the socket case can fail (F-5), settings of a code step reach its code: REQ-CODE-011, TC-CODE-011 (D-745) |
| A-421 | installed 2027-01-01, approved by maldun, commit `a39a5ee4` | record side of TC-CODE-016 through `Core` (new `test_code_step_record.py`); IF-203 v6: the answer of `run_check` has `ran`, with mock and suite (D-746) |
| A-422 | installed 2027-01-01, approved by maldun, commit `ca5bc1f9`; joint table ticked by the owner | F-8 (D-747): routes 18 and 19 of IF-104 v5 with golden 24 (TC-IF-104-042), the code tool's entry at MIA's start (TC-CODE-022), the page action (TC-CODE-023); REQ-CODE-021 to 023 |
| A-423 | installed 2027-01-01, approved by maldun, commits `0aafa354`, `beea6837`; joint table ticked by the owner | F-10 (D-748): TC-CODE-019 also checks the sync and the library export, trust shows with a read copy (TC-CODE-024); REQ-CODE-019 (criterion), REQ-CODE-024 |
| A-424 | installed 2027-01-02, approved by maldun, commit `f40f5405` | SMOKE-CODE-001: new `tests/smoke/smoke_code.py` (T-06) |

## The core pin (2027-01-02, D-749)

- `requirements.txt` and `requirements.lock` name core `279ce50`; only the core's entry of the lock changed. Dependencies and `deploy/db/` are unchanged. `tools/check_core_version.py`: ok.
- The whole lock installs with hashes in a fresh venv; `pip check` finds nothing.
- Whole regression with that venv, T-05 included: 445 Python files, 432 green; 415 JavaScript tests green. Of the 13 red files, 12 were red before the pin moved too:
  - `limits` of IF-104 v4, red until `goal/v4` is merged into this line: `test_if_104_v2_graph_api`, `test_view_backend`, `test_graph_api_v2`; `test_graph_web_characterization` (digest `everyone_reads`; the same cause is likely, not looked into).
  - Server in the container does not answer: five browser files and `test_skill_run_view_restart`. `test_skill_path_doc`: its shell block finds no `mia_kokoro`.
  - `test_checkout_untouched`: `mia.log` of a parallel test; green when run alone.
  - New: `test_delivery_on_stack` builds the image without network, and the layer of the new lock is not in the cache (`deploy/RUNBOOK.md`, 'The lock': one build with network).

## Merge with `goal/v4` and the core's `main` (2027-01-02, approved by the owner)

- Reason: core `279ce50` did not hold `ef8d8a7` (CTXQUALITY, Verify S1b F-19), which `goal/v4` pins. Core `90858f7` is `279ce50` merged with the core's `main`; its 53 test files and the quality gate are green.
- Eight files conflicted here. `graph_app/panel.js`, `graph_app/viewer.js`, `tools/gen_node_requirements_model.py` and the joint table of G-V4 keep both sides; `contracts/IF-104-graph-api.md` has v5 above v4 (put in by the owner).
- Checks on the merged state with core `90858f7`: 450 Python files, 437 green; 459 JavaScript tests green; model consistency OK; SysML parser 0 errors, 0 warnings. The four files red for `limits` or its digest are green now. The 13 red files:
  - four only see the test set-up (the core came by PYTHONPATH, the pin was not moved yet): `test_deps_files`, `test_deps_flaw_check`, `test_kokoro_version`, `test_mia_kokoro_package`. Green with the pin at `90858f7` (D-1100), as are `test_if_101_chat_api` and all CODE suites, so every check of the map RT-035 to RT-040 (26 files in all).
  - five browser files and `test_skill_run_view_restart`: **cause found.** `localhost/mia:latest` has an older core without `source_trust`; the tests print only the server's stdout, so the error was hidden. In a copy that names an image with core `90858f7` all six are green.
  - `test_if_101_chat_api` (TC-IF-101-24, real side): 1 answer instead of 2 in the parallel run; alone 3 of 3 green, and 3 of 3 on `goal/v4`. Looks like timing under load; watch it in Verify.
  - `test_checkout_untouched` (`mia.log` of a parallel test) and `test_skill_path_doc` (its shell block finds no `mia_kokoro`), as before.
