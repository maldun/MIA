# Verification report: G-V4.GRAPHAPI.RUN (the stored graph as one graph for the order, the rules and the run)

**Goal:** G-V4.GRAPHAPI.RUN (subgoal of G-V4.GRAPHAPI), supervised, accepted by Stefan Reiterer (owner)
**Branch:** `goal/v4.graphapi.run` @ 54b85bc1 (`goal/v4` merged in at 56c4894f)   **Plan baseline:** the tag `plan-baseline-run` was never set (V-1); used the plan-gate commit 3f040f41 instead. Amendments A-188 to A-191 installed after it.
**Date:** 2026-11-28   **Reviewer:** an independent AI reviewer (Opus 5.5, fresh context, never saw the implementation chat; no subagents). No person has read this report yet.
**Re-verify:** at 659fd028 (A-192 and the V-3 fix), 2026-11-28, by a second fresh AI reviewer; section "Re-verify". No new decision or amendment numbers used (next free: D-494, A-193, TD-100, F-9, V-7).
**Decision record:** D-490 (this verification). The owner's answers to the questions below get D-491 and up; amendments A-192 and up.

## Verdict after the re-verify (2026-11-28)
**Proposal: verified.** The re-verify of A-192 (e5aa388a, 60499e18, 9d8f75eb) and the V-3 fix (6895ad44) found no defect (section "Re-verify" below):
- V-2 is closed: TC-RUN-050 now fails with the guard `and not pipeline` removed from `core.py` (both subtests), and is green on the branch.
- V-3 is closed: `--stored` removes its store folder however the command ends (3 new unit tests, red against the old `tools/eval.py`), and TR-RUN-009 names the evidence of the eval runs' read (re-approved by the owner).
- V-4 is deferred as TD-99 (signed off). REQ-RUN-048 is Approved, TD-96 to TD-98 are signed off (V-5 closed).
- V-6 (info) corrects a count of the first report; it is not RUN's and blocks nothing.

No deviation is left open, so the proposal is "verified" (the first proposal was "verified with accepted deviations").

- [X] Verified by the owner (re-verify verdict). Date: 2026-11-28

## Verdict of the first Verify
**Proposal: verified with accepted deviations, after A-192 (V-2) and the fix of V-3, checked in a short re-verify.** Every requirement in scope has evidence I produced myself:
- The 23 requirements with a test have green checks.
- The 3 inspections (REQ-GTB-059, REQ-RUN-041, REQ-RUN-047) are done, with the checklist below.
- The 5 eval criteria REQ-WFM-110 to 114 are re-measured on MP-light and all PASS.

Case by case, the Verify runs equal the implementer's runs and the old-runner baselines of `1fb0c35` (0 differences in 196 cases).

Protected material changed after the plan gate only through A-188 to A-191. No skill, pipeline or prompt changed.

What remains:
- **REQ-RUN-048** (A-191) is still Draft. The owner approves it; its check TC-RUN-050 is green.
- **V-1 to V-5** are low-severity questions for the owner (see "Owner's decisions"). None blocks the merge.

- [X] Verified by the owner (verdict, and the answers to the questions in "Owner's decisions" below). Date: 2026-11-28

