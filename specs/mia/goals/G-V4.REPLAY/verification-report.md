# Verification report: G-V4.REPLAY (Phase 4)

- Branch `goal/v4.replay`, head `9b575c71` (merge of `goal/v4` at `b6a28905` is `c9919d06`), baseline tag `plan-baseline-replay`
- Worktree: `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`
- Reviewer: AI reviewer, Claude Sonnet 5.5, 2026-12-06, fresh session (did not implement or merge). Nothing fixed, nothing committed, no push, no model run.
- Inputs: `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay/specs/mia/handover-2026-12-06-g-v4-replay-verify.md` and `handover-2026-12-02-g-v4-replay-verify.md` (same folder; the 12-06 file wins)

## Verdict proposal
**Verified with accepted deviations**, subject to the owner's decision on F-1 to F-3 (all low or medium, none breaks a REPLAY outcome criterion; each is a gap on a combination or a corner the plan's tests do not cover) and F-4 (stale planted-defect evidence). No blocker found. The verdict boxes are the owner's.

## Automated results (all run by me on `9b575c71`, test venv `/home/maldun/prog/Python/venvs/mia312/bin/python`)
| Check | Result |
|---|---|
| Full Python unit suite `-m unittest discover -s tests` (foreground-equivalent, one process) | 2835 run, OK, skipped 4, expected failures 2 |
| Acceptance loop over every `tests/acceptance/test_*.py` and `tests/acceptance/contract/test_*.py`, one process per file | 115 files: 113 exit 0, 2 exit 1 |
| REPLAY's own files in that loop | `test_graph_replay_browser` 9 OK, `test_replay_contract` 4 OK, `test_replay_move` 1 OK; VIEW/EDIT browser files: `test_graph_view_browser` 8 OK (TC-GA-037 green), `test_graph_edit_browser` 11 OK, `test_graph_view_files` 2 OK |
| Known reds, pre-existing, outside REPLAY (V-9) | `tests/acceptance/test_decide_guard.py` and `tests/acceptance/test_judge_calibration.py` do not start as scripts (`FUNCTIONS = {**checks.OFFLINE_FUNCTIONS ...` import error, module shadowing). Not REPLAY findings. |
| JS: `node --test "tests/js/*.test.mjs" tests/acceptance/*.test.mjs tests/acceptance/contract/*.test.mjs` | 513 run, 483 pass, 0 fail, 30 skipped (all "real side" cases of IF-104, IF-111: they run elsewhere; none belongs to REPLAY) |
| `bash tools/check_sysml.sh` (all models) | 4 files, 0 errors, 0 warnings |
| `python3 -I tools/check_sysml_model.py .` | OK (note: `part operation.freeCheck carries no requirement`, not REPLAY) |
| `trace_check.py --spec-dir specs/mia --tests-dir tests` | 588 error lines (the known kind on a goal branch: requirement files of other goals); none names REQ-GA-091 to 134 or TC-GA-08x to 11x |
| Matrix by script | 44 requirements REQ-GA-091 to 134, each with a `Verified by` TC; 32 TCs of `test-spec.md` all occur in tests; no gap |
| PostgreSQL / TC-GA-108 | Part of the acceptance loop above (no failures); not run separately |
| Static tools (ruff, mypy, bandit, gitleaks, ...) | **Not run**: `tool_env.sh` needs a temporary venv and gitleaks; I did not create a venv and did not fake it. Not verified. |
| Real model runs | none (REPLAY has no model step) |

## Protected material (check 2)
- `git diff --stat goal/v4 HEAD -- tests/acceptance tests/helpers tests/smoke eval benchmarks`: only REPLAY's own new files (13 files, additions only: `graph_replay_page.test.mjs`, `test_graph_replay_browser.py`, `test_replay_contract.py`, `test_replay_move.py`, `replay_*` helpers, `smoke_replay.py`). The diff against `plan-baseline-replay` alone is huge only because of the two merges of `goal/v4` (other goals' material), so I compared against the merged `goal/v4`.
- `git log plan-baseline-replay..HEAD --no-merges` on REPLAY's protected files: only `251598a5` (A-250 installed) and `59a2808d` (A-252 installed). Approvers: A-250 by D-718, A-252 by D-848, both the owner (maldun), in `specs/mia/review-log.md`. No self-approved amendment. No `skip`/`xfail` added in REPLAY's files.
- All 44 REQ-GA-091 to 134 carry `Status: Approved` (REQ-GA-102 included, A-252). None is Verified yet: the owner's word.
- Note: D-848 names REQ-GA-102, 118, 125, 126 for A-252; the 12-06 handover says 102, 124, 126. The installed text of REQ-GA-118, 124, 125 is consistent with End staying in the playback (checked in `requirements.md` and `test-spec.md`). A wording difference only.

