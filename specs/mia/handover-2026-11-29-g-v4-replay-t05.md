# Handover: G-V4.REPLAY T-05, layout, keyboard, read only (2026-11-29, written ahead)

For the session after REPLAY's T-03 and T-04 (T-05 depends on both; plan.md). Branch `goal/v4.replay`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`. Supervised; one task per session. Written while T-03 is still running and T-04 not started: check their state in `specs/mia/goals/G-V4.REPLAY/implementation-log.md`.

## Preconditions (stop if one fails)
1. T-03 and T-04 done (span, jumps and boundary check; the comparison with its three mark tokens).
2. Run T-05's checks first and log which already pass: since T-01, **TC-GA-097, 102 and 103 pass early** (D-719, D-841): each must be shown able to fail by a planted defect in T-05.

## T-05 (plan.md)
- **Implements** REQ-GA-118 to REQ-GA-127 (groups LY and RO, `specs/mia/goals/G-V4.REPLAY/requirements.md` lines ~412 to ~544):
  - 118 the list and the controls in the replay part of the history row (D-698);
  - 119 the current entry highlighted (`aria-current="step"`) and scrolled into view;
  - 120 the left column keeps showing the selection;
  - 121, 122 places kept through a playback and a comparison: the saved arrangement, else the start version's layout; an added step placed without moving the others; nothing saved (D-696);
  - 123 the `[data-later=REPLAY]` line stays with its words (D-695, D-703);
  - 124 replay by keyboard: every control reachable and usable (D-704, NFR-14 partly);
  - 125, 126 no control that alters an entry; the replay part sends only GET requests;
  - 127 no playback while an editing session runs: Start and Compare disabled until Keep or Discard (D-705).
- **Tests to turn green:** TC-GA-099, 102, 103, 104 (page), TC-GA-097, 098, 100, 101 (Firefox headless, 1280 × 800, D-711); TC-GA-033 (VIEW's, unchanged) stays green.
- **Touches:** `graph_app/replay.js` (highlight, keyboard, disabled states, read only), `graph_app/viewer.js` (left column; places from the arrangement or the start layout, the added step's place); the keyboard handling where the history row lives; new unit tests under `tests/js/`.
- **Must not touch:** protected material; the backend; the `data-later` line and its words; EDIT's editor state (REPLAY reads whether a session runs, never sets it).
- **Done when:** the listed checks green; VIEW's and EDIT's browser checks green; **TR-REPLAY-013:** `defects/T-05.json` with "a delete control on an entry" → TC-GA-102 caught, "a save sent on End" → TC-GA-103 caught, "Start enabled while editing" → TC-GA-104 caught; **D-719:** TC-GA-097 (and 102, 103) shown to fail; **D-841 (3):** one planted defect for TC-GA-084's second half (another version chosen during a playback leaves the played picture) caught; all run with `plant_defects.py`'s baseline and logged; node suite, IF-104 suites green except T-06/T-07's REPLAY checks; unit suite alone at the end (`/home/maldun/prog/Python/venvs/mia312/bin/python -m unittest discover -s tests`).

## Notes
- **Shared modules:** `viewer.js` is changed by CONTEXT too (its legend in the picture area, T-06 `abcd39cb`, on `goal/v4.context`) and by EDITPLUS later (the read-only notice, the Save arrangement button). Keep REPLAY's changes small and name them; whichever merges into `goal/v4` second resolves. **EDITPLUS's "Save arrangement" (REQ-GA-140 to 145, D-788)** must not be offered during a playback or comparison (its REQ-GA-145): REPLAY's state is what EDITPLUS reads; name in the log how REPLAY exposes "a playback or comparison runs" (`state()`), so EDITPLUS can use it.
- After T-05 the replay part is complete on the branch; the owner may try it on a local server (optional; the living MVP shows REPLAY only after its merge).
- No model step. Do not merge into `goal/v4`.
- **Numbers:** REPLAY's block D-840 to D-854 (D-840, D-841 taken); next free D-842 or as left by T-03/T-04; record none yourself, questions to the owner.

## Start prompt
```
Implement G-V4.REPLAY T-05 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-replay-t05.md, specs/mia/goals/G-V4.REPLAY/plan.md (T-05),
the page-interface-note, the test-spec rows and scenarios of TC-GA-097 to 104, D-695, D-696, D-698, D-703 to D-705,
D-719, D-841 in specs/mia/review-log.md and implementation-log.md; load dev-workflow and implement-phase.
Check first that T-03 and T-04 are done; stop if not. Take no decision number. Do not push.
```
