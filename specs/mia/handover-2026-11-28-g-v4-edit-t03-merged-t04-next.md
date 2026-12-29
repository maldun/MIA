# Handover: G-V4.EDIT T-01 to T-03 done, T-04 next (2026-11-28)

For the session that implements G-V4.EDIT T-04. Read `CLAUDE.md` and this file. It replaces `handover-2026-11-28-g-v4-edit-t01-done-t02-next.md` for the state; the ways of working, protected material and "things the implementing session must know" of `handover-2026-11-28-g-v4-edit-plan-done-implement-next.md` stay valid (read its sections "Implement: the tasks" and "Things the implementing session must know").

## State
| Task | Commit on `goal/v4.edit` | Notes |
|---|---|---|
| T-01 Kinds and toolbox | `c3c676ba` | |
| T-02 Guard, header fields, `change_header`, read path | `dadb7e4c` | the real backend checks a `change_header` entry's `before` (the mock does not) |
| T-03 Viewer's editor interface, drawing | `9e383579`, D-676 `a2e48927`, merged `b1a3c1d2` | the viewer also has `onConnect(fn)` (D-676, `page-interface-note.md` section 2): the editor gets the connecting drag through it |

After the merge (my runs, feedback only): `node --test "tests/js/*.test.mjs"` 244/244; `graph_view_page.test.mjs` 15/15; `test_edit_backend.py` 11/11; `test_graph_api_v2.py`, `test_graph_api_edit.py` OK; TC-GA-058 in Firefox OK. Not pushed yet.

What T-04 meets:
- The current TC-GA-039 (A-211) needs the editor's Edit button (`#edit-start`); it turns green in T-04. VIEW's other browser checks (TC-GA-033 to 038, 040) are green.
- `graph_app/editor.js` and the `api.js` methods `check`, `save`, `restore` are stubs of Plan step 4; T-04 replaces them.
- Open questions for Verify are in `specs/mia/goals/G-V4.EDIT/implementation-log.md` (T-02, T-03).

## Next free numbers
EDIT: D-677 (range D-660 to D-689), A-212. CONTEXT: D-649, A-227, TD-99 (shared).

## Start prompt (T-04)
> Implement G-V4.EDIT task T-04 in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` (branch `goal/v4.edit`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-28-g-v4-edit-t03-merged-t04-next.md` (and the sections it names of `handover-2026-11-28-g-v4-edit-plan-done-implement-next.md`), `specs/mia/goals/G-V4.EDIT/plan.md` (T-04), `requirements.md` (REQ-GA-056 to 063, 065 to 069, REQ-GA-043), `test-spec.md` (TC-GA-052 to 057, 059, 060, TC-GA-039), `test-requirements.md` (TR-EDIT-006 and the items applying to those checks), `page-interface-note.md` and `implementation-log.md`. Load dev-workflow and implement-phase. Test first; the protected tests are fixed at `plan-baseline-edit`. No model runs. Log the TR-EDIT-006 runs for TC-GA-055, 057, 059, 060. One commit for the task; do not push.
