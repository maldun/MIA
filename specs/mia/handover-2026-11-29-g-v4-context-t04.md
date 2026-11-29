# Handover: G-V4.CONTEXT T-03 done, next T-04 (2026-11-29)

Follows `handover-2026-11-29-g-v4-context-t03.md`. Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`. Supervised; one task per session.

## Done
- T-03 (`c115bffc`): `graph_model.py` keeps the header of a context graph. `CONTEXT_HEADER = ("categories", "relations", "budget")`, each stored and read only when given (ASM-15); one helper `_header(graph, kind)` serves `_first_refusal`, `_write` and `read_graph`, so save and read cannot disagree. A workflow graph stores and reads its three fields as before (REQ-WFM-157). The context step check gets `categories=graph_tables.category_schemas(graph)` of the graph's own header (REQ-WFM-171).
- Unit tests, `tests/test_graph_model_context.py` (3 new): a changed relation alone makes a header version and no member version; a workflow graph keeps only its three header fields; the step check reads the graph's own categories.
- Green (reported): TC-WFM-189 to 191, TC-WFM-174, TC-WFM-177 [files], [postgres], TC-WFM-165, 169 (28 subtests), the D-654 read-backs; all of `tests/acceptance/test_core_*`, `test_rules_*`, `test_context_*`, the five IF-301 contract suites, `tests/test_graph*.py`, no skips. Unit suite: 2694 tests OK (4 skipped, 2 expected failures).
- No decision or amendment taken: next free D-655, A-230.

## Open question for Phase 4 (logged)
- TC-WFM-191 turned green with T-02: the rule `category` of the rule set refuses the step before the model's own record check runs. The model's check with the graph's categories is therefore not reachable through `save_graph`; its unit test calls `_first_refusal` directly. Whether that suffices as evidence for REQ-WFM-171 is Verify's call.

## T-04 is blocked: what must happen first
T-04 (plan.md: REQ-API-067, 068; TC-API-069, 070) depends on "T-03; EDIT's core merged". State on 2026-11-29:
- `goal/v4.edit`: Implement done (T-01 to T-07, `8880b2d2`), **Verify and Commit open**; its T-07 is not in `goal/v4`.
- The red tests TC-API-069, 070 do not exist yet: they belong to Plan step 4 part 2 (plan.md item 5), written against EDIT's modules and the IF-104 v3 mock after EDIT's merge.
- `goal/v4` is 2 commits ahead of this branch (docs only: `c26918c4`, `2eec307f`).

Order:
1. EDIT: Verify, then Commit into `goal/v4` (EDIT's own sessions).
2. Merge `goal/v4` into `goal/v4.context` (`git status` clean first; no other session's changes).
3. Plan step 4 part 2, in a session of its own: the page and API red tests (TC-API-069, 070, TC-GA-042 to 051) against EDIT's modules and the IF-104 v3 mock; installed by the owner; commit "plan: CONTEXT red tests, page".
4. T-04 in a fresh session.

## T-04 (plan.md)
- Implements REQ-API-067 (the `context` entry of the `kinds` answer: `editable` true, `types_from` `"header"`, `node_fields` with the required text `source`, `connection_fields` with the required choice `relation` (`list` `"relations"`) and the required text `source`, `rules` those of REQ-GTB-035) and REQ-API-068 (check and save of IF-104 v3 take `categories`, `relations`, `budget` when sent and keep the stored ones when not sent).
- Where: on `goal/v4.edit` the profile table is `graph_profiles.py` (`_CONTEXT` at line 40 is today `editable: False` with `CONTEXT_LATER`); the routes are in `graph_api_v2.py` (line ~321 reads `editable`). Change the `context` entry only.
- "Keep the stored ones when not sent" is the route's job: T-03's model stores exactly the keys it is given, so the route fills missing header keys from the newest stored version before it calls `save_graph`/the check.
- Must not touch: protected material; EDIT's routes and the record of changes (`change_header` is EDIT's, D-646 (1)).
- Done when: TC-API-069, 070 green; EDIT's IF-104 v3 contract suite green; CORE, RULES, CONTEXT backend suites still green; unit suite.

## Notes for the next session
- Venv `/home/maldun/prog/Python/venvs/mia312/bin/python` for every test.
- Don't run the acceptance loop and the unit suite at the same time (`mia.log`, `test_checkout_untouched`).
- Red before CONTEXT too, also on `goal/v4` (not CONTEXT's): `tests/acceptance/test_decide_guard.py`, `tests/acceptance/test_judge_calibration.py` (ImportError, relative import).

## Next (the owner)
1. Push the branch: `git push -4 origin goal/v4.context`.
2. Run steps 1 to 3 above. Then start T-04 with:

```
Implement G-V4.CONTEXT T-04 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-context-t04.md, specs/mia/goals/G-V4.CONTEXT/plan.md (T-04)
and implementation-log.md; load dev-workflow and implement-phase. Check first that EDIT is merged into goal/v4,
goal/v4 into this branch, and TC-API-069, 070 are installed; stop if not. Next free decision number is D-655,
next amendment A-230. Do not push.
```
