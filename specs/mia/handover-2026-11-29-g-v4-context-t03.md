# Handover: G-V4.CONTEXT T-02 done, next T-03 (2026-11-29)

Follows `handover-2026-11-28-g-v4-context-red-tests-staged.md`. Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`. Supervised; one task per session.

## Done
- T-01 (`a2da1aa5`): IF-301 v6 in `graph_tables.py`: field language, `fields_to_schema`, `category_schemas`, `header_parts`, `budget_ok`, the header guard of `check_record`. A-228 (contradictory field lists, D-652) installed `59cb3dea`.
- T-02 (`95726791`): the eight rules of the context kind in `graph_rule_set.py`, reading the header with `graph_tables` (one description, D-633). The ten runs of TR-CONTEXT-007 all caught (`goals/G-V4.CONTEXT/implementation-log.md`, defects in `goals/G-V4.CONTEXT/tr-context-007-defects.json`).
- D-653 / A-229 (drafted `46abf554`, installed `4d4b35af`): REQ-RUN-047 and TC-RUN-049 admit `graph_tables.py` and `graph_rules.py` with jsonschema and referencing. Applied to the goal copy of RUN and to the node files of N-2.4.1 (the generator reads those first); model block regenerated.
- D-654: the context graphs of `tests/test_graph_model_context.py` carry a header and source notes.

## Red now, all for T-03 (the graph model drops a context graph's header)
| Check | File | Count |
|---|---|---|
| TC-WFM-189 to 191 | `tests/acceptance/test_context_graph_model.py` | 2 tests red (one turned green with T-02) |
| TC-WFM-174 | `tests/acceptance/test_core_context_and_history.py` (`test_workflow_rules_do_not_apply_to_a_context_graph`) | 1 |
| TC-WFM-177 | same file, `test_every_version_reads_back_as_saved` [files], [postgres] | 2 |
| TC-WFM-165, 169 | `tests/acceptance/test_core_save.py` (D-651) | 28 subtests |
| read-back (D-654) | `tests/test_graph_model_context.py`, `test_a_context_graph_reads_back_with_its_kind_and_history` | 2 subtests |

Red before CONTEXT too, also on `goal/v4` (not T-03's): `tests/acceptance/test_decide_guard.py`, `tests/acceptance/test_judge_calibration.py` (ImportError, relative import).

## T-03 (plan.md)
- Implements REQ-WFM-169 to 171, REQ-WFM-156 (changed criterion). Touches `graph_model.py` and `tests/test_graph_model_context.py` only; not the routes (T-04), no protected material.
- Where: `graph_model.py` line 30 `HEADER = ("context_graph_id", "testbench_id", "description")` is one tuple for both kinds; `_write` (line 106) and `read_graph` (line 131) copy only it. Per kind: `categories`, `relations`, `budget` for `context` (each optional; a header without them reads back without them, ASM-15, unless a requirement says otherwise: read REQ-WFM-169 to 171 first). The context step check (around line 95) gets `categories=graph_tables.category_schemas(graph)` of the graph's own header.
- Reference for the behaviour: `ContextGraphModel` of round 06 (`prototype/g-v4` at `079eb7e9`), not its code (prototype finding 3).
- Done when: the table above green; the CORE and RULES suites green (`tests/acceptance/test_core_*.py`, `test_rules_*.py`, the IF-301 contract suites); unit suite (`<venv> -m unittest discover -s tests`, about 10 min).

## Notes for the next session
- Venv `/home/maldun/prog/Python/venvs/mia312/bin/python` for every test.
- Don't run the acceptance loop and the unit suite at the same time: both write `mia.log`, and `test_checkout_untouched` then fails (alone it is green).
- Numbers: next free decision D-655, next amendment A-230.
- The changed REQ-RUN-047 is installed; its Status line is the owner's (Approved stays; History records the change).

## Next (the owner)
1. Push the branch (3 commits ahead of origin, plus this handover's commit): `git push -4 origin goal/v4.context`.
2. Start T-03 in a fresh session with:

```
Implement G-V4.CONTEXT T-03 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-context-t03.md, specs/mia/goals/G-V4.CONTEXT/plan.md (T-03)
and implementation-log.md; load dev-workflow and implement-phase. Next free decision number is D-655,
next amendment A-230. Do not push.
```
