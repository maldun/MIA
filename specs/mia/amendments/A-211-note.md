# A-211: VIEW's protected checks that change with EDIT (G-V4.EDIT Plan step 4, 2026-11-28)

Status: **approved** by the owner (2026-11-28, D-670, questionnaire); the box below is the owner's to tick. Written in the test session, not the implementing one (TR-EDIT-007).

- From: REQ-GA-043 changed (the page writes only on Keep and Restore; D-626), REQ-GA-064 (a placed step can be moved again; D-618, D-626).
- What changes (protected, `tests/acceptance/`):
  - **TC-GA-039** in `tests/acceptance/test_graph_view_browser.py`: VIEW's walk of opening, dragging, settings and history gets Edit, ten changes, Undo, Redo and Discard (the confirmation answered Yes); the expectation stays "only GET" for every route except `check`, which is allowed. Its marker gains `REQ-GA-043` as changed; its docstring names A-211.
- Checked and **not** changed: TC-GA-026 (`tests/acceptance/graph_view_page.test.mjs`) asserts that a saved place is handed to the drawing with `fixed: true`; TC-GA-037 asserts no `fixed`. REQ-GA-064 is met inside `drawing.js`: the library releases `fixed` once the picture has settled (physics then off), and a dropped step is not fixed, so what the viewer hands to `show` stays as TC-GA-026 expects.
- What changes without an amendment (`tests/js/`, not protected; VIEW's unit tests of its helpers): `tests/js/graph-drawing-scheme.test.mjs` line 54 expects a dropped step `fixed: true` inside the drawing; it changes in the implementation task that builds REQ-GA-064, test first, and is listed in that task's log.
- Not changed: every other check of VIEW and of IF-104 v1 and v2 (TR-EDIT-007).
- How: drafts in `specs/mia/amendments/A-211/tests/acceptance/`, installed by the owner with `tools/apply_amendment_a211.sh` (look first, then `--do`).
- Approval: [X] the owner