## Close look at the merge points (viewer.js, drawing.js)
Code read against `git diff goal/v4 HEAD -- graph_app/`.

| Merge point | Result |
|---|---|
| `selected` vs redraw order in `selectStep` / `drawPlayedGraph` / `showSelected` | `selectStep` calls `showStep`, then `selected = {step}`, so `showSelected` after a redraw reads the right value; `draw()` and `drawWorkingCopy()` reset `selected` (a new version is a new look). Correct. |
| `selectSteps` (BUILDER, several steps) vs REPLAY's `selected` | **Gap, F-1.** `selectSteps` with two or more steps never sets or clears `selected`. |
| `records` / `confirmedLine` during a playback | `confirmedLine` is called only from `selectStep`; the line is not re-added when a playback redraws via `showSelected` -> `showStep` (F-3, low). `records` (viewer cache, route 7) is reset on open; the stale-await guard (`h3` text check) holds. |
| Combined dashed line in `visNode` | Rules: `dashed = missing or untrusted or removed`; proposed (BUILDER) stays dashed; border colour is the mark colour when `n.change` is set, otherwise danger / border; `categoryColour` returns early for a marked step (a marked step loses its category colour by design). A step that is both proposed and changed, removed or missing keeps one dashed line in the mark colour: union as the merge note says, no crash. **Gap, F-2:** the custom hexagon renderer ignores `n.change`. |
| `showSourceParts` in the redraw during a playback | Called from `showStep`, the connection branch of `showSelected` and `selectConnection`: the source passage survives a redraw. No defect found by reading; no test covers "playback + source passage" (not tested by me beyond reading). |

## Findings
Each reproduction is a failing test to write first (a scratch run is in `/tmp/claude-1000/s/342458017086/scratchpad/repro.test.mjs`, built from the head of `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay/tests/js/graph-replay-play.test.mjs`; I did not add it to the repo).

