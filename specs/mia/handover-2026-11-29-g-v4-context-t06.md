# Handover: G-V4.CONTEXT T-06, the look per category, content as text (2026-11-29)

For the session after T-05. Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`. Supervised; one task per session. Written ahead, while A-230 (Plan step 4 part 2) is still being drafted: check the preconditions against the repository.

## Preconditions (stop if one fails)
1. A-230 installed by the owner; TC-GA-048, 049 (page, on the IF-104 v3 mock) and TC-GA-050 (Firefox) exist and are red for the right reason; A-230's note names the look table's form and the hooks the checks read.
2. T-05 done (`implementation-log.md`): a context graph is edited in the page with its own categories, source notes and relations.

## T-06 (plan.md)
- **Implements** REQ-GA-052 to REQ-GA-054 (`specs/mia/goals/G-V4.CONTEXT/requirements.md`, lines ~377 to ~418):
  - 052 each step of a context graph drawn with the shape and colour of a **page-side look table** for its category, and with the category's name; a category not in the table gets the table's default (D-639: the category look from a page table, not from the header);
  - 053 while a context graph is shown, a legend of the categories drawn (shape, colour), no workflow words; a workflow graph keeps the workflow legend;
  - 054 every field, category name, relation name and source note of a context graph goes into the page and the picture as text, never as markup.
- **Tests to turn green:** TC-GA-048, 049 (page), TC-GA-050 (Firefox, the payloads of TR-CONTEXT-009: `<img src=x onerror=alert(1)>`, `<script>alert(1)</script>`, `"><b>x</b>`, `&lt;i&gt;`, a 300-character label with a new line; the check counts `img`, `script` and `b` elements). VIEW's checks (its look and legend for workflow graphs) and EDIT's page checks stay green.
- **Touches:** a page-side look table (shape, colour per category, a default), e.g. a new module beside `graph_app/step-marks.js`; VIEW's `graph_app/drawing.js` and `step-marks.js` read it **for the kind `context` only**; the legend; the text paths of the context profile (forms, labels, tooltips, the left column) checked for `textContent`/`createTextNode`, no `innerHTML` from data; vis-network labels as plain text (its HTML label mode off). New unit tests under `tests/js/`.
- **Must not touch:** protected material; the workflow look and legend (VIEW's checks stay green); T-05's editing behaviour; the backend.
- **Done when:** the three checks green; **TC-GA-050's check fails once on a page that sets `innerHTML` from one field** (TR-CONTEXT-009: plant that defect in a scratch copy or restore it with checksums, log the run in `implementation-log.md`); VIEW's and EDIT's page and browser checks green; JS unit tests green.

## Notes
- Firefox checks run headless through Playwright as `tests/acceptance/test_graph_edit_browser.py` does (A-212's Tab emulation applies to EDIT's checks only).
- The living MVP shows `goal/v4`, not this branch; looking at VIEW's current look there (https://localhost:8687) helps before choosing shapes and colours, read only.
- REPLAY works in the same N-5 page (history row); `drawing.js` is shared: keep the context branch small and separate.
- After T-06: T-07 (AC-1 end to end, the smoke check, TC-GA-051).
- Numbers: next decision as left by T-05 (CONTEXT stays below D-660).

## Start prompt
```
Implement G-V4.CONTEXT T-06 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-context-t06.md, specs/mia/goals/G-V4.CONTEXT/plan.md (T-06),
specs/mia/amendments/A-230-note.md and implementation-log.md; load dev-workflow and implement-phase.
Check first that A-230 is installed, T-05 is done and TC-GA-048 to 050 are red; stop if not. Do not push.
```
