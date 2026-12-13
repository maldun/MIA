# Verification report: G-V4.EDITPLUS (arrangement save, copy of a step, live store, viewer defects)

**Goal:** G-V4.EDITPLUS (subgoal of G-V4), supervised
**Branch:** `goal/v4.editplus` @ `e84af7da` (worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus`, clean, not pushed)   **Parent line of work:** `goal/v4`   **Plan baseline:** `plan-baseline-editplus` (`26a396be`); diff base for the Implement work `662bbab1` ("installed A-270", after the merge of `goal/v4`)
**Date:** 2026-12-13   **Reviewers:** Claude Sonnet 5.5 (AI, fresh session, signs as verifier); the owner's review of this report is open

## Verdict
**Verified with accepted deviations (proposed).** No blocker: every automated check of the goal is green in a clean clone, the protected material changed only through the approved A-270, A-272, A-273, and the six planted-defect files catch every defect. The deviations to accept or route are F-1 to F-5 below (none is a product fault).

Proposed by: Claude Sonnet 5.5, 2026-12-13.   Approved by: *(open: the owner; never filled in by the agent)*

- [ ] Verdict and accepted deviations approved by the owner (tick: `M-x requirement-sign`)

## Automated checks
Clean environment: `git clone --no-hardlinks` of the head into `/tmp/claude-1000/s/733985862952/scratchpad/cl/MIA`, venv `/home/maldun/prog/Python/venvs/mia312` (Python 3.12, psycopg 3), node 22, Firefox headless (Playwright), podman with local postgres:16. No model run (EDITPLUS uses no model; `agent-app` does not apply). Logs (may be cleaned): `/tmp/claude-1000/s/733985862952/scratchpad/{js,mjs,unit,py_acc,defects,trace}.log`.

| Check | Result |
|---|---|
| Stage log / CI | none: no CI on this repository; results are the verifier's own runs (feedback of the implementer is not used as evidence) |
| `tests/js` (`node --test "tests/js/*.test.mjs"`) | 404 of 404 pass |
| Node acceptance + contract (`tests/acceptance/*.test.mjs`, `contract/*.test.mjs`) | 166 tests: 133 pass, 0 fail, 33 skipped: 32 are the `[real]` halves of mock contract cases (their real side runs in the Python suites), 1 is TC-GA-145 (see F-2) |
| Browser, clean clone | `test_editplus_browser.py` 5 OK; `test_graph_edit_browser.py` 11; `test_graph_view_browser.py` 8; `test_graph_replay_browser.py` 9; `test_context_browser.py` 2 (needs A-272); `test_skill_run_view_browser.py` 16: all OK |
| Backend / contract, clean clone | `test_editplus_backend.py` 11 (PostgreSQL cases ran, not skipped); `test_transfer_backend.py` 8; `test_edit_backend.py` 11; `contract/test_if_104_v3_graph_api.py` 24; `..._v2_...` 33: all OK |
| Full unit suite (`discover -s tests`, clone) | 2841 tests, 5 failures, 4 skipped, 2 expected failures. The 5 are not product faults: `test_make_voice_lines…not_named_mia` fails because my clone is named `MIA` (the test needs a checkout not named MIA); 4 × `test_sandbox.PodmanTests` timed out while the suite ran beside my browser, postgres and defect runs. Both files re-run alone in the worktree: `test_make_voice_lines.py` 4 OK, `test_sandbox.py` 67 OK. Note for F-5 |
| Protected material vs. baseline | `git diff 662bbab1 HEAD` over `tests/acceptance`, `tests/helpers`, `tests/smoke`, `tests/integration`, `contracts`, `benchmarks`, `specs/mia/{test-requirements.md,stages.yaml,deferred.md,decomposition.yaml}`: only 3 files, 6 lines: `builder_edit_page.test.mjs`, `test_context_browser.py` (A-272), `graph_editplus_page.test.mjs` (A-273), all in `08f2d513`. The three installed files equal their staged copies under `specs/mia/amendments/A-272/` and `A-273/` byte for byte (`cmp`). Both notes have the owner's approval box ticked (2026-12-12), A-272's CONTEXT and BUILDER agreement boxes ticked. (A diff against the tag `plan-baseline-editplus` itself is 148 files because `goal/v4` was merged into the branch after the tag; those belong to other lines.) |
| Skips in EDITPLUS's own checks | one: TC-GA-145 (F-2); the PostgreSQL cases skip only where psycopg or podman is missing, and ran here |
| Traceability (`trace_check.py --spec-dir specs/mia --tests-dir tests`) | 594 errors, the same count as at T-01 and T-02 (handover); no error line names an EDITPLUS ID, A-270, A-272, A-273 or REQ-OPR-013. EDITPLUS's requirements show as WARN "in architecture.sysml but not in requirements.md" until their merge into the node files (plan.md, "At the merge"). 2 adopted TRs not compared with a catalog (no `--catalog` given) |
| `goal_check.py --parent-ref goal/v4` | no GL error for EDITPLUS; WARN GL4 "has not agreed to the split" (also for KOKORO, CHATPIPE, ...: a gate of the owner) |
| SysML | `bash tools/check_sysml.sh`: 4 files, 0 errors, 0 warnings; `python3 -I tools/check_sysml_model.py .`: OK |
| Refactoring commits touch no check file | `refactor_check.py --base 662bbab1`: 0 refactoring commits. (Against the tag it reports an R1 for `c10f6e35`, another line's commit that came in with the merge of `goal/v4`, not EDITPLUS) |
| Agent configuration | `agent_config_diff.py --base 662bbab1`: no configuration change |
| Static / security | no linter, type checker or SAST is configured (CLAUDE.md); not run, not verified. Manual: no `innerHTML`, `insertAdjacentHTML` or `eval` in the changed page modules; TC-GA-152 (hostile step ID shown as text) is green and its planted defect "step ID set as HTML" is caught; route 14 is a guarded write (Origin, session, owner), the name refuses `/` (IF-104 row 53) |
| Dependencies / lock files | no dependency or lock file changed (`git diff 662bbab1 HEAD --stat` shows 10 source files: `graph_api_v2.py`, `graph_app/*`, two apply scripts) |
| Deployable artifact | `deploy/Containerfile` has `COPY . MIA/`, `.dockerignore` excludes none of the changed files (inspected; image not built, Deploy's) |
| Smoke SMOKE-EDITPLUS-001, 002 | not run: they need a target and the owner's yes (TR-EDITPLUS-008, 009); Phase 6 |
| Escalated checks, amendments (P9, P11) | A-270 (baseline), A-272, A-273: approver named (the owner, 2026-12-12), committed by the owner's session separately (`08f2d513`), changes equal the staged patches. A-273's reason (TC-GA-156 could not catch "route 2 asked by a timer") reproduced by me: see defect runs |

### Planted defects (TR-EDITPLUS-011), run by me with `tools/plant_defects.py … --python <venv python>`
| File | Result |
|---|---|
| `defects/T-01.json` | 1 of 1 CAUGHT (TC-IF-104-34, TC-API-098), baseline 0 failing |
| `defects/T-02.json` | 3 of 3 CAUGHT (TC-API-101, 102, 103) |
| `defects/T-03.json` | 3 of 3 CAUGHT (TC-GA-161, 162, 164) |
| `defects/T-04.json` | **exit 2, nothing planted**: three of its five defects no longer apply (F-3). The two that do (TC-GA-141, 160) caught in the adapted run below |
| `defects/T-04.json` adapted by me (`/tmp/claude-1000/s/733985862952/scratchpad/T-04-adapted.json`, a scratch copy; the tree stayed clean) | 5 of 5 CAUGHT (TC-GA-141, 143 ×2, 144, 160) |
| `defects/T-05.json` | 2 of 2 CAUGHT (TC-GA-152, 147) |
| `defects/T-06.json` | 5 of 5 CAUGHT (TC-GA-153, 155, 156 ×2, 159); "route 2 asked by a timer" is CAUGHT now (A-273) |

## Verification matrix (by group; each requirement has at least one check, all green above)
| Group | Requirements | Method / checks | Result |
|---|---|---|---|
| AR arrangement save | REQ-GA-140 to 144 | demonstration + automated: TC-GA-140 to 144, 160 (page), TC-GA-057, 072 (changed), TC-GA-051, 201 (A-272) | met |
| AR | REQ-GA-145 | TC-GA-145 **skipped** (F-2); code reads `viewer.playing()`, which REPLAY's `drawPlayed` sets (inspected: `viewer.js:529`, `editor.js:237`, `:779`) | **not evidenced by a check** |
| CP copy form | REQ-GA-146 to 152 | TC-GA-146 to 151 (page), TC-GA-152 (browser, hostile text) | met |
| BE route 14 | REQ-API-096 to 101 | TC-API-096 to 100 (files, PostgreSQL), TC-IF-104-33, 34 (mock, files, PostgreSQL) | met |
| LS live store | REQ-API-066 (changed), 102 to 104, REQ-OPR-013 | TC-API-101 to 103, TC-API-066; REQ-OPR-013 by inspection (`deploy/setup_cfg.compose.json` `"copy": ""`) and by the implementer's note; the living MVP itself is Deploy's (SMOKE-002) | met; MVP part verified in Phase 6 |
| RO read-only | REQ-GA-153 to 157, 159, REQ-GA-017, 043 (changed) | TC-GA-153 to 159, TC-GA-075 (changed); witnesses TC-GA-021, 039 green | met |
| VF viewer fixes | REQ-GA-158, 045, 021, 027, 037 (changed) | TC-GA-160 to 164; witnesses TC-GA-017, 024, 029; TC-GA-163 browser | met, but the owner's look at REQ-GA-158 is still open (F-4) |
| HR-015 to 017 | measures | TC-GA-165, 166, 167 (browser walks), all green | met |
Counts: 49 checks planned; 47 run green, TC-GA-145 skipped, SMOKE-EDITPLUS-001, 002 are Deploy's. Believability: results match the planted-defect runs (each named check fails when its defect is planted), so no test passes without exercising the code; no `prototype-results.yaml` figure applies (no performance claim).

## Test requirements (M41)
TR-EDITPLUS-001 to 013 (product-specific, no catalog adoption except the two WARN'd items). Checked in this run: **003** (TC-GA-166 rewrites only path, step, target, name) green; **005** (move looked up at call time) green through TC-API-102 defect; **010** (TC-GA-145 written by the line that merges second, outside the implementing session) **not met**, see F-2; **011** (planted defects) met, see the table, with F-3 for T-04; **008, 009** (smoke) Deploy's. Others (001, 002, 004, 006, 007, 012, 013): the checks they govern ran as demanded (PostgreSQL cases ran, no skip; fixtures `demo.one`, `cp2.multi` as the TRs name them).

## Goal acceptance
| Item | Result |
|---|---|
| Requirements in scope verified | 36 of 37 with a green check; REQ-GA-145 by inspection only (F-2) |
| Frozen requirements unchanged vs. parent | `goal_check.py --parent-ref goal/v4`: no GL error |
| Protected checks identical to the baseline | yes, except A-270 (baseline), A-272, A-273 |
| Nothing outside the goal's parts touched | `web_app.py` was touched in T-02 by one line (log notes it, the copy branch's `log` keyword): inside the write path's wiring, accepted in the log; `e5d9c7af`, `d0831bcd` are doc notes in CHATPIPE's `goal.md`, not EDITPLUS's (handover) |
| Every stop condition logged | yes: T-03/TC-GA-160, TC-GA-166 and the TC-GA-156 defect are in `implementation-log.md`; the A-272 and A-273 proposals were escalated, not self-installed |
| Exit criterion | checked in Validate (VAL-EDITPLUS-01, 02, G-V5) |

## Specification vs. code
| Direction | Item | Finding | Destination |
|---|---|---|---|
| done, not specified | route 14 reads the source `version` after `same_graph`, before the step; an unknown or non-integer `version` is 404 `not_found` `detail: version` | IF-104 v3 (line 44, D-804 order) names no place for it; the code matches the owner's decision D-910 (1) (a) "add the row at a later joint amendment" and now sits after the kind refusals (T-07 fix, regression test first) | Phase 2: one-sentence joint amendment of IF-104 (F-1); not a code change |
| done, not specified | the `saving` flag against a double click (T-04); the stale target list rebuilt when a late answer arrives; wording for `invalid` and unknown refusal codes (T-05); undo and redo working while the store is away; a failed "Try again" worded "The store could not be asked: <reason>."; a 503 on Restore or Copy also making the page read-only (T-06) | behaviour the implementers report, harmless and consistent with the requirements' intent, but no requirement states them (handover item 3) | Phase 2 amendment adding a line each, or removal (F-6) |
| specified, not done | none found | every requirement has code and a green check except REQ-GA-145's check | – |
| code vs. SysML | `copyStepRoute`, `liveStoreWrites`, `arrangementSave`, `copyForm`, `readOnlyNotice` are `built` in `architecture.sysml` with the modules that hold them (`graph_api_v2.py`, `web_app.py`, `graph_app/editor.js`, `viewer.js`, `store-note.js`); no new module, no dependency without a flow; the model parses | consistent | – |

Human review: specification side via `review-log.md` is the owner's; code read here for route 14 (`graph_api_v2.py:381`, order checked line by line against IF-104 rows 44 to 55) and the page's save-after-Keep path (`editor.js:700-722`). No item is marked `Code review: needed` that I found.

Usability: refusal wording was checked through the page tests (refusals as text, band lines); no heuristic session with a real browser and bad inputs was run beyond the acceptance walks TC-GA-165 to 167.

## Quality evidence per characteristic (M32)
| Characteristic | Evidence | Gap |
|---|---|---|
| Functional suitability | matrix above | REQ-GA-145 check |
| Reliability | live-store-away behaviour TC-GA-153 to 159, TC-API-103, write refused with no write; move "behind" TC-API-102 | – |
| Security | Origin/session/owner guard of route 14, hostile text TC-GA-152, no HTML injection by inspection | no SAST configured: not now (project-wide) |
| Interaction capability | band lines, "Try again", copy form | the owner's look at REQ-GA-158 (F-4) |
| Performance, compatibility, maintainability, flexibility, safety | no requirement of this goal; Firefox only (D-797) | not now |

## Open deferrals (M26)
None of EDITPLUS's own. TD-91 to 94 (viewer defects) are the goal's targets: their checks TC-GA-160 to 164 are green, so the deferrals can be closed by the owner at the merge (`deferred.md` is protected, not edited here).

## Review findings
| # | Finding | Severity | Destination |
|---|---|---|---|
| F-1 | IF-104 v3 does not say where route 14 reads the source `version` (404 `not_found` `detail: version`, after `same_graph`, before the step); handover item 1 asked this | minor | Phase 2: joint amendment adding the sentence to `contracts/IF-104-graph-api.md` line 44 and a row in the refusal table; no code change |
| F-2 | TC-GA-145 is still an empty skipped stub although REPLAY is merged into this branch (`replay.js`, `playback.js`, `comparison.js` present) and the code for REQ-GA-145 exists. TR-EDITPLUS-010 says it is written by the line that merges second, outside the implementing session | **moderate**: one requirement has no automatic check | Phase 2 amendment: write TC-GA-145 outside the implementing session (protected file; I did not touch it); until then REQ-GA-145 is verified by inspection only |
| F-3 | `defects/T-04.json`: three defects (the two TC-GA-143, the TC-GA-144 one) no longer plant because T-05/T-06 changed the lines; `plant_defects.py` exits 2 and plants nothing. The handover's "all CAUGHT at the last run" is true of an earlier code state | minor (a stale file, the checks do catch the defects, shown by the adapted run) | Phase 3: update the three `old` texts (the adapted copy is in the scratchpad path above); file is not protected |
| F-4 | The owner's Firefox look at REQ-GA-158 (D-797, light and dark) is not recorded as done anywhere | open for the owner | the owner; a change he wants is an amendment to REQ-GA-158, TC-GA-162, 163. Not recorded as done here |
| F-5 | The full unit suite is sensitive to load: `test_sandbox.PodmanTests` (4) timed out while other test runs shared the machine; green alone (67 OK) | minor, not EDITPLUS's | note for the stage ladder: run it alone |
| F-6 | Behaviours in the code that no requirement states (see the table above) | minor | Phase 2 amendment lines, or remove (the owner decides) |
| F-7 | `implementation-log.md`'s top table still lists T-03 to T-07 as "open" and `goal.md`'s Implement row says "T-01 done", although the log text says all seven are built and the tests are green | cosmetic | the implementer's side to update the two lines; the Verify row of `goal.md` is not changed by me (the owner's gate) |
| F-8 | The branch does not contain the latest `goal/v4` (2 commits ahead, docs only: `specs/mia/handover-2026-12-06-g-v4-lines.md`). The plan asked for the merge "at the latest before Verify"; it is not a code difference | minor | Commit phase: merge `goal/v4` in and re-run the automated checks |
| F-9 | A-272 and A-273 notes still have `Status: **Proposed … nothing installed**` although the boxes are ticked and the files installed; I did not edit them | cosmetic | the owner may change the Status lines |
| F-10 | Who ran `apply_amendment_a272.sh --do` stays unknown; the files equal the staged copies and the owner approved them as installed, so P9 is met in substance | note | none |

Out of scope and unchanged: `test_decide_guard.py` and `test_judge_calibration.py` reds (V-9, another goal); not run here.

## Accepted deviations (candidates, for the owner)
| Deviation | Reason | Accepted by |
|---|---|---|
| REQ-GA-145 without an automatic check until TC-GA-145 is written (F-2) | the stub waits for a session outside the implementer | *(open)* |
| IF-104 sentence and the behaviours of F-6 handled by one later amendment (F-1, F-6) | decided with D-910 (1) (a) | *(open)* |

## Notes for Phase 7 (validation)
- VAL-EDITPLUS-01 and 02 at the first test run of G-V5 (02 after the gate that moves the live store to the database).
- Things only users can judge: the look of untrusted and missing steps (D-796); the wording of the band lines and of "Try again"; whether "Save arrangement" after Keep (two PUTs) is what the owner wants to see in practice.
- Smoke on the target (SMOKE-EDITPLUS-001 with the throw-away database `mia_smoke`, 002 after `cp2.multi` is placed in the living MVP's copy volume, D-908) belongs to Deploy and needs the owner's yes.
