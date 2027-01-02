# A-410: the fake DOM no longer reads a false property as an attribute (G-V4.CTXQUALITY, slice S1b, 2026-12-30)

Status: installed, approved by maldun (questionnaire of 2026-12-30), executed by the agent at the owner's request.
Patch: `specs/mia/amendments/A-410.patch` (1 file, `tests/js/fake-dom.mjs`).

- Why: `closedDialog.open` is `false`; `attribute()` turned it into the text "false", so `dialog[open]` matched a closed dialog. In a browser a closed dialog has no `open` attribute. TC-GA-214 asks that no dialog is open and failed on this alone.
- Change: in `attribute()` a property that is `false` counts as absent, as `undefined` and the empty text do already.
- Effect on the other checks: in a scratch copy with the product code of T-S1b-05, `tests/js` (443 tests) and `tests/acceptance/*.test.mjs` (94) gave the same results with and without the change, TC-GA-214 excepted (red without, green with it).
- The file is not in a protected folder, but protected checks measure with it (test requirements of G-V4.VIEW, EDIT, REPLAY), so the owner decided.
