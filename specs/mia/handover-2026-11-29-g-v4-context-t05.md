# Handover: G-V4.CONTEXT T-05, editing a context graph in the page (2026-11-29)

For the session after T-04. Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`. Supervised; one task per session. Written ahead, while Plan step 4 part 2 (A-230) is still being drafted: check the preconditions against the repository, not against this file.

## Preconditions (stop if one fails)
1. **A-230 installed** by the owner: the page red tests TC-GA-042 to 047 exist (`tests/acceptance/`, on the IF-104 v3 mock) and are red for the right reason; A-230's note (`specs/mia/amendments/A-230-note.md`) names the page functions and hooks the tests call (it extends EDIT's `specs/mia/goals/G-V4.EDIT/page-interface-note.md`; the owner approves them with A-230).
2. **T-04 done** (`implementation-log.md`): the `kinds` answer gives the editable `context` profile (REQ-API-067), check and save carry the header (REQ-API-068), route 8 reports record refusals (D-656, TD-120's target). The page works against the mock in its checks, but the browser checks of T-07 need the real backend.

## T-05 (plan.md)
- **Implements** REQ-GA-046 to REQ-GA-051 (`specs/mia/goals/G-V4.CONTEXT/requirements.md`, lines ~297 to ~375):
  - 046 the step types of a context graph are its header's categories, in header order;
  - 047 a source note on every step and connection (required field; clearing it shows its message and the rule `source_note`);
  - 048 only relations the two ends allow are offered (none, with a reason, for a pair no relation allows);
  - 049 the header edited as JSON text (categories, relations, budget), with undo, the rule report updated (e.g. budget 0 names `budget`, Keep disabled);
  - 050 header text that is not JSON: a message beside the text; working copy, undo list and rule report unchanged;
  - 051 copy categories and relations from another context graph (only what is missing is added, what is present is named, undo removes the copy).
- **Tests to turn green:** TC-GA-042 to TC-GA-047 (A-230); EDIT's page tests (`tests/acceptance/graph_edit_page.test.mjs`, 13 incl. TC-GA-074, 075) and VIEW's (`graph_view_page.test.mjs`) stay green; the JS unit tests (`node --test "tests/js/*.test.mjs"`).
- **Touches:** EDIT's editor core in `graph_app/` where the profile is read: `edit-model.js` (types and fields from the profile; for `types_from: "header"` from the graph's own categories), `editor.js` and `edit-panel.js` (forms, the relation choice, the header text editor, the copy), `api.js` if a call for the other graph's header is needed; new unit tests under `tests/js/`. The part `contextEditing` in `specs/mia/architecture.sysml` (line ~393) gets its modules (`bash tools/check_sysml.sh`, `python3 -I tools/check_sysml_model.py .`).
- **Reuses (behaviour, not code):** round 06 of `prototype/g-v4` at `079eb7e9`: `graph_app_v2/edit-model.js` (`profileFor`, `relationsBetween`, `setHeader`, `copyDefinitions`) and its checks `proto_checks/cp28.test.mjs`, `cp29.test.mjs`. Rewrite test-first (plan-phase rule; prototype finding 3: copied code drifted).
- **Must not touch:** protected material; the workflow profile and EDIT's core behaviour (undo, keep, restore, conflicts, the start check of REQ-GA-090 with "Not checked yet.", the edit state of REQ-GA-017); the look per category and the legend (T-06); the backend (T-04's).
- **Mind:**
  - With D-656 a refused record shows in the rule report while editing; the page withholds Keep for it as for a broken rule (EDIT's path, REQ-GA-061/073).
  - Text from the header and from items is untrusted (TR-CONTEXT-009 is T-06's check, but write no `innerHTML` from data here either).
  - REPLAY plans page modules in the same N-5 (`goal/v4.replay`, history row; D-706 holds REQ-GA-091 to 139): no conflict expected in T-05's files, but keep changes to shared modules (`app.js`, `viewer.js`) small.
- **Done when:** TC-GA-042 to 047 green; EDIT's and VIEW's page tests and the JS unit tests green; the SysML checks clean; logged in `implementation-log.md` (findings with their tests; open questions for Verify).

## Notes
- No model step; the shared Ollama is not needed.
- Node 22.22.0 for the page checks; venv `/home/maldun/prog/Python/venvs/mia312/bin/python` for any Python check.
- After T-05: T-06 (look per category, content as text, TC-GA-048 to 050), T-07 (AC-1 end to end in Firefox, the smoke check, TC-GA-051).
- Numbers: next decision as left by T-04 (D-657 if unused; CONTEXT stays below D-660).

## Start prompt
```
Implement G-V4.CONTEXT T-05 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-context-t05.md, specs/mia/goals/G-V4.CONTEXT/plan.md (T-05),
specs/mia/amendments/A-230-note.md, the page interface note it extends, and implementation-log.md;
load dev-workflow and implement-phase. Check first that A-230 is installed, T-04 is done and TC-GA-042 to 047 are red;
stop if not. Do not push.
```