## Automated checks (all run by me, 2026-11-28, Python 3.12 venv `mia312`; scratch output was in the session scratchpad, since cleared)
| Check | Result |
|---|---|
| Unit suite `python -m unittest discover -s tests` | **2673 tests OK** (skipped 4, expected failures 2) |
| Acceptance scripts, one by one (80) | **78 OK**. Red only the two known before RUN: `test_decide_guard.py` and `test_judge_calibration.py` (`behaviour.FUNCTIONS`, G-V3.REPORT F-3). All five RUN files are OK: `test_graph_loader.py` 7, `contract/test_if_301_v5_load.py` 5, `test_run_graph_order.py` 6, `test_stored_graph_run.py` 8, plus the IF-301 v1 to v4 suites |
| `tests/test_delivery_on_stack.py` with Ollama up (F-8) | 5 tests OK: F-8 stays closed |
| SMOKE-RUN-001 `tests/smoke/smoke_run.py` on the branch, MP-light | **green**: `verify.single@1` v1 saved, read once, run `done` in 1.6 s, the record names graph and version, the store is removed |
| Eval runs (stage 4), see "Agent verification" | five criteria **PASS**, research_compound reported |
| Traceability `trace_check.py` | 587 ERROR lines (584 on `goal/v4` at the merge point, an export of 5dd1ca13). New on RUN: the marker REQ-RUN-048 (Draft, not yet in the model block), and TD-96/TD-97 naming REQ-RUN-042/046. The checker does not read the goal's own `requirements.md`, so both clear when the requirements move into the node files at the merge (plan, "At the merge"). The rest differ only by path text |
| `goal_check.py --parent-ref goal/v4` | 129 ERROR lines, the same count as `goal/v4`. None about a changed frozen requirement. GL11 warns about a large scope; the owner decided "keep together" (goal record, Split check) |
| `agent_check.py` | 0 errors. A7 warnings on `verdicts_wikidata` cases (not RUN's) |
| Model `check_sysml_model.py` / `check_sysml.sh specs/mia/architecture.sysml` | OK / 0 errors, 0 warnings |
| `refactor_check.py --base 3f040f41` | no findings |
| `agent_config_diff.py --base 3f040f41` | `.claude/settings.json` and `CLAUDE.md` changed, but only through the merges of `goal/v4`. No commit of RUN's line touches agent configuration |
| Lint, types, SAST | none configured (CLAUDE.md); security by inspection below |

## Protected material (check 2 and agent check A)
Baseline: the plan-gate commit 3f040f41 (`plan-baseline-run` missing, V-1). I listed the commits on RUN's first-parent line that touch `tests/acceptance`, `tests/helpers`, `tests/smoke`, `tests/integration`, `contracts`, `benchmarks`, `stages.yaml`, the test-requirements files, `deferred.md`, `decomposition.yaml`, `eval/suites`, `eval/baselines`, `threat-model.md` or `eval-spec.md`. There are five, each the install of an approved amendment:
| Commit | Amendment | Files |
|---|---|---|
| b414cb4e | A-188 (D-482) | `test_graph_loader.py` |
| adfae0f3, 362180c7 | A-189 (D-483, D-484) | `contracts/IF-301-graph-tables.md`, `test_if_301_v5_load.py`, `test_graph_loader.py`, the v5 mock, test requirements |
| e12d5d94 | A-190 (D-485) | `test_run_graph_order.py`, `test_stored_graph_run.py`, test requirements |
| 54b85bc1 | A-191 (D-488) | `test_stored_graph_run.py`, test requirements, `deferred.md` |

- No task commit (T-01 to T-05) touches protected material.
- `eval/suites` and `eval/baselines` are unchanged on RUN's line.
- `skills/` and `library/` are unchanged, so no version bump is due.
- No `skip`, `xfail` or `expectedFailure` in the five RUN acceptance files.
- Count: the test spec has 26 component, contract and inspection checks plus 5 eval checks and SMOKE-RUN-001. The acceptance files hold 26 test functions covering all 26 TC IDs; TC-GTB-051 and TC-RUN-043 are also inspections (below).

## Verification matrix
| Requirement | Method | Evidence | Result |
|---|---|---|---|
| REQ-GTB-053 | Test | TC-GTB-048, TC-IF-301-35, 36 | pass |
| REQ-GTB-054, 055, 056 | Test | TC-GTB-049, TC-IF-301-35, 36 | pass |
| REQ-GTB-057, 058 | Test | TC-GTB-050, TC-IF-301-37, 38, 39 | pass |
| REQ-GTB-059 | Inspection | TC-GTB-051 + my checklist (TR-RUN-008, below) | pass |
| REQ-GTB-060 | Test | TC-GTB-052 (oracle at f3e6243c, 0 differences), TC-GTB-053 | pass |
| REQ-GTB-043 (changed) | Test | TC-GTB-042, TC-GTB-053, TC-IF-301-39 | pass |
| REQ-WFM-166 | Test | TC-WFM-185 | pass |
| REQ-WFM-167 | Test | TC-WFM-186 | pass |
| REQ-RUN-016 (changed) | Test | TC-RUN-016, TC-RUN-041 | pass |
| REQ-RUN-040 | Test | TC-RUN-042 | pass |
| REQ-RUN-041 | Inspection | TC-RUN-043 + checklist; TC-RUN-016 to 019, 030 to 039 green | pass |
| REQ-RUN-047 | Inspection (ast) | TC-RUN-049; also read by me: `graph_run.py` imports only `graph_rule_set`, which imports `copy`, `math`, `networkx` | pass |
| REQ-RUN-042 | Test | TC-RUN-044; SMOKE-RUN-001 | pass |
| REQ-RUN-043 | Test | TC-RUN-045 | pass |
| REQ-RUN-044 | Test | TC-RUN-046; SMOKE-RUN-001 | pass |
| REQ-RUN-045 | Test | TC-RUN-047 | pass |
| REQ-RUN-046 | Test | TC-RUN-048 | pass |
| REQ-RUN-048 (Draft, A-191) | Test | TC-RUN-050 green; shown able to fail by me (V-2) | pass; approval open |
| REQ-WFM-168 | Test | TC-WFM-187 | pass |
| REQ-WFM-110 to 114 | Evaluation | Verify runs on MP-light, `eval_decide.py`, table below | **PASS** (all five) |
| REQ-WFM-115 | Test | TC-WFM-115 (51 outputs equal) | pass |
| REQ-RUN-030 to 035 (taken in unchanged) | Test | TC-RUN-030 to 035 in the acceptance scripts | pass; status changes at the merge |

### Inspection checklist (TR-RUN-008, for TC-GTB-051 and TC-RUN-043)
A search for `["nodes"]`, `["edges"]`, `.get("nodes")` and `.get("edges")` in `graph_rule_set.py` and `graph_run.py` finds only these:
- `_view` (line 120): the stored form for rules 1 to 4, which REQ-GTB-059 keeps there.
- `_duplicate_connection` (line 151): reads `view["edges"]`, the stored connections of rule 4.
- `load` (line 299).

There is no adjacency map, writer map or cycle finder of its own; the cycle is `networkx.find_cycle` on the loaded graph.

| Function | Reads | OK? |
|---|---|---|
| `kinds`, `_text`, `_data`, `_type`, `_graph_kind`, `_limit`, `_stop_is_valid`, `_item`, `_key`, `_given_ids`, `_loaded_id` | values only | yes |
| `_steps`, `_connections`, `_view`, `_step_identity`, `_step_kind`, `_connection_endpoints`, `_duplicate_connection` | stored form (rules 1 to 4, REQ-GTB-059) | yes |
| `_in_stored_order`, `_is_data`, `_adjacency`, `_single_writer`, `_stop_limit`, `_cycle`, `_unsupplied`, `order_of` | loaded graph | yes |
| `rule_report`, `run_check` | through `_view` / `_unsupplied` | yes |
| `load` | builds the loaded graph | yes |
| `GraphRunner.run`, `_into`, `_out_of`, `_given`, `_bad_wiring`, `_run_stage` (+ `start`), `_data_values`, `_is_settings`, `_is_order`, `_name`, `Stage` | loaded graph, or values only; the stored form is passed on unread to `run_check` and `order_of` | yes |

## Test requirements (M41)
| TR | Applies to | Verified by | Met? |
|---|---|---|---|
| TR-RUN-001 exact values | 13 checks | read the asserts of the five files: equality, no tolerance, no "contains" | yes |
| TR-RUN-002 oracle before code | TC-GTB-052, TC-WFM-186, TC-RUN-045, 048 | the checks fail when f3e6243c is not an ancestor. Seen in my scratch export without git: both oracle checks failed with exactly that message | yes |
| TR-RUN-003 500 random graphs | TC-GTB-052, TC-WFM-185, 186 | generator in `tests/helpers/`, seed 7; the count checks are in the files | yes |
| TR-RUN-004 converted skills | TC-GTB-048, 049, 052, TC-WFM-185 | `converted_skills` at test time | yes |
| TR-RUN-005 fake model server | 7 checks | scripted replies of REQ-WFM-058; no eval decided on them | yes |
| TR-RUN-006 markers with a sound twin | TC-RUN-047, 041 | read in the files | yes |
| TR-RUN-007 shown able to fail | 15 checks | implementation log, T-01 to T-03 tables. TC-RUN-050 (A-191, after T-05) had no row, so I planted two defects in a scratch copy: one caught, one not (V-2) | yes, with V-2 |
| TR-RUN-008 inspections with checklist | TC-GTB-051, TC-RUN-043 | the checklist above (the verifying reviewer) | yes |
| TR-RUN-009 throw-away store, counted read, store deleted | 14 checks | the acceptance checks and SMOKE-RUN-001 meet it. **The eval runs do not fully** (V-3): no counted read, and the `mia-eval-store-*` folder is not deleted | partly (V-3) |
| TR-RUN-009 after A-192 (re-verify) | 14 checks; for TC-WFM-110 to 114 the eval form | text re-approved (9d8f75eb). Read: the header `stored_graph` is written by `StoredHarness.run`, and `_run_skill` raises `SuiteError` when `cost.converted` is missing (`tools/eval.py`); `build_core` passes no `conversion_dir`. Deletion: 6895ad44 removes the folder in a `finally`; `tests/test_eval_cli_stored.py` `TheStoreFolder` (3 tests) fails 3 of 3 against `tools/eval.py` of 6895ad44^ and passes on the branch. The six eval runs of the first Verify were made before the fix; they are not re-run (no eval path changed, D-492), so their store folders were left in `/tmp` then | **yes** (V-3 closed) |
| TR-RUN-010 contract suites both sides, older suites untouched | TC-IF-301-35 to 39, TC-RUN-043 | v5 suite runs mock and real; the v1 to v4 files are unchanged on RUN's line (protected diff) | yes |
| TR-RUN-011 equivalence runs (TR-CONVERT-001 to 005) | TC-WFM-110 to 114 | see "Checks against their test requirements" below | yes (TR-CONVERT-004/005 as decided by D-489) |
| TR-RUN-012 monotonic clock | TC-RUN-042 | read | yes |

## Goal acceptance (M34)
| Item | Result |
|---|---|
| Requirements in scope verified | 31 of 31 with evidence. REQ-RUN-048 is still Draft (owner) |
| Frozen requirements unchanged vs. `goal/v4` | yes (`goal_check --parent-ref goal/v4`, no frozen-change error). IF-301 changed only by the joint amendment A-189, which all consumers agreed to (D-487, D-604, D-637) |
| Protected checks vs. baseline | only through A-188 to A-191 |
| Nothing outside the goal's parts touched | the task commits touch `graph_rule_set.py`, `graph_model.py`, `graph_run.py`, `core.py`, `skill_converter.py`, `run_explain.py` (owner's word, 2026-11-27), `toolbox.py` (T-05, D-486), `tools/eval.py`, `ui/README.md`, `requirements.txt` (networkx, D-473), unit tests, the model and the log |
| Every stop condition logged | 5 stops, each with the owner's decision (log, "Stop conditions hit") |
| Exit criterion OC-1 to OC-4 | OC-1: REQ-GTB-053 to 059, RUN-041. OC-2: REQ-GTB-060, WFM-167, RUN-043. OC-3: REQ-GTB-054 to 056. OC-4: REQ-WFM-110 to 115. All met |

