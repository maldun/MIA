# Handover: G-V4.CONTEXT T-03 done, next T-04 (2026-11-29)

Follows `handover-2026-11-29-g-v4-context-t03.md`. Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`. Supervised; one task per session.

## Done
- T-03 (`c115bffc`): `graph_model.py` keeps the header of a context graph. `CONTEXT_HEADER = ("categories", "relations", "budget")`, each stored and read only when given (ASM-15); one helper `_header(graph, kind)` serves `_first_refusal`, `_write` and `read_graph`, so save and read cannot disagree. A workflow graph stores and reads its three fields as before (REQ-WFM-157). The context step check gets `categories=graph_tables.category_schemas(graph)` of the graph's own header (REQ-WFM-171).
- Unit tests, `tests/test_graph_model_context.py` (3 new): a changed relation alone makes a header version and no member version; a workflow graph keeps only its three header fields; the step check reads the graph's own categories.
- Green (reported): TC-WFM-189 to 191, TC-WFM-174, TC-WFM-177 [files], [postgres], TC-WFM-165, 169 (28 subtests), the D-654 read-backs; all of `tests/acceptance/test_core_*`, `test_rules_*`, `test_context_*`, the five IF-301 contract suites, `tests/test_graph*.py`, no skips. Unit suite: 2694 tests OK (4 skipped, 2 expected failures).
- No decision or amendment taken: next free D-655, A-230.

## Open question for Phase 4 (logged)
- TC-WFM-191 turned green with T-02: the rule `category` of the rule set refuses the step before the model's own record check runs. The model's check with the graph's categories is therefore not reachable through `save_graph`; its unit test calls `_first_refusal` directly. Whether that suffices as evidence for REQ-WFM-171 is Verify's call.

## T-04 is blocked: what must happen first (updated 2026-11-29, after EDIT's Verify)
T-04 (plan.md: REQ-API-067, 068; TC-API-069, 070) depends on "T-03; EDIT's core merged". State:
- `goal/v4.edit`: T-01 to T-08 done; Verify and re-verify done, report signed by the owner (`b28ce4e5`); **Commit in progress** (handover `handover-2026-11-29-g-v4-edit-commit.md` on that branch). Not in `goal/v4` yet.
- What EDIT's Verify changed that T-04 meets:
  - **A-213** (installed `20974169`, approved `6cab4776`): IF-104 v3 states that a `change_header` entry plays back only for `description` or a header field of the stored kind, only from its stored `before`, else 422 `changes_do_not_match`; with several header fields sent, the first in the order `categories`, `relations`, `budget` is named. Both v3 mocks follow it. For a context graph these are exactly REQ-API-068's three fields.
  - **TD-120** (D-680, D-684, signed `e98798a5`): route 8 reports only the rule set; a record-check refusal (since IF-301 v6 also an empty `toolbox_id`, REQ-GTB-067) shows first on Keep. Its trigger is **CONTEXT's T-04 Plan** (Plan step 4 part 2 below) or 2026-12-31: the owner decides there whether route 8 gets the record check now. T-04 must not build TD-120's target unless that decision says so.
  - EDIT's deferral block is TD-120 to TD-129; MIGRATION holds TD-100 and up (D-560). CONTEXT has no TD block yet: ask the owner before taking one.
- The red tests TC-API-069, 070 do not exist yet: Plan step 4 part 2 (plan.md item 5), against EDIT's modules and the IF-104 v3 mock **as changed by A-213**.

Order:
1. EDIT's Commit into `goal/v4` (the owner merges).
2. Merge `goal/v4` into `goal/v4.context` (`git status` clean first). Expected conflict in `graph_model.py`, `read_graph`: EDIT's `_member_tables` / `_pinned` and the unknown-kind line `kind = {} if data["kind"] == "workflow" else {"kind": data["kind"]}` against T-03's `**_header(data, data["kind"])` in the return. Keep both: EDIT's member lookup and kind line, T-03's `_header` (an unknown kind reads with the three base fields only). Then `tests/test_graph_model_context.py`, the CORE and CONTEXT suites and EDIT's `tests/acceptance/test_edit_backend.py` (REQ-WFM-172) green. Other conflicts likely in `architecture.sysml` (generated block: regenerate) and `review-log.md` (both sides append rows: keep both).
3. Plan step 4 part 2, in a session of its own: the page and API red tests (TC-API-069, 070, TC-GA-042 to 051) against EDIT's modules and the IF-104 v3 mock; the owner's decision on TD-120's trigger; installed by the owner; commit "plan: CONTEXT red tests, page".
4. T-04 in a fresh session.

## T-04 (plan.md)
- Implements REQ-API-067 (the `context` entry of the `kinds` answer: `editable` true, `types_from` `"header"`, `node_fields` with the required text `source`, `connection_fields` with the required choice `relation` (`list` `"relations"`) and the required text `source`, `rules` those of REQ-GTB-035) and REQ-API-068 (check and save of IF-104 v3 take `categories`, `relations`, `budget` when sent and keep the stored ones when not sent).
- Where: on `goal/v4.edit` the profile table is `graph_profiles.py` (`_CONTEXT` at line 40 is today `editable: False` with `CONTEXT_LATER`); the routes are in `graph_api_v2.py` (line ~321 reads `editable`). Change the `context` entry only.
- "Keep the stored ones when not sent" is the route's job: T-03's model stores exactly the keys it is given, so the route fills missing header keys from the newest stored version before it calls `save_graph`/the check.
- Must not touch: protected material; EDIT's routes and the record of changes (`change_header` is EDIT's, D-646 (1); its v3 playback rules are A-213's); TD-120's target unless the owner decided it at step 3.
- Done when: TC-API-069, 070 green; EDIT's IF-104 v3 contract suite green; CORE, RULES, CONTEXT backend suites still green; unit suite.

## Notes for the next session
- Venv `/home/maldun/prog/Python/venvs/mia312/bin/python` for every test.
- Don't run the acceptance loop and the unit suite at the same time (`mia.log`, `test_checkout_untouched`).
- Red before CONTEXT too, also on `goal/v4` (not CONTEXT's): `tests/acceptance/test_decide_guard.py`, `tests/acceptance/test_judge_calibration.py` (ImportError, relative import).

## Next (the owner)
1. Push the branch: `git push -4 origin goal/v4.context`.
2. Run steps 1 to 3 above (step 2 can be a session of its own; tell it the conflict notes of step 2). Then start T-04 with:

```
Implement G-V4.CONTEXT T-04 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-context-t04.md, specs/mia/goals/G-V4.CONTEXT/plan.md (T-04)
and implementation-log.md; load dev-workflow and implement-phase. Check first that EDIT is merged into goal/v4,
goal/v4 into this branch, TC-API-069, 070 are installed, and the owner's TD-120 decision is recorded; stop if not. Next free decision number is D-655,
next amendment A-230. Do not push.
```
