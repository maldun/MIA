# A-229: the graph tables join the module boundary of the graph run (G-V4.CONTEXT T-02, 2026-11-29)

Status: **approved by the owner 2026-11-30 and installed (`4d4b35af`).** Staged in `specs/mia/amendments/A-229/`, installed by `bash tools/apply_amendment_a229.sh --do`.

- [X] A-229 approved by the owner (maldun). Date: 2026-11-30
- [X] Agreed for G-V4.GRAPHAPI.RUN (merged; REQ-RUN-047 is its requirement, the owner speaks for it). Date: 2026-11-29

From: D-653 (T-02 finding: the planned reuse of `graph_tables` in `graph_rule_set.py` breaks TC-RUN-049). Builds on A-190 (D-485) and IF-301 v6 (A-225).

## Why
REQ-RUN-047 (A-190, D-485) lets `graph_run.py` and `graph_rule_set.py` import only the standard library, networkx and each other, so the two files can be copied out of MIA. IF-301 v6's rule C4 checks a context step with `check_record("context_nodes", …, categories=category_schemas(graph))`, and T-01 wrote `header_parts`, `budget_ok` and `category_schemas` in `graph_tables.py` for T-02 to reuse, so the record guard and the rule report read the header the same way (D-633: one description). With that import TC-RUN-049 is red. Owner's choice (D-653): the boundary grows by `graph_tables.py` and `graph_rules.py` (which `graph_tables.py` imports) and their libraries `jsonschema` and `referencing` (already dependencies of MIA; nothing new is installed). Not chosen: a copy of the header and field checks inside the rule set (two descriptions), or context rules registered from another module (the report would depend on import order).

## Files (staged under `specs/mia/amendments/A-229/`, same paths as in the repository)
| File | What changes |
|---|---|
| `tests/acceptance/test_run_graph_order.py` | TC-RUN-049: `ALONE` admits `jsonschema`, `referencing`, `graph_tables`, `graph_rules`; the check reads the four modules (was two); docstring and Then line |
| `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` | REQ-RUN-047: text, rationale, acceptance criterion, history (Status line untouched: set by the owner) |
| `specs/mia/goals/G-V4.GRAPHAPI.RUN/test-spec.md` | TC-RUN-049: the table row and the scenario |
| `specs/mia/nodes/…/N-2.4.1-pipeline-runner/requirements.md`, `test-spec.md` | the same text, applied after the install (2026-11-29): RUN's merge had moved REQ-RUN-047 and TC-RUN-049 into the node files, which the model generator reads first; the draft named only the goal copies |

## Assertion changes
TC-RUN-049 checks two more modules against a wider list; the sound twin (`graph_model` is reported, TR-RUN-007) is unchanged. Covered requirement: REQ-RUN-047 (changed).

## Evidence
The staged test, run from its folder against the T-02 working tree (venv mia312): 6 tests OK. The installed one: TC-RUN-049 red on `['graph_tables']` for `graph_rule_set.py`.
