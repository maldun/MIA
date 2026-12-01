# Verification report: G-V4.CONTEXT (context graphs in the graph app)

**Goal:** G-V4.CONTEXT (subgoal of G-V4), supervised, accepted by Stefan Reiterer (owner)
**Branch:** `goal/v4.context` @ 2d2120d2 (tasks T-01 `a2da1aa5`, T-02 `95726791`, T-03 `c115bffc`, T-04 `a9d81087`, T-05 `f945b82e`, T-06 `abcd39cb`, T-07 `5b9c0e6c`; merge-base with `goal/v4` 7cd46e15, `goal/v4` merged in at `4d48f26c`)   **Plan baseline:** `plan-baseline-context` (1dba330d)
**Date:** 2026-11-30 (runs 2026-11-29 and 30)   **Reviewer:** an independent AI reviewer (Opus 5.5). It worked in a fresh context and never saw the implementation chats. It read the plan package, the amendments, the decisions and the code itself and ran every check listed below. No person has read this report yet.

## Verdict
**Proposal: verified with accepted deviations, if the owner accepts V-1 to V-7 as listed (or sends V-1 to Plan).** No finding is an implementation defect against an approved requirement:
- All 29 requirements in scope (27 new, REQ-GTB-035 and REQ-WFM-156 changed) and the measures HR-007, HR-008 have a green check in my runs; TD-120's target (D-656) is green on files and PostgreSQL and on the page.
- Each check ran under its test requirements; SMOKE-CONTEXT-001 belongs to Deploy (TR-CONTEXT-010, verified in Phase 6).
- The protected material differs from `plan-baseline-context` and from the merge-base with `goal/v4` only by A-225, A-227, A-228, A-229 and A-230, each file byte-identical to its draft, every install commit made by the owner. EDIT's files changed only by A-230. No frozen requirement differs from `goal/v4`.
- Every planted defect of TR-CONTEXT-007 (10), T-04 (1), T-05 (7), T-07 (3) and TR-CONTEXT-009 (1) was caught again; of my own 8 defects (one or more per task) 7 were caught.

