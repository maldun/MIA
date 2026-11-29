# Verification report: G-V4.EDIT (graph viewer: editing in the web app, the editor core)

**Goal:** G-V4.EDIT (subgoal of G-V4), supervised, accepted by Stefan Reiterer (owner)
**Branch:** `goal/v4.edit` @ 33d3e727 (tasks T-01 `c3c676ba` to T-07 `f3e022ec`; merge-base with `goal/v4` 1a0aefed)   **Plan baseline:** `plan-baseline-edit` (dc68a738)
**Date:** 2026-11-29   **Reviewer:** an independent AI reviewer (Opus 5.5). It worked in a fresh context and never saw the implementation chats. It read the code and the plan package itself and ran every check listed below. No person has read this report yet.

## Verdict
**Proposal: verified with accepted deviations, if the owner accepts V-1 to V-9 as listed or sends V-1 and V-2 to Plan.** No finding is an implementation defect against an approved requirement:
- All 46 requirements in scope have a green check.
- Each check ran under its test requirements, except the Phase 6 items named below.
- The protected material differs from `plan-baseline-edit` only by A-212 (installed byte for byte) and by the owner's Status lines.
- The four guard checks I broke on purpose all failed, as TR-EDIT-006 demands.

Two findings are gaps in the specification that the owner would notice at the page (Medium, Plan's to decide):
- **V-1:** a processing step can be kept without a tool. The profile marks the tool as required, but nothing asks for it unless the owner types into the field. Reproduced in Firefox.
- **V-2:** a value that the record check refuses is not shown while editing. Keep is offered, and Keep is then refused (`refused`, `schema_break`). HR-008 asks that check and keep name the same thing. Reproduced against routes 8 and 9.

The rest (V-3 to V-9) is low or informational.

- [X] Verified by the owner. Date: 2026-11-29

## Automated checks (all run by me on 2026-11-29; venv `mia312` Python 3.12, node 22.22.0, Playwright 1.64.1 with headless Firefox; no model runs)
| Check | Result |
|---|---|
| Clean state | Worktree `goal-v4-edit` at 33d3e727, `git status` clean before and after. A `git archive` export of HEAD in my scratch folder for the deliberate-defect runs and the acceptance regression, so the worktree was never edited during a run |
| Protected material since `plan-baseline-edit` (`git diff --stat plan-baseline-edit HEAD` on `tests/acceptance`, `tests/helpers`, `tests/smoke`, `tests/integration`, `contracts`, `benchmarks`, `stages.yaml`, the test requirements) | 2 files only. `tests/acceptance/test_graph_edit_browser.py` is byte-identical to `specs/mia/amendments/A-212/tests/acceptance/` (A-212, approval box ticked, installed `0dc5bc6e`). `specs/mia/goals/G-V4.EDIT/test-requirements.md`: the owner's Status lines (Draft -> Approved) and A-212's change of TR-EDIT-007. Nothing else |
| Protected material since `goal/v4` (merge-base, three-dot diff; TR-EDIT-007) | `test_graph_view_browser.py` is byte-identical to the A-211 draft (only TC-GA-039 changes: two hunks). `contracts/IF-104-graph-api.md`, both v3 mocks and both v3 suites are byte-identical to A-210's drafts. The rest is new EDIT material from the red commit. The IF-104 v1 and v2 suites, VIEW's page checks and `tests/fixtures/graph_view/` are unchanged. (A two-dot diff also shows RUN's files as removed: `goal/v4` merged RUN after the merge-base. This branch does not touch them) |
| Skips | No `skip` or `xfail` in EDIT's acceptance files. The JS v3 contract suite skips its `[real]` cases as planned (the Python suite runs them over HTTP) |
| IF-104 v3 contract (Python) | 15/15: TC-IF-104-28 to 32 on mock, files and PostgreSQL 16 (podman, throw-away). None skipped (TR-EDIT-003) |
| IF-104 v1 / v2 contract (Python) | 10/10, 33/33 |
| JS contract suites (`tests/acceptance/contract/*.test.mjs`) | 68: 39 pass, 29 `[real]` skipped by design, 0 fail |
| `test_edit_backend.py` | 11/11 (TC-API-071 to 080, TC-WFM-192 on files and PostgreSQL) |
| `test_view_backend.py` | 9/9 |
| Page checks (`node --test tests/acceptance/*.test.mjs`) | 26/26: EDIT's 11 (TC-GA-052, 053, 055 to 057, 059, 061 to 065) and VIEW's 15 |
| `test_graph_edit_browser.py` (Firefox, headless) | 11/11 in each of three runs in a row (27 to 37 s; TC-GA-054, 058, 060, 066 to 073) |
| `test_graph_view_browser.py` (Firefox) | 8/8 (TC-GA-033 to 040, TC-GA-039 changed by A-211) |
| `tests/js/*.test.mjs` | 276/276 |
| Unit suite `python -m unittest discover -s tests` (worktree) | Ran 2667 in 611 s: **OK** (4 skipped, 2 expected failures). No failure, `test_checkout_untouched` included (I left the worktree alone during the run) |
| Acceptance regression, every `tests/acceptance/**/test_*.py` on its own (export of HEAD) | 79 scripts: 76 OK. 2 known reds outside EDIT, `test_decide_guard.py` and `test_judge_calibration.py` (`behaviour` has no `FUNCTIONS`; the same reds as in VIEW's report, files unchanged by EDIT). `test_rules_rule_set.py` failed 8 subtests in the export only, because it diffs files against `goal/v4` with git and the export has no `.git`. Re-run in the worktree: 9/9 OK |
| SMOKE-EDIT-001 | Not on the target (Phase 6, TR-EDIT-010). As feedback only, I ran it on a throw-away local server (`tests/helpers/graph_view_server.py`). The two cookies came from a login from the page in Firefox, and the protected script ran unchanged: `SMOKE-EDIT-001 green`, exit 0, GET only |
| Deliberate defects (TR-EDIT-006), repeated by me on the export, each restored afterwards | guard of save and restore removed -> TC-API-075 fails (2 subtests); Keep never disabled -> TC-GA-055 fails; a workflow word in the panel's label -> TC-GA-064 fails; Edit for every account -> TC-GA-070 fails. The other six runs (TC-API-078, 080, TC-GA-057, 059, 060, 072) are taken from `implementation-log.md` (T-02, T-04, T-07) |
| Inspections (TR-EDIT-002, 009, 005, 010) | `tests/helpers/edit_fixtures.py` `put_unknown` is identical to `proto_checks/cp22_check_fixtures.py` at `5106fd08`. `edit_demo_kind.mjs` `DEMO` is identical to `cp21.test.mjs` at `808e486c`. The browser file uses 1500 × 900, scale 1, en-US, and one `wait_for_timeout` only (the 2 s of TC-GA-058, line 353). `smoke_edit.py` sends GET only and aborts and lists every other request |
| Traceability `trace_check.py` | 606 errors against 584 at the merge-base. The 22 new ERROR lines are all "test marker points to unknown requirement" for EDIT's IDs (REQ-API-069 to 078, REQ-WFM-172, REQ-GA-056 to 089, HR-008, 009): `goals/` requirements move into the node files at the merge (plan.md "At the merge"). No error disappeared. The new warnings are CONTEXT's planned requirements in the model and open deferrals not in CHANGELOG |
| Goal check `goal_check.py --parent-ref goal/v4` | 148 errors against 145 at the merge-base. The 3 new ones are GL10 for OC-9 (FR-72, 73, 94 live in EDIT's own `top-level-spec.md`; the same pattern as VIEW's OC-1 to 7). No frozen requirement differs (no GL5 line names EDIT) |
| Model `check_sysml_model.py`, `check_sysml.sh specs/mia/architecture.sysml` | OK; pilot parser 0 errors, 0 warnings |
| `refactor_check.py --base plan-baseline-edit` | 0 refactoring commits, no findings |
| `agent_config_diff.py --base goal/v4` | no configuration changes |
| `test_doc_check.py` | no finding in EDIT's Python test files |
| Static and security | No tool configured (CLAUDE.md), none added. By hand: no `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval` or `new Function` in `graph_app/*.js`; every text goes in through `textContent`, text nodes or `.value`. No `subprocess` or file access in `graph_profiles.py`, `graph_api_v2.py` or `graph_model.py`. No dependency changed (`requirements*.txt`, `package.json` untouched) |
| Deployable artifact | Not rebuilt by me (podman shared with another session). By inspection, `deploy/Containerfile` copies the whole repository (`COPY . MIA/`), `.containerignore` excludes none of the new modules, and `deploy/compose.yaml` serves `graph_app/` as a folder. The implementer's build check is in the T-07 log. The build itself is Deploy's |
| Agent material | No skill, prompt, pipeline, eval suite or model pin touched; `agent-app-verify` does not apply |
| CI / stage log | No CI run; every result above is from my local runs |

## Verification matrix
All 46 requirements are verified by Test. Each check passed in my runs; the last column names a finding where it qualifies the result.

| Requirements | Check(s) | Result |
|---|---|---|
| REQ-API-069 | TC-IF-104-28, TC-API-071 | pass |
| REQ-API-070 | TC-IF-104-28, TC-API-072 | pass (V-1: the start content of `transform` and `master` passes every check with an empty tool) |
| REQ-API-071 | TC-API-073 | pass |
| REQ-API-072 | TC-IF-104-28, TC-API-073 | pass |
| REQ-API-073 | TC-IF-104-29, TC-API-074 | pass |
| REQ-API-074 | TC-IF-104-31, TC-API-075 | pass; defect run repeated |
| REQ-API-075 | TC-IF-104-30, TC-API-075 | pass; defect run repeated |
| REQ-API-076 | TC-IF-104-32, TC-API-076 | pass (V-9) |
| REQ-API-077 | TC-IF-104-32, TC-API-077 | pass |
| REQ-API-078 | TC-API-078 | pass (V-9) |
| REQ-WFM-172 | TC-IF-104-31, TC-WFM-192 (files, PostgreSQL) | pass |
| REQ-GA-056 | TC-GA-052 | pass (V-3) |
| REQ-GA-057, 058 | TC-GA-053 | pass |
| REQ-GA-059, 060 | TC-GA-054 | pass |
| REQ-GA-061, 062 | TC-GA-055 | pass; defect run repeated (V-2, V-3) |
| REQ-GA-063, 081 | TC-GA-056 | pass |
| REQ-GA-065 | TC-GA-057 | pass |
| REQ-GA-043 (changed) | TC-GA-039 (changed), TC-GA-057 | pass |
| REQ-GA-064 | TC-GA-058 | pass |
| REQ-GA-066, 067 | TC-GA-059 | pass |
| REQ-GA-068, 069 | TC-GA-060 | pass |
| REQ-GA-070, 071 | TC-GA-061 | pass |
| REQ-GA-072, 073, 076 | TC-GA-062 | pass (V-2: REQ-GA-073's rationale "which the rule report then names" does not hold) |
| REQ-GA-074, 075 | TC-GA-063 | pass (V-1) |
| REQ-GA-077 | TC-GA-064 | pass; defect run repeated (V-4) |
| REQ-GA-078 | TC-GA-065 | pass (V-7) |
| REQ-GA-079, 080 | TC-GA-066 | pass |
| REQ-GA-082, 083 | TC-GA-067 (A-212) | pass |
| REQ-GA-084 | TC-GA-068 | pass |
| REQ-GA-085 | TC-GA-069 (A-212) | pass |
| REQ-GA-086 | TC-GA-070; SMOKE-EDIT-001 at Deploy | pass; defect run repeated |
| REQ-GA-087 | TC-GA-071 | pass |
| REQ-GA-088 | TC-GA-072 | pass (V-2: the walk's rule-breaking copies are rule graphs only) |
| REQ-GA-089 | TC-GA-073 | pass |
| HR-008, HR-009 (measures) | TC-API-079, 080, TC-GA-070, 072, 073 | pass on their methods; HR-008's text is wider than its method (V-2) |
| NFR-18 | VAL-EDIT-01 | Validate of G-V5 (parked) |

## Test requirements (M41)
All ten are product-specific (no catalog adoption).

| TR | Kind | Applies to | Credibility aspect | Met? (evidence) |
|---|---|---|---|---|
| TR-EDIT-001 exact values | unit | contract, component, page checks, smoke | reference accuracy | yes. Every assertion I read is an exact equality. `graph_profiles.py` matches the profile text of TR-EDIT-001, including the corrected `master` message (D-663) |
| TR-EDIT-002 golden store, fixtures | setup | backend, page, browser | validity domain | yes. The helper equals the prototype fixture at `5106fd08`. The fixture folder is unchanged against `goal/v4`. TC-API-080 uses `rules_graphs.py` |
| TR-EDIT-003 throw-away stores | setup | backend and browser | stand-in fidelity | yes. Temporary files store per check. PostgreSQL 16 ran (not skipped) for TC-WFM-192, golden 14 and the v3 suite |
| TR-EDIT-004 page on the v3 mock | setup | page checks | stand-in fidelity | yes. The v3 JS contract suite passes on the mock. The mock suites are byte-identical to A-210 |
| TR-EDIT-005 real page in Firefox | setup | browser checks | measurement conditions | yes. Playwright 1.64.1, 1500 × 900, scale 1, en-US, login through `/api/login`, one fixed wait (2 s). A-212's Tab emulation is the approved exception |
| TR-EDIT-006 each guard can fail | setup | ten checks | power and false-alarm rate | yes. 10 of 10 runs logged by the implementer; 4 repeated by me, each failed |
| TR-EDIT-007 protected material | setup | VIEW's and IF-104's checks, v3 suites | reviewer independence | yes. Only A-211 and A-212, each byte-identical to its draft and approved by the owner |
| TR-EDIT-008 injected text | setup | TC-GA-071 | validity domain | yes. The payloads are as listed. The implementer's `innerHTML` try failed the check (T-06 log). No HTML sink in `graph_app/` |
| TR-EDIT-009 made-up kind | setup | TC-GA-064, TC-API-073 | validity domain | yes. `DEMO` equals `cp21.test.mjs` at `808e486c`. The word list is as listed |
| TR-EDIT-010 smoke reads only | setup | SMOKE-EDIT-001 | measurement conditions | script yes (GET only, cookies from the environment, never printed); **the run on the target is Phase 6** |

## Goal acceptance (M34, M36)
| Item | Result |
|---|---|
| Requirements in scope verified | 46 / 46 by their checks; NFR-18 is Validate's |
| Frozen requirements unchanged vs. `goal/v4` | yes (goal_check: no new GL5; no node requirement file changed) |
| Protected checks identical to the baseline | yes, except A-211 and A-212, both approved and installed byte for byte |
| Nothing outside the goal's parts touched | Product files: `graph_api_v2.py`, `graph_profiles.py` (N-2.1), `graph_model.py` (N-2.3), `graph_app/*` (N-5). Plan text, amendments, handovers and `tools/apply_amendment_a21*.sh` are on the branch too (Plan's). Also `tests/test_graph_api_v2.py`: one VIEW unit test changed with REQ-API-077 (logged, T-02 deviation 1; not protected) |
| Every stop condition logged | yes: T-04 findings 1 and 2 (D-677, D-678), T-06's Tab wrap (D-679, A-212) |
| Exit criterion | met: an edit of a valid graph is kept as a new version (TC-GA-057, 072), and a rule-breaking edit is refused with the rule named (TC-GA-055, 059, TC-API-080). V-2 qualifies the second half for record checks |

## Specification vs. code (M42)
| Direction | Item | Finding | Destination |
|---|---|---|---|
| specified, not done | – | nothing found: every requirement's criterion is met in the code I read and in the runs | – |
| specified, inconsistent | HR-008 text vs. method; REQ-GA-073 rationale | V-2 | Phase 2 |
| specified, inconsistent | REQ-GA-078 text "without Edit" vs. its criterion "Edit disabled" | V-7 | Phase 2 wording |
| done, not specified | required fields only checked when typed; Keep offered with an empty required tool | V-1 | Phase 2 |
| done, not specified | "No rule is broken." before any check | V-3 | Phase 2 or accept |
| done, not specified | the page names `workflow` (absent kind) and the list name `toolbox` | V-4 | accept or HR-001 wording |
| done, not specified | texts, IDs, behaviours listed by the implementer (T-04, T-05, T-06 open questions) | V-5 | accept as a group, or Plan |
| done, not specified | `change_header` `before` checked against the stored value; the first header field named | V-9 | accept or IF-104 v3 wording |

Human review: the specification side (V-1 to V-9) through the questions below. Code marked for a person's read: none.

## Code against the architecture
- `graphApiV2` lists `graph_api_v2.py` and `graph_profiles.py` (built). `editorCore` lists the nine page files (`partly`: EDITPLUS adds the arrangement save). `workflowGraph` names REQ-WFM-172's read path in `graph_model.py`. Its status `proposed` predates EDIT.
- Dependencies: `graph_api_v2 -> graph_profiles -> graph_rule_set` (the registry of IF-301 v4 `kinds()`, a flow the model has for `graphApiV2`). Page: `editor.js -> edit-model.js, edit-panel.js, undo-stack.js`, the viewer only through its editor interface (page-interface-note.md section 2, `onConnect` added by D-676), and `api.js` (routes 8, 9, 10, 12, 13). I found no dependency without a flow.
- IF-104 v3 as specified (golden 9, 10, 13, 14, 15 green on the real side). The guard runs after session, `Origin` and owner, and before the body (A-210 order). Route 12 is open while the store is down. Route 13 answers 503 `store_unreachable`.
- EDIT's requirements are not yet in the model's generated block. plan.md puts that at the merge, after the Status lines are set.

## Quality evidence per characteristic (M32)
| Characteristic | Requirement(s) | Evidence | Result | Gap |
|---|---|---|---|---|
| Functional suitability | REQ-API-069 to 078, REQ-WFM-172, REQ-GA-056 to 078, 088, 089 | contract, component, page and browser checks | pass | V-1, V-2 |
| Performance efficiency | – | none (no bound, D-614 (5); ASM-EDIT-1, about fifty steps) | – | not now: Validate |
| Compatibility | REQ-GA-043 (changed), REQ-GA-064, IF-104 v1/v2 | VIEW's checks and the v1, v2 suites unchanged and green | pass | – |
| Interaction capability | REQ-GA-079 to 085 | TC-GA-066 to 069 | pass | V-3, V-5; NFR-18 in Validate |
| Reliability | REQ-GA-066, 067, 089 | TC-GA-059, 073 | pass | – |
| Security | REQ-GA-086, 087, HR-009, REQ-API-074, 075 | TC-GA-070, 071, TC-API-075, 079; manual sink search | pass | – |
| Maintainability | HR-001 | TC-GA-064; module boundaries as in the interface note | pass | V-4 |
| Flexibility | REQ-API-071, REQ-GA-077 | TC-API-073, TC-GA-064 (a kind the page never saw) | pass | – |
| Safety | – | not applicable (no physical effect) | – | – |

## Open deferrals (M26)
None opened or closed by EDIT. TD-91 to TD-94 moved to G-V4.EDITPLUS (D-608), and TD-95 is G-V4.GRAPHAPI.CODE's. trace_check's warnings about open deferrals missing from CHANGELOG predate EDIT.

## Review findings
| # | Finding | Severity | Resolution / destination |
|---|---|---|---|
| V-1 | **A processing or loop-controlling step can be kept without a tool.** The start content is `toolbox_id: ""` (REQ-API-070). The page checks `required` only for the field the owner types into (`graph_app/edit-model.js:111`, called from `edit-panel.js` on `change`). `keepOffered()` does not look at required fields (`graph_app/editor.js:220`). Route 8's rule report and route 9's record check both accept an empty tool. Reproduced in Firefox: Edit on `cp2.multi`, Add step (processing step), Keep -> version 5 holds `transform.1` with `toolbox_id: ""`, and "A processing step needs a tool." is never shown. The same goes through routes 8 and 9 directly. `requirements.md` "Not covered here" assumes that the record check refuses a step that breaks its type's schema; an empty required tool is not refused. No requirement says what should happen | Medium (specification gap) | Phase 2: question Q-1 |
| V-2 | **What the record check refuses is not shown while editing.** Example: a step whose `type` was changed in the other-fields text keeps the old type's keys (T-05 open question 3). For a data step with an extra `toolbox_id`, route 8 answers `rules: []`, so Keep is offered, and route 9 then refuses with 422 `refused`, `rule: schema_break`, `detail: toolbox_id` (reproduced against the routes). The page names the refusal and keeps the working copy (REQ-GA-067 holds). HR-008's text says "every refused change shall be refused with the same rules while editing and on keep", but its method and TC-API-080 cover the workflow rules only, not record checks. REQ-GA-073's rationale says that the rule report then names the unknown key; it does not | Medium (specification inconsistency) | Phase 2: question Q-2 |
| V-3 | **"No rule is broken." before any check.** Edit sends no check (T-04 open question 6) and starts with an empty report (`editor.js:325`), shown as "No rule is broken." (`editor.js:208`). Reproduced in Firefox on `sample.broken`, whose stored version breaks `connection_endpoints` (route 8 says so): after Edit the panel says "No rule is broken." until the first change. REQ-GA-056 asks for an empty rule report, so the code follows the criterion, but the text claims something that was not checked. Keep is disabled before the first change anyway | Low | Phase 2 or accept: question Q-3 |
| V-4 | **HR-001's "names no kind" vs. the code.** The page names the kind `workflow` as IF-104 v2's default for a graph without `kind` (`graph_app/edit-model.js:15`, `:19`). It names the list `toolbox` as the source of a `list: "toolbox"` choice (`graph_app/editor.js:76`; T-05 open question 8). TC-GA-064 is green because no workflow word reaches the panel of another kind. Both are names of the interface (IF-104), not field lists | Low | accept as deviation, or HR-001 wording: question Q-4 |
| V-5 | **Behaviour that no requirement states** (from the implementer's open questions, which I checked in the code): the page's texts (T-04 q2, T-05 q1); new IDs `<type>.<n>`, `e<n>`; Keep offered after every change was undone, which sends a save that the backend answers `changed: false`; Keep disabled while a check is pending or failed; the connection form does not check its fields before adding; a stored choice value outside the options stays choosable; lists read once per session, and an unreadable list is not said; the actions row moved before the left column for the owner also outside a session (REQ-GA-083 says "while editing"); the conflict message stays until the next Keep; the editor reads route 1 a second time; the status bar says "read-only" during and after a session (seen in Firefox after Keep: "… version 5 · … · read-only", VIEW's REQ-GA-017 text); the `[data-later=EDIT]` line beside a working Edit (D-677, decided) | Low | accept as a group, or name items for Plan: question Q-5 |
| V-6 | **Records that lag.** `specs/mia/amendments/A-212-note.md:3` says "Status: drafted … for the owner's approval", although the box is ticked and A-212 is installed (`0dc5bc6e`). `test-spec.md` lines 13, 289 and 300 still call A-212 "proposed". The History lines of TR-EDIT-007 (`test-requirements.md:315`) and REQ-GA-067 (`requirements.md:363`) end with "back to Draft" while the Status says Approved; the re-approvals are in commits `8f5c9bcd` and `8ffaf224`. The header Status lines of `requirements.md`, `test-spec.md`, `test-requirements.md` and `plan.md` say Draft. The plan gate's "Date:" is empty (`plan.md:106`). Typo "editsy" in HR-006's title (`high-level-spec.md:83`). I changed none of them (Status lines are the owner's) | Low | the owner or the Commit phase tidies the records |
| V-7 | REQ-GA-078's text says "without Edit or Restore". Its criterion and TC-GA-065 say "Edit disabled", and the page shows Edit disabled with the kind note beside it | Info | Phase 2 wording at the merge |
| V-8 | Tool notes: trace_check's 22 new errors and the missing model block are EDIT's requirements still in `goals/` (moved at the merge). goal_check's 3 new GL10 errors are OC-9's FR-72, 73, 94, which live in the goal's own top-level spec | Info | Commit (plan.md "At the merge") |
| V-9 | Backend choices that the contract does not state (T-02 deviation 2 and open questions). A `change_header` entry must carry the stored `before`, and its target must be a header field of the stored kind; this is stricter than the v3 mock. With several header fields sent for a workflow graph, the first in contract order is named. `read_graph` now gives `kind` for every kind other than `workflow`, which matches IF-104 v2's graph shape | Info | accept, or IF-104 v3 text at the merge: question Q-6 |

## Accepted deviations
Decided by the owner 2026-11-29 (`specs/mia/review-log.md`): V-1 and V-2 accepted for now, fix after the merge, deferral TD-120 (D-680); V-3: Edit sends one check at the start, A-213 (D-681); V-4 and V-5 accepted, except the status bar's "read-only" during a session, fixed in A-213; V-9 written into IF-104 v3 in A-213 (D-682); V-6 tidied before sign-off (D-683). V-7 and V-8 are informational. The report is signed after A-213 is installed and its fix task re-verified.

## Checks that did not run as their test requirements demand
- **SMOKE-EDIT-001** (TR-EDIT-010): it must run on the target host after the release, with sessions that the operator made in the browser. That is Phase 6. Here it ran on a local throw-away server only (feedback).
- **Release image** (T-07 "Done when"): not rebuilt by me; inspection only. The build and its listing are Deploy's.
- **TR-EDIT-006**: six of the ten defect runs come from the implementation log only (TC-API-078, 080, TC-GA-057, 059, 060, 072). I repeated four.
- **VAL-EDIT-01 / NFR-18**: Validate of G-V5 (parked).
- No CI stage log exists; every result is from my local runs.

## Open questions for the owner
- **Q-1 (V-1):** Should a step be keepable while a required field of its type is empty (for example a processing step without a tool)? Options:
  - (a) the page refuses Keep and names the field, a new page requirement;
  - (b) a rule or record check on the backend refuses it, so check and keep agree; this needs RULES' or CODE's rule set (out of EDIT);
  - (c) accept for now and record it for Validate.
- **Q-2 (V-2):** Should route 8's report include the record checks (`refused`, for example `schema_break`), so the page blocks Keep before the owner tries? Or should HR-008's text and REQ-GA-073's rationale be narrowed to the rule set, with a refusal on Keep accepted as the way record checks are said?
- **Q-3 (V-3):** Should Edit send one check at the start, so a stored graph that already breaks a rule is shown so? Or should the empty report read "Not checked yet" until the first change? Or accept as is?
- **Q-4 (V-4):** Accept the default kind `workflow` (IF-104 v2's absent kind) and the list name `toolbox` (IF-104 v3 route 13) in the page as interface names, or amend HR-001's wording?
- **Q-5 (V-5):** Accept the listed unspecified texts and behaviours as a group, or name the ones Plan should state or change (the status bar's "read-only" during a session is the one a user meets first)?
- **Q-6 (V-9):** Accept the stricter `change_header` check and the first-field naming, or write them into IF-104 v3 at the merge?
- **Q-7 (V-6):** Tidy the stale records (A-212 note status, test-spec "proposed", History lines, header Status lines, plan gate date, "editsy") now on this branch, or at Commit?

Numbers for the decisions: D-680 onward (EDIT's range D-660 to D-689), amendments from A-213.

## Notes for Phase 7 (validation)
- Whether the owner meets V-1 (a step kept without a tool) or V-2 (Keep refused after the rule report said nothing) in a first real session; both show up only on a workflow whose steps are changed by type or added without filling the form.
- NFR-18 (a first change in under three minutes without instructions, VAL-EDIT-01).
- The status bar's "read-only" while editing and the `[data-later=EDIT]` line beside a working Edit: do they confuse?
- Layout B at widths other than 1500 px (the side panel is 20 to 26 rem; the picture gets narrower in edit mode).

## Re-verify (T-08, A-213)
**Date:** 2026-11-29   **Commit re-verified:** `029ac34e` (T-08) on `goal/v4.edit`; the diff since the first report `0f1e202e`: `a99aa1c3`, `542ecfe6`, `1176404a`, `564cd998` (Plan's records and the A-213 drafts), `20974169` (A-213 installed, the owner's commit), `029ac34e` (T-08). While my unit suite ran, two more commits from the owner's account arrived: `6cab4776` ("plan: A-213 approved (owner)": the note's box, five Status lines) and `e98798a5` ("plan: TD-120 signed off (owner)"). They change records only, no code and no check. I read them and took them into the records part below (HEAD `e98798a5`).
**Reviewer:** an independent AI reviewer (Opus 5.5), fresh context; it never saw the implementation chats. It treated the implementation log as claims and ran every check below itself. No model runs. No person has read this section yet.

### Proposal
**Verified with accepted deviations**, as proposed in the first report and decided in D-680 to D-684, once the owner has answered Q-8 and Q-9 below. A-213's approval is recorded by the owner's commit `6cab4776`. T-08 meets REQ-GA-090 and REQ-GA-017 (changed): their checks are green, and the seven defects I planted were all caught. The protected material changed only by A-213's install, byte for byte. V-3 is closed. The status-bar part of V-5 is closed. The new findings V-10 to V-12 are Low or Info. None is an implementation defect.

- [X] Re-verify accepted by the owner. Date: 2026-11-29

### Protected material (TR-EDIT-007)
| Check | Result |
|---|---|
| `git diff --stat 0f1e202e HEAD` on `tests/acceptance`, `tests/helpers` (mocks included), `tests/smoke`, `contracts`, `benchmarks`, `stages.yaml`, `specs/mia/goals/G-V4.EDIT/test-requirements.md`, `specs/mia/deferred.md` | 8 files. All 8 are changed by `20974169` ("plan: A-213 installed (owner)") and by no other commit in the range. `tests/smoke`, `benchmarks` and `stages.yaml` are unchanged |
| Each installed file vs. its draft under `specs/mia/amendments/A-213/` (`cmp`) | byte-identical, all 8: `contracts/IF-104-graph-api.md`, `specs/mia/deferred.md`, `test-requirements.md`, `tests/acceptance/graph_edit_page.test.mjs`, both v3 suites, both v3 mocks. The drafts have not changed since `1176404a` |
| T-08 commit `029ac34e` | touches no protected path: only `graph_app/editor.js`, `store-note.js`, `viewer.js`, three files in `tests/js/` (not protected), `goal.md` and `implementation-log.md` |
| Approval of A-213 | The install commit `20974169` comes from the owner's account. At `029ac34e` the note's box was still `[ ]`. The owner ticked it in `6cab4776` ("Approval: [x] the owner (Mal'Dun Finsterschreck, 2026-11-29)"). The same commit set REQ-GA-090, REQ-GA-017 (changed), TR-EDIT-001, 004 and 007 to Approved. The note's header line still says "Status: **drafted**" (`A-213-note.md:3`, V-12) |
| After `029ac34e` | `e98798a5` changes one line of the protected `specs/mia/deferred.md`: TD-120's `Sign-off: [X]`. This is an owner's record, not a check. `6cab4776` changes `test-requirements.md` in its Status lines only |

### Matrix rows (added and changed)
| Requirement | Check(s) | Result |
|---|---|---|
| REQ-GA-090 (new; Approved in `6cab4776`) | TC-GA-074; unit test `tests/js/graph-editor.test.mjs` (a start check that fails) | pass. Defect runs D1, D4 and D6 all caught (see below). V-10: the text while the start check runs is not specified |
| REQ-GA-017 (changed; Approved in `6cab4776`) | TC-GA-075 (editor's page); TC-GA-021 (VIEW's page, still `read-only`); unit tests `store-note.test.mjs`, `graph-viewer-editor.test.mjs` | pass. Defect runs D2, D3, D5 and D7 all caught. V-11: `showEditState` is not in the interface note |
| TC-IF-104-32 (extended; REQ-API-076, 077; IF-104 v3 interpretation) | Python suite on mock, files and PostgreSQL 16; JS suite on the mock | pass on all three sides, none skipped. The interpretation matches the real side: `graph_api_v2.py:184-189` `_header_changed` (target in `header_of` of the graph's kind; `before` equal to the value in the graph played so far, `None` when absent); `:202-213` `editor_entries` (plays the entries in order, so "the graph the entries before it give" holds); `:283-286` `sent_graph` (loops `HEADER_FIELDS` in contract order, so the first field in that order is named, whatever the body order) |

### My runs (2026-11-29, worktree `goal-v4-edit` at `029ac34e`; venv `mia312` Python 3.12, node 22.22.0, Playwright Firefox headless)
| Check | Result |
|---|---|
| `node --test tests/acceptance/graph_edit_page.test.mjs` | 13/13 (TC-GA-052 to 065, 074, 075) |
| `node --test tests/acceptance/graph_view_page.test.mjs` | 15/15 (TC-GA-021 included) |
| Whole node suite `tests/js/*.test.mjs` + `tests/acceptance/*.test.mjs` + `tests/acceptance/contract/*.test.mjs` | 375 tests: 346 pass, 0 fail, 29 skipped (the JS v1, v2 and v3 suites' `[real]` cases, as designed; the Python suites run the real side). `tests/js` alone: 279/279 |
| IF-104 v1 / v2 / v3 (Python) | 10/10, 33/33, 15/15 (v3: TC-IF-104-28 to 32 × mock, files, PostgreSQL 16 under podman; 0 skipped) |
| `test_graph_edit_browser.py` (Firefox) | 11/11 in each of 3 runs (28 s each) |
| `test_graph_view_browser.py` (Firefox) | 8/8 in each of 3 runs (22 s each) |
| Unit suite `python -m unittest discover -s tests`, alone after the browser runs | Ran 2667 in 590 s: 1 failure (4 skipped, 2 expected failures). The failure was `test_checkout_untouched`: "files left or changed in the checkout: requirements.md, test-requirements.md". The cause was the owner's commit `6cab4776` (16:52) during the run, not a test. I re-ran the module alone once after that: OK (1 test, 89 s). Every other test passed |
| `trace_check.py` | 607 errors, against 606 in the first report. The one new error is `TD-120: requirement REQ-GA-073 is not in any requirements.md`. The A-213 note foresaw it: it clears when REQ-GA-073 moves into N-5's file at the merge |
| `check_sysml_model.py` | OK (no `.sysml` changed in the range) |
| Static, by hand on T-08's diff | No new HTML sink. The edit-state word and "Not checked yet." go in through `textContent` or `el(...)` text nodes. No dependency changed |

### Defect runs (TR-EDIT-006; my own, in a `git archive` copy of `029ac34e` in my scratch folder; each defect planted alone, `node --test tests/acceptance/graph_edit_page.test.mjs` run once, then the original restored and checked with `sha1sum -c`; the worktree was never edited)
| # | Defect | Expected to fail | Result |
|---|---|---|---|
| D1 | Edit without the start check (`edit()` draws and renders as in T-07, without `redrawAndCheck()`) | TC-GA-074 | **failed**, as required. TC-GA-052 failed too (it expects `[data-rules-ok]` after `edit()`). 11 pass |
| D2 | the status word fixed to `read-only` in `graphStatus` | TC-GA-075 | **failed**; 12 pass |
| D3 (own) | `editable` shown to a guest (the `owner &&` dropped from the edit state) | TC-GA-075 | **failed** (ben's page); 12 pass |
| D4 (own) | "No rule is broken." shown before the start check answers (`session.checked` taken as true) | TC-GA-074 | **failed**; 12 pass |
| D5 (own) | `editable` on an older version (the edit state ignores `older`) | TC-GA-075 | **failed**; 12 pass |
| D6 (own) | the start check sent, but its answer ignored (only answers to later checks count) | TC-GA-074 | **failed**. TC-GA-052 failed too. 11 pass |
| D7 (own) | `editable` instead of `editing` during a session | TC-GA-075 | **failed**; 12 pass |

All restored. The copy's `editor.js` and `store-note.js` matched their checksums after each run.

### Code against the specification (T-08's files)
- **Specified, done.** `editor.js:343`: `edit()` ends with `await redrawAndCheck()`, which sends the working copy (the stored graph) once to route 8 through REQ-GA-061's path and its newest-answer guard. `edit()` resolves after the answer, as `page-interface-note.md` section 1 says. `editor.js:211-213`: until a check has answered, the panel shows neither `[data-rule]` nor `[data-rules-ok]`. `editor.js:93`: `editing` during a session, `editable` for the owner where Edit is offered (an opened current version of an editable kind), `read-only` otherwise, as the Terms entry says. `store-note.js:11-13` defaults to `read-only`, so VIEW's page without an editor keeps TC-GA-021. `viewer.js:172`: every newly drawn version writes `read-only` until the editor's `showOffers()` runs. `showOffers()` runs right after: `draw()`, then `tell(editor.opened)`, both in the same turn once the kinds are known. Discard (`endSession(true)`) redraws first and then sets the word. `drawWorking` of a working copy and `layered()` do not touch the status line, so `editing` stays during a session.
- **Done, not specified.** V-10: the text "Not checked yet." with `[data-rules-unchecked]`. V-11: `showEditState`, and `[data-rules-unchecked]` as a hook.
- **"Edit and Restore no longer wait for the kinds"** (implementer's question 3; `editor.js:89`). Once route 12 has answered, `showOffers()` now runs in the same turn. Before, it ran one microtask later. While the kinds are unknown, or after their read failed, it still waits and asks again. I found no change a user can see, apart from the word following a new version at once. The order `decorateHistory` → `onOpened` is unchanged. `onOpened` runs `showOffers()` → `showRestoreButtons()` over every history entry, so a stale `opened` during `decorateHistory` is put right in the same turn. All page and browser checks are green. **No finding.**
- **Before route 12 answers** on the first load, the owner sees `read-only`. Edit is not offered yet in that moment, so this follows the definition. Info only, no finding.
- **V-9 / IF-104 v3 interpretation.** Matches `graph_api_v2.py` (rows above). One detail that no case reaches: the Python side compares with `==` (`1 == 1.0 == True`), while the JS mock compares sorted-key JSON (`true` ≠ `1`). A `before` of `true` against a stored `1` would be accepted by Python and refused by the JS mock. Header values are text, lists and objects from IF-301, so I record this without a number.

### New findings
| # | Finding | Severity | Destination |
|---|---|---|---|
| V-10 | **"Not checked yet." is behaviour that no requirement states.** `graph_app/editor.js:213`: while the start check is pending, and after a start check that failed, the rule report shows `[data-rules-unchecked]` "Not checked yet.". After a failure, REQ-GA-061's message "The rules could not be checked (…); Keep waits for a check." appears beside it (`editor.js:286`), and Keep stays disabled. REQ-GA-090 says only what the panel must not say, and the interface note's `rules` part (`page-interface-note.md:53`) lists only `[data-rule]` and `[data-rules-ok]`. D-681 chose the start check *instead of* "Not checked yet" until the first change. Here the words appear only for the length of the start check, or after it failed. That is a narrower use, but it is the same text the owner did not choose. The implementer raised it as T-08 open question 1 | Low | Phase 2 wording (REQ-GA-090's criterion and the note's `rules` part), or accept: Q-8 |
| V-11 | **The viewer's new interface method `showEditState(word)` is not in `page-interface-note.md` section 2** (`graph_app/viewer.js:358-361`; the note's table is at `page-interface-note.md:34-47`). Section 3 also lacks the hook `[data-rules-unchecked]`. The note is approved, and its line 3 says a change after approval is a plan amendment. A-213 changed the note's section 1 (`edit()`) and its status-bar hook, but not section 2. The same pattern as T-03's `onConnect`, which was added later by D-676 | Low | Plan: two lines in the note (sections 2 and 3), at the merge or with the A-213 approval: Q-9 |
| V-12 | **Records that still lag after the approval.** `A-213-note.md:3` still says "Status: **drafted** … for the owner's approval", although its box is ticked (`6cab4776`). `page-interface-note.md`'s History line says A-213 is "drafted". REQ-GA-017 (changed)'s History (`requirements.md:631`) does not name the approval, although REQ-GA-090's does. TD-120's Status says `open` with `Sign-off: [X]`. That is consistent: the deferral is signed off and still open until its target is met. This is the same kind of record lag as V-6 (A-212). D-683 left such lines to the owner, and I changed none | Info | Owner, or Commit's tidy |

### Status of earlier findings
- **V-3: closed.** Edit sends one check (`editor.js:343`), and `sample.broken` shows `connection_endpoints` from the start (TC-GA-074 green; D1, D4 and D6 caught). The words while the check runs are V-10.
- **V-5, the status-bar part: closed.** REQ-GA-017 (changed) was approved in `6cab4776`. The status bar says `editing` during a session and `editable` after Keep or Discard (TC-GA-075 green; D2, D3, D5 and D7 caught). VIEW's page still says `read-only` (TC-GA-021 green). The rest of V-5 stays accepted (D-682).
- **V-9:** written into IF-104 v3 (A-213), and both mocks follow it. TC-IF-104-32 is green on mock, files and PostgreSQL. Closed (A-213 approved, `6cab4776`).
- **V-1, V-2:** deferred as TD-120 (`specs/mia/deferred.md:638-651`), as D-680 and D-684 decided: number TD-120, requirements HR-008 and REQ-GA-073, interim criterion, target, owner, trigger (G-V4.CONTEXT's T-04 Plan or 2026-12-31), Decision D-680, Status open. At `029ac34e`, `Sign-off: [ ]` was empty, as expected. The owner ticked it in `e98798a5`. It sits after TD-95 on this branch and moves after TD-99 at the merge (D-684). The `Relaxed: TD-120` lines on HR-008 and REQ-GA-073 are left for the merge (D-684). Target check: specified only.
- **V-6:** the A-212 note still says "drafted" (`A-212-note.md:3`). D-683 left it to the owner, unchanged.

### Checks that did not run as required (this re-verify)
- No CI stage log; every result above comes from my local runs.
- SMOKE-EDIT-001 and the release image stay Phase 6, as in the first report. T-08 changes no backend and no packaging.
- Nothing else: TR-EDIT-005 (Firefox, 3 runs each), TR-EDIT-003 (PostgreSQL ran, not skipped) and TR-EDIT-006 (both required defects plus five of my own) were met.

### Open questions for the owner (from D-685)
- **Q-8 (V-10):** While the start check runs, and after it failed, the panel says "Not checked yet." (`[data-rules-unchecked]`). Options: (a) write the words and the hook into REQ-GA-090's criterion and the note's `rules` part; (b) accept them as unspecified page text, as with V-5; (c) other words, such as "Checking…" while pending and only the failure message after a failure.
- **Q-9 (V-11):** Add `showEditState(word)` to `page-interface-note.md` section 2 and `[data-rules-unchecked]` to section 3: now, on this branch with A-213's approval, or at the merge?
- **Q-10 (V-12):** Should the stale lines be tidied now or at Commit (A-213 note line 3 "drafted", the interface note's History, REQ-GA-017's History)? They are approval records, so they are yours to set.

Decided by the owner 2026-11-29 (D-685, `specs/mia/review-log.md`): Q-8 the words are accepted and written into REQ-GA-090 at the merge; Q-9 the interface note gets `showEditState` and `[data-rules-unchecked]` at the merge; Q-10 the stale lines are tidied at Commit by the owner.

### Updated proposal
**Verified with accepted deviations** (V-1 and V-2 through TD-120; V-4, V-5 and V-9 as D-682 decided; V-7, V-8 and V-12 informational; V-10 and V-11 as the owner answers Q-8 and Q-9). A-213 is approved (`6cab4776`), and TD-120 is signed off (`e98798a5`). Nothing in T-08 needs to go back to Implement. The report's sign-off boxes stay the owner's.
