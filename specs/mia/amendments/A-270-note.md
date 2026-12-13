# A-270: EDITPLUS's red tests and the joint amendment of IF-104 v3 (golden 11 and 12, the answer key `copy`, route 14's refusal order), the changed checks of EDIT and TRANSFER, the triggers of TD-91 to TD-94 (G-V4.EDITPLUS, 2026-11-29)

Status: **Installed** (Plan step 4, written by the agent outside any implementing session; staged under `specs/mia/amendments/A-270/`, nothing installed). The owner approves it and installs it with `tools/apply_amendment_a270.sh --do` (TR-EDITPLUS-012); the consumers agree in G-V4's Joint amendments table (row A-270). Was `A-270-draft-note.md` (Plan step 3, approved with the test spec, D-902, numbered D-812 before D-903).

- From: D-673 (golden 11 and 12 copy a step `cp2.multi` does not have), D-800 (`step.write`), D-794 (the key `copy`), D-783 (the Trigger lines), D-785 (`demo.one` for a kind the editor cannot change), D-787 and D-798 (REQ-API-066 and REQ-GA-043 changed), D-803 (the suites' `plan.b`), D-804 (route 14's order), D-805 (1500 × 900), D-807 (`demo.two`, `odd.plan2`), D-808 (planted defects of `.mjs` checks wait for REPLAY's runner), D-809 (TC-GA-166 rewrites the request).
- Joint amendment (M35): IF-104 v3 is shared; VIEW, EDIT, CONTEXT and REPLAY agree; TRANSFER agrees for REQ-API-066 and TC-API-066.

## Re-based on A-230 (2026-12-06)
Where this section and the text below differ, this section holds. Written in the scratch tree `merge/editplus-v4` (commit `2d5571ad`, `goal/v4` `358a1856` merged into `goal/v4.editplus`); nothing installed, no installer run with `--do`.

**Why.** A-270 was written before A-230 (G-V4.CONTEXT) was installed on `goal/v4`. In the merged tree the six protected or IF-104 files are byte-identical to `goal/v4`'s, so A-270's additions (first installed by `26a396be`) are missing from them. All other files of `26a396be` merged cleanly and are identical to the first staged copies: `tests/helpers/editplus_page.mjs`, `editplus_stores.py`, `editplus_server.py`, `tests/acceptance/graph_editplus_page.test.mjs`, `test_editplus_backend.py`, `test_editplus_browser.py`, `tests/acceptance/test_graph_edit_browser.py` (TC-GA-072), `test_transfer_backend.py` (TC-API-066), `tests/smoke/smoke_editplus*.py`, `specs/mia/deferred.md` (TD-91 to 94), `specs/mia/test-requirements.md`, `specs/mia/goals/G-V4.EDITPLUS/test-requirements.md`.

**What changed against the first draft.**
1. The staged set is six files, each = the file of `goal/v4` (A-230 installed) plus A-270's additions, made by a three-way merge of `26a396be^`, `26a396be` and the merged tree, with the six conflicts resolved by hand:
   - `contracts/IF-104-graph-api.md`: golden 11 and 12 copy `step.write` (A-230's text still says step `a`); golden 13 stays as A-230 has it ("replaced by golden 16 at CONTEXT's merge"); the 503 row for routes 9, 10, 11, 14 while a copy is set; the section "v3 Answers of the write routes while a copy is set (A-270, D-794)" with the key `copy` (`moved` or `behind`); `plan.b` with the one data step `var.b`; the reworded refusal-order sentence of route 14; the row `v3 (A-270)` after A-230's row `v3 (CONTEXT)`. A-230's golden 16, golden 17 and context text are untouched.
   - both mocks: only route 14's order (D-804: texts, the two graphs, `kinds_differ`, the target's guard, then `name`, `same_graph`). The mocks hold no `plan.b` (it is the suites' fixture) and no `copy` key (they never set a copy); the Python docstring and the JS header name the order. A-230's context rules and record check are untouched.
   - both v3 suites: TC-IF-104-33 (golden 11) and TC-IF-104-34 (golden 12) added before A-230's TC-IF-104-35; `plan.b` with the one step `var.b`; the real side's `copy_step`; the docstrings name the cases. A-230's TC-IF-104-30 (golden 16), 35 (golden 17) and the other cases are untouched.
   - `tests/acceptance/graph_edit_page.test.mjs`: TC-GA-057 (the arrangement save after Keep, REQ-GA-143); TC-GA-075 adds the live store that does not answer (the profile-less `demo.one` is A-230's own change and stays); the import of `answers, LIVE_AWAY` from `../helpers/editplus_page.mjs`.
2. The staged copies of the files that are installed and identical (the list above) are removed from `specs/mia/amendments/A-270/`; the stale staged `deferred.md`, `specs-mia-test-requirements.md` and `G-V4.EDITPLUS-test-requirements.md` would have reverted later changes (the owner's approvals of 2026-11-29) if installed. They stay in git history.
3. `tools/apply_amendment_a270.sh` compares the live file with the staged one (six files; the amendment library's look, `--report`, `--full`, `--do`), and `--checks` runs the checks on a scratch copy.

**Golden and TC numbers.** TC-IF-104-33 and 34 are golden 11 and 12 (A-230's note, Q-6, names them as EDITPLUS's). Golden 13 stays replaced by golden 16 under TC-IF-104-30 as on `goal/v4`; A-270's golden 13 text is dropped, not moved: its content (a kind the editor cannot change) is covered by golden 9 and REQ-API-071 and, on the page, by TC-GA-075 on `demo.one`. Golden 17 (TC-IF-104-35, record checks of route 8, HR-008) stays. No new number was needed.

**Collision check.** `python3 -I id_registry.py check TC-IF-104-31` to 36: all "free" in the register (the register never held them), TC-IF-104-31 to 35 on every branch with their `goal/v4` meaning, TC-IF-104-34 only on `goal/v4.editplus` and `merge/editplus-v4`, 36 nowhere. `git grep TC-IF-104-3[0-9] goal/v4`: 30 (golden 16), 31, 32 (golden 14, 15), 35 (golden 17) are A-230's or older; 33 and 34 appear on `goal/v4` only as EDITPLUS's (A-230's note Q-6, the handovers and CONTEXT's merge request); no check uses them. Golden numbers 11, 12 (A-270), 13 (replaced), 16, 17 (A-230): no clash in the contract or in either mock. Nothing reserved.

**Evidence (scratch copy of `HEAD` with the six staged files overlaid; venv mia312, node 22; no model).** With the overlay: the v3 contract suite 24 of 24 OK on mock, files and PostgreSQL (without: 18 of 18, TC-IF-104-33, 34 absent); `tests/test_graph_api_v2.py` 35 OK; `test_editplus_backend.py` 11 OK (REQ-API-096 to 101); `test_transfer_backend.py` 8 OK; `tests/test_web_app_live_store.py` 6 OK; `tests/js` 386 pass. Red with and without the overlay, as expected before the page is built: TC-GA-140 to 144, 146 to 151, 153 to 162, 164 (EDITPLUS's page checks), TC-GA-072 (Keep sends one PUT, not two), TC-GA-152, 163, 165, 166, 167 (browser). Red only with the overlay (the changed checks wait for the page): TC-GA-057 (0 arrangement saves after Keep) and TC-GA-075 (the status bar says `editable` where the live store does not answer, not `read-only`).

**Install (the owner, on the line that takes this tree).**
```
bash tools/apply_amendment_a270.sh             # look: 6 files DIFFER; --report readable, --full uncut
bash tools/apply_amendment_a270.sh --checks    # the checks on a scratch copy
bash tools/apply_amendment_a270.sh --do        # install
git add contracts/IF-104-graph-api.md tests/helpers/mocks/if_104_v3_graph_api.py tests/helpers/mocks/if_104_v3_graph_api.mjs \
  tests/acceptance/contract/test_if_104_v3_graph_api.py tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs \
  tests/acceptance/graph_edit_page.test.mjs
git commit -m "plan: A-270 re-based on A-230 (IF-104 v3 golden 11, 12, key copy, route 14 order)"
```
Approval of the re-based staging (a new box; the first line below is the owner's of 2026-11-29 and is not touched):
- [X] the owner

## What and why
1. **The red tests of EDITPLUS** (the approved `test-spec.md`, 49 checks; TR-EDITPLUS-001 to 013): page checks on the IF-104 v3 JS mock, Firefox checks at 1500 × 900, backend checks of route 14 and of the writes while a copy is set, golden 11 and 12 in both v3 suites, two smoke checks. Hooks they name: `specs/mia/goals/G-V4.EDITPLUS/page-interface-note.md` (Draft, for the owner with this amendment).
2. **IF-104 v3 contract text** (`contracts/IF-104-graph-api.md`): golden 11 and 12 copy `step.write` (four places), golden 11 says the answer has no `copy` key, golden 12 adds "also with an empty `name`"; the store sentence names `plan.b`'s one data step `var.b`; one sentence fixing route 14's refusal order; a section "v3 Answers of the write routes while a copy is set" (the key `copy`: `moved` or `behind`, absent without a copy); an error row "with a copy set, the live store cannot be reached: 503 `store_unreachable`, routes 9, 10, 11, 14"; a version row `v3 (A-270)`. Additive: v3 keeps its number.
3. **Both v3 mocks** (`tests/helpers/mocks/if_104_v3_graph_api.py`, `.mjs`): only `copy_step` / `_copyStep`, the order of D-804 (texts, the two graphs, `kinds_differ`, the target's `unknown_kind`/`not_editable`, then `name`, `same_graph`, the step, `name_taken`, the rules); a request that meets only one refusal gets the same answer as before.
4. **Both v3 suites**: the fixture `plan.b` as the page helper's (one step `var.b`, D-803); TC-IF-104-33 (golden 11) and TC-IF-104-34 (golden 12) added; the Python suite's real side gets `copy_step`; the docstrings name the two cases.
5. **Changed checks of other goals** (TR-EDITPLUS-012): TC-GA-057 (one arrangement save right after the save; the last assertion lists save, arrangement, restore), TC-GA-075 (`demo.one` in place of `ctx.one`, with A-230's helper text word for word so the second merge of CONTEXT and EDITPLUS meets identical lines; at the end a page whose route 2 answers `live_reachable: false` says `read-only`), TC-GA-072 (Keep sent `["PUT", "PUT"]`, the second to `.../arrangement`; a bounded wait on the request record, at most 10 s, because the arrangement save follows the save's answer), TC-API-066 (the move replaced by a recording stand-in; restore, arrangement save and copy added; the stand-in called with `cp2.multi` three times and `plan.b` once).
6. **`specs/mia/deferred.md`**: TD-91 to TD-94 Trigger "met: the Plan of G-V4.EDIT (D-600 (2)); carried by G-V4.EDITPLUS (D-608), closes at its merge (A-270, D-783)"; Target check TC-GA-160 (TD-91), TC-GA-162, 163 (TD-92), TC-GA-164 (TD-93), TC-GA-161 (TD-94).
7. **`specs/mia/test-requirements.md`** (staged flat as `A-270/specs-mia-test-requirements.md`, the deny rule also blocks the mirrored path): only the History lines of TR-EDIT-007 and TR-TRANSFER-007 name A-270; text and Status unchanged.
8. **`specs/mia/goals/G-V4.EDITPLUS/test-requirements.md`** (staged flat as `A-270/G-V4.EDITPLUS-test-requirements.md`): TR-EDITPLUS-002 and 003 name the route 4 answer of `sample.plain` without trust fields (D-904), TR-EDITPLUS-004 expects route 9's record-check refusal `422 refused`, `schema_break` in TC-API-100's setup (D-905); the three back to Draft with a History line, for the owner.

Not changed: IF-104 v1, v2; goldens 1 to 10 and 13 to 16; every other check of VIEW, EDIT, TRANSFER, REPLAY; VIEW's and EDIT's page helpers; `edit_fixtures.py` (its `plan.b` has no `step.write` either); IF-302.

## Every path the script writes (`--do`)
New: `tests/helpers/editplus_page.mjs`, `tests/helpers/editplus_stores.py`, `tests/helpers/editplus_server.py`, `tests/acceptance/graph_editplus_page.test.mjs`, `tests/acceptance/test_editplus_backend.py`, `tests/acceptance/test_editplus_browser.py`, `tests/smoke/smoke_editplus.py`, `tests/smoke/smoke_editplus_mvp.py`.
Changed: `contracts/IF-104-graph-api.md`, `tests/helpers/mocks/if_104_v3_graph_api.py`, `tests/helpers/mocks/if_104_v3_graph_api.mjs`, `tests/acceptance/contract/test_if_104_v3_graph_api.py`, `tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs`, `tests/acceptance/graph_edit_page.test.mjs`, `tests/acceptance/test_graph_edit_browser.py`, `tests/acceptance/test_transfer_backend.py`, `specs/mia/deferred.md`, `specs/mia/test-requirements.md` (from `specs/mia/amendments/A-270/specs-mia-test-requirements.md`), `specs/mia/goals/G-V4.EDITPLUS/test-requirements.md` (from `specs/mia/amendments/A-270/G-V4.EDITPLUS-test-requirements.md`).
Each other file comes from `specs/mia/amendments/A-270/<same path>`. `bash tools/apply_amendment_a270.sh` shows the diffs (`--readable`, `--full`); `--report` runs the checks on a scratch copy.

## Checks written
| File | Checks |
|---|---|
| `tests/acceptance/graph_editplus_page.test.mjs` | TC-GA-140 to 144, 145 (skipped: "needs G-V4.REPLAY's replay part (D-693)", TR-EDITPLUS-010), 146 to 151, 153 to 162, 164 |
| `tests/acceptance/test_editplus_browser.py` | TC-GA-152, 163, 165, 166, 167 |
| `tests/acceptance/test_editplus_backend.py` | TC-API-096 (files, PostgreSQL), 097, 098, 099, 100, 101 (files, PostgreSQL), 102, 103 (PostgreSQL closed port, files folder missing) |
| both v3 suites | TC-IF-104-33, 34 (mock, files, PostgreSQL; JS: mock, real skipped) |
| `tests/smoke/smoke_editplus.py`, `smoke_editplus_mvp.py` | SMOKE-EDITPLUS-001, 002 |
| changed | TC-GA-057, 075 (`graph_edit_page.test.mjs`), TC-GA-072 (`test_graph_edit_browser.py`), TC-API-066 (`test_transfer_backend.py`) |

## The red state (evidence, scratch copy of `f273ad56` with the drafts installed; node 22.22.0, venv mia312, Firefox 157.0 headless; 2026-11-29)
- Page checks: 21 red, each by assertion naming its first missing hook or behaviour (`#arrangement-save not found`, `[data-copy-form] select[data-copy-target] not found`, `#store-try-again not found`; TC-GA-143 without the arrangement request, TC-GA-155 `editing` instead of `read-only`, TC-GA-158 no band line, TC-GA-160 "the page threw instead of naming the failure", TC-GA-161 `cp2.multi`'s steps drawn after `plan.b` was chosen, TC-GA-162 `borderDashes [4, 3]`, width 1, TC-GA-164 "a field is missing": the five trust fields hidden for a step whose `steps` entry has no trust, after D-904); TC-GA-145 skipped with its reason. (Before D-904 TC-GA-164 passed on the mock's answer.)
- EDIT's page checks: TC-GA-057 red (0 arrangement saves), TC-GA-075 red only at its new last part (`editable`, not `read-only`); the other 11 green.
- Browser: TC-GA-152 red (route 14: Flask's 404), 163 (`window.graphViewTest.border` missing), 165 (`#arrangement-save` missing), 166 (the copy form missing), 167 (after Keep the copy still shows version 6: no move); TC-GA-072 red only at Keep's requests (`['PUT'] != ['PUT', 'PUT']`).
- Backend: TC-API-096 to 099 red on the missing route 14 (files and PostgreSQL), TC-API-101 (both) and 102 red on the missing `copy` key, TC-API-103 red (files: the writes answer 404 `not_found` from the empty "live store"; PostgreSQL: route 14 missing, 9 to 11 already 503); TC-API-100 red on the missing route 14 (its setup, route 9's `422 refused` `schema_break`, holds after D-905; before it the setup failed on `rules_broken`); TC-API-066 red on the missing route 14 (save, restore, arrangement in the live store already pass).
- v3 suites: TC-IF-104-33 and 34 green on both mocks, red on files and PostgreSQL ("no route POST .../copy-step"); TC-IF-104-34 fails on today's mocks (`invalid name` before `kinds_differ`, D-804's defect), so the mock change is caught.
- Smoke: both "cannot run" (exit 2) without a target; the database name check refuses any name but `mia_smoke`.
- No import or collection error anywhere.

## Stays green (same scratch copy)
Node suite without EDITPLUS's file and the two changed checks: 347 passed, 31 skipped (the `[real]` cases), 0 other failures; VIEW's browser checks (8) OK; EDIT's browser checks OK except TC-GA-072; EDIT's backend checks (11) OK; VIEW's backend checks (9) OK; IF-104 v1 (10) and v2 (33) suites OK; the v3 suite OK except TC-IF-104-33/34 on the real side (the 15 existing cases green on files and PostgreSQL with the new `plan.b`); TRANSFER's backend checks OK except TC-API-066. CONTEXT and REPLAY are not merged into `goal/v4`, so their checks are not in this branch.

## Expected values reachable (scratch-only stand-ins, never committed)
A stand-in "Save arrangement" with a status band in `editor.js`, `saveArrangement` in `api.js`, a ticket guard in `viewer.js` `openGraph` and the border rule of REQ-GA-158 in `drawing.js` make TC-GA-140, 141, 142, 144, 161 and 162 pass, and five fields for a `steps` entry without trust in `panel.js` make TC-GA-164 pass, with no other node check turning red; the mocks make TC-IF-104-33 and 34 pass.

## One value recalculated by hand (TC-GA-141)
VIEW's recording drawing places a step that has no saved or dropped place at x = 100 × its index, y = 0 (`recordingDrawing` in `tests/helpers/graph_view_page.mjs`); cp2.multi version 4 has no arrangement, its steps in stored order are `var.in` (0), `step.write` (1), `var.out` (2). After the drag of `var.in` to (120, −40) the drawn places are `var.in` (120, −40), `step.write` (100, 0), `var.out` (200, 0), so the one route 11 request must carry exactly `{"var.in": {"x": 120, "y": -40}, "step.write": {"x": 100, "y": 0}, "var.out": {"x": 200, "y": 0}}` (±1 px for the two read from the drawing). The stand-in run sent exactly that.

## Planted defects (TR-EDITPLUS-011, D-808)
Not run here. The page checks TC-GA-141, 143, 144, 147, 153, 155, 156, 159, 160, 161, 162, 164 are `.mjs`: their planted-defect runs wait for REPLAY's merge into `goal/v4`, which brings the Node runner of `tools/plant_defects.py` and its baseline; EDITPLUS adds no runner. The Python checks (TC-GA-152, TC-IF-104-34, TC-API-098, 101, 102, 103) run with the tool as it is, in the task that builds the behaviour. Shown here already: TC-IF-104-34 catches "the name checked before the kinds" on both mocks.

## Questions for the owner: answered 2026-11-29, all as recommended (D-904 Q-1; D-905 Q-2, Q-3; D-906 Q-4 to Q-6; D-907 Q-7, Q-8); applied: the answer helper and TC-GA-164, TC-API-100's setup, the staged TR-EDITPLUS-002 to 004, REQ-GA-142 (proposed change, in force until approved), the page-interface note's History, `test-spec.md`'s path. Next free decision D-908
1. **TC-GA-164 is green today.** The mock and the real backend give every transform step its trust fields (`it is not in the toolbox` without an entry), so `step.plain` shows all five already; TD-93's case is a `steps` entry *without* trust fields (as for a step added in an editing session). Recommended: the check answers `sample.plain`'s route 4 through EDITPLUS's answer helper with `steps["step.plain"] = {"kind": "transform"}` and expects the five fields (trust `untrusted` with its reason, `none` where missing); TR-EDITPLUS-002/003 name that answer. Other: keep it as it is (a guard, not a red check).
2. **TC-API-100's setup does not hold.** Route 9 refuses `plan.b` with `step.bad` (`toolbox_id: 5`) as `422 refused` (`rule: schema_break`, `detail: toolbox_id`: the record check), not `422 rules_broken` as TR-EDITPLUS-004 says. Recommended: TR-EDITPLUS-004 expects route 9's record-check refusal (REQ-API-100 covers "or the record check refuses it"); the check is otherwise as staged. Other: `step.bad` becomes `{"type": "loop"}`, which route 9 answers `rules_broken` (`step_kind`).
3. **TC-GA-158 and the arrangement save after Keep.** After a Keep answered `copy: "behind"` the page also sends the arrangement (REQ-GA-143), whose answer REQ-GA-142 would announce in the same one-line band. Recommended: REQ-GA-142's line only for the button; the check expects exactly the Keep's line (as staged). Other: the band shows the Keep's line and then the arrangement line.
4. **A files live store that is missing (TC-API-103, TC-GA-167).** In the real start the files live store is the data folder that also holds the accounts, so renaming it away logs everyone out. Recommended: as staged, these cases run the same blueprint through `create_app(copy, …, live=…)` with an accounts store of their own; the PostgreSQL case of TC-API-103 keeps the real start.
5. **TC-GA-167 and TC-API-102 start from a synced copy.** With AC-006's lag the page shows the copy's version 4 and Keep sends `expected_version: 4` against the live store's 6: a 409 conflict; TC-API-102's lag would count cp2.multi before the save. Recommended: as staged, AC-006 with the copy synced first. Other: keep the lag and expect the conflict.
6. **The checksum of SMOKE-EDITPLUS-002.** `deploy/deploy-current.sh` computes none (TR-EDITPLUS-009 says "as it computes it"). Recommended: as staged, the smoke check computes its own (sha256 over every file of the release's volume, mounted read-only); TR-EDITPLUS-009's wording follows at the merge.
7. **The page-interface note** (`specs/mia/goals/G-V4.EDITPLUS/page-interface-note.md`, Draft): approve the hook names and "no new module" (the controls in `editor.js` and `viewer.js`).
8. **The order with CONTEXT.** CONTEXT's A-230 (installed on `goal/v4.context`) changes the same lines of `graph_edit_page.test.mjs` (TC-GA-065, 075), both v3 mocks, both v3 suites and the contract; whichever merges second into `goal/v4` resolves (D-785). TC-GA-075 here uses A-230's helper text word for word.

## Agreement (for G-V4's Joint amendments table)
| Consumer                 | What it agrees to                                                                          | Box                        |
|--------------------------|--------------------------------------------------------------------------------------------|----------------------------|
| G-V4.VIEW                | golden 11, 12 text; the key `copy` is additive; route 14's order                             | [x] Mal'Dun Finsterschreck |
| G-V4.EDIT                | the mocks' order; the suites' `plan.b`; TC-GA-057, 072, 075 changed                          | [x] Mal'Dun Finsterschreck |
| G-V4.CONTEXT             | the suites' fixture `plan.b`; TC-IF-104-35 beside 33 and 34; TC-GA-075 with A-230's `demo.one` | [x] Mal'Dun Finsterschreck |
| G-V4.REPLAY              | the suites' fixture `plan.b` (its golden store builds on it, D-710)                          | [x] Mal'Dun Finsterschreck |
| G-V4.GRAPHSTORE.TRANSFER | REQ-API-066 changed; TC-API-066 changed                                                    | [x] Mal'Dun Finsterschreck  |

The row of G-V4's `goal.md` (Joint amendments) is prepared: A-270, proposed, boxes empty.

## Install (the owner, on `goal/v4.editplus`)
```
bash tools/apply_amendment_a270.sh             # look
bash tools/apply_amendment_a270.sh --report    # the checks on a scratch copy
bash tools/apply_amendment_a270.sh --do        # install, then run the checks
git add contracts/IF-104-graph-api.md tests/helpers/mocks/if_104_v3_graph_api.py tests/helpers/mocks/if_104_v3_graph_api.mjs \
  tests/acceptance/contract/test_if_104_v3_graph_api.py tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs \
  tests/acceptance/graph_edit_page.test.mjs tests/acceptance/test_graph_edit_browser.py tests/acceptance/test_transfer_backend.py \
  tests/helpers/editplus_page.mjs tests/helpers/editplus_stores.py tests/helpers/editplus_server.py \
  tests/acceptance/graph_editplus_page.test.mjs tests/acceptance/test_editplus_backend.py tests/acceptance/test_editplus_browser.py \
  tests/smoke/smoke_editplus.py tests/smoke/smoke_editplus_mvp.py specs/mia/deferred.md specs/mia/test-requirements.md \
  specs/mia/goals/G-V4.EDITPLUS/test-requirements.md
git commit -m "plan: A-270 installed (red tests of EDITPLUS, joint amendment of IF-104 v3)"
git tag plan-baseline-editplus
```

## Approval
- [X] A-270 approved by the owner (maldun, 2026-11-29); TR-EDITPLUS-002 to 004 and REQ-GA-142 approved again