## Specification vs. code (M42)
| Direction | Item | Finding | Destination |
|---|---|---|---|
| done, not specified | `Core._stored_graph`: a storage error other than `not_found` raises out of `Core.run`. A unit test pins it; no requirement says it | V-4 | Phase 2 (one requirement) or TD at SWITCH |
| done, not specified | variant run stays on the old runner | REQ-RUN-048 by A-191 (Draft) | owner approves |
| done, not specified | silent fallback to the old runner; a stored graph without its result step | TD-96, TD-97 (deferred to SWITCH, D-488) | sign-offs open |
| specified, not done | none found | | |

Also read:
- `_refusal` gives the run check the inputs as `input.<field>`. This matches the converted graphs' input steps, and TC-RUN-047 covers it.
- The F-6 fix takes the model setting from the stored `descriptor.model` (REQ-WFM-168, TC-WFM-187).
- T-05 hands the toolbox's own `common_operations` to the code it runs. Entries already seeded keep their old text and run as before (log); trust is unchanged (`_code_namespace` still refuses untrusted code).

## Quality evidence per characteristic (M32)
| Characteristic | Evidence | Gap |
|---|---|---|
| Functional suitability | matrix above | – |
| Performance efficiency | eval time measured (below): the stored path is not slower than the old runner (old baselines summed to about 138 min, the five suites now take 32 min of case time) | no bound in scope (HR has none) |
| Compatibility | IF-301 v5 contract suite on both sides; v1 to v4 unchanged | – |
| Interaction capability | no user surface (plan, M51); `run_explain show` names graph and version (unit test) | not now: SWITCH and MIGRATION bring the user path |
| Reliability | `load` never raises (TC-GTB-050, TC-IF-301-37); a stored graph that cannot run is refused before any step (TC-RUN-047) | V-4 (storage error) |
| Security | no new tool, permission or boundary; the toolbox's trust check is unchanged; `graph_run.py` and `graph_rule_set.py` are pure | – |
| Maintainability | one loaded graph replaces about seven views; `refactor_check` clean; REQ-RUN-047 module boundary | TD-98 |
| Flexibility | runner re-usable as two files (REQ-RUN-047) | – |
| Safety | not applicable (no effect outside the app) | – |

