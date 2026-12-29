# A-273: TC-GA-156 (EDITPLUS) enables the fake clock before the page opens, so "route 2 asked by a timer" can be caught (TR-EDITPLUS-011) (G-V4.EDITPLUS, 2026-12-11)

Status: **Installed** (Plan step 4, written by the agent outside any implementing session; staged under `specs/mia/amendments/A-273/`, nothing installed). The owner approves it and installs it with `tools/apply_amendment_a273.sh --do`. EDITPLUS's own check, so no agreement table.

- From: T-06 planted defects (`specs/mia/goals/G-V4.EDITPLUS/defects/T-06.json`), entry "route 2 asked by a timer (TC-GA-156)"; finding TR-EDITPLUS-011.
- Requirement: REQ-GA-156, "Try again" asks route 2 once; nothing asks it by a timer. The requirement stands; only the check is changed.

## What and why
`tests/acceptance/graph_editplus_page.test.mjs`, TC-GA-156 (line 383). The check first runs `refusedKeep()` (page opened, Keep refused with 503) and only then calls `fakeClock(t, ...)`. A timer armed at start or at the 503 is therefore a real timer, and `clock.tick(60_000)` never fires it. The defect `setInterval(() => controller.tryAgain(), 10000)?.unref?.()` passed the check.

Change (minimal): the line `const clock = fakeClock(...)` moves above `const { root, mock, editor, added } = await refusedKeep();`, and the Given comment says why. `start = asked()` stays after `refusedKeep()`, `clock.tick(60_000)` and every assertion are unchanged. The diff is three lines (one comment line becomes two, one line moves).

`refusedKeep()` runs under the installed clock: `settle()` waits with `setImmediate`, which `fakeClock` does not mock (it mocks `setTimeout`, `setInterval` and `Date`), and `refusedKeep()` sets no timer of its own. The mocked `Date` only starts at the fixed time; the check reads no date.

## Other checks scanned (named, not changed)
- TC-GA-155: no clock and no claim about timers; it asserts only the writes after Keep. No weakness of this kind.
- TC-GA-157: `fakeClock` is also called after `refusedKeep()`. Here the clock only fixes the time shown in "Tried again at 12:00:05" (read when "Try again" is pressed, so the order is right for that claim). It makes no claim about timers, so nothing to fix. A timer defect is outside what it says it checks.
- TC-GA-161 (line 522) installs the clock after `viewer.start()`; it checks the last chosen graph, not timers. Named for completeness.

## Cause and lesson
Cause: the check's own timer defect was not catchable; the clock was installed after the state that could arm the timer. Lesson: a planted-defect run is the evidence that a check can fail; a check that names a timer claim needs the fake clock before the code that could arm the timer.

## Evidence (`bash tools/apply_amendment_a273.sh --checks`: scratch copy of `HEAD` with the draft overlaid; venv mia312, node; no model)
- Unplanted, the whole file: 22 pass, 0 fail, 1 skipped.
- Planted, only "route 2 asked by a timer", with the draft: baseline 0 failing; CAUGHT by TC-GA-156.
- Planted, the same defect, with the file as it is at `HEAD`: NOT CAUGHT (the finding).

## Install (the owner, on `goal/v4.editplus`)
```
bash tools/apply_amendment_a273.sh             # look
bash tools/apply_amendment_a273.sh --checks    # the checks on a scratch copy
bash tools/apply_amendment_a273.sh --do        # install
git add tests/acceptance/graph_editplus_page.test.mjs
git commit -m "plan: A-273 TC-GA-156 enables the fake clock before the page opens (TR-EDITPLUS-011)"
```

## Approval
- [x] A-273 approved by the owner (2026-12-12)
