# Handover: G-V4.CONTEXT T-06, the look per category, both legends, content as text (2026-11-29)

For the session after T-05. Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`. Supervised; one task per session. Updated after A-230's install (`b4067cf0`), the owner's answers D-657 to D-659 and T-04 (`a9d81087`); T-05 was started in the background on 2026-11-29: check its state in `implementation-log.md`.

## Preconditions (stop if one fails)
1. A-230 installed (`b4067cf0`); TC-GA-048, 049 (page, on the IF-104 v3 mock) and TC-GA-050 (Firefox) red for the right reason (`[data-legend]` missing, the look table `graph_app/context-look.js` a stub with `LOOK = null`).
2. T-05 done (`f945b82e`): a context graph is edited in the page with its own categories, source notes (multi-line) and relations.
3. REQ-GA-053, 054 and VIEW's REQ-GA-028 approved in their changed form (`4c6ebf93`).

## First step of T-06 (D-856, the owner's answer to T-05's Q-4)
Copying a relation from another graph **brings the categories it needs along** (named in the copy message), so the copy creates nothing broken: a failing unit test first (in `tests/js/graph-context-edit.test.mjs`), then the change in `copyDefinitions` (`graph_app/edit-model.js`); TC-GA-047 stays green; one planted defect (the categories left behind) caught by the new unit test; logged. T-05's other readings (Q-3, Q-5) and its visible words (Q-6) are accepted (D-857).

## T-06 (plan.md, as changed by A-230 and D-657 to D-659)
- **Implements** REQ-GA-052 to REQ-GA-054 (`specs/mia/goals/G-V4.CONTEXT/requirements.md`) and, through REQ-GA-028's narrowing, VIEW's neutral boxes only for kinds other than workflow and context:
  - **052** each step of a context graph drawn with the shape and colour of the **page-side look table** for its category, with the category's name; a category not in the table gets the table's default (D-639). A-230 fixed the table's place: `graph_app/context-look.js` (`LOOK`).
  - **053, changed by D-658 (the owner chose a workflow legend):** a context graph shows a legend of the categories it draws (shape, colour), no workflow words; **a workflow graph shows a legend of the step types it uses** (in the order data, transform, master; word and shape as VIEW's `kindOf` in `graph_app/step-marks.js`, e.g. `data` "data" ellipse, `transform` "processing" box), naming no category; a graph of another kind (e.g. `swarm.one`) shows no legend. Hook `[data-legend]`.
  - **054, changed by D-659:** every field, category name, relation name and source note goes into the page and the picture as text, never as markup; text fields and source notes are multi-line (T-05 built the textareas; T-06 keeps the picture's labels plain text).
- **Tests to turn green:** TC-GA-048 (look per category, default), TC-GA-049 (both legends, compared with `kindOf`; no legend for `swarm.one`), TC-GA-050 (Firefox: the payloads of TR-CONTEXT-009 `<img src=x onerror=alert(1)>`, `<script>alert(1)</script>`, `"><b>x</b>`, `&lt;i&gt;` and a 300-character label **with its newline shown as typed in the textareas**; the check counts `img`, `script` and `b` elements in the page and the picture's labels). VIEW's TC-GA-025 now runs on `swarm.one` only (A-230) and stays green; VIEW's and EDIT's page and browser checks stay green (A-230's evidence: with a stand-in legend, VIEW 15 + 8, EDIT 13 + 11 stayed green).
- **Touches:** `graph_app/context-look.js` (the table and its default); `graph_app/drawing.js` and `step-marks.js` read it **for the kind `context` only**; the legend module (both kinds) and its place in the page; text paths of the context profile checked for `textContent`/`createTextNode`; vis-network labels plain text (HTML label mode off). New unit tests under `tests/js/`.
- **Must not touch:** protected material; the workflow look itself (only a legend is added for it); T-05's editing behaviour; the backend.
- **Done when:** the three checks green; **TC-GA-050 fails once on a page that sets `innerHTML` from one field** (TR-CONTEXT-009; planted in a scratch copy or restored by checksum; logged); one planted defect for the legend (e.g. the workflow legend left out: TC-GA-049 fails); VIEW's and EDIT's page and browser checks, the JS unit tests green; unit suite alone at the end.

## Notes
- **REPLAY works in parallel** (`goal/v4.replay`, its T-02 started 2026-11-29) and changes `drawing.js` (marks of the changed part, the `change` field), `viewer.js`, `app.js`. T-06 changes `drawing.js` and `step-marks.js` too: keep the context and legend branches small and separate, name every change to a shared module in the log; whichever goal merges into `goal/v4` second resolves.
- Firefox headless through Playwright, as the existing browser checks (A-212's Tab emulation is EDIT's only).
- The living MVP (https://localhost:8687) shows `goal/v4` with VIEW's current look: useful before choosing shapes and colours, read only.
- **Numbers:** CONTEXT's new decision block is D-855 to D-869 (D-855); next free D-858.
- After T-06: T-07 (AC-1 end to end, the smoke check, TC-GA-051), then Verify (`handover-2026-11-29-g-v4-context-verify.md`).

## Start prompt
```
Implement G-V4.CONTEXT T-06 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-context-t06.md, specs/mia/goals/G-V4.CONTEXT/plan.md (T-06),
specs/mia/amendments/A-230-note.md, D-657 to D-659 in specs/mia/review-log.md and implementation-log.md;
load dev-workflow and implement-phase. Check first that T-05 is done and TC-GA-048 to 050 are red; stop if not.
Next free decision D-858. Do not push.
```