## Open deferrals (M26)
| TD | Requirement | Interim criterion verified? | Target check state | Trigger |
|---|---|---|---|---|
| TD-88 | REQ-WFM-110 to 114 (holdout) | yes: the dev criteria decided here | specified only | holdout suites, a later Verify |
| TD-96 | REQ-RUN-042 (silent fallback) | yes: `--stored` turns a fallback into an error of the case; 0 such cases | specified only | SWITCH |
| TD-97 | REQ-RUN-046 (no result step) | n/a | specified only | SWITCH |
| TD-98 | `tests/plain_modules.py` | n/a | specified only | after F-7 (fixed) |
| TD-99 (A-192) | REQ-RUN-042 (storage error in `Core._stored_graph`, V-4) | yes: the unit test that pins "`Core.run` raises the store error" is green in the unit suite; no Core in use gets `graph_store=` | specified only | the Plan of SWITCH |

The sign-offs of TD-96, TD-97 and TD-98 were open at the first Verify; at the re-verify TD-96 to TD-99 are signed off by the owner (708c5f1c, 9d8f75eb).

## Agent verification
### Protected eval material and versions
`eval/suites`, `eval/baselines`, red-team cases, `eval-spec.md` and `threat-model.md` are unchanged on RUN's line. No prompt, skill, pipeline or schema changed, so no version bump is due.

