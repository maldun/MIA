# Verification report: G-V4.BUILDER (the context-graph builder)

**Goal:** G-V4.BUILDER (subgoal of G-V4), supervised
**Branch:** goal/v4.builder @ `01c14fa1` (round two; round one was `ecfa069c`)   **Parent line of work:** goal/v4 (merged in once, `b46e1d80`)   **Plan baseline:** tag `plan-baseline-builder` (`b311d65e`)
**Date:** 2026-12-01 (round one), 2026-12-05 (round two)   **Reviewers:** (human review pending: see "Transcript review"), Claude Sonnet 5.5 (AI; fresh session, signs this report as the verifier; did not see the implementation)
**Reference host:** the owner's host (Fedora, RX 7800 XT 16 GB), Ollama at `127.0.0.1:11434`, Python 3.12 venv `mia312`. **Pins held:** MP-light `gemma4:12b-it-qat` sha256:38044be4…, MP-full `gemma4:26b` sha256:001e5daf… (the digests assert of TC-CGB-024 passed for both).

## Verdict
**[ ] Verified   [X] Verified with accepted deviations   [ ] Not verified**   (the owner ticks one; not pre-filled)

**Final state (2026-12-05): the owner ticked "Verified with accepted deviations"** after round two and two short re-Verifies (proposed: Verified, V-17 closed, V-18 to V-20 closed by A-316; TC-CGB-054 decided MET, 40 of 40 relations right); the accepted deviations are listed under "Accepted deviations". **Round two (2026-12-05) had proposed: Not verified yet** (V-12, four protected tests missed the second skill file; REQ-CGB-029 awaited the owner's marks); see "Round two" below. Round one, 2026-12-01: **Not verified.** Four findings block (V-1 to V-4), and V-1 and V-2 need the owner's decision before anything is built. The rest of the branch is in good order: all 62 requirements have a test row and a marker (58 clean), the builder acceptance modules, the JS tests and the real-model network check (TC-CGB-051) are green, and no protected file changed without an installed amendment. Approved by: –

## Round two (2026-12-05, Claude Sonnet 5.5, a fresh session that did not fix anything)
Proposed verdict of round two: **Not verified yet, one blocking finding (V-12, a protected-test count) and one open piece of evidence (TC-CGB-054, the owner's marks).** Everything else of round one is fixed or accepted (D-945 to D-947).

| Check | Result |
|---|---|
| Protected files vs `plan-baseline-builder` | 20 files changed since the baseline that `goal/v4` did not also change; each appears in an installed amendment (A-294, A-296 to A-304, A-306 to A-308) and **18 equal the latest amendment copy byte for byte**. The other 2 (`test_run_graph_order.py`, `rules_graphs.py`) differ only by `goal/v4`'s A-225 and A-229 (CONTEXT), as in round one. `eval/baselines`, `benchmarks` unchanged. `eval/suites/builder_equiv` is the plan's. |
| Unit suite (`unittest discover -s tests`, venv python, started with output to a file) | **2814 run, OK, 4 skipped, 2 expected failures** (878 s); the shutdown tests passed too. |
| Acceptance, 112 modules one by one | 104 OK. **8 not OK:** `test_decide_guard.py`, `test_judge_calibration.py` (V-9, as before); **4 caused by this branch (V-12)**: `test_graph_loader.py` TC-GTB-052, `test_run_graph_order.py` TC-WFM-186, `test_rules_measures.py` TC-RUN-040, `test_migration_writers.py` TC-WFM-216 (all four are OK on `goal/v4` `fd38db20`); **2 red on `goal/v4` itself, not BUILDER's (V-13)**: `test_migration_move.py` (1 failure, 4 errors: TC-WFM-204, 208, 217 and 1 more) and `test_migration_two_stores.py` (TC-WFM-218). |
| Round one's red protected tests | TC-WFM-060 (`test_skill_conversion.py`) and TC-GA-066 (`test_graph_edit_browser.py`): both OK. |
| JS: `node --test "tests/js/*.test.mjs" tests/acceptance/*.test.mjs tests/acceptance/contract/*.test.mjs` | 423 run, 393 pass, 0 fail, 30 skipped (by design: the "real side" of contract suites runs elsewhere; none is a builder test). The builder page tests: 10 of 10. |
| TC-CGB-051 on the real stack (image rebuilt from `01c14fa1`, `--add-host ollama:host-gateway`, D-944) | OK, 2 tests, 17 s (HostGuard and the container run). |
| V-2 re-check | `tests/test_builder_run_record.py` (6 tests, in the green unit suite): a build leaves one run of workflow `context.build`, the event `context_read` is in the run's events, a refusal before the run leaves none, `model=full` names MP-full. `tests/test_web_app_wiring.py` checks that `web_app.py` uses `core_build(core)` and no direct `build`. I read `core_build`, `graph_api_v2.create_builder_blueprint` and the `common_operations._late` hook: they match. |
| Model steps (RT-020 to 024, threat model) | `library/pipelines/context.build` and the two `view.builder_*` nodes name no tool; both skill files carry `tools: []`; `test_builder_red_team.py` green. |
| Verification matrix | **54 items** (REQ-CGB-001 to 046 as numbered in the goal's `requirements.md`, REQ-GA-200 to 209): all have a test row in `test-spec.md`, and all but one a test file naming it. The one: **REQ-CGB-029 / TC-CGB-054 is inspection** (the owner's marks, A-306): **open**. |
| Static | `bandit -ll` on `context_builder.py`, `graph_api_v2.py`, `tools/build_context.py`, `web_tools.py`, `common_operations.py`: nothing at medium or above (venv in the scratchpad, since `tool_env.sh` still refuses without gitleaks, V-10). `ruff` C901 (limit 10): `saved_version` 12, `create_builder_blueprint` 18 (the neighbouring `create_graph_v2_blueprint` is 27): noted, not a gap. Secrets scan not run. |
| Dependency | `pypdf==7.2.0` is the only change of `requirements.txt` (D-525 (8)); not audited (dependency cleanup is its own goal). |
| Shared code | `web_tools._INJECTION`: the builder phrases and the narrowed `system prompt` pattern (D-874, D-886; web skills get the same hints); `harness.EXPECTATIONS` adds `equal`; both are covered by tests and decisions. |
| VRAM | `ollama ps` after the run: MP-light `gemma4:12b-it-qat` 7.97 GB fully in VRAM, context 8192, digest `38044be4…` as pinned. Tokens and seconds per run not measured (no model run of the shipped path in this round; see "Not done"). |
| TC-CGB-024 (regression log) | not run (optional, not gating since A-306). |

### New findings of round two
| # | Finding | Severity | Destination |
|---|---|---|---|
| V-12 | **Four protected tests count skills and do not know the second skill file** `context_build_full.md` (D-947; 17 skills, `ls skills/*.md`). TC-RUN-040: `SKILL_COUNT = 16` (`tests/helpers/rules_graphs.py:34`), got 17. TC-GTB-052 and TC-WFM-186: `ADDED_SINCE_ORACLE = ("context_build.md",)` (line 37) lacks `context_build_full.md`, so the oracle comparison reads a skill the oracle never had. TC-WFM-216: expects 15 skills (`test_migration_writers.py:72`, MIGRATION's test merged in); it was already red with `context_build` alone, so round one's merge into `goal/v4` could have shown it. A-300 and A-307 covered only the first skill. The tests are green on `goal/v4`. | **Medium** (red protected tests on the line of work) | Plan amendment, the owner installs: `SKILL_COUNT` 17, `ADDED_SINCE_ORACLE` plus `context_build_full.md`, TC-WFM-216 to 17 (or "the skills of `goal/v4` plus the builder's two"). The implementer needs an A-number from the owner (BUILDER's block is used up). No code change. |
| V-13 | `test_migration_move.py` and `test_migration_two_stores.py` fail on `goal/v4` `fd38db20` too (5 tests, e.g. TC-WFM-208 and 217 raise `MigrationRefused: not a real-move report (kind real, nothing moved)`, TC-WFM-218 finds only `verify.single@1` in the graph store). Not BUILDER's code. They were green in MIGRATION's Verify (per its report), so something changed since then, perhaps the date (today 2026-12-05) or the environment; I did not look further. | Medium for `goal/v4` | outside BUILDER: tell the MIGRATION line before its Deploy |
| V-15 | **A model server that drops the connection gives a `done` build with no proposals.** The two model nodes of `context.build` have `on_error: default`, so an error that `pipeline_model._unreachable` does not match becomes `bad_reply` per chunk, and the route would save an empty version. Checked on the app's wiring (`OllamaModel` over `TurnClient`, a client that raises): connection refused and reset **do** end the run ("Can't reach my brain right now beep"); **a dropped connection** (httpx `RemoteProtocolError`, "Server disconnected without sending a response") does not. (My first sample runs used the client without `TurnClient`, which made every error look swallowed; corrected 2026-12-05.) | **Medium** | A-313 drafted (REQ-CGB-050, TC-CGB-059, TC-CGB-060); then Implement, test first |
| V-14 | Not a finding but a note: V-5 (`c10f6e35` labelled `refactor`, history pushed) stays a noted deviation as the owner decided; V-6 goes to the Deploy preflight (D-946). | Info | – |

### Round one's findings now
| # | State |
|---|---|
| V-1 | decided (c) (A-306); REQ-CGB-028 is equality on the same scripted replies only; REQ-CGB-029 needs the new sample (**open**, below) |
| V-2, V-3, V-4, V-7, V-8 | fixed and re-checked above (V-3 TC-WFM-060 and V-4 TC-GA-066 green; but V-3's cause came back as V-12) |
| V-5, V-6, V-9, V-10, V-11 | accepted or routed (D-946) |

### Amendments A-310 to A-315 (2026-12-05; installed by the owner and committed as `fb607c5a`; A-block A-310 to A-319, D-948)
**State:** all six installed in the order A-311, A-313, A-312, A-314, A-315 (A-310 independent). REQ-CGB-037 Approved; REQ-CGB-048, 049, 050 and REQ-GA-210, 211 still `Draft` in the files at this commit (the owner approves; REQ-GA-211 was reported approved by the owner in the session but the Status line was not yet saved). The real sides of TC-IF-107-06, TC-CGB-003/057/058/059/060 and the IF-106 contract are red until Implement T-10 (expected: the drafts precede the code). Decisions: D-949 (A-313: shared `_unreachable` fix naming `RemoteProtocolError` and `ReadError`, no retry), D-950 (connections show source and changed passages).
- **A-310** (V-12): `SKILL_COUNT` 17, `ADDED_SINCE_ORACLE` plus `context_build_full.md`, TC-WFM-216 counts the skills of the folder. The four tests are green with the drafts (run here as if installed).
- **A-311**: REQ-CGB-037 names the event kind `context_read`; TC-CGB-050 asserts it (green at once with the drafts).
- **A-313** (V-15): new REQ-CGB-050 (Draft), TC-CGB-059, TC-CGB-060; Implement afterwards (name the dropped connection in `pipeline_model._unreachable`).
- **A-312** (the quote check, `follow-up-quote-check.md`): REQ-CGB-048 and 049 (Draft), IF-107 v1 `passage_match`, stub and contract suite (TC-IF-107-06), TC-CGB-057 and 058; Implement T-10 afterwards. The spec-file amendments are stacked: **install A-311, then A-313, then A-312, then A-314** (the scripts refuse otherwise; A-310 is independent).
- **A-314** (the editor shows changed passages): REQ-GA-210 (Draft), TC-GA-211, the saved mark holds `passage_match` (IF-106 v1, both IF-106 mocks and the contract suite), page hook `[data-passage-changed]`; Implement with T-10. Replayed in that order on a scratch copy: final files equal A-312's drafts.
- **A-315** (connections, D-950): new REQ-GA-211 and TC-GA-212; the panel of a connection from a build shows document, passages, original relation and `changed`; Implement with T-10 (`selectConnection` shows `sourceParts(edge)`). Extends A-314 (open point 2 of its note, decided).

### Follow-up wanted by the owner (not blocking)
`follow-up-quote-check.md` (same folder): the builder's check logs, per accepted passage, whether it is verbatim or changed (REQ-CGB-048, record field) and one `quote_check` event per run (REQ-CGB-049); words left out stay refused. Draft only; it needs an A-number and a task after V-12 and V-15.

### Open: TC-CGB-054 (REQ-CGB-029)
**Run valid, marks complete: rule of D-948 MET (40 of 40 relations right, 0 invented), decided on 2026-12-05.** Plan, driver, draw and scorer: `specs/mia/goals/G-V4.BUILDER/sample-054/` (seed 20261123 before any result; run of 15:40 to 16:01 on 2026-12-05, MP-light digest `38044be4…`, 804 proposals; attempts 1 and 2 invalid, kept). By the owner's decisions the 80 item cards with a verbatim or shortened passage are exempt and the owner marks the 40 relation cards under the rule of D-948 (at most 4 invented, at least 28 right). **Marks received (`tc-cgb-054-marks.json`, re-downloaded after T028 was marked): 40 of 40 marked: 40 right, 0 useless, 0 wrong, 0 invented (`score_054.py`: MET; the old 120-card reading is MET as well). Only T028 differs from the first download (it was unmarked, now right).** Scope as decided: relations only; the 80 item cards (77 verbatim, 3 shortened) are exempt by the machine check, so items are not judged by the owner's marks and definitions and facts stay unmeasured (D-882). The earlier plan (120 cards, at most 4 invented, at least 91 right) was replaced by the owner's exemption of items (D-948). The marks are the owner's alone. The n6 marks are not carried over (V-1).

## Round one (2026-12-01, kept as history)
### What blocks (read this first)
| # | Finding | Why it blocks |
|---|---|---|
| V-1 | **TC-CGB-024 / REQ-CGB-028 fail, with a located cause.** The builder's request differs from spike C's by one field: the Python `ollama` client sends `"tools": []`, the oracle's raw HTTP body has no `tools` key, and that changes the model's reply, deterministically. | An eval criterion is FAIL after the one fresh-process re-run (TR-BUILDER-004). The carry-over of the owner's marks (D-521 (2)) rests on this equality. |
| V-2 | **A build through the shipped route or command leaves no run record.** The route calls `context_builder.build()` directly. The stored workflow `context.build@1` runs only in tests, through Core. | REQ-CGB-003 and OC-5 ("every builder run is recorded like any other run") are not met in the product; REQ-CGB-037's event is in no run record either. |
| V-3 | **Protected test TC-WFM-060 is red** (`tests/acceptance/test_skill_conversion.py`): it expects exactly 15 skills; `context_build` is the 16th. A-300 amended three tests and missed this fourth. | A red protected test on the line of work. Needs an amendment. |
| V-4 | **Protected test TC-GA-066 is red** (`tests/acceptance/test_graph_edit_browser.py`): the side panel now has an eighth `[data-part]`, `proposed`, where REQ-GA-079 and the test have seven. | Same. Needs an amendment (or the code changes). |

## Automated checks
| Check | Result |
|---|---|
| Unit: `python -m unittest discover -s tests` (venv python) | 2775 run, 4 skipped, 2 expected failures. **5 failures, all in `test_shutdown*.py`**, caused by how I started the run (a `nohup … &` job ignores SIGINT, and those tests send it). Both modules re-run in the foreground: 15 OK and 5 OK; the files are unchanged since the baseline. Counts as green. |
| Acceptance, every module of `tests/acceptance/` (104 files, each as a script, one by one) | 100 OK. **2 red: `test_skill_conversion.py` (V-3), `test_graph_edit_browser.py` (V-4).** 2 do not start as scripts (`test_decide_guard.py`, `test_judge_calibration.py`: `tools/behaviour.py` shadows `behaviour.py` when `tools` comes first on the path): **pre-existing**, unchanged since the baseline, outside BUILDER (V-9). Note: `discover -s tests/acceptance` fails with a module-name clash, and `discover -s tests` does not reach `tests/acceptance`, so Implement's unit count never covered these modules. |
| Builder acceptance `tests/acceptance/test_builder_*.py` | 12 modules, all OK (checks 8, command 5, end_to_end 1 with Firefox, limits 7, reading 4, read_stage 1, red_team 5, route 6, steps 12, workflow 4; equivalence and host_only skip without their switches, run below). |
| JS: `node --test "tests/js/*.test.mjs" "tests/acceptance/*.test.mjs"` | 348 of 348 pass. |
| Real model, TC-CGB-051 (`MIA_BUILDER_NETCHECK=1`, image rebuilt from the head with `--pull=never`, `ollama` mapped with `--add-host`, D-944) | OK in 10.9 s: HostGuard (can fail) and the container run; the marker went only to `ollama`. |
| Real model, TC-CGB-024 (`MIA_BUILDER_EQUIV=1`) | **FAIL**, see V-1 and "Eval criteria". Run to 2 of 78 cases, then stopped: about 6.5 min per case (about 8 h in all), and the cause was found. |
| Protected material vs `plan-baseline-builder` | No change outside an amendment. Every non-merge commit that touches `tests/acceptance`, `tests/helpers`, `tests/smoke`, `eval/suites`, `test-requirements.md` is a `plan: A-xxx installed` commit or comes from a `goal/v4.*` line through the merge. `eval/baselines` unchanged. The new files under `eval/runs/` are not protected. |
| Installed drafts = protected files (script, 67 files of A-294 to A-304) | 64 identical. 3 differ, all explained: `requirements.md` (REQ-GA-209 Draft → Approved, `598d1799`, owner's word); `test_run_graph_order.py` and `rules_graphs.py` (A-300's draft was cut before A-229 and A-225 of `goal/v4`; HEAD = the `goal/v4` side of the merge + A-300's delta, checked by diff). |
| Amendment approvers (P9) | Install commits are authored by the owner's account; each draft names the owner. `Co-Authored-By` trailers name Claude on most, as the owner ran the apply scripts in an agent session. I cannot tell more from git: **the owner should confirm** that A-294, A-296 to A-304 were installed by them. |
| Traceability and goals | `trace_check.py` and `goal_check.py` give hundreds of errors on `specs/mia` and on the goal folder, of the known kind: BUILDER's IDs live in the goal folder until the merge (D-879), GL10 on OC-5. Not a signal. I built the matrix below by script instead. |
| `agent_check.py` | 35 errors, A8 on THR-014 to 016 (BUILDER's requirements not in the system `requirements.md`, same cause) and 2 older (MP-tiny moving tag, THR-009/011). Nothing new from the code. |
| SysML | `check_sysml.sh`: 4 files, 0 errors; `check_sysml_model.py`: OK. |
| Refactoring commits (`refactor_check.py`) | 1 error: `c10f6e35`, see V-5. |
| Agent configuration (`agent_config_diff.py`) | No changes. |
| Architecture | `context_builder.py` imports only the standard library at module level; the build route and `AppModel` match the `buildLink*` and `builderResultLink` interfaces of the model. Not checked with `import-linter`. |
| Static, security, dependencies, secrets | **Not verified with tools:** `tool_env.sh` refuses to start without `gitleaks` (missing), so ruff, bandit, vulture, pip-audit did not run. By hand: no `subprocess`, `eval`, `exec`, `innerHTML` or `shell=True` in the changed code; compiles; `requirements.txt` unchanged since the baseline (`pypdf==7.2.0` was approved, D-525 (8)); upload limit 100 MB (app-wide). |
| Usability with bad inputs | Partly: refusals of a wrong ending, a scanned PDF, a Latin-1 text are tested (TC-CGB-007, 008, 046). The command logs in first, so with no server a missing file is never reported (exit 2 `login failed`); not tested against a running server. |
| Documentation, clean-machine walkthrough | Not done. |
| Current-state deployment record | `specs/mia/deployment/current-state.md` names `d89d6371` (goal/v4), not BUILDER's head. Not used as evidence. |
| Mutation testing, license and bill of materials | Not done (optional / no new dependency). |

## Verification matrix
Built by script from `requirements.md`, the test spec rows and the markers: **62 items** (REQ-CGB-001 to 046, REQ-GA-200 to 209, REQ-API-090 to 095, IF-106, IF-107): all 62 have at least one row in `test-spec.md` and at least one marker or test file; 60 are `Approved` (the two interfaces carry no status line). Result per group, from the runs above:

| Group | Items | Method and evidence | Result |
|---|---|---|---|
| WF workflow, DC, PR, CK, DU, LM, CL (REQ-CGB-001 to 032, 039 to 046) | 40 | unit and integration with scripted replies; builder acceptance green | pass, **except REQ-CGB-003** (V-2) and **REQ-CGB-028, 029** (V-1) |
| RD read stage (REQ-CGB-033 to 038) | 6 | `test_builder_reading.py`, `test_builder_read_stage.py` green | pass for 033 to 036 and 038; **037 not shown in a run record** (V-2) |
| ED editor (REQ-GA-200 to 209) | 10 | JS 348 green, `test_builder_end_to_end.py` in Firefox green, `builder_edit_connections.test.mjs` green | pass; gap in the page's own reach (V-8); side panel breaks TC-GA-066 (V-4) |
| IF routes (REQ-API-090 to 095, IF-106, IF-107) | 8 | `test_builder_route.py`, contract suites, end to end | pass |
| HR-015 (NFR-24, documents stay on the host; not one of the 62) | – | TC-CGB-051 real, HostGuard | pass |

Believable? The TC-CGB-051 time (10.9 s for one document on MP-light, model warm) is in line with the 344 s measured for one whole 12 000-character document in the equivalence run. Nothing is faster than a model call or better than the spike.

## Test requirements (M41)
| TR | Applies to | Aspect | As run | Met? |
|---|---|---|---|---|
| TR-BUILDER-001 exact values | all checks | reference accuracy | tests green; asserts are exact (spot-read, not every one) | met |
| TR-BUILDER-002 fixtures, sample documents | fixtures | – | the 13 sample documents are in place and used | met |
| TR-BUILDER-003 scripted replies | unit and integration | stand-in fidelity | green; fidelity of the scripted model to the real one is exactly what V-1 questions | spot-read |
| TR-BUILDER-004 equivalence run | TC-CGB-024 | reproducibility | run on the host, both pins at the digests, warm-up before each case, logged (`commit ecfa069c`), a differing case re-run once in a fresh process | **run as required; criterion FAIL** |
| TR-BUILDER-005 owner's marks | NFR-23 evidence | – | not an eval run; the plan itself records sample A as not reproduced and sample B as unmarked (D-882) | open, see Notes |
| TR-BUILDER-006 browser walk | TC-CGB-049 | – | Firefox, scripted replies, green | met |
| TR-BUILDER-007 the command | TC-CGB-039 to 043 | – | `test_builder_command.py` green | met |
| TR-BUILDER-008 adversarial replies | RT-020 to 024 | – | `test_builder_red_team.py` green (deterministic, as the eval-spec says) | met |
| TR-BUILDER-009 ability to fail | HostGuard and others | – | HostGuard shown able to fail (green on its stand-in test). The other checks were not planted with defects (`plant_defects.py` not run) | partly |
| TR-BUILDER-010 network check | TC-CGB-051 | – | real run, green | met |

## Eval criteria (agent addition)
| Requirement | Suite / select | Metric | Result | Decision |
|---|---|---|---|---|
| REQ-CGB-028 | EV-builder_equiv, `req:REQ-CGB-028,pin:MP-light` (26 cases) | share equal, min 1.0 | **Citation items: differs, again in a fresh process.** Citation definitions: differs (one run). Diagnostics, outside the test: `arxiv_2410.05779` items equal; `arxiv_2005.11401` items differ (oracle 13/15, builder 15/13 accepted in two runs) | **FAIL** (the re-run rule of TR-BUILDER-004 is met for the first case; 24 cases not run, see below) |
| REQ-CGB-029 | EV-builder_equiv, `req:REQ-CGB-029,pin:MP-light` (26 cases) | equal | not run (the harness ran in file order; the cases are the oracle against itself over the marked runs, and the oracle's transport is the one that works) | NOT DECIDED |
| MP-full cases | – | – | not run; the plan decides nothing for MP-full until sample B is marked | – |

**Why I stopped at two cases.** The cause is established by controlled experiments (saved in this session's scratchpad, `/tmp/claude-1000/-home-maldun-prog-Python-MIA/eb7ad235-74b9-4d61-94c5-cf033646f0a0/scratchpad/diag_*.py`; not part of the repository):
1. For one chunk of `arxiv_2005.11401`, the oracle's own request, repeated six times with the fixed warm-up before each, gave one reply six times; the builder's transport gave another reply six times. So the server is repeatable and the two transports are not equal.
2. The only difference in the request body (captured with an httpx hook) is `"tools": []` from the Python client; prompt, schema, options (`num_ctx` 8192, `temperature` 0), `think` false and the key order of `format` are equal.
3. The oracle's body posted by raw HTTP with and without `"tools": []`: the reply flips with that key, twice each (`db572125` without, `d140b123` with).
The harness's `OllamaChat` and the app's `OllamaModel` (which the shipped route uses through `AppModel`) both use the Python client, so both send it. The fresh-process re-run of Citation-items-light is logged in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/eval/runs/builder_equiv__20261201T191608Z.jsonl` (untracked, `equal: false`, commit `ecfa069c`). The log of the first two cases is in `/tmp/claude-1000/-home-maldun-prog-Python-MIA/eb7ad235-74b9-4d61-94c5-cf033646f0a0/scratchpad/equiv_run1_full_aborted.jsonl`.
This may also bear on D-882 and D-884 (sample A "not reproduced", the definitions step "not reliably deterministic"): worth checking whether those runs mixed the two transports. I did not check it.

## Red-team, threat conformance, budgets, replay
| Item | Result |
|---|---|
| RT-020 to 024 | deterministic checks with a compromised scripted model, 5 tests green; no model suite exists for them (eval-spec). Not decided on a holdout (none exists). |
| Tools per step, boundaries | The build route is owner only (also GET), `Origin` checked on writes, upload read into memory (100 MB app limit), refusal before any run starts. The model step has no tools; the document is data. Read by code, not by a boundary test beyond RT-020 to 024. |
| Time | Seconds limit 600 per document is a fake-clock test. Real: one 12 000-character document (oracle items + builder items + builder definitions, cold start) took 344 s, so a document is inside the limit on this host. |
| VRAM, tokens per run | Not measured. `ollama ps` showed MP-light (7.97 GB) loaded; MP-full was swapped in by the equivalence harness only for later cases, which did not run. |
| Replay (`tools/run_explain.py reproduce`) | Not possible: builds leave no run record (V-2). |
| Sanity of results | Zero variance over six repeats is real (a deterministic server), and it is what makes V-1 sharp rather than a flaky result. No fake model left in the real runs. |

## Goal acceptance
| Item | Result |
|---|---|
| Requirements in scope verified | 58 of 62 clean; REQ-CGB-003, 028, 029, 037 not (V-1, V-2) |
| Frozen requirements unchanged vs goal/v4 | not run with `goal_check.py --parent-ref` as a clean check (its errors are the known kind); no frozen requirement of CONTEXT/EDIT is touched by a BUILDER amendment I can find; the merge brought `goal/v4`'s side |
| Protected checks identical to the baseline | yes, except by installed amendments (above); **two protected tests are red** (V-3, V-4) |
| Nothing outside the goal's parts touched | The diff since the merge is 14 files: `context_builder.py`, `graph_api_v2.py`, `web_app.py`, `core.py`, `common_operations.py`, `tools/build_context.py`, `library/nodes/code.read_context`, and the editor's `graph_app/*`. `core.py` and `common_operations.py` are shared parts: the read stage is bound for both runners (the "close look" item); small and covered. |
| Every stop condition logged | yes (implementation log); T-04 was committed with three tests red and noted, but the fourth red test (V-3) is not in the log |
| Exit criterion OC-1 to OC-5 | OC-1, OC-4 met in tests; OC-2 met for items and relations on MP-light only; definitions and facts unmeasured, MP-full unmarked (known, D-882); OC-3 met in tests (read stage), event not in a run record (V-2); **OC-5 not met in the product (V-2)** |

## Specification vs. code (M42)
| Direction | Item | Finding | Destination |
|---|---|---|---|
| specified, not done | REQ-CGB-003, OC-5, IF-106 ("no run record" for a refusal implies one otherwise) | the route runs `context_builder.build()`; no Core run, no run log entry | V-2: Implement, or Plan amendment if the direct call is the intended product path |
| specified, not done | REQ-CGB-037 | the event is in the step's output only; in a converted run `common_operations.run_events()` stays `[]` (I ran TC-CGB-050's workflow and read it); the unit test calls `pipeline._brief` on the return value, which proves the 200-character cut for the `pipeline.py` runner only | V-2 |
| specified, not done | REQ-CGB-028 | see V-1 | Plan amendment (decide the transport) |
| done, not specified | the ending of a name is compared without case (`NOTES.MD`) | REQ-CGB-007 names the endings in lower case | Plan amendment, or keep (log item) |
| done, not specified | `read_context` counts `len(text) // 4` | REQ-CGB-036 says characters / 4 (no rounding rule); an item under 4 characters costs 0 and always fits (V-7) | Plan amendment |
| done, not specified | the build route: runs in daemon threads, state in a dict that is never trimmed and lost on restart; any owner can read any run id; the error text of an exception goes to the client; no cap on concurrent builds | none of this is in IF-106 | Plan amendment or accepted as written in the log (low, single owner) |
| done, not specified | `AppModel`: pin → profile map, `think` dropped, reply read as JSON | the record names `MP-light` whatever model the app's `light` profile holds; no digest check on this path (the TC-CGB-024 harness asserts digests, the route does not) | V-6: Deploy preflight or amendment |
| done, not specified | the side panel's `proposed` part (an eighth `[data-part]`) | REQ-GA-079 says seven; hidden by `hidden` but still in the DOM | V-4 |
| done, not specified | `#confirm-all-proposed` and the `proposed` part show only while an **item** is marked | a build's connections are always marked `proposed`; a relation between two items that are **already confirmed** leaves only marked connections that the page cannot clear (V-8) | Implement (small), plus an amendment of REQ-GA-207 if the owner agrees |

Human review: specification side through `review-log.md` (the owner's decisions D-520 to D-944 cover the plan; REQ-GA-209 was approved in the session, D-943, and written by the agent). Code read for marked items: none are marked `Code review: needed` for BUILDER.

## Quality evidence per characteristic (M32)
| Characteristic | Evidence | Result | Gap |
|---|---|---|---|
| Functional suitability | acceptance and end-to-end green; NFR-23 marks | partly | V-1, V-2; definitions and facts unmeasured |
| Performance efficiency | 344 s per large document; limits by fake clock | ok | VRAM and tokens not measured |
| Compatibility | IF-106 and IF-107 contract suites green | ok | – |
| Interaction capability | editor tests, Firefox walk | ok | V-8; no human feedback slice held |
| Reliability | refusals, limits, failed run answers `failed` | ok | runs lost on restart (accepted in the log) |
| Security | owner only, `Origin`, red-team 5 green, TC-CGB-051 real | ok | static tools not run |
| Maintainability | module per part; copy of option 1 inside `context_builder.py` on purpose (P11) | ok | – |
| Flexibility | stored workflow, pins as profiles | ok | the stored workflow is not what the route runs (V-2) |
| Safety | not applicable | – | – |

## Open deferrals (M26)
None found for BUILDER (no `TD-15x` in use for it; `quality_check.py` not run).

## Review findings
| # | Finding | Severity | Destination |
|---|---|---|---|
| V-1 | REQ-CGB-028 / TC-CGB-024 FAIL; cause: `"tools": []` from the Python client changes the reply; marks carry over only for the oracle's transport | **High** | **Owner decides** (stop and report): (a) the builder calls the model without `tools` (a raw-HTTP path in the model layer: new interface), (b) the references are redone with the Python client (new marks: the equality moves, the owner's marks of NFR-23 would be drawn again), or (c) accept different replies and decide the quality on a new sample from the shipped path. Then a Plan amendment of REQ-CGB-028/029 and TR-BUILDER-004. |
| V-2 | No run record for a build through the route or command; REQ-CGB-037's event in no run record | **High** | Owner decides: run the stored workflow through Core from the route (Implement), or amend REQ-CGB-003, OC-5 and IF-106 to say the route's run is the record (Plan). Regression test first either way. |
| V-3 | TC-WFM-060 red: 16 skills against the expected 15 (A-300 missed a fourth test of the same kind as TC-RUN-040) | **Medium** | Plan amendment (owner installs): expected list and the rule for the added skill (`context_build` is neither one of the six nor one of the nine with a "user interface" reason; the owner decides its record) |
| V-4 | TC-GA-066 red: `[data-part]` list has `proposed` | **Medium** | Plan amendment of REQ-GA-079 / TC-GA-066 (eight parts) or Implement (render the part only while needed) |
| V-5 | `c10f6e35` is labelled `refactor` but removes the single-`passage` form of the mark and changes a JS test's input (`refactor_check` R1, R3) | Low | accepted deviation, or relabel; A-303 installed it beforehand |
| V-6 | The record names the pin while the model is whatever the app's profile holds; `think` relies on `OllamaModel`'s default `False` | Low | Deploy preflight check of the profile against the pin |
| V-7 | `read_context` rounds characters / 4 down | Low | note, or amendment |
| V-8 | A new build whose relations join already confirmed items leaves marked connections the page cannot clear (found by reading `renderProposed` and `saved_version`; the log calls it "legacy") | **Medium** | Implement with a test; REQ-GA-207 may need one line |
| V-9 | `test_decide_guard.py`, `test_judge_calibration.py` do not start as scripts (module shadowing) | Low, pre-existing | outside BUILDER |
| V-10 | Static and secrets tools did not run (gitleaks missing) | Info | run when installed |
| V-11 | Feedback slice 1 (after T-07) was not held | Low | accepted deviation by the owner, or hold it with slice 2 (`builder-slices-protocol.md`) |

## Accepted deviations
Accepted by the owner's tick of "Verified with accepted deviations" (2026-12-05): V-5, V-6, V-9, V-10, V-11, V-24, V-25 and the contract real sides that skip (7 in IF-106, 6 in IF-107). V-7 is closed by A-308. TC-CGB-054 is no longer a candidate: decided MET (40 of 40).

## Not done in this Verify
- Transcript review by a person (F): a sample of the builder's real output, and the three chunks where V-1 shows. The owner's marks of NFR-23 are evidence, not this review.
- Holdout: none exists for this goal (exact equivalence, no sampling).
- SMOKE-BUILDER-001: after the merge on the living MVP, started by the owner with the login (D-944).
- The remaining 24 cases of TC-CGB-028 on MP-light, the 26 of REQ-CGB-029 and the MP-full cases: not run (V-1 gives the reason; a decision on V-1 changes what they would show).
- Mutation testing, documentation walkthrough, `quality_check.py`, `release_check.py`.

## Notes for Phase 7 (validation)
- NFR-23 is met for items and relations on MP-light from the n6 sample only; definitions and facts and MP-full stay unmeasured until new samples are marked (D-882). V-1 decides whether the n6 marks describe the shipped path.
- VAL-014 (the limits) and VAL-015 (feedback slices) need the owner's own documents, through the command and the editor; feedback slices 1 and 2 are one protocol, `specs/mia/deployment/feedback/builder-slices-protocol.md`.
- The editor's page cannot clear marked connections between confirmed items (V-8); the owner will meet it when they build a second document into the same graph.

## Sign-off
- [ ] Verdict as proposed (Not verified), findings routed
- [X] Verified with accepted deviations (list above)
- [ ] Verified

Owner: Maldun Finsterschreck   Date: 2026-12-01

## Re-Verify of the T-10 fix commits (2026-12-05)
Reviewer: fresh AI session (Sonnet 5.5), short re-Verify of `fb607c5a` (A-310 to A-315 installed) and `18e49fde` (T-10: code and tests); `t-10-brief.md` read as stated intent only. No code, test or spec changed; no real model; sign-off boxes untouched. Mutations ran on a copy in the scratchpad, never in the worktree.

| # | Check | Result |
|---|---|---|
| 1a | `git diff 40126243 18e49fde -- tests/acceptance tests/helpers tests/smoke eval benchmarks` | empty (T-10 touched no protected file) |
| 1b | the same against `plan-baseline-builder` | maps to A-294, A-296 to A-304, A-306 to A-308, A-310 to A-315 for BUILDER. The diff also holds the installs of the merged subgoals (CONTEXT, EDIT, MIGRATION, TINY, A-225 to A-281 and others) because the tag is older than those merges; not BUILDER's. Protected files of A-310, A-311, A-312, A-314: byte-equal to the copies in `amendments/A-nn/`. The spec files differ from the single drafts as expected (stacked drafts, final state A-315). Stray `__pycache__/*.pyc` files sit in `A-310/` and `A-312/` (Info). |
| 2 | Tests run by me, one script at a time | all OK: quote_check 6, connection_error 4, context_builder 28, run_record 6, runner_model_server 10, all `acceptance/test_builder_*.py`, `test_migration_writers.py` (TC-WFM-216), contract IF-106 (14, **7 skipped**) and IF-107 (12, **6 skipped**). Skips: contract real side `N-2.1 build route not integrated yet (G-V4.BUILDER, A-291)` as stated; `test_builder_equivalence` (TC-CGB-024) `stage 4: set MIA_BUILDER_EQUIV=1` (V-1, open); `test_builder_host_only` (TC-CGB-051) `stage 3: set MIA_BUILDER_NETCHECK=1`. Node: 427 tests, 397 pass, 0 fail, 30 skipped (real sides of IF-104 v2/v3 etc., TD-23, Godot). |
| 3 | New tests against `test-spec.md` | see V-17 to V-20; the values are exact (`P`->`p`, `.`->nothing, two backticks, `{"kind":"quote_check","verbatim":3,"changed":1,"proposals":["p2"]}`, `changed: I → i, . → (nothing)`). Mutations caught: changed count 0, `op != equal` narrowed, case-folded verbatim, `also_match` dropped, event wrapper removed, `RemoteProtocolError` removed, connection `sourceParts` removed, changed line for any entry, `(nothing)` removed. **Survived: `passage_match` removed from the saved mark (V-17).** |
| 4 | Code review of the diff | `passage_match`, `_stretch`, `fold`/`_merge` keep `passage_match` parallel to `passages` (order, duplicate quotes); `quote_check_event` counts per passage; wrapper emits through `_event` (no event outside a run, as for `context_read`); text only in the viewer (`el` uses `append(string)`, no `innerHTML`; attribute values are fixed). Marks without `passage_match` give `[]` and render (tested). `_unreachable` change adds two names; `TurnClient` is shared, so chat and skills now also say "Can't reach my brain" for a dropped connection (intended, D-949); `test_chat_backend`, `test_preflight`, `test_pipeline` green; a non-connection error still gives `bad_reply` (TC-CGB-059 second test). |
| 5 | Untrusted text, tools, versions | `git diff 40126243 18e49fde -- skills library` empty: no prompt, schema, node or graph change, versions unchanged (as A-312/A-313 said). No new tool, network or write access for a model step; the document and the quote reach the panel as text. |
| 6 | Known facts | contract skips as stated (7 and 6). The run log says `error`, the route says `failed`: REQ-CGB-050 says "the run record is `failed`"; the test asserts `error` and notes why (V-18). REQ-CGB-048/049/050, REQ-GA-210/211 are `Status: Draft`, REQ-CGB-037 `Approved` with the history line "needs approval again" (Status never edited). |

### Findings
| # | Finding | Severity | Destination |
|---|---|---|---|
| V-16 | **Both directions, requirements implemented:** REQ-CGB-037 (kind `context_read`, TC-CGB-050 green), 048, 049, 050, REQ-GA-210, 211 are implemented and have a green test. Nothing specified is missing except V-17. | Info | – |
| V-17 | **The saved mark's `passage_match` has no test that can fail.** A-314 asked for a test first ("`mark(p)` adds `passage_match`", `tests/test_context_builder.py` style). I removed that line from `saved_version.mark` in a copy: all unit tests and the executed acceptance tests stay green. The only check is TC-IF-106-02 on the real side, which skips (A-291). The chain record -> mark -> panel is therefore tested only at its two ends. | Medium | Implement: add the unit test (mark of a saved version equals the proposal's list, one entry per passage, deep copy) |
| V-18 | REQ-CGB-050's criterion and TC-CGB-059 say the run record is `failed`; the run log's word is `error` (`pipeline.py`), `failed` is the route's state (TC-CGB-060 asserts that). The test asserts `error` and explains it. The code is right; the text of the requirement and the test-spec row is not. | Low | Plan amendment (wording: "the run record ends with the error"), or accepted deviation |
| V-19 | TC-GA-211 and TC-GA-212 are rows of level "browser, stage 2"; T-10 wrote JS tests on the fake DOM (the file header says the Firefox form is not written). TC-GA-212 uses other values than its Given (edge e1, original "points at", not e2 and "follows") and checks the unmarked edge in a second test. TC-CGB-060 runs through the real `graph_api_v2` route and `core_build`, not the IF-106 mock backend (stronger, not weaker). The checked behavior is the stated one. | Low | accepted deviation, or Plan: change the level to "JS" in the rows |
| V-20 | **Behavior in code that no text states exactly.** (a) `_stretch` extends the document side by the punctuation that sticks to the stretch and first tries whole words, then words inside longer words (so `.` and backticks count as differences); IF-107 says only "first stretch whose words equal the passage's words". The examples need this; another implementer could not derive it. (b) If no stretch is found the code answers one change `{document: raw, passage: given}` (never hit by the tests). (c) `ReadError` is matched, `ReadTimeout` is not (a server that hangs while answering still becomes `bad_reply`; REQ-CGB-050 says "ends the request without an answer"). (d) The `quote_check` event counts every passage including the extra passages of merged duplicates (REQ-CGB-049 says "passages": consistent). | Low | Plan amendment: one sentence in IF-107 for (a); decide (c) |
| V-21 | The two-chunk merge of TC-CGB-057's "And" line is tested through one chunk (duplicate quotes of one document); the code path (`fold`/`_merge`) is the same and the mutation of `also_match` is caught. | Info | accepted |

### PROPOSED verdict for the fix commits
**Verified with one open point:** V-17 (a missing test, Implement, small) blocks a clean "Verified" for REQ-GA-210's chain; V-18, V-19, V-20 are Plan wording or accepted-deviation candidates. Standing from earlier rounds and not decided here: V-1 / TC-CGB-024 (stage 4, real models), TC-CGB-054 marks, SMOKE-BUILDER-001, the contract real side (A-291). Not signed; the boxes above stay as they are.

## Second re-Verify: the V-17 and V-20 commits (2026-12-05)
Reviewer: fresh AI session (Sonnet 5.5), short re-Verify of `7a8fbd9a` (test, V-17) and `7634105b` (fix, V-20) and of the A-316 drafts (`3822f141`, `37928cc6`, not installed). No code, test or spec changed (only this section); no real model; sign-off boxes untouched. Mutations ran on a copy under `/tmp/claude-1000/mut/` (from `git archive HEAD`), never in the worktree.

| # | Check | Result |
|---|---|---|
| 1 | `git diff 18e49fde 7634105b -- tests/acceptance tests/helpers tests/smoke eval benchmarks skills library` | empty (no protected file, no prompt, schema or graph change; no version bump needed) |
| 2 | Tests run by me, one script at a time | all OK: saved_mark 3, connection_error 4, quote_check 7, context_builder 28, run_record 6, runner_model_server 10, pipeline 26, all 12 `acceptance/test_builder_*.py`. `tests/test_communicator*.py` does not exist. Skips: `test_builder_equivalence` (TC-CGB-024, stage 4, `MIA_BUILDER_EQUIV=1`, V-1 open) and `test_builder_host_only` (TC-CGB-051, stage 3, `MIA_BUILDER_NETCHECK=1`). Node: 427 tests, 397 pass, 0 fail, 30 skipped (real sides, TD-23, Godot; as in the first re-Verify). |
| 3 | V-17 mutations of `saved_version.mark` | caught: `passage_match` dropped (3 errors), same list without copy (1), `list(...)` sharing the inner entries (1), first entry only (1), empty list (3), reversed (1), doubled (2). All seven mutations caught; the three tests check item and connection, the `original` copy, length equal to `passages`, and that the record is unchanged after edits of the mark. |
| 4a | `_unreachable` and `ReadTimeout` | TC-CGB-059 is red without the fix (subtest `error='ReadTimeout'` fails, "RuntimeError not raised"). Callers of `_unreachable`: only `TurnClient._call` and `_stream` (`pipeline_model.py`), so chat, skills and the runner share it; `communicator.model_client` sets `MODEL_TIMEOUT = (10, None, None, None)` (read `None`), checked with `ollama.Client(...)._client.timeout`: `connect=10, read=None`. A bare `ollama.Client(host)` has `Timeout(timeout=None)`: no read timeout either. So in the app and in all tests ReadTimeout is never raised by a real client; the change only matters for a client built with a read timeout (none in the repo; `ollama_remote.py` has a bare client and is not wrapped in `TurnClient`). No behavior change besides the builder in practice. |
| 4b | Removed fallback | docstring reasoning holds: `raw` starts at a word character (moved back only over characters that are neither white space nor alphanumeric) and ends before white space or an alphanumeric, so `squash(raw)` is a substring of `squash(text)`; `raw == given` would then be verbatim already. Property search, 60,000 random cases (a 38-symbol alphabet with unicode: no-break and ideographic space, `ß`, `ı`, `İ`, `ﬁ`, `²`, combining accent, zero width space, `\x1f`, markdown marks, `\r\n`; empty strings; passages cut from the text with one character changed): 0 empty `changes` for `changed`, 0 exceptions, 0 cases where `_stretch` returned a stretch that is not inside the squashed text. |
| 4c | `test_a_changed_passage_always_names_a_change` | does **not** exercise the removed branch: with the fallback put back it still passes (it can only fail when `changes` comes out empty). It is a guard for the new code: with `op == "replace"` only it fails (5), with a whole-text verbatim test it fails (4). It stays green when `_stretch` returns a wrong stretch (`"x"`) because it only asks for non-empty changes (V-24). |
| 5 | A-316 drafts | `bash tools/apply_amendment_a316.sh` (look only): clean diff on the installed files, +5 -5 / +12 -12 / +1 -1 lines, three files, only the lines of D-951; nothing changed. The drafts say what D-951 says (V-18 `error` / route `failed`; V-19 level `js`, real route, values of the tests; V-20a stretch rule; V-20b five errors, no retry). TC-GA-211/212 (level `js`, `doc.md`, e1, "points at", second case unmarked) match `tests/js/graph-edit-passage-changed.test.mjs`. The IF-107 v1 stretch sentence matches `_stretch` (whole words first, then inside longer words, punctuation stuck to the ends, `_` counts as punctuation). See V-22, V-23. |
| 6 | Code against spec, both directions, these two commits | done and specified: the saved mark's `passage_match` (IF-106 v1, A-314), `ReadTimeout` (REQ-CGB-050 draft of A-316, D-951), the note of the unreachable fallback. Not done: nothing. Done but not (yet) specified: the installed REQ-CGB-050 and TC-CGB-059 still say three errors and `failed` until A-316 is installed (V-18, V-20b). |

### Findings
| # | Finding | Severity | Destination |
|---|---|---|---|
| V-22 | The A-316 draft of REQ-CGB-050's acceptance criterion says "with each of **three** errors" and then lists five (refused, reset, dropped, read ended, read timeout). The Text line reads "ends the run with the sentence ... as error": the word `error` there is the run log status, easy to read as "the error". | Low | Plan: fix the draft before the install ("each of five errors", "the run log's status is `error`") |
| V-23 | The draft's TC-CGB-060 says "the real build route (the app's wiring, A-316)". The test builds `graph_api_v2.create_app(..., build=cb.core_build(core))`: the real route and the real build function, but not `web_app`'s own wiring; the model side is the app's wiring (`OllamaModel` over `TurnClient`) as before. | Info | Plan: "the real route `graph_api_v2` with `core_build`" in the draft, or accepted |
| V-24 | `test_a_changed_passage_always_names_a_change` guards the removed fallback only against a future regression that empties `changes`; it cannot show the branch was unreachable and survives a wrong `_stretch` result. The unreachability is argued in the docstring and holds by my 60,000-case search. | Info | accepted |
| V-25 | ReadTimeout is matched by name in a shared function but no client in the repo can raise it (read timeout `None` in the app, none in a bare client); the test uses a fake class of that name. The code comment says so. If a read timeout is ever set on the app's client, a slow model answer ends every run (also chat and skills) with "Can't reach my brain" (the A-316 note names this check). | Info | note for Deploy and for any change of `MODEL_TIMEOUT` |

### PROPOSED verdict for these commits
**Verified** for `7a8fbd9a` and `7634105b` as code and tests: V-17's test fails on all seven mutations, V-20b's test is red without the fix, the removed fallback is unreachable (reasoning and search agree). One open wording point for the draft (V-22) that the owner should have fixed before installing A-316. Standing from earlier rounds, not decided here: V-1 / TC-CGB-024, TC-CGB-054 marks, SMOKE-BUILDER-001, the contract real side (A-291). Not signed; the boxes above stay as they are.

### Earlier findings
| # | State |
|---|---|
| V-17 | closed (test exists, red on dropped, shared, not parallel) |
| V-18 | waits for the A-316 install (wording drafted; fix V-22 first) |
| V-19 | waits for the A-316 install (levels and values match the tests) |
| V-20 | (a) waits for the install (sentence matches `_stretch`); (b) code closed, spec waits for the install; (c) closed (fallback removed, unreachable) |

### After the review (main session)
V-22 (the draft criterion said "three errors" and listed five) and V-23 (the draft said "the app's wiring" for a route built by `graph_api_v2.create_app` over `core_build`) are fixed in the A-316 drafts before the install; the look-only run of `tools/apply_amendment_a316.sh` shows the same three files. V-24 and V-25 stay as Info.
