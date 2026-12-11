# Handover: G-V4.EDITPLUS, Implement done (T-01 to T-07), ready for Verify

For a fresh Verify session (Sonnet, never the implementing chat; load `dev-workflow`, `verify-phase`). Read `/home/maldun/prog/Python/MIA/CLAUDE.md`, this file, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/specs/mia/goals/G-V4.EDITPLUS/plan.md`, `requirements.md`, `test-spec.md` and `implementation-log.md` in the same folder.

Ways of working (memory): decisions as a questionnaire (AskUserQuestion), recommended option first; full absolute paths in every report; the owner signs, ticks, approves and pushes (`git push -4`), never the agent; never edit a `Status:` line or a sign-off box; new IDs only through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve|check|add`; name the paths in every `git add`; test python `/home/maldun/prog/Python/venvs/mia312/bin/python`.

## Tree state
| Item | Value |
|---|---|
| Worktree | `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus` |
| Branch / head | `goal/v4.editplus` at `d53ee500` (not pushed) |
| Implement commits | T-03 `6d91a18a`, T-04 `091e0666`, T-05 `2fdaf479`, T-06 `9133549c`, T-07 `ffe979c2` (architecture status, log) and `d53ee500` (route 14 fix); T-01, T-02 earlier (see the log) |
| Base | `662bbab1` "installed A-270" (merge of `goal/v4` `7297ed1c` done before) |
| Uncommitted in the tree (owner's) | A-272 and A-273: modified `tests/acceptance/builder_edit_page.test.mjs`, `tests/acceptance/test_context_browser.py`, `tests/acceptance/graph_editplus_page.test.mjs`; untracked `specs/mia/amendments/A-272-note.md`, `A-272/`, `A-273-note.md`, `A-273/`, `tools/apply_amendment_a272.sh`, `tools/apply_amendment_a273.sh` |

**Before Verify starts:** check `git status`. Verify must run on a tree where the owner has ticked, committed and installed A-272 and A-273 (the notes' approval boxes). If they are still open, the three protected checks below are red or unamended, and that is not a product fault.

## Amendments of this Implement (both Proposed until the owner ticks)
| ID | What | Why |
|---|---|---|
| A-272 | TC-GA-051 AC 1 (CONTEXT, `test_context_browser.py`) and TC-GA-201 (BUILDER, `builder_edit_page.test.mjs`) expect the version save, then the arrangement save after Keep | REQ-GA-143 (T-04) adds one route 11 request after a successful Keep; the two checks listed every write after Keep as exactly one PUT. Requirements REQ-GA-055 and REQ-GA-201 are not contradicted, only the tests over-specified. Joint amendment (M35): CONTEXT and BUILDER agree (boxes in the note). |
| A-273 | TC-GA-156 (`graph_editplus_page.test.mjs`): fake clock before the page opens | the check could not catch "route 2 asked by a timer" (TR-EDITPLUS-011 defect), found by the T-06 defect run |

Note for Verify: who ran `apply_amendment_a272.sh --do` is not known (the files were already modified when the T-06 implementer looked; the note's boxes were empty). Check that both installed files equal their staged copies under `specs/mia/amendments/A-272/` and `A-273/`, and that the owner approved.

## What Implement built (details in `implementation-log.md`)
| Task | Content |
|---|---|
| T-01 | route 14 `copy-step` (`graph_api_v2.py`) |
| T-02 | writes to the live store, the move into the copy, key `copy`, 503 `store_unreachable` |
| T-03 | viewer fixes TD-91 to 94: status band, only the graph chosen last drawn, untrusted/missing borders, trust fields; `graphViewTest.border` |
| T-04 | `#arrangement-save`, save after Keep (before the re-read), band line; REQ-GA-145 via `viewer.playing()` / `onPlayed` (no `replay.js` change) |
| T-05 | copy form in `editor.js`, `api.copyStep`, refusals as text |
| T-06 | read-only while the live store is away, "Try again" (no timer), edit state, `copy: "behind"` line; `store-note.js` |
| T-07 | architecture status; no packaging change (`COPY . MIA/`); finding: route 14 read the source `version` before the kind checks (404 instead of 422 `not_editable`), found by TC-GA-166; fixed in `copy_step` test first |

## Things Verify should look at closely
1. **Route 14 order after the T-07 fix.** Kind refusals now come from the stored current entries, before the source is read at `version`; a missing `version` answers 404 now only after name and `same_graph` checks. IF-104 v3 fixes no place for it. Confirm against `contracts/IF-104-graph-api.md` (line ~44, D-804) and decide whether the contract needs a sentence (an amendment, not a code change).
2. **TD-91 to 94 / TC-GA-160 to 164:** TC-GA-160's second half needs the T-04 button; it closes in T-04 (owner confirmed).
3. **Behaviour no requirement covers** (all from the implementers' reports; each needs a requirement, an amendment or removal): the `saving` flag against a double click (T-04); in T-05 the stale target list (read when another graph opens, rebuilt with reset choices when a late answer arrives) and refusal wording for `invalid` and unknown codes; in T-06 undo/redo still work inside a session while the store is away, a failed "Try again" is named "The store could not be asked: <reason>.", a 503 on Restore or Copy also makes the page read-only.
4. **The owner's Firefox look at REQ-GA-158 (D-797)** is still open (light and dark). Script: `/tmp/claude-1000/s/435539976885/scratchpad/editplus_t03_look.py` (may be gone). A change he wants is an amendment to REQ-GA-158, TC-GA-162 and 163. Do not record it as done.
5. **Cross-goal sweep.** Lesson of this goal (plan-phase skill updated 2026-12-11, Step 4 "Cross-goal check"): run every goal's page and browser suite, not only EDITPLUS's. Do it in the clean environment.
6. **Defect runs:** `defects/T-01.json` to `T-06.json`, `python3 tools/plant_defects.py <file> --python <venv python>`; T-01 to T-06 all CAUGHT at the last run (T-06 only after A-273). Note on T-03: its defect "a failure leaving the band empty" lives in `T-04.json`. T-07 has no defect file (none required).
7. **TC-GA-145** stays skipped (TR-EDITPLUS-010: written by whichever line merges second); REPLAY is merged, so check whether the test can run now and say so in the report.

## Results at the last implementer and main-session runs (feedback only, not verification)
Page: `graph_editplus_page.test.mjs` 22 pass, 1 skipped (TC-GA-145); `graph_edit_page.test.mjs` 13 pass; all other node acceptance and contract files green. `tests/js` 404 of 404. Browser: `test_editplus_browser.py` 5 of 5, edit 11, view 8, replay 9, context 2, skill run view 16 (context and builder green only with A-272 installed). Backend: editplus 11, transfer 8, view 9, edit 11, `test_graph_api_v2.py` 36, v3 contract 24. Smoke: SMOKE-EDITPLUS-001 and 002 show "cannot run" (exit 2) without a target; they belong to Deploy and need the owner's yes. Known reds outside scope (V-9): `tests/acceptance/test_decide_guard.py`, `tests/acceptance/test_judge_calibration.py`. Full unit suite (`discover -s tests`, 2026-12-11 after T-07, tree with the uncommitted A-272/A-273 files): 2841 tests, OK, 4 skipped, 2 expected failures, no failure or error (T-02: 2720, 1 failure caused by files changing during the run). `trace_check.py --spec-dir specs/mia --tests-dir tests`: 594 errors, 1148 warnings; the error count equals T-01 and T-02, and no error line names an EDITPLUS ID or A-270, A-272, A-273 (22 `TC-GA` error lines belong to other goals, not checked whether they predate T-01). Logs: `/tmp/claude-1000/s/435539976885/scratchpad/unit.log` and `trace.log` (may be gone).

## Owner-only items
`git push -4` of `goal/v4.editplus`; ticking and installing A-272 and A-273 and committing them; all gates (Approved, Verified, Validated); the Firefox look; Deploy smoke (throw-away DB `mia_smoke`; `cp2.multi` into the living MVP's copy volume first, D-908).

## Other lines (context)
KOKORO: Explore starts in its own Opus session and worktree `explore/kokoro` (owner 2026-12-11: whole-system review, OC-1 stays "behaves the same", small code impact). GRAPHAPI.CODE: Plan step 1. CHATPIPE: another session; do not touch its goal folders.

## Start prompt (new session, Sonnet)
```
Verify G-V4.EDITPLUS in a fresh session. Load dev-workflow and verify-phase. Read /home/maldun/prog/Python/MIA/CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/specs/mia/goals/G-V4.EDITPLUS/handover-2026-12-11-editplus-verify.md,
then plan.md, requirements.md, test-spec.md and implementation-log.md of that folder.
Worktree: /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus (branch goal/v4.editplus, head d53ee500 or later). Check git status first: A-272 and A-273 must be installed and committed by the owner.
Re-run all checks in a clean environment (all goals' page and browser suites), confirm protected files unchanged except by approved amendments, build the verification matrix, check the code against the SysML model and the specification in both directions, run the T-01 to T-06 defect runs, and draft the verification report. Do not push, never edit Status lines or sign-off boxes.
```
