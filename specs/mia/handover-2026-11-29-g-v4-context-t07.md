# Handover: G-V4.CONTEXT T-07, AC-1 end to end and the smoke check (2026-11-29)

For the session after T-06; the last task of CONTEXT. Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`. Supervised. Updated after A-230's install (`b4067cf0`), D-657 to D-659 and T-04 (`a9d81087`); T-05 started in the background on 2026-11-29, T-06 follows: check their state in `implementation-log.md`.

## Preconditions (stop if one fails)
1. T-04 to T-06 done (`implementation-log.md`): the API's context entries and route 8's record check (D-656, TD-120's target), editing in the page (T-05: categories, source notes multi-line, relations, header text, copy), the look per category and both legends (T-06, D-658).
2. TC-GA-051 (Firefox, `tests/acceptance/test_context_browser.py`) and `tests/smoke/smoke_context.py` installed by A-230. TC-GA-051 was red before T-04 with "Edit is not offered: Kind: context …"; after T-04 to T-06 it should fail only on what T-07 must show, or pass already: run it first and log which.

## First steps of T-07 (after T-06, `abcd39cb`)
1. **D-858 (Q-10):** copying a relation does not add a category whose name the header already has under another ID; the copy message names the clash, nothing is added for it; a failing unit test first (`tests/js/graph-context-edit.test.mjs`), then the change in `copyDefinitions` (`graph_app/edit-model.js`); TC-GA-047 stays green; one planted defect caught; logged.
2. **TC-GA-051 already passed at T-06** (Firefox 2/2 with TC-GA-050): T-07 shows it can fail (D-719's rule, applied here too): plant at least one defect per part of it (AC-1 not ending at versions 2 and 3; one rule graph whose refused restore names other rules than the check) and log the runs.

## T-07 (plan.md)
- **Implements** REQ-GA-055 and HR-007: the owner's AC-1 walk on `ctx.lookup` in Firefox (as `specs/mia/goals/G-V4/prototype/rounds/06/validation.md`: add a `claim`, see the rules, fill it and its source note, connect it by `about`, keep, restore version 1) ends with versions 2 and 3; for **one graph per context rule (8 rule graphs)** the rule report while editing, the refused keep and the refused restore name the same rules (0 differences). A-230's stand-ins already showed the values reachable (AC-1 ends at versions 2 and 3; all 8 rule graphs equal).
- **Tests to turn green:** TC-GA-051. Everything of CONTEXT stays green: TC-GTB-055 to 069, TC-WFM-174, 189 to 191, TC-API-069, 070, TC-GA-042 to 050, the IF-301 v1 to v6 and IF-104 v1 to v3 suites (golden 9, 16, 17 incl.), EDIT's 12 of D-655, VIEW's and EDIT's page and browser checks.
- **Touches:** nothing of the product unless TC-GA-051 finds a difference; then the finding gets a failing test first (CLAUDE.md), and a fix outside the page and route modules of T-04 to T-06 is a stop-and-report.
- **SMOKE-CONTEXT-001, once on the branch, on copies only** (TR-CONTEXT-010: read only, every stored graph through the Storage layer, lists each graph with what it breaks: no categories, a step without a source note, a `transform`/`master` step with an empty `toolbox_id`):
  1. on a **test store that breaks it** (one graph per broken case): it lists exactly those;
  2. on a **clean copy**: it reports nothing.
  A copy of the owner's data exists: the living MVP's data volume (`podman volume ls | grep mia-live-data`, the newest; a copy of the whole data folder, D-754). Mount it **read only** (`:ro`) or make a fresh copy with `graph_store_transfer.move_store` into a scratch folder. **Never** run it against the live volume `mia_mia-data`: that run is Deploy's, on the target, before the release. A finding on the owner's data (a stored context graph the eight rules refuse) is reported to the owner, not fixed here.
- **Done when:** TC-GA-051 green; both smoke runs logged; `bash tools/regress.sh --out <scratch> --base goal/v4` with only the known reds (`tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py`); `implementation-log.md` complete (every task, findings with their tests, open questions for Verify: T-01 Q-1, T-02's TR-CONTEXT-007 reading, T-03/T-04's REQ-WFM-171 path, T-04's `record_refusal` not yet in the model, and whatever T-05, T-06 logged); Implement recorded done in `goal.md`'s Phases table.

## Notes
- **Other sessions:** REPLAY implements in `goal/v4.replay` (page modules `viewer.js`, `drawing.js`, `app.js` shared with CONTEXT); TINY may run `tools/regress.sh` in its worktree. Run CONTEXT's regression set when no other `regress.sh` runs (`ps -ef | grep regress.sh`), or re-run a PostgreSQL clash alone once. No model step; Ollama not needed.
- Firefox headless through Playwright, as the existing browser checks.
- **Numbers:** CONTEXT's decision block is D-855 to D-869 (D-855); next free as left by T-06.
- **After T-07:** Verify by a fresh session (`handover-2026-11-29-g-v4-context-verify.md`), then Commit: requirements into the node files, TD-120 closed (its record set to done in the protected `deferred.md`), the owner merges into `goal/v4`, and the post-merge hook refreshes the living MVP with CONTEXT in it (one full-model call at its start: tell running sessions before the merge).

## Start prompt
```
Implement G-V4.CONTEXT T-07 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-context-t07.md, specs/mia/goals/G-V4.CONTEXT/plan.md (T-07),
test-requirements.md (TR-CONTEXT-006, 010), specs/mia/amendments/A-230-note.md and implementation-log.md;
load dev-workflow and implement-phase. Check first that T-04 to T-06 are done; stop if not. Never run the smoke
check on the live volume. Do not push.
```
