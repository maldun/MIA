# Handover: G-V4.REPLAY T-03, span, jumps and the check at each boundary (2026-11-29, written ahead)

For the session after REPLAY's T-02. Branch `goal/v4.replay`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`. Supervised; one task per session. Written while T-02 is still running (started 2026-11-29): check its state in `specs/mia/goals/G-V4.REPLAY/implementation-log.md`.

## Preconditions (stop if one fails)
1. T-02 done: playback step by step with the played graph (`state().graph`), the marks of the changed part, the header change named, leaving a playback; `tools/plant_defects.py` has the **baseline** of D-719 (failures beyond a run without the defect count).
2. TC-GA-085 to 092 red, except those T-01/T-02 already turned green (T-01 found TC-GA-086 passing): run them first and log which pass already.

## T-03 (plan.md)
- **Implements** REQ-GA-103 to REQ-GA-112 (groups SJ and BC, `specs/mia/goals/G-V4.REPLAY/requirements.md` lines ~211 to ~343):
  - 103 choosing a span: one From/To pair for playback and comparison; it starts with the shown version's own record; To offers only versions later than From (D-701);
  - 104, 105 the records of a span chained, each version boundary marked;
  - 106, 107 a restore or a version kept before the record existed is a **named jump**, one step both ways;
  - 108, 109 an entry is applied only where it fits (as `apply_change` would); one that does not fit is named;
  - 110, 111 each boundary and the end checked against the kept version (description and header fields included); a mismatch is named, and the span **goes on from the kept version as a named jump** (D-697);
  - 112 a route that fails: one line, the list and the picture kept.
- **Tests to turn green:** TC-GA-085 to 092 (page, `tests/acceptance/graph_replay_page.test.mjs`); TC-GA-105 (contract, playback equals `apply_change`) run as feedback only (it counts in T-06).
- **Touches:** `graph_app/playback.js` (`playSpan` over any span: records chained, boundaries `{version, identical}`, jumps `before_the_record`, `restore`, `mismatch`, `differs`, going on from the kept version), `graph_app/replay.js` (From and To, the jump and boundary lines, the error line of 112); new unit tests under `tests/js/`. Shared modules (`viewer.js`, `drawing.js`, `app.js`, `api.js`) only if unavoidable, named in the log.
- **Reuses** round 02's `replay.js` (`prototype/g-v4` at `4e9b9777`), behaviour only, test-first.
- **Must not touch:** protected material, in particular REPLAY's fault wrapper `tests/helpers/replay_faults.mjs` (F1 to F5, D-714) and the sequences; the backend and IF-104; EDIT's and VIEW's behaviour.
- **Done when:** TC-GA-085 to 092 green; **TR-REPLAY-013** (as amended by D-718): `specs/mia/goals/G-V4.REPLAY/defects/T-03.json` with "the fit check taken out of the page's playback" → TC-GA-089 and 090 caught, and "the boundary check always saying identical" → TC-GA-091 caught (its TC-GA-105 part is T-06's), run with the baseline and logged; **D-719:** the checks of this group that passed before T-03 (at least TC-GA-086) shown to fail with a planted defect; EDIT's and VIEW's page and browser checks, IF-104 suites and the node suite green except REPLAY's checks of T-04 to T-07; unit suite alone at the end (`/home/maldun/prog/Python/venvs/mia312/bin/python -m unittest discover -s tests`).

## Notes
- **CONTEXT works in parallel** (`goal/v4.context`, T-05 and T-06 change `edit-model.js`, `editor.js`, `edit-panel.js`, `drawing.js`, `step-marks.js`, `context-look.js`): stay out of those; whichever goal merges into `goal/v4` second resolves.
- No model step; Ollama not needed. A PostgreSQL clash with another session's tests: re-run alone once.
- **Numbers:** REPLAY's decision block is used up (D-690 to D-719). Take none; questions go to the owner, who gives a new block (proposed D-840 to D-854, free on 2026-11-29).
- After T-03: T-04 (comparison) and T-03's results feed T-05 (layout) and T-06 (contract, seeded measure).

## Start prompt
```
Implement G-V4.REPLAY T-03 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-replay-t03.md, specs/mia/goals/G-V4.REPLAY/plan.md (T-03),
the page-interface-note, the test-spec rows and scenarios of TC-GA-085 to 092, D-697, D-701, D-718, D-719 in
specs/mia/review-log.md and implementation-log.md; load dev-workflow and implement-phase. Check first that T-02 is
done and the plant_defects baseline exists; stop if not. Take no decision number. Do not push.
```
