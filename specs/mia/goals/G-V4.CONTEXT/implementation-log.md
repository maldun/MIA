# Implementation log: G-V4.CONTEXT

Goal: G-V4.CONTEXT   Line of work: goal/v4.context   Supervision: supervised

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 IF-301 v6 in the graph tables | done | (this commit) | TC-GTB-055 to 062 (`tests/acceptance/test_context_graph_tables.py`, 8 of 8; TC-GTB-062: 0 differences on 1,527 steps, recorded counts unchanged); TC-IF-301-41, 42, 46 real side (`contract/test_if_301_v6_context.py`; 43 to 45 stay red for T-02); new `tests/test_graph_field_language.py` (11); the IF-301 v1 to v5 suites green except the registry check of `test_if_301_v4_rule_set.py` (TC-IF-301-27, the eight rules: T-02); `tests/test_graph*.py` and the RUN acceptance scripts green; unit suite (`unittest discover -s tests`) 2687 tests OK | Red as planned: `test_rules_rule_set.py` 1 (registry, T-02); `test_context_graph_model.py` 3 and TC-WFM-174 (T-03); the 30 read-backs of D-651 (TC-WFM-165, 169: 28 subtests in `test_core_save.py`; TC-WFM-177: 2), counted exactly, until T-03. Demonstrator prints `{'rule': 'schema_break', 'detail': 'toolbox_id'}` |

## T-01 notes
- `TYPE_SCHEMAS` is now derived from `TYPE_FIELDS` (the field lists of the fixed list) with `fields_to_schema(..., closed=True)`, so the field list is the one description (HR-002, D-633). The order of the fields keeps the order of `required` of v5: a step lacking `toolbox_id` and `stop` still names `toolbox_id` (unit test).
- `header_parts(header)` gives every part rule C0 names, in order; `check_record("graphs", ...)` of kind `context` names the first, then `budget` (`budget_ok`). The member checks of v3 come first, as the v6 mock does. Both are for T-02 to reuse (`graph_rule_set.py`), so the record guard and the rule report cannot disagree.
- Reused the behaviour of `graph_context_proto.py` at `079eb7e9`, rewritten test-first (unit tests first, red on `ImportError` of `header_parts`).

## Open questions for Phase 4
- **Q-1 (stricter than the v6 mock, where the contract text is short; decided D-652: keep, A-228 drafted).** `fields_to_schema` raises `ValueError` (so `category_schemas` leaves the category out and C0 names `categories.<id>`) also for: a field whose path goes through another field (`a` text and `a.b`), a field described twice (including a field named `type`), `options` that is not a list, `above` that is not a finite number. The v6 mock accepts these and builds a schema that contradicts itself (`a` a string with properties) or that is no schema (`above` `"0"`, which `check_record` then refuses as `schema_break type` for every step). No golden example or acceptance check covers them; the contract says only that an unknown `input` is "not the field language". Proposed: record it as an interpretation in the next IF-301 amendment (and the mock's list), or relax to the mock's reading if the owner prefers.
