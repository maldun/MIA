# Handover: G-V4.CONTEXT Plan step 4, part 1 staged (2026-11-28)

Follows `handover-2026-11-28-g-v4-context-red-tests.md`. Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`.

## Done
- `goal/v4` (with RUN) merged into `goal/v4.context` (merge `2d7e7503`); one conflict in `specs/mia/architecture.sysml`, two doc comments where RUN and CONTEXT each added lines: both kept, RUN's first. `tools/check_sysml.sh` and `tools/check_sysml_model.py` clean.
- IF-301 v5 as merged equals the base A-225 was written on (the diff of the two texts shows only A-225's additions): no rebase.
- Staged in `specs/mia/amendments/A-225/tests/` (tree layout of the repository):
  - new: `tests/acceptance/contract/test_if_301_v6_context.py` (TC-IF-301-41 to 46, mock and real side), `tests/helpers/mocks/if_301_graph_tables_v6.py`, `tests/helpers/context_graphs.py` (ctx.lookup and ctx.other copied from 079eb7e9, TR-CONTEXT-002; the generator of TR-CONTEXT-003), `tests/acceptance/test_context_graph_tables.py` (TC-GTB-055 to 062, with the recorded counts), `tests/acceptance/test_context_rule_set.py` (TC-GTB-063 to 069), `tests/acceptance/test_context_graph_model.py` (TC-WFM-189 to 191)
  - changed (TR-CONTEXT-008): `tests/helpers/mocks/if_301_graph_tables_v4.py`, `tests/helpers/rules_graphs.py` (`sound_context`), `tests/acceptance/contract/test_if_301_v4_rule_set.py`, `tests/acceptance/test_rules_rule_set.py`, `tests/acceptance/test_core_context_and_history.py` (TC-WFM-174's fixture). `tests/test_graph_rule_set.py` is free and changes in T-02.
- Stubs in `graph_tables.py`: `fields_to_schema`, `category_schemas` raise `NotImplementedError` (T-01 builds them).
- `tools/apply_amendment_a225.sh` (dry run without `--do`). Red state on a scratch copy: `plan.md`, "State at the red commit".

## Hand recalculation (plan-phase step 4)
Golden 39: the header lists only `topic` and the relation `about` (topic to topic), budget 2000. `c1` has the category `claim`, not in the header: `category ["c1"]`. Budget 2000 is a finite number above 0: no item. Source notes: `t1` "book p. 3" and `e1` "own note" have text, `c1` has `""`: `source_note ["c1"]`. `e1` uses the listed `about` from `t1` (topic) to `t1` (topic), allowed: no item. Rules 1, 3, 4: unique IDs, both ends exist, one connection: no item. In the order of REQ-GTB-035 (category 5th, source_note 7th): `[category ["c1"], source_note ["c1"]]`, as TC-IF-301-43 expects.

## Open, for the owner before the install
1. **Protected tests outside TR-CONTEXT-008 break with the eight rules.** On the scratch copy, with the v6 rule set laid over `graph_rule_set`, these protected tests save context graphs without categories or source notes and are refused: `tests/acceptance/test_core_save.py` (23 failures), `test_core_context_and_history.py` (7 besides TC-WFM-174), `test_core_both_stores.py` (2), `test_rules_save.py` (2), `test_transfer_backend.py` (8), `test_transfer_interrupt.py` (3), `test_transfer_move.py` (7), `test_transfer_sets.py` (5), `test_transfer_sync.py` (11); probably also the fixture `tests/fixtures/graphs/context.cp13.json` and `tests/helpers/transfer_stores.py`. TR-CONTEXT-008 allows only five files and TC-WFM-174's fixture, so T-02 and T-03 could not finish with the v1 to v5 suites green. A decision is needed (for example: widen TR-CONTEXT-008 and A-225's test amendment to these fixtures, or keep the old context graphs valid some other way); not staged here.
2. **TC-GTB-056 against REQ-GTB-062.** The test spec gives `ctx.lookup`'s header for all five cases, but `ctx.lookup` has a category `claim`, so a relation to `claim` is well formed there. The staged test uses golden 37's header for that one case, as REQ-GTB-062's acceptance criterion does. Likewise TC-GTB-055, TC-WFM-189 and 190 set `ctx.lookup`'s budget to 2000 as their scenarios say (the fixture has 800).
3. The mock fixes some details the contract text leaves open (list in the mock's docstring): a category without `fields` has an empty field list; a malformed category's ID still counts for `from`/`to` of a relation; an unlisted relation is named whatever its ends are.

## Next (the owner)
1. Decide items 1 and 2 above (or install as is and amend later).
2. `bash tools/apply_amendment_a225.sh` (look), then `bash tools/apply_amendment_a225.sh --do`.
3. `git add` the installed paths and commit "plan: A-225 installed (red tests of CONTEXT, backend)".
4. Push: `git push -4 origin goal/v4.context`.
5. Part 2 (page and API red tests) after EDIT's core is merged into `goal/v4` and into this branch (handover of the red tests, "Part 2").