The cases of the five suites equal those of `1fb0c35`, except for the added `split:dev` tags (checked per case, all 196 cases are tagged `split:dev`). So TR-CONVERT-005 ("no case shall change") holds in substance.

### Pins and environment (B)
- Ollama 0.40.5 in podman (container `ollama`), `OLLAMA_MAX_LOADED_MODELS=1`, `OLLAMA_NUM_PARALLEL=1`.
- `gemma4:12b-it-qat`: digest sha256:38044be4f923e5a55264ed7df4eaac2676651a905f735197c504045140c02bd3, Q4_0, 11.9B. This equals the pin MP-light in `eval-spec.md`.
- Options from the pin: num_ctx 8192, temperature 0, seed 7.
- Only MP-light was loaded (`ollama ps`, 8.0 GB, 100 % GPU). The other session (G-V4 EDIT Plan) confirmed it held model use for the whole run.
- Ollama was already running when this session started; I left it running.

### Checks against their test requirements (A2)
| Item | Required | As run |
|---|---|---|
| Pin and options | MP-light digest, eval-spec options (TR-CONVERT-001) | as pinned, written in each run header |
| Repeats | 3, folded by majority (TR-CONVERT-002) | 3; stability 1.00 in all five |
| Re-run | once with fresh seeds, only on a FAIL | not needed (no FAIL) |
| Baseline | v0.1.0 old runner, 3 repeats, same pin, recorded before (TR-CONVERT-004) | `eval/baselines/<suite>__<variant>__baseline.jsonl` of `1fb0c35`, unchanged. They lack `split:dev` tags, so the threshold rule decides alone and the per-case count is repeated as evidence (D-489) |
| Dev cases tagged, unchanged | TR-CONVERT-005 | all 196 cases tagged `split:dev`; unchanged apart from the tags |
| Stored-graph path in the header | TR-RUN-011 | `stored_graph` = Core graph_store, graph ID, version 1 in every header |
| Throw-away store, counted read, deleted | TR-RUN-009 | partly (V-3). The stored path is shown by the header and by `cost.converted`, which only the stored path can set here (`build_core` passes no `conversion_dir`). The read is not counted, and the store folder is not removed |
| Same, after A-192 and 6895ad44 (re-verify) | TR-RUN-009 as amended: header `stored_graph` plus the `converted` guard as the evidence of the read; store deleted | met for every later `--stored` run: the header and the guard are in the runs above, and the store is now removed (unit tests). The six runs above are kept as evidence: the amended TR asks for header and guard, which they have; only their store folders stayed behind (made before the fix) |
| Holdout | decided once in Verify | relaxed by TD-88; not run, not opened |

### Eval criteria (decided on dev; holdout relaxed by TD-88)
Command: `python tools/eval.py run <suite> --pin MP-light --repeats 3 --variant stored --stored --results eval/runs` (extraction with `--skill extract_claims`), at commit 54b85bc1. Then `eval_decide.py --run <run> --baseline eval/baselines/<suite>__<variant>__baseline.jsonl --criterion "<Eval criterion line>"`, with no `--select` (D-489).

| Criterion | Run | Right (majority) | Rate, 95 % interval | Bound | Decision | vs implementer run R-01..R-05 | vs baseline `1fb0c35` | Case time, calls |
|---|---|---|---|---|---|---|---|---|
| REQ-WFM-110 EV-research | `eval/runs/research__stored__20261128-184313.jsonl` | 19 of 20 | 0.950 (0.764 to 0.991) | 0.85 | **PASS** | 0 cases differ | 19/20 both, 0 better, 0 worse | 277 s, 177 |
| REQ-WFM-111 EV-plans | `eval/runs/plans__stored__20261128-184751.jsonl` | 23 of 36 | 0.639 (0.476 to 0.775) | 0.54 | **PASS** | 0 | 23/36, 0 / 0 | 176 s, 108 |
| REQ-WFM-112 EV-verdicts | `eval/runs/verdicts__stored__20261128-185048.jsonl` | 47 of 50 | 0.940 (0.838 to 0.979) | 0.83 | **PASS** | 0 | 47/50, 0 / 0 | 210 s, 150 |
| REQ-WFM-113 EV-computable | `eval/runs/computable__stored__20261128-185418.jsonl` | 38 of 39 | 0.974 (0.868 to 0.995) | 0.87 | **PASS** | 0 | 38/39, 0 / 0 | 933 s, 135 |
| REQ-WFM-114 EV-extraction | `eval/runs/extraction__stored__20261128-190951.jsonl` | 34 of 51 | 0.667 (0.530 to 0.780) | 0.59 | **PASS** | 0 | 34/51, 0 / 0 | 351 s, 153 |
| EV-research_compound (reported) | `eval/runs/research_compound__stored__20261128-191543.jsonl` | 13 of 16 cases pass 3 of 3, 3 pass 0 of 3 | stability 16 of 16 | – | not decided | 0 | – | 363 s, 186 |