- **F-1 (Medium, implementation, Phase 3): a multi-selection is not kept as a selection during a playback.** Reproduction (ran, confirmed): start a playback 1 to 2; `selectStep('a')`, then `selectSteps(['a','b'])` (left column shows "2 steps"), press Forward: the left column shows `step a`, the stale earlier single selection (`selectSteps` never updates `selected`). With no earlier single selection the next playback step shows "Nothing selected" instead of the several-steps text. REQ-GA-120 speaks of "the selected step", so it is a gap in the combination REPLAY x BUILDER (REQ-GA-201), not a plan error. Fix idea (not done): `selectSteps` sets `selected` to `{}` or keeps a `steps` list; `showSelected` handles it. Test first: the scratch test above.
- **F-2 (Low to Medium, implementation, Phase 3): changed, added or removed loop-controlling steps (hexagon) show no mark colour.** `hexagon(t, dashed)` in `graph_app/drawing.js` draws its own border from `t.border` / `t.danger` / `t.accent` and ignores `n.change`; only the label word ("... . removed") shows. REQ-GA-100 and 116 want a mark in its own colour plus the word, "not on colour alone"; the word is there, the colour is not, for workflow graphs with a loop step. No test covers a hexagon with a mark (TC-GA-095 and `graph-drawing-marks.test.mjs` use plain shapes). Not run in a browser; found by reading and the renderer code path. Test first: `visDrawing` with a step `{shape:'hexagon', change:'added'}` and a fake canvas context: `strokeStyle` must be the `--ok` token.
- **F-3 (Low, implementation or plan): the "confirmed by" line (REQ-GA-206) is shown on a click but dropped when the playback redraws the selection.** `showStep` (used by `showSelected`) does not call `confirmedLine`; `selectStep` does. Two different looks for one selected step inside a playback. No requirement states which is right (REQ-GA-120 vs REQ-GA-206): the owner decides whether REQ-GA-120 should include it; if yes, an amendment plus a test.
- **F-4 (Medium for the evidence, plan/implementation): four planted defects of TR-REPLAY-013 are stale and plant nothing.** `python tools/plant_defects.py .../defects/T-02.json` and `T-05.json` print "nothing planted ... old text found 0 times in graph_app/replay.js" for: "the playback starting at the version shown, not at From", "a header change not named in the line", "End leaving the played picture drawn" (T-02), and "a save sent on End" (T-05). After the End fix (`91d212af`) and the later refactor the old text is gone, so the ability-to-fail evidence for TC-GA-081, 083, 084 (and 103 for the End-save defect) is not current. The other five defect files (T-01, T-03, T-04, T-06, T-07) were re-run and each listed defect is caught by named tests. Judgement of the implementer's choice in T-06: its third defect sits in `comparison.js`, caught by TC-GA-105 and `test_replay_contract.py`; acceptable. Next step: update the four `old` strings to the current code (not by me), re-run, and show each caught.
- **F-5 (Medium, implementation, Phase 3): a Start or Compare that is waiting for its reads can finish after an editing session began.** `replay.js` `contentsOf` checks only `asked` (the shown version), not `editing()`, so the playback is drawn over the working copy (REQ-GA-127 "no playback while editing"). Reproduction (ran, confirmed): click `#replay-start` with `api.readGraph` held back, call `viewer.showEditState('editing')`, release the reads: `replay.state().mode` is `playback`. The window is the read latency, so it is narrow in use. Test first: the second scratch test in `repro.test.mjs`.
- **F-6 (Low, for the owner): FB-017 may not be fully closed.** The owner's note on `acceptance-walks.md` says several changes "like description" make "every change its own version". D-848 closed it after a headless run with steps only (add, add, remove, one Keep, one version). A description-only save is by design its own `change_header` version (TC-IF-104-30, 32); I did not test a description change together with step changes in one Keep. Ask the owner what they saw.
- **F-7 (Info): the record's text is safe.** No `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `eval` or `new Function` in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay/graph_app/*.js`; the page's replay part sends only `GET` of routes 4, 5, 6, 7 (TC-GA-103, `api.changes` is a GET). The planted defect "a reason set as HTML" is caught by TC-GA-079.