One finding is a gap in the checks (Medium, Plan's to decide):
- **V-1:** the relation rule's `to` end has no check. With `end not in relation["to"]` removed from the rule, no acceptance check, contract case, free unit test, API or browser check fails (NOT CAUGHT, run twice with a widening set of checks). The code is right by inspection; REQ-GTB-072's acceptance criterion names only the `from` side.

The rest (V-2 to V-7) is low or informational: records that lag behind the owner's decisions, the model text, and the readings the implementer left for Verify.

- [X] Verified by the owner. Date: 2026-11-30

## Automated checks (all run by me on 2026-11-29 and 30; venv `mia312` Python 3.12, node 22.22.0, Playwright 1.64.1 with headless Firefox; no model runs)
| Check | Result |
|---|---|
| Clean state | Worktree `goal-v4-context` at 2d2120d2, `git status` clean before and after every run (compared before and after the defect runs). The defect runs used `tools/plant_defects.py` in the worktree (each file restored byte for byte by the tool; nothing else ran in this worktree meanwhile) |
| Precondition | Implement `done` in `goal.md` (Phases table); T-01 to T-07 logged in `implementation-log.md` |
| Protected material since `plan-baseline-context` (`git diff --stat plan-baseline-context HEAD` on `tests/acceptance`, `tests/helpers`, `tests/smoke`, `tests/integration`, `tests/fixtures`, `contracts`, `benchmarks`, `stages.yaml`, `specs/mia/test-requirements.md`, `specs/mia/deferred.md`, `eval/`) | 25 files. Most come from `goal/v4` (EDIT's merge `4d48f26c`, `git show --cc` shows no conflict hunk in a protected file); the rest is A-228, A-229 and A-230 (below) |
| Protected material since the merge-base 7cd46e15 (TR-CONTEXT-008) | 35 files, all changed only in the five owner commits `d73f714f` (A-225, A-227), `1dba330d` (IF-301 v6 text, A-225), `59cb3dea` (A-228), `4d4b35af` (A-229), `b4067cf0` (A-230); no task commit touches protected material. Every changed protected file has a draft under `specs/mia/amendments/A-225`, `A-228`, `A-229` or `A-230` (no changed file without a draft) |
| Drafts against installed files (byte for byte, `cmp`) | At each install commit every draft file is identical to the installed file. At HEAD every file equals its latest draft: `contracts/IF-301-graph-tables.md`, `test_if_301_v6_context.py` and `mocks/if_301_graph_tables_v6.py` equal A-228's drafts (they differ from A-225's, which A-228 replaced); all other A-225, A-229 and A-230 files equal their drafts |
| EDIT's files against `goal/v4` (D-655) | Changed only by A-230: `edit_fixtures.py` (`ctx.one` with a header and source notes), `graph_edit_page.mjs`, both v3 mocks, both v3 suites (golden 9, 16, 17), `test_edit_backend.py` (TC-API-073, 075), `graph_edit_page.test.mjs` (TC-GA-065, 075), `smoke_edit.py`, VIEW's `graph_view_page.test.mjs` (TC-GA-025), `contracts/IF-104-graph-api.md`, TD-120 in `deferred.md`; each byte-identical to its A-230 draft |
| Skips | No `skip`/`xfail` in CONTEXT's acceptance files. The JS contract suites skip their `[real]` cases by design (the Python suites run the real side over HTTP on files and PostgreSQL); every Python run below with `-v`: 0 skipped |
| Goal check `goal_check.py --parent-ref goal/v4` | 191 errors (197 on `goal/v4` itself; the difference is records of TINY and RUN on `goal/v4`, none of CONTEXT). The 4 GL5 lines are the old IF-203 / IF-301 marking at G-V2, the same on `goal/v4`; no GL5 line says a frozen requirement differs |
| Traceability `trace_check.py` | 587 errors, the same 587 as on `goal/v4` (sorted ERROR lines identical); CONTEXT's requirements appear as warnings "in architecture.sysml but not in requirements.md" because they move into the node files at the merge (plan.md, as EDIT) |
| Model `check_sysml_model.py`, `check_sysml.sh` | OK (40 acceptance criteria); pilot parser 4 files, 0 errors, 0 warnings (2 min 50 s under the load of another session's unit suite) |
| `refactor_check.py --base plan-baseline-context` | 0 refactoring commits, no findings |
| `agent_config_diff.py --base 7cd46e15` | no configuration changes; no skill, prompt, pipeline, eval material or model pin touched (`agent-app-verify` does not apply) |
| `test_doc_check.py --tests-dir tests/acceptance` | 366 errors, none in a CONTEXT file (the count A-227's note recorded before CONTEXT) |
| Unit suite `python -m unittest discover -s tests` (worktree, alone: no other run in this worktree, no edit) | Ran 2712 in 673 s: **OK** (4 skipped, 2 expected failures) |
| CONTEXT acceptance (Python) | `test_context_graph_tables.py` 8/8 (TC-GTB-055 to 062; TC-GTB-062: 1,527 steps, 0 differences, the recorded counts of TR-CONTEXT-003 unchanged); `test_context_rule_set.py` 7/7 (TC-GTB-063 to 069); `contract/test_if_301_v6_context.py` 12/12 (TC-IF-301-41 to 46, real and mock side); `test_context_graph_model.py` 3/3 (TC-WFM-189 to 191); `test_core_context_and_history.py` 8/8 (TC-WFM-174, TC-WFM-177 on files and PostgreSQL 16); `test_context_api.py` 2/2 (TC-API-069, 070) |
| CONTEXT page checks (`node --test tests/acceptance/context_edit_page.test.mjs`) | 8/8 (TC-GA-042 to 049) |
| CONTEXT browser checks (`test_context_browser.py`, Firefox headless) | 2/2 (TC-GA-050, 051; 17.7 s); the page is the product's (`/graph/`, title "MIA graph viewer") |
| IF-301 contract suites v1 to v6 (Python) | v1 8/8, v2 and v3 (`test_if_301_v2_graph_tables.py`) 44/44, v4 16/16, v5 10/10, v6 12/12. These suites are pure (graph tables and rule set, no store); the store side of IF-301 on PostgreSQL ran in TC-WFM-177 [postgres] (above), `test_core_both_stores.py` 6/6, `test_core_save.py` 6/6 and the IF-102 contract on PostgreSQL (`tools/contract_postgres.sh`: 12/12) |
| IF-104 contract suites v1 to v3 (Python, mock, files, PostgreSQL) | v1 10/10, v2 33/33 (11 PostgreSQL cases), v3 18/18 (6 PostgreSQL cases, TC-IF-104-28, 30, 35 among them); none skipped |
| IF-104 contract suites (JS mock side) | v1 7 pass + 7 `[real]` skipped, v2 11 + 11, v3 6 + 6; 0 fail |
| EDIT's checks | `test_edit_backend.py` 11/11; `graph_edit_page.test.mjs` 13/13; `test_graph_edit_browser.py` (Firefox) 11/11 |
| VIEW's checks | `test_view_backend.py` 9/9; `graph_view_page.test.mjs` 15/15; `test_graph_view_browser.py` (Firefox) 8/8; `test_graph_view_files.py` 2/2 (TC-GA-032, the `border-radius` finding of T-07) |
| Older checks A-225/A-227 changed | `test_graph_context_tables.py` 5/5, `test_rules_rule_set.py` 9/9, `test_rules_save.py` 6/6, `test_run_graph_order.py` 6/6 (TC-RUN-049 with A-229) |
| `tests/js/*.test.mjs` | 296/296 |
| Regression set `tools/regress.sh --out <scratch> --base 7cd46e15` | One run, 2026-11-29 23:44 to 2026-11-30 00:05, started only after another session's regress.sh had ended; no podman or PostgreSQL clash, so no re-run. Unit suite 2712 OK (4 skipped, 2 expected failures). 89 acceptance scripts: not OK only the known reds `test_decide_guard.py`, `test_judge_calibration.py` (`behaviour` has no `FUNCTIONS`, not CONTEXT's). Against the base export: CONTEXT's six new scripts OK; `test_graph_loader.py`, `test_rules_rule_set.py`, `test_run_graph_order.py`, `test_stored_graph_run.py` red on the base export and OK here (as T-07's log says); no script OK on the base and red here |
| SMOKE-CONTEXT-001 | Not run (Deploy, TR-CONTEXT-010). T-07's record checked: see "Smoke check" below |
| Static and security | No tool configured (CLAUDE.md), none added. By hand: no `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval` or `new Function` in `graph_app/*.js`; legend names go in through `createTextNode`, the swatch's `style` takes only a token name of the page's own table (`context-look.js`), never text of the graph; vis-network labels stay `multi: false`. No `subprocess` or file access in `graph_tables.py`, `graph_rule_set.py`, `graph_model.py`, `graph_profiles.py`, `graph_api_v2.py`. No dependency changed (`requirements*.txt`, `package*.json`, `graph_app/vendor` untouched) |
| CI / stage log | No CI run; every result above is from my local runs |

## Deliberate defects (TR-CONTEXT-007, TR-CONTEXT-009, the task files, my own)
Each planted with `tools/plant_defects.py` (restores byte for byte; `git status` the same before and after). Node checks ran through a 4-line wrapper that prints `FAIL: <test>` per `not ok` line, as T-05 did.

| Defect file | Runs | Result |
|---|---|---|
| `tr-context-007-defects.json` (TR-CONTEXT-007) | 10: each of `header`, `category`, `budget`, `source_note`, `relation` removed from the registry, and each rule's exception removed | all caught. Runs 1 to 5 fail TC-GTB-063 and the rule's own checks (TC-GTB-064 to 069, TC-IF-301-43, 44); run 6 TC-GTB-069; run 7 TC-GTB-064, 065, TC-IF-301-44; run 8 TC-GTB-066; run 9 TC-GTB-067; run 10 TC-GTB-068, TC-IF-301-44. Same failing checks as the T-02 log |
| `t04-defects.json` (TD-120's target removed from route 8) | 1 | caught: TC-API-070, TC-IF-104-35 [files], [postgres] |
| `t05-defects.json` | 7 (REQ-GA-046 to 051, D-656 Keep beside a refusal) | all caught, each by its own check (TC-GA-042 to 047) |
| `t07-defects.json` (TC-GA-051) | 3 (Restore sends the next version; restore of `rule.budget` without relations; restore drops the header) | all caught by TC-GA-051 |
| TR-CONTEXT-009: the legend item's name set through `innerHTML` (`legend.js`) | 1 | caught: TC-GA-050 fails for every payload |
| Own, T-01: `transform`'s `toolbox_id` no longer required (`graph_tables.py` TYPE_FIELDS) | 1 | caught: TC-GTB-061, TC-GTB-062, TC-IF-301-46 [real] |
| Own, T-02: the relation rule ignores the `to` end (`graph_rule_set.py:274`) | 1, then again with the free unit tests, TC-WFM-189 to 191, TC-API-069/070, the IF-104 v3 suite and the browser checks | **NOT CAUGHT** (V-1) |
| Own, T-03: `budget` not kept in a context header (`graph_model.py` `_header`) | 1 | caught: TC-WFM-189, 190, TC-WFM-177 (files and PostgreSQL) |
| Own, T-03: the model's own context step check without the graph's categories (`graph_model.py` `_first_refusal`) | 1 | caught only by the free unit test `tests/test_graph_model_context.py`; no acceptance check fails (V-2) |
| Own, T-04: the context profile's `types_from` not `header` | 1 | caught: TC-API-069, TC-IF-104-28 [files], [postgres] |
| Own, T-05: the context form's text fields single-line (D-659) | 1 | caught: TC-GA-043 |
| Own, T-06: the picture label without the category name | 1 | caught: TC-GA-048 |
| Own, T-07: D-858's name clash check off | 1 | caught by the D-858 unit test of `tests/js/graph-context-edit.test.mjs`; TC-GA-047 stays green, as the log says |

## Verification matrix
All requirements are verified by Test. Each check passed in my runs; the last column names a finding where it qualifies the result.

| Requirements | Check(s) | Result |
|---|---|---|
| REQ-GTB-061 | TC-IF-301-41, TC-GTB-055 | pass |
| REQ-GTB-062 | TC-IF-301-41, TC-GTB-056 | pass |
| REQ-WFM-169 | TC-WFM-189 | pass |
| REQ-WFM-170 | TC-WFM-190 | pass |
| REQ-GTB-063 | TC-IF-301-42, TC-GTB-057 | pass (the stricter field language of A-228 / D-652, V-4) |
| REQ-GTB-064 | TC-GTB-058 | pass |
| REQ-GTB-065 | TC-IF-301-42, TC-GTB-059 | pass |
| REQ-GTB-066 | TC-GTB-060 | pass |
| REQ-GTB-067 | TC-IF-301-46, TC-GTB-061, TC-GTB-062; SMOKE-CONTEXT-001 | pass; the smoke part verified in Phase 6 |
| REQ-WFM-171 | TC-WFM-191 | pass (V-2: the criterion is met through the rule `category`; the model's own check is seen only by a free unit test) |
| REQ-GTB-035 (changed) | TC-GTB-037, TC-GTB-038, TC-IF-301-43, TC-GTB-063 | pass |
| REQ-GTB-068 | TC-IF-301-44, TC-GTB-064, TC-GTB-069 | pass |
| REQ-GTB-069 | TC-IF-301-43 to 45, TC-GTB-065, TC-GTB-069; SMOKE-CONTEXT-001 | pass; smoke in Phase 6 |
| REQ-GTB-070 | TC-IF-301-43, TC-GTB-066, TC-GTB-069 | pass |
| REQ-GTB-071 | TC-IF-301-43, TC-GTB-067, TC-GTB-069; SMOKE-CONTEXT-001 | pass; smoke in Phase 6 |
| REQ-GTB-072 | TC-IF-301-43 to 45, TC-GTB-068, TC-GTB-069 | pass (V-1: the `to` end of "does not allow its ends' categories" has no check) |
| REQ-WFM-156 (changed) | TC-WFM-174 | pass |
| REQ-API-067 | TC-API-069 (and TC-IF-104-28, golden 9) | pass |
| REQ-API-068 | TC-API-070 | pass |
| REQ-GA-046 | TC-GA-042 | pass |
| REQ-GA-047 | TC-GA-043 | pass |
| REQ-GA-048 | TC-GA-044 | pass |
| REQ-GA-049 | TC-GA-045 | pass |
| REQ-GA-050 | TC-GA-046 | pass |
| REQ-GA-051 | TC-GA-047 | pass (copy wording accepted as unspecified text, D-857, D-859) |
| REQ-GA-052 | TC-GA-048 | pass (look table D-858 Q-7, judged in Validate) |
| REQ-GA-053 | TC-GA-049 | pass |
| REQ-GA-054 | TC-GA-050 | pass |
| REQ-GA-055 | TC-GA-051 | pass |
| HR-007 (measure AC-1) | TC-GA-051 | pass (0 differences) |
| HR-008 (measure, field lists and stored schemas) | TC-GTB-062 | pass (0 differences on 1,527 steps) |
| TD-120's target (EDIT's HR-008, D-656) | TC-IF-104-35 (files, PostgreSQL, both mocks), TC-API-070, TC-GA-043 | pass |

## Test requirements (M41)
| TR | Kind | Checks | Aspect | Met? How verified |
|---|---|---|---|---|
| TR-CONTEXT-001 exact values | unit | TC-IF-301-41 to 46, TC-GTB-055 to 069, TC-WFM-174, 189 to 191, TC-API-069, 070, TC-GA-042 to 049, TC-IF-104-30, 35 | reference accuracy | yes, by reading the assertions: `assertEqual` on rule names, part lists, versions and answers; TC-GTB-057's table as written |
| TR-CONTEXT-002 the two context graphs | setup | TC-GTB-055, 056, TC-WFM-189 to 191, TC-API-069, 070, TC-GA-042 to 051 | validity domain | yes: `tests/helpers/context_graphs.py` lines 25 to 57 equal `proto_checks/cp26_check_fixtures.py` lines 4 to 36 at `079eb7e9` (diff empty) |
| TR-CONTEXT-003 generated steps | setup | TC-GTB-062 | repetitions and seeds | yes: 1,500 generated steps, counts asserted equal to `RECORDED_COUNTS` (recorded at `2d7e7503` before the change); every `schema_break` detail of the three types occurs |
| TR-CONTEXT-004 throw-away store | setup | TC-WFM-174, 189 to 191, TC-API-069, 070, TC-GA-050, 051 | stand-in fidelity | yes: `core_stores.fresh_backend` makes a `mkdtemp` folder removed by `addCleanup`; the browser checks use the server's own `mkdtemp` store |
| TR-CONTEXT-005 page on the v3 mock | setup | TC-GA-042 to 049 | stand-in fidelity | yes: real page modules under `node --test` on the JS v3 mock; the v3 contract suite green on both sides (Python real side files and PostgreSQL, JS mock side) |
| TR-CONTEXT-006 real page in Firefox | setup | TC-GA-050, 051 | measurement conditions | yes: `/graph/` of the backend under test, title asserted; Firefox started, nothing skipped |
| TR-CONTEXT-007 each rule check can fail | setup | TC-GTB-063 to 068, TC-IF-301-43 to 45 | power and false-alarm rate | yes, with a reading (V-5): ten runs re-run by me, all caught |
| TR-CONTEXT-008 protected material | setup | as listed (A-227, A-230) | reviewer independence | yes: diffs above; every change by an owner commit, byte-identical to its draft. The TR's Status line still says Draft (V-4) |
| TR-CONTEXT-009 injected text | setup | TC-GA-050 | validity domain | yes: payloads as listed; my `innerHTML` defect in `legend.js` failed TC-GA-050 for every payload |
| TR-CONTEXT-010 smoke reads the live store only | setup | SMOKE-CONTEXT-001 | measurement conditions | verified in Phase 6. By inspection `tests/smoke/smoke_context.py` calls only `ids` and `read_graph`, no `put` |

## Goal acceptance (M34, M36)
Supervised goal; no unsupervised acceptance check. OC-1: AC-1 ends with versions 2 and 3, and per context rule the report while editing, the refused keep and the refused restore are equal (TC-GA-051, 0 differences). Scope: `git diff --stat 7cd46e15 HEAD` outside `specs/` touches the graph tables, rule set, graph model, profiles, the v2 API, the page modules of `graph_app/`, free unit tests and the owner's install scripts `tools/apply_amendment_a22{5,8,9}.sh`, `a230.sh`; nothing outside the goal's parts (N-5, N-3.2, N-2.1 stand-in / N-2.3 graph model).

## Specification vs. code (M42, both directions)
- **Specified, built:** every requirement above; TD-120's target as IF-104 v3 route 8 says (`refused` only when the rule report is empty, D-657 Q-5; `graph_api_v2.py:311`).
- **Specified, not evidenced:** the `to` end of REQ-GTB-072 (V-1).
- **Built, not specified, accepted by the owner as interpretations:** T-05's Q-3, Q-5, Q-6 (D-857); T-06's Q-7 to Q-9 (D-858); T-07's clash message and "the relation is still copied" (D-859 (1)); D-858's clash behaviour itself is decided.
- **Built, not specified, not yet named anywhere (V-6, Low):** (a) the Copy button does nothing and says nothing when no graph is chosen (`graph_app/edit-panel.js:82`); (b) a workflow graph's legend leaves out a step type other than data, transform and master (`graph_app/legend.js:22`), while REQ-GA-053 says "its step types"; (c) `GraphModel.record_refusal` answers None for a kind without member tables, so route 8 answers `{"rules": []}` for such a graph (`graph_model.py:100`; plan.md T-04 and A-230's stand-in note describe it, IF-104's text does not).
- **Interfaces:** IF-301 v6 (A-225, A-228) and IF-104 v3 (A-230) as written: the v6 and v3 contract suites green on both sides.
- **Security:** no HTML sink; content of a context graph enters as text everywhere I looked (form, choices, header text, legend, labels), confirmed by TC-GA-050 and my TR-CONTEXT-009 run.

## Code against the architecture
- `contextEditing` (`architecture.sysml:393`) names the modules T-05 to T-07 changed except `graph.css` (legend rules); `legend.js` also draws the workflow legend of D-658 (VIEW's area). Status `partly`; D-859 (2) leaves `built` to the Commit session.
- `graphRecords` (`:783`) describes T-01 and T-02 as built but keeps `status = proposed` (modules `graph_tables.py`, `graph_rules.py`, `graph_rule_set.py`).
- `workflowGraph` (`:532`) and `graphApiV2` (`:341`) still say "G-V4.CONTEXT (target)"; neither names `GraphModel.record_refusal` nor route 8's `refused` (TD-120's target). See V-3.
- Dependencies: `graph_rule_set.py` imports `graph_tables` (A-229 widened REQ-RUN-047, TC-RUN-049 green); no other new import between parts.

## Quality evidence per characteristic (M32)
| Characteristic | Evidence | Gap |
|---|---|---|
| Functional suitability | matrix above, all green | V-1 |
| Performance efficiency | no hard bound (D-646 (3)); TC-GTB-062 checks 1,527 steps in 0.4 s | not now (no bound specified) |
| Compatibility | IF-301 v1 to v6 and IF-104 v1 to v3 suites green; A-225/A-227 fixtures keep every older check green | – |
| Interaction capability | TC-GA-042 to 051; EDIT's and VIEW's page and browser checks green | look and words judged in Validate (D-857, D-858) |
| Reliability | refused saves write nothing (TC-WFM-191, TC-IF-104-35); unit suite green | – |
| Security | TC-GA-050, TR-CONTEXT-009 re-run, sink search | – |
| Maintainability | one field language for workflow types and categories (HR-002, TC-GTB-062); rule set and record guard share functions | V-3 (model text) |
| Flexibility | categories open (REQ-GTB-065), copy between graphs | – |
| Safety | not applicable (no physical effect) | – |

## Open deferrals (M26)
- **TD-120** (EDIT's, `specs/mia/deferred.md:698`): target built in T-04 and T-05 (D-656); its target checks TC-IF-104-35 (files, PostgreSQL, both mocks), TC-API-070 and TC-GA-043 are plain checks (no xfail) and green in my runs; my planted removal of route 8's record check failed all three Python parts again. The record stays `open` on the branch and becomes `done` at CONTEXT's merge into `goal/v4` (its own Decision line). For Commit.
- No other deferral of CONTEXT.

## Smoke check (SMOKE-CONTEXT-001, T-07's record)
Not run by me: it belongs to Deploy on the target (TR-CONTEXT-010), and the live volume `mia_mia-data` and the mia-live containers were not touched (I started, stopped or refreshed no container besides the throw-away postgres:16 of the checks). T-07's record (`implementation-log.md`, "SMOKE-CONTEXT-001 runs"): a test store with 5 planted graphs listed exactly those 5 (red, exit 1), a clean copy green, a copy of the living MVP's volume green with 1 graph; checksums equal before and after each run. As D-859 notes, the living MVP's store holds one graph (`verify.single`), so no run so far has seen the owner's real graphs; Deploy's run must read the store the release actually uses (see open question D-864).

## Review findings
| ID | Severity | Finding | Where | Destination |
|---|---|---|---|---|
| V-1 | Medium | No check fails when the relation rule stops judging the `to` end of a listed relation. REQ-GTB-072 says "does not allow its ends' categories"; its acceptance criterion and TC-GTB-068 use only a wrong `from` (`about` from `topic`), TC-IF-301-43 to 45 do not separate the ends, and the page's `relationsBetween` (TC-GA-044) is another code path. Planted twice, NOT CAUGHT by any acceptance, contract, unit, API or browser check. The code is right by inspection | `graph_rule_set.py:274`; `tests/acceptance/test_context_rule_set.py:161-180` | Phase 2: a case "`about` from `claim` to `claim`" in TC-GTB-068 (and the criterion), by amendment of the protected test (D-860) |
| V-2 | Low | REQ-WFM-171's own check in the graph model (`_first_refusal` with `category_schemas` of the graph's header) cannot be seen through `save_graph` or route 8: the rule `category` refuses the same step first (both use `graph_tables`). My planted removal of the categories fails only the free unit test `tests/test_graph_model_context.py`, no acceptance check. The criterion (refused, no version) is met | `graph_model.py:122`; T-03 Q-2 | Owner: accept as defence in depth with the unit test as evidence (D-861) |
| V-3 | Low | The model lags behind the code: `GraphModel.record_refusal` and route 8's `refused` (TD-120's target) are not in `architecture.sysml`; `workflowGraph` and `graphApiV2` still say "G-V4.CONTEXT (target)"; `graphRecords` keeps `proposed`; `contextEditing` `partly` and without `graph.css` | `specs/mia/architecture.sysml:341-354, 393-409, 532-541, 783-798` | Commit (D-859 (2) already gives `contextEditing` to Commit) |
| V-4 | Low | Approval records lag behind the owner's acts: `A-228-note.md:5` box unticked and undated, although the owner installed A-228 (`59cb3dea`) after deciding it (D-652); `A-229-note.md:5` ticked but undated; `test-requirements.md:27` (TR-CONTEXT-001) and `:107` (TR-CONTEXT-008) still "Draft ... for the owner's approval" although A-227 (approved 2026-11-28) and A-230 (ticked, `A-230-note.md:89`) are installed. Not a P9 case: every install commit is the owner's, outside the implementing session | as named | Owner ticks and dates; the Status lines become Approved before the TRs move into the protected file at the merge |
| V-5 | Low | TR-CONTEXT-007 asks for each of the five rules a run "with the 'one cause, one item' exception removed"; `budget` and `source_note` have no such exception (D-641 (2)), so runs 8 and 9 removed the rule's subtle condition instead (a boolean is no number; white space is no note). Both are caught. The reading is stronger than nothing and sensible, but it is not the TR's text | `test-requirements.md` TR-CONTEXT-007; `implementation-log.md:46` | Owner: accept the reading; the TR text gets "or, where the rule has no such exception, its subtle condition" when it moves into the protected file (D-862) |
| V-6 | Low | Behaviour in the code that no requirement or decision names: (a) Copy with no graph chosen does nothing and says nothing; (b) a workflow legend omits step types other than data, transform, master; (c) route 8 answers `{"rules": []}` for a kind without member tables (plan and A-230 note only, not IF-104's text) | `graph_app/edit-panel.js:82`; `graph_app/legend.js:22`; `graph_model.py:100-108` | Owner: accept as interpretations, or Plan (D-863) |
| V-7 | Info | REQ-API-072 ("While G-V4.CONTEXT's profile is not merged, ... `editable: false` with the reason ...") is Approved in EDIT's and N-2.1's files; T-04 removed its text `CONTEXT_LATER` as planned. At the merge its condition ends: Commit marks it superseded by REQ-API-067 | `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/requirements.md:844`; `specs/mia/goals/G-V4.EDIT/requirements.md:89` | Commit |

## Accepted deviations (candidates)
V-1 (if the owner keeps the check as is), V-2, V-5, V-6.

## Checks that did not run as their test requirements demand
- SMOKE-CONTEXT-001 (TR-CONTEXT-010): Deploy's, on the target before the release; not run on the branch's live data by design.
- TR-CONTEXT-007 runs 8 and 9: run on the implementer's reading (V-5), not on the TR's literal text.
- None of the other checks ran outside its TR. Notes on conditions: the IF-301 suites have no PostgreSQL variant of their own (pure functions), the store side ran on PostgreSQL through TC-WFM-177, the CORE checks, the IF-104 v2/v3 suites and the IF-102 contract (above). The unit suite ran alone in this worktree; after it ended another session's unit suite (worktree `goal-v4-replay`) ran on the same host during my acceptance, browser and defect runs (load only; every run green). `tools/regress.sh` ran once with no other regress.sh running (I waited for another session's run to end first).
- No static analysis tool is configured (CLAUDE.md); the HTML sink and subprocess search was by hand.

## Open questions for the owner (CONTEXT's decisions from D-860; none recorded by me)
1. **D-860 (V-1):** add a case for the `to` end to TC-GTB-068 (and REQ-GTB-072's criterion) by a plan amendment before the merge? Recommended: yes, a small amendment (`about` from `claim` to `claim` names `e1`); the code needs no change. Alternative: accept as a deviation and leave it to a later goal.
2. **D-861 (V-2, T-03 Q-2, T-04 on REQ-WFM-171's path):** accept TC-WFM-191 (behaviour through the rule `category`) plus the free unit test as REQ-WFM-171's evidence? Recommended: yes; the model's check is the same function and only defence in depth.
3. **D-862 (V-5, T-02):** accept runs 8 and 9 as TR-CONTEXT-007's runs for `budget` and `source_note`, and clarify the TR text at the merge? Recommended: yes.
4. **D-863 (V-6):** accept (a) the silent Copy without a source, (b) the workflow legend's three types only, (c) route 8's empty answer for a kind without member tables as interpretations? Recommended: accept (b) and (c); for (a) a one-line message is cheap, but it is Validate's to judge.
5. **D-864 (smoke, D-859's note):** which store does Deploy's SMOKE-CONTEXT-001 read? The living MVP's store holds only `verify.single`; the owner's real graphs are elsewhere (`mia_mia-data` or the store D-750 names). Recommended: run it at Deploy on the store the release's graph container mounts, read only, and record the graph count with the result.
6. **Records (V-4):** tick and date A-228's approval box and A-229's date, and set TR-CONTEXT-001 and 008 to Approved. No decision number needed.
7. **T-01 Q-1 (A-228, D-652):** settled; A-228 is installed and its checks are green on both sides; only the approval record is open (item 6).
8. **TD-120:** closes at the merge (Commit sets `done`, as its record says); `record_refusal` into the model (V-3) with it.

## Notes for Phase 7 (validation)
- The look table (claim box accent, source database ok, topic ellipse warn, default box muted; colour as the border) and the legend's place over the picture's lower-left corner: the owner's judgement in Validate (D-858).
- The words of the header part and of the copy messages ("Already in this graph: ...", "Not in <graph>: ...", "Brought along for the relations: ...", "Not brought along: ...") are unspecified texts accepted for Validate (D-857, D-859).
- A context graph's header is edited as JSON text only (ASM-17, D-639 F11); whether the owner manages categories this way in real use is Validate's question (BUILDER follows).
- No run has seen the owner's real graphs yet (D-859); Deploy's smoke run is the first.

## Reviewers
- AI reviewer: Claude (Opus 5.5), fresh context, 2026-11-30. Proposed verdict: verified with accepted deviations.
- Owner: see the sign-off box under "Verdict".

## Re-verify (A-231, V-1)
Date 2026-11-30. Commit re-verified: `6348fd38` (goal/v4.context; diff since the first verification `8725cd54`: `c39fcf23`, `bd54c26d`, `676ae61d`, `6348fd38`). Fresh AI reviewer (Claude Opus 5.5) that saw neither the implementation nor the first verification chat. Venv `/home/maldun/prog/Python/venvs/mia312` (Python 3.12). No model runs, nothing on the living MVP. Scope: only A-231 and V-1; the first report stands for the rest.

**Protected material.** `git diff --stat 8725cd54 HEAD` over `tests/acceptance`, `tests/helpers`, `tests/smoke`, `tests/integration`, `contracts`, `benchmarks`, `stages.yaml`, `eval/suites`, `eval/baselines`: one file, `tests/acceptance/test_context_rule_set.py` (+7 −1), changed only by the owner's install commit `676ae61d` ("plan: A-231 installed ..."). `cmp` with the draft `specs/mia/amendments/A-231/tests/acceptance/test_context_rule_set.py`: byte-identical. The diff adds only the `to`-end case and widens the docstring; no existing assertion or expected value changes. No other protected path changed.

**Approval state (reported, not set by me).** `A-231-note.md:61` ticked and dated by the owner ("[X] ... 2026-11-30", `6348fd38`). REQ-GTB-072 (`requirements.md:252`) Status `Approved`; its History names D-860 and A-231. D-860 (`review-log.md:1128`) decides the amendment. See V-8 for the leftover wording.

**Runs (all green):**
| Check | Count | Result |
|---|---|---|
| `tests/acceptance/test_context_rule_set.py` | 7 | OK (TC-GTB-068 with the new case "about to claim only, used topic -> topic") |
| `tests/acceptance/contract/test_if_301_v6_context.py` | 12 | OK |
| `tests/test_graph_rule_set.py` | 15 | OK |

**Defect runs (`tools/plant_defects.py --python <venv>`, the tool restored `graph_rule_set.py` each time; `git status` clean afterwards):**
| Defect set | Result |
|---|---|
| `a231-defects.json`: the relation rule without its `to` check | **caught** by `test_the_relation_rule` (TC-GTB-068) |
| `tr-context-007-defects.json`: TR-CONTEXT-007's ten | **10 of 10 caught**, the same failing checks as in the first report; run 5 (rule `relation` removed) now fails three subtests of TC-GTB-068 |
| Own (scratch file): `end not in relation["to"]` becomes `end not in relation["from"]` | **caught** by `test_the_relation_rule` |
| Own probe (scratch file, also with `tests/test_graph_rule_set.py`): `end not in relation["to"]` becomes `start not in relation["to"]` | **NOT CAUGHT** (V-9) |

**V-1: closed.** The `to` end of REQ-GTB-072 now has a check that fails when the rule stops judging it (the planted defect and my own variant are caught); the criterion and TC-GTB-068 name the case.

**New findings:**
| ID | Severity | Finding | Where | Destination |
|---|---|---|---|---|
| V-8 | Low | Records lag behind the owner's approval: REQ-GTB-072's Status reads "Approved (proposed change; in force until it is approved: <the old criterion>)", and its History ends with "Draft for the owner's approval; the approved criterion stays in force until then", no approval entry. TC-GTB-068's History says the same ("Draft for the owner's approval with A-231"). The approval itself is clear (`6348fd38`, A-231 note ticked); only the text is stale. Not a P9 case | `specs/mia/goals/G-V4.CONTEXT/requirements.md:252-253`; `specs/mia/goals/G-V4.CONTEXT/test-spec.md:180` | Owner or Commit: Status `Approved` without the parenthetical, a History line "approved by the owner 2026-11-30 (A-231)" in both |
| V-9 | Low | Every case of TC-GTB-068 (and TC-IF-301-43 to 45) uses an edge whose two ends have the same category (`topic` to `topic`), so a rule that judges the wrong end against a list cannot be told from the right one: with `start not in relation["to"]` in place of `end not in relation["to"]` no acceptance, contract or unit check fails. The code is right by inspection; this is the same family as V-1 (end confusion), narrower and less likely | `graph_rule_set.py:274`; `tests/acceptance/test_context_rule_set.py:160-182` | Owner: accept as a deviation (recommended: the A-231 case covers the defect D-860 named), or a later amendment with an edge between two categories (e.g. `about` allowing `from` `topic`, `to` `claim`, used from `claim` to `topic`, names `e1`) |

**Updated proposal: verified with accepted deviations**, if the owner accepts V-2, V-5, V-6 (decided in D-861, D-862, D-863) and V-9, and V-8's records are fixed (or accepted) before the merge. V-1 is closed and no longer a deviation candidate. No implementation defect against an approved requirement. Decision numbers: next free D-864; none recorded by me.

**Sign-off (owner):**
- [X] Re-verify accepted, V-1 closed
- [X] V-9 accepted as a deviation (or sent to Plan)
- [X] V-8's records fixed or accepted

Reviewer: Claude (Opus 5.5), fresh context, 2026-11-30.