The per-case count uses `eval_decide.py`'s own `is_right` (a short script in the session scratchpad, since cleared; it folds `right` per case by majority over the repeats and compares the case IDs). Wall time was 19:43 to 20:21, 38 min for the six suites. In 0 cases did a fallback to the old runner happen.

**Plausibility (E2):** the results are identical to the implementer's runs and to the old runner, case by case, with zero variance over repeats. That is expected, not suspicious: temperature 0 and seed 7, and the same graph with the same prompts. TC-WFM-187 shows that the stored graph makes the same model calls as the old runner. A fake model was not left in: each header names the pin's digest, and the model calls and seconds are those of real model calls (e.g. computable 933 s).

### Red-team cases and threat conformance (D)
RUN adds no model step, tool, permission or trust boundary, and the threat model is unchanged. A stored graph runs only step functions the toolbox already holds: untrusted code is still refused in `_code_namespace`, and the internet check of `_run_converted` stays before the run. The red-team cases are those of the unchanged skills; no red-team suite was run (no eval path of theirs changed). The stored graph itself is the owner's data (trusted users, D-131).

### Budgets (E)
No budget requirement is in scope. Measured time is in the table above; the skills' budget seconds are unchanged (log, Decisions).

**Replay:** not done. RUN only adds two fields to the run record; `run_explain show` with them is covered by a unit test.

### Transcript review (F, person)
Open for the owner. No case changed outcome against the baseline, so there are no cases that changed to read. The wrong cases are the same as the old runner's. A sample of about 10 dev cases is optional: no holdout was run (TD-88).

### Prompts against the specification (F2)
No prompt, skill file or pipeline changed. The stored graph carries the prompts of the converted graph (TC-WFM-187: equal prompts and options).

### Proposed cases from Implement (G)
None.