## Specification both ways (check 6, by reading the diff, not line by line)
- Specified, not done: none found.
- Done, not specified (already in the implementer's list, the owner answered D-844 to D-847): dragged places ignored while a playback draws (`moved`), first-free-slot place for an added step, comparison laid out afresh, `End` and editing-start behaviour (D-846). No new undocumented behaviour found apart from F-3.
- Route 5 is not called by the replay part (REQ-GA-112 names it): versions come from route 7's records; nothing can fail on it. Accepted as built.
- No change outside the task bounds: `git diff --stat goal/v4 HEAD -- . ':!specs' ':!tests'` shows only `graph_app/*` and `tools/apply_amendment_a250.sh`, `tools/apply_amendment_a252.sh`, `tools/plant_defects.py` (the last is covered by `tests/test_plant_defects.py`, in the unit run).

## Test requirements, SMOKE, quality, deferrals
- TR-REPLAY-013 (ability to fail): see F-4. Reference hardware, repeats: no statistical check in REPLAY.
- SMOKE-REPLAY-001: not re-run (a throw-away server, GET only, median 0.69 s by the implementer); the real number is Deploy's on the live store.
- Open deferrals: none for REPLAY (no TD number taken). A Stop control for leaving a playback is noted for a later goal (D-848), no TD number yet.
- Quality characteristics (`quality_check.py`): not run by me.
- Static and security tooling: not run (see table). Untrusted text: F-7.

## Owner's open items
1. **Acceptance walks** (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay/specs/mia/goals/G-V4.REPLAY/acceptance-walks.md`): you asked me to record them as open. The sheet in the worktree already shows the three verdict lines ticked `[X]` (committed with `1b39a4db`, 2026-12-01) with the owner's notes, and the walks predate the End fix (A-252). I did not touch it and did not rely on it. I record: **walks open for this Verify**; the owner decides whether the ticks stand after the End change.
2. Status lines: all 44 requirements `Approved`; setting `Verified` is after this report and the owner's word.
3. Push (`git push -4`): the owner's.
4. `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay/specs/mia/brief-replay-t06.md` is untracked and stale (T-06, T-07 done); the owner can delete it. Left out of every commit.
5. The goal record `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay/specs/mia/goals/G-V4.REPLAY/goal.md`: the Implement and Verify rows lag behind (Implement still "in progress", T-01 to T-07 done). I did not edit it.

## Notes for Phase 7
- How the playback feels with a long span (list length of 6rem, scroll).
- Whether a Stop control is wanted sooner (D-848 note).
- Whether the multi-selection in a playback is something users do (F-1).

## Sign-off (owner's, left empty)
- [ ] Verdict: verified
- [X] Verdict: verified with accepted deviations (list: F-2's mark-over-accent colour, N-1 and N-2 (closed by A-254 and its correction)
- [ ] Verdict: not verified, back to Phase 3 / 2 (findings: ...)
- [X] Acceptance walks confirmed after the End change
- [X] Reviewer's report read

## Re-Verify 2026-12-06
Reviewer: AI reviewer (Sonnet 5.5), fresh session, read-only apart from this section. Commits reviewed: 37341c22, ee83ccda, fb4e85dd, 6fdff95c, 0dd081b4 (A-253 is committed in 0dd081b4 and the tree is clean apart from the untracked files named above).

### Per finding
- **F-1 closed.** `replay_multiselect.test.mjs` tests 9 and 10 fail with the viewer.js fix reverted (scratch copy `git archive HEAD` in `/tmp/claude-1000/s/342458017086/scratchpad/reverify`, reverse patch) and pass with it. `selectSteps` now sets `selected = { steps }`, `showSelected` tries a single step first, then the several-steps text (only ids still in the picture, more than one), then the connection, then the hint. Order is sound; a later single selection overwrites `selected`, so nothing stale returns. Side effect noted, harmless: a multi-selection replaces a remembered connection selection (as a single step already did).
- **F-2 closed.** `drawing_hexagon_mark.test.mjs` test 1 fails without the fix, passes with it: added `--ok`, changed `--warn`, removed `--danger` and dashed; unmarked keeps the muted border. (c) A removed AND marked step: the mark colour of `removed` is `--danger`, and `dashed` still sets the dash, so it gets the same look as `visNode`; consistent. Judgment call for the owner, not a defect: a marked hexagon that is also selected shows the mark colour, not the accent (width 3 either way), as `visNode` does through `color.border` while `highlight` would use the accent; so the two shapes differ slightly on selection (a plain box shows the accent when selected, the hexagon does not).
- **F-3 closed.** `replay_confirmed_line.test.mjs` test 3 fails with the 0dd081b4 viewer.js reverted, passes with it (the "no line for an unconfirmed step" test stays green both ways). `addConfirmedLine` is shared by `selectStep` and `showSelected`; records are read once (`records ??=`); stale-answer guard (the `h3` must still say `step <id>`) plus a duplicate guard (`[data-confirmed-by]`) cover a redraw between the answer and the insert; proposed steps and non-context graphs get no line. `selectStep` now ends with `return addConfirmedLine(id)` (the same await as before). Text of REQ-GA-135 matches the code. See new issue N-1 for the model.
- **F-4 closed.** `plant_defects.py` on T-02.json and T-05.json: "nothing planted" no longer appears; all 7 defects of T-02 and all 9 of T-05 (the planted "End leaving the played picture", "a save sent on End", "a header change not named", "playback starting at the version shown" included) are caught by named tests; baselines 0 failing. `git status` is unchanged afterwards.
- **F-5 closed.** `replay_multiselect.test.mjs` tests 11 (Start) and 12 (Compare) fail with the replay.js fix reverted, pass with it. The guard `call !== asked || editing()` returns null only when an editing session is on; a legitimate Start/Compare when not editing is untouched (the existing replay page tests, the browser test and the TC-GA-104 planted defect stay green).
- **F-6 closed by the owner as no finding** (no description control in the editor; replay and comparison handle description changes; the 27 JS tests green as given). Not re-tested by me.
- F-7 unchanged (no new HTML sinks in the diff: graph_app diff only touches viewer.js, replay.js, drawing.js, all via `textContent`/`el`).

### New issue
- **N-1 (Low, plan/model, Phase 2): REQ-GA-135 has no `satisfy`, `allocate` or `verify` line in `specs/mia/architecture.sysml`.** A-253 added only the requirement def (l. 7212) and the usage `r_req_ga_135` (l. 8401); REQ-GA-134 has `satisfy` at l. 9349 and `allocate` at l. 10296. Reproduce: `python3 -I tools/check_sysml_model.py .` prints `PROBLEMS: generated r_req_ga_135: no satisfy` (the only problem line). `bash tools/check_sysml.sh specs/mia/architecture.sysml` is clean (syntax). Needs a small amendment (satisfy by `mia.graphApp`, allocate; a `verify` link for TC-GA-112 if the model carries them for TC-GA-111).
- **N-2 (Low, plan, report only):** TC-GA-112 is in no `Applies to:` line of `test-requirements.md` (TC-GA-111 is in six TR-REPLAY items): no TR-REPLAY row covers it, so the trace check cannot show that its checks ran as a test requirement demands (at least the ability-to-fail and fidelity items that name TC-GA-111/110). The trace check also WARNs "REQ-GA-135 in architecture.sysml but not in requirements.md" (same WARN for REQ-GA-112; it reads `specs/mia/requirements.md`, not the goal's file, so it is the path, not a gap). No planted defect exists for REQ-GA-135 (this is optional: the revert test above shows the test fails without the fix).

### Run counts
- `node --test "tests/js/*.test.mjs"`: 386 tests, 386 pass, 0 fail.
- `node --test tests/acceptance/*.test.mjs tests/acceptance/contract/*.test.mjs`: 139 tests, 109 pass, 0 fail, 30 skipped (not looked into; they are the existing skips of acceptance tests I may not touch).
- Browser/script tests with the venv: test_graph_replay_browser 9 OK, test_graph_view_browser 8 OK, test_graph_edit_browser 11 OK, test_replay_contract 4 OK, test_replay_move 1 OK.
- Full unit suite `-m unittest discover -s tests`: Ran 2835 tests, OK (skipped=4, expected failures=2).
- Planted defects T-02 and T-05: all caught (see F-4).
- `check_sysml_model.py`: 1 problem (N-1). `check_sysml.sh specs/mia/architecture.sysml`: 1 file, 0 errors, 0 warnings.
- Trace check: other ERRORs listed (BM-MIA, HR-/IF- markers) are outside this re-verify and unchanged by the fix commits; I did not compare them with the earlier report.
- Not run: Ollama or any model run, static/security tools, quality_check, SMOKE-REPLAY-001, `binding_check`, `goal_check`.

### Verdict suggestion
Findings F-1 to F-5 are fixed with tests that fail without the fix; F-6 closed by the owner. Suggest **verified with accepted deviations**: N-1 and N-2 (model satisfy/allocate lines and a TR-REPLAY Applies-to line for TC-GA-112 and REQ-GA-135, both a small amendment). **The three acceptance walks are still open**: the owner must walk them again on the fixed branch (the ticks in `acceptance-walks.md` predate the End fix and these fixes). The verdict, walk and review boxes above stay the owner's and are not touched.

### Closed after the Re-Verify (2026-12-06, coordinating session)
- N-1 closed: A-254 installed (`9301d352`); `check_sysml_model.py .` on the installed tree ends `OK`, no `no satisfy` problem.
- N-2 closed: TC-GA-112 is in the Applies-to of TR-REPLAY-001 (A-254). The owner left it out of TR-REPLAY-007 (runs on a stand-in `api`, not the IF-104 v3 mock; `22fdbc00`).
- F-6 closed by the owner as no finding.
- Still open, the owner's: the three acceptance walks on the fixed branch, the verdict boxes, the judgment call of F-2 (a selected, marked hexagon shows the mark colour, not the accent).
