# Handover: G-V4.REPLAY, Phase 4 (Verify) in a fresh Sonnet session (2026-12-02)

For the verifying session. It never saw the implementation; read `CLAUDE.md`, load `dev-workflow`, `verify-phase` and `agent-app-verify` is not needed (REPLAY has no model step: pure page and backend reads). Verify on Sonnet, never Haiku. Do not push. The verdict boxes are the owner's.

## State
- Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`, branch `goal/v4.replay`, head `91d212af`, plan baseline tag `plan-baseline-replay`. `goal/v4` is merged in (`12078ad3`; conflicts in `drawing.js`, `graph.css`, `graph-app-files.test.mjs` resolved: CONTEXT's category colours and legend and REPLAY's change marks coexist, a replay mark keeps its own border over a category colour: look at this in the code review).
- Implement done: T-01 to T-07 (`specs/mia/goals/G-V4.REPLAY/implementation-log.md`), T-06 and T-07 in `5c11ca9b`, `2b5dc56e`; the End fix `91d212af` (FB-016, D-848, A-252 installed `59a2808d`).
- Plan amendments of this goal: A-250 (installed earlier), A-252 (End stays in the playback; REQ-GA-102, 124, 126; TC-GA-084, 100 to 103 copies). The Status lines of the changed requirements are the owner's to set: they may still say "for the owner's approval again".
- Decisions to know: D-844 to D-847 (T-05's questions, all "kept as built"), D-848 (End; FB-017 closed; leaving the playback stays without a new control; a Stop control is noted for a later goal, no TD number yet).
- Owner's acceptance walks: sheet `specs/mia/goals/G-V4.REPLAY/acceptance-walks.md`, feedback `feedback-acceptance-walks.md` (FB-016 fixed, FB-017 closed). The owner's verdict boxes on the sheet are theirs; they may not be ticked yet. Do not tick them.

## To do (verify-phase)
1. Protected material identical to the baseline except by installed amendments (A-250, A-252): `git diff plan-baseline-replay -- tests/acceptance tests/helpers tests/smoke eval benchmarks` and compare with the amendment copies.
2. Re-run every check in a clean way: acceptance **per module** (`discover -s tests/acceptance` fails with a module-name clash): `for f in tests/acceptance/test_*.py tests/acceptance/contract/test_*.py; do /home/maldun/prog/Python/venvs/mia312/bin/python $f; done` (about 15 min; REPLAY's, VIEW's and EDIT's browser files included; TC-GA-108 needs postgres:16 locally, under podman, never pulled) and `node --test "tests/js/*.test.mjs" tests/acceptance/*.test.mjs tests/acceptance/contract/*.test.mjs`. Unit suite in the foreground, not with `nohup &` (shutdown tests then fail falsely).
3. Verification matrix of REQ-GA-091 to 134 against tests and test markers; traceability: `python ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests` (hundreds of known-kind errors on a goal branch are not a signal; build the matrix by script from `requirements.md`, `test-spec.md` and markers if needed).
4. Code against the SysML architecture (`bash tools/check_sysml.sh`, `python3 -I tools/check_sysml_model.py .`) and against the specification in both directions (specified, not done / done, not specified). Close look at: the merge resolution in `graph_app/drawing.js`; `replay.js` End and offer rules (REQ-GA-102, 099); only reads (REQ-GA-125 to 127, routes 4 to 7); nothing alters the record.
5. Ability to fail: TR-REPLAY-013 `defects/T-01.json` to `T-07.json` (re-run `python tools/plant_defects.py <file> --python /home/maldun/prog/Python/venvs/mia312/bin/python`; T-06's third defect sits in `comparison.js` by the implementer's choice: judge it); the End defect of A-252 was shown red on a scratch copy only.
6. SMOKE-REPLAY-001 ran once on a throw-away local server (median 0.69 s, spread 0.17 s, GET only); the real number is Deploy's on the live store.
7. Static and security checks as far as the tools exist (`tool_env.sh` refuses without gitleaks; say so, do not fake it). Untrusted text: every text of a record goes in as text (REQ-GA-096): look for an `innerHTML` path.
8. Draft `specs/mia/goals/G-V4.REPLAY/verification-report.md` with findings (each a failing test first, never fixed by you), the sign-off section as empty checkboxes for the owner. Findings only; the session that fixes does not verify.

## Not yours / traps
- Never edit `tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `eval/`, `benchmarks/`. Name paths in every `git add`. New IDs only through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve <KIND> --owner G-V4.REPLAY --what "..."`.
- Known: TC-GA-037 (VIEW) can fail by 1 px when the history row's height changes (D-847, note only); two protected tests do not start as scripts (`test_decide_guard.py`, `test_judge_calibration.py`, module shadowing, outside REPLAY). Never `pkill -f` with a pattern in your own command line.
- Real model runs: none needed. Before anything long, `ListAgents`.

## Start prompt
```
Verify G-V4.REPLAY (Phase 4) as a fresh reviewer. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay/specs/mia/handover-2026-12-02-g-v4-replay-verify.md.
Work in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay. Load dev-workflow and verify-phase. Do not fix
anything; findings go in the report. Do not push; the verdict boxes are the owner's.
```
