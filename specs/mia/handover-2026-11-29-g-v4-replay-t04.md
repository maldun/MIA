# Handover: G-V4.REPLAY T-04, the comparison (2026-11-29, written ahead)

For the session after REPLAY's T-02 (T-04 depends on T-02, not on T-03; plan.md). Branch `goal/v4.replay`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`. Supervised; one task per session. Written while T-02 is still running: check its state in `specs/mia/goals/G-V4.REPLAY/implementation-log.md`. T-03 and T-04 both change `replay.js`: run them one after the other, not in parallel.

## Preconditions (stop if one fails)
1. T-02 done (the played graph, marks of the changed part, `tools/plant_defects.py` with the baseline of D-719); T-03 done or not started (never both running).
2. TC-GA-093 to 096 red: run them first and log which already pass (D-719: any that pass must be shown to fail with a planted defect).

## T-04 (plan.md)
- **Implements** REQ-GA-113 to REQ-GA-117 (group CM, `specs/mia/goals/G-V4.REPLAY/requirements.md` lines ~345 to ~409):
  - 113 the **net difference** between From and To listed (what `derive` gives, in its order), not the records in between;
  - 114 old and new content of each changed part;
  - 115 both versions in one picture, with the earlier version's places (D-696: places kept, nothing saved);
  - 116 three marks (added, removed, changed), each with its word and its own colour from the look tokens, distinct in light and dark;
  - 117 no difference: "Version a and version b do not differ.", empty list, no mark.
- **Tests to turn green:** TC-GA-093 (sequence D, From 3, To 6: four lines in `derive`'s order), 094 (the drawing gets version 6 plus the removed `e2`; marks on `var.note`, `e2`, `step.write`), 096 (sequence C, From 1, To 6: "do not differ") on the page; TC-GA-095 in Firefox (the three mark colours differ from each other in light and in dark). TC-GA-106 (contract: difference equals `derive` on the golden store) run as feedback only; it counts in T-06.
- **Touches:** new `graph_app/comparison.js` (`difference`, as the approved page interface names it); `graph_app/replay.js` (Compare, `[data-difference]`, the "do not differ" line); `graph_app/viewer.js` and `graph_app/drawing.js` (both versions in one picture, the three marks); `graph_app/tokens.css` (three new mark tokens, light and dark). New unit tests under `tests/js/`.
- **Reuses** round 02's `compare.js` (reuse map R4), behaviour only; its gap (records in between instead of the net difference) is what TC-GA-093 guards.
- **Must not touch:** protected material; the backend (IF-104 v1 `diff` stays as it is); VIEW's look tokens other than the three new ones; EDIT's and VIEW's behaviour.
- **Done when:** the four checks green; **TR-REPLAY-013:** `specs/mia/goals/G-V4.REPLAY/defects/T-04.json` with "the comparison listing the records in between instead of the net difference" → TC-GA-093 caught (its TC-GA-106 part is T-06's), run with the baseline and logged; one planted defect for the marks (e.g. two marks sharing a colour: TC-GA-095 fails); EDIT's and VIEW's page and browser checks (VIEW's look checks in light and dark), IF-104 suites and the node suite green except REPLAY's checks of later tasks; unit suite alone at the end (`/home/maldun/prog/Python/venvs/mia312/bin/python -m unittest discover -s tests`).

## Notes
- **CONTEXT works in parallel** (`goal/v4.context`, T-06 changes `drawing.js`, `step-marks.js`, adds `context-look.js` and a legend): T-04's changes to `drawing.js` and `tokens.css` overlap the area; keep the comparison marks a small separate branch in `drawing.js`, name every change in the log; whichever goal merges into `goal/v4` second resolves. The mark colours must not collide with CONTEXT's category colours in a way that confuses: note it for Verify if they share tokens.
- Firefox headless through Playwright, 1280 × 800 (D-711). No model step.
- **Numbers:** REPLAY's decision block is used up (D-690 to D-719). Take none; questions go to the owner (proposed new block D-840 to D-854).
- After T-04 (and T-03): T-05 (layout, keyboard, read only) and T-06 (contract, seeded measure, move).

## Start prompt
```
Implement G-V4.REPLAY T-04 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-replay-t04.md, specs/mia/goals/G-V4.REPLAY/plan.md (T-04),
the page-interface-note, the test-spec rows and scenarios of TC-GA-093 to 096, D-696, D-718, D-719 in
specs/mia/review-log.md and implementation-log.md; load dev-workflow and implement-phase. Check first that T-02 is
done and T-03 is not running; stop if not. Take no decision number. Do not push.
```