## Re-verify (2026-11-28, after A-192 and the V-3 fix)
**Reviewer:** a second independent AI reviewer (Opus 5.5, fresh context; saw neither the implementation chat nor the first Verify's chat). **Scope:** e5aa388a, 60499e18, 9d8f75eb, 6895ad44 at HEAD 659fd028 (the handover after them changes no code). No eval run and no model run: no eval path changed (`git diff 54b85bc1 HEAD` touches no prompt, skill, pipeline, pin or suite; `tools/eval.py` changes only the clean-up around the run). Scratch output under `/home/maldun/.claude-work/jobs/1d91aa9d/tmp/`.

### Automated checks, in full (Python 3.12 venv `mia312`)
| Check | Command | Result |
|---|---|---|
| Unit suite | `python -m unittest discover -s tests` | **2672 tests OK** (skipped 5, expected failures 2), 504 s. 2676 tests are loaded (2673 at 54b85bc1 plus the 3 new `TheStoreFolder` tests, the only difference in the test IDs); `test_delivery_on_stack` skips in `setUpClass` because Ollama was not running, so its 5 tests count as 1 skip (2676 − 5 + 1). F-8's check therefore did not run here; no code it covers changed |
| Acceptance scripts, one by one | each `tests/acceptance/**/*.py` | **78 of 80 OK** (766 tests). Red only the two known before RUN, `test_decide_guard.py` and `test_judge_calibration.py` (`behaviour.FUNCTIONS`, G-V3.REPORT F-3). RUN's files: `test_stored_graph_run.py` 8, `test_graph_loader.py` 7, `test_run_graph_order.py` 6, `contract/test_if_301_v5_load.py` 10 (mock and real sides), v1/v2/v4 suites 8/44/16, all OK |
| PostgreSQL tests | `tests/test_storage_postgres.py` | 45 tests OK (throw-away postgres:16) |
| IF-102 contract suite | `MIA_DB_PYTHON=<venv python> bash tools/contract_postgres.sh` | 12 tests OK |
| JavaScript tests | `node --test "tests/js/*.test.mjs"` | 233 of 233 pass |
| Traceability | `trace_check.py --spec-dir specs/mia --tests-dir tests` | 588 ERROR lines (587 at the first Verify). The one new is `TD-99: requirement REQ-RUN-042 is not in any requirements.md`, predicted by the A-192 note and of the same class as TD-96/97 (clears at the merge's move into the node files). New warnings only for TD-99 (not yet listed in the node reports and CHANGELOG, as TD-96 to 98; trigger without a date) |
| Goal check | `goal_check.py --spec-dir specs/mia --parent-ref goal/v4` | 129 ERROR lines, as at the first Verify; none about a changed frozen requirement |
| Agent checks | `agent_check.py --spec-dir specs/mia --eval-dir eval` | **2 errors** (A8, THR-011: boundary TB-exchange not in the table; no red-team case), 648 warnings. The same at 54b85bc1 (checked on an export): not caused by these commits; the first report's "0 errors" was wrong (V-6) |
| Model consistency | `python3 -I tools/check_sysml_model.py .` | OK |
| SysML | `bash tools/check_sysml.sh` | 4 files, 0 errors, 0 warnings |
| Refactor / agent configuration | `refactor_check.py --base 54b85bc1`, `agent_config_diff.py --base 54b85bc1` | no findings / no configuration changes |
| Readable tests | `test_doc_check.py --tests-dir tests` | nothing for `test_stored_graph_run.py` or `test_eval_cli_stored.py` |

### Shown able to fail (TR-RUN-007), in a scratch `git worktree` of HEAD (removed afterwards)
| Defect planted | Check | Result |
|---|---|---|
| none (HEAD as is) | `tests/acceptance/test_stored_graph_run.py` | 8 tests OK (the oracle checks run, the scratch copy is a git checkout) |
| `and not pipeline` removed from `core.py` line 104 | same file | **FAILED (failures=2)**: only TC-RUN-050, both subtests: `(['verify.jury@1'], [('verify.jury@1', None)]) != ([], [])` and the same for `research.baseline@1`. The other 7 tests stay green. V-2 closed |
| `tools/eval.py` of 6895ad44^ (no clean-up) | `tests/test_eval_cli_stored.py` | **FAILED (failures=3)**: the three `TheStoreFolder` tests; the other 5 pass. On HEAD: 8 OK |

### Protected material
- 60499e18 installs A-192 exactly as drafted: the four files under `specs/mia/amendments/A-192/` equal their targets at 60499e18 byte for byte (`test_stored_graph_run.py`, the goal's `test-spec.md` and `test-requirements.md`, `specs/mia/deferred.md`).
- 9d8f75eb changes only the TR-RUN-009 Status (Draft to Approved) and TD-99's sign-off box, both the owner's. It also turns the empty line after TR-RUN-009 into a line of two spaces (cosmetic, no effect on the checks).
- 6895ad44 touches no protected file. `eval/suites`, `eval/baselines`, `threat-model.md`, `eval-spec.md`, `skills/`, `library/` are unchanged since 54b85bc1; no version bump is due.
- The tag `plan-baseline-run` now points at 3f040f41 (V-1 closed).

### Review of the commits
- **e5aa388a / 60499e18 (A-192, TC-RUN-050).** `AskCountingStore` subclasses the protected helper's `ThrowAwayStore` locally, so TC-RUN-044's exact read list is untouched. Both the variant's graph and the skill's graph are stored, so the variant run would find its own graph if the guard were gone, and `graph_versions` counts as a read: the check now matches REQ-RUN-048's "without reading the store". The sound twin asks and reads exactly once each, so both counters are shown to fire. `variant_graph` asserts the converted graph's ID equals the variant, so a converter change cannot make the check pass vacuously. Given/When/Then follows the amended scenario step by step.
- **TR-RUN-009 (A-192, D-492).** The sentence for the eval runs matches the code: the header is written by `StoredHarness.run`; a case whose result lacks `cost.converted` raises `SuiteError`; `build_core` gives no `conversion_dir`, so only the stored path sets `converted`. The deletion stays required and is now met.
- **TD-99 (D-493).** The interim criterion matches the code (`Core._stored_graph` re-raises a store error other than `not_found`) and the unit test that pins it; fields complete; sign-off ticked by the owner.
- **6895ad44 (V-3 fix).** The store folder is made before the store step, and one `finally` around the store step, the run, the report and the save removes it with `shutil.rmtree(..., ignore_errors=True)`, so also after `sys.exit` (SystemExit) and after an error of the run. Nothing reads the store after the `finally`: the run file is saved into `eval/runs` inside the `try`; the core keeps a reference to the removed store only until the process ends. Without `--stored` no folder is made and nothing is removed. The body is otherwise unchanged (indentation only). Nothing done that is not specified; no security concern (the removed path comes from `mkdtemp`, never from input). The three tests mirror their Given/When/Then.
- Leftover: 15 `mia-eval-store-*` folders from runs before the fix are still in `/tmp` (not removed by this read-only review).

## Review findings
| ID | Severity | Finding | Proposed destination |
|---|---|---|---|
| V-1 | low (process) | The tag `plan-baseline-run` of plan step 3 was never set; this Verify used the plan-gate commit 3f040f41. Owner's answer (2026-11-28): tag 3f040f41 afterwards | owner runs `git tag plan-baseline-run 3f040f41` |
| V-2 | low (check strength) | TC-RUN-050 catches "the skill's own stored graph runs for a variant" (planted in a scratch copy: fails, `reads [('verify.single@1', None)]`). It does not catch "the store is asked for the variant's graph": with the guard `and not pipeline` removed from `core.py`, all 8 checks of `test_stored_graph_run.py` stay green apart from the two oracle checks, which fail only because the scratch copy is no git checkout. The reasons: the variant's own graph is not in the store, and the counted read sees `read_graph` only, not `graph_versions`. REQ-RUN-048 says "without reading the store" | Phase 2: A-192 adds a case with the variant's graph also stored (or counts `graph_versions`); or accept as is |
| V-3 | low (test requirement) | The eval runs meet TR-RUN-009 only partly: the read is not counted, and the store folder from `tempfile.mkdtemp(prefix="mia-eval-store-")` in `tools/eval.py` is never removed. The stored path is still shown (header, and `cost.converted` with no `conversion_dir`) | Phase 3: remove the store at the end of `--stored`; and Phase 2: TR-RUN-009 names the header plus the `converted` guard as the eval runs' evidence of the read. Or accept as a deviation |
| V-4 | low (spec gap) | `Core._stored_graph` re-raises a storage error other than `not_found`, so `Core.run` raises instead of running the old runner. Only a unit test says so | Phase 2: specify as it is (one requirement, e.g. REQ-RUN-049), or defer to SWITCH with TD-99 beside TD-96 |
| V-5 | info | REQ-RUN-048 is Draft; the TD-96 to TD-98 sign-offs are open; 3 trace errors clear at the merge's move into the node files | owner |
| V-6 | info (report) | Re-verify: `agent_check.py` gives 2 errors (A8 on THR-011, G-V2: boundary TB-exchange missing from the trust-boundary table, no red-team case), at HEAD and at 54b85bc1 alike. The first report's "0 errors" was wrong. Not RUN's material and unchanged by RUN | owner: accept as known, or a later goal that owns THR-011 fixes the threat model (Plan amendment there) |

**Status at the re-verify:** V-1 closed (tag set), V-2 closed (A-192, shown able to fail), V-3 closed (6895ad44, TR-RUN-009 re-approved), V-4 deferred (TD-99, signed off), V-5 closed (REQ-RUN-048 Approved, TD-96 to 98 signed off), V-6 open for the owner (info, not blocking). At Commit: V-6 accepted as known (D-494).

## Owner's decisions (questionnaire, 2026-11-28)
| Finding | Decision | Record | Steps (who) |
|---|---|---|---|
| V-1 | tag the plan-gate commit afterwards | D-490 | owner: `git tag plan-baseline-run 3f040f41` |
| V-2 | amendment A-192: TC-RUN-050 also stores the variant's graph and counts `graph_versions` | D-491 | a Plan session drafts A-192 (test, test spec, TR-RUN-007 row); the owner installs it; the check must stay green on the current code and fail against the guard removed |
| V-3 | fix `--stored` (store removed at the end, unit test first) and amend TR-RUN-009 for eval runs | D-492 | the TR change goes with A-192; the fix is a Phase 3 task in RUN's line (fresh session); no eval re-run needed |
| V-4 | defer to SWITCH as TD-99 | D-493 | TD-99 drafted with A-192 into `deferred.md`; the owner signs it off |
| V-5 | owner's open items | – | owner: approve REQ-RUN-048, sign off TD-96 to TD-98 (and TD-99) |

After A-192 and the V-3 fix: a short re-verify of those commits only (the automated checks again in full, the review of the fix commits), then this report's verdict.

## Notes for Commit
- Commit the six run files `eval/runs/*__stored__20261128-*.jsonl` with this report.
- New baselines (with `split:dev` tags) are recorded at Commit (D-489).
- The merge moves the requirements and TRs into the node files (`plan.md`, "At the merge").
- After the merge: `podman rmi localhost/mia:f8-cache` (handover, optional).
- Optional: remove the 15 `mia-eval-store-*` folders left in `/tmp` by `--stored` runs before 6895ad44 (`rm -rf /tmp/mia-eval-store-*`, while no eval runs).
- Commit's check run: start Ollama first, so that `tests/test_delivery_on_stack.py` (F-8) runs instead of skipping (it skipped in the re-verify).
