# A-334: `duplicate_connection` compares the relation type too (G-V4.REVIEWCTX, 2026-12-19)

Status: **Approved** (owner, 2026-12-19; code and REQ-GTB-044 installed in 4f9ec22e; IF-301 rule 4 not yet changed: owner's choice v6 or v7). Changes a Verified requirement (REQ-GTB-044) and the protected contract IF-301.

## Finding
Slice 1 of REVIEWCTX: the context builder read `review-2026-11-29-...-devops-2.md` and proposed 244 items. The store refused the whole graph (`saved False`, rule `duplicate_connection`, connections `c1797701043.e43` and `.e53`), so nothing was written for `ctx.review`.

Cause: the rule's key is (from, to, `data.role`, `data.as`) (`graph_rule_set.py:168`). A context connection carries its relation type in `data.relation`, which is not in the key, so "A causes B" and "A is part of B" look identical. `context_builder.saved_version` (line 519) already treats a connection as the same only if from, to **and relation** are equal, so the builder and the rule disagree. Every later document that proposes two relation types between the same two items fails the same way.

## What changes
| Where | Now | Proposed |
|---|---|---|
| REQ-GTB-044, text | "repeats the ID, or the start, end, role and name, of an earlier connection" | "... or the start, end, role, name and relation type (`data.relation`)" |
| REQ-GTB-044, rationale and criterion | two connections that differ only in `as` are not duplicates | the same for `relation`; example: `c1` to `c2` with `relation` `causes` and `part of` gives no item, `causes` twice names the second |
| `contracts/IF-301-graph-tables.md`, rule 4 and the definition of "identical" (line 62, 71) | start, end, role, name | add the relation type; the version stays v6 or becomes v7: **owner's choice** (no consumer reads the key; workflow graphs have no `relation`, so `None == None` and their results do not change) |
| `graph_rule_set.py:168` (after approval) | key of four values | key of five: add `_data(edge).get("relation")` |

No change to TC-GTB-042 (its three examples stay true). No other protected test changes.

## Test (red, written first)
`tests/test_graph_rule_set.py::RuleSetUnit::test_two_relation_types_between_the_same_two_steps_are_not_duplicates` (REQ-GTB-044). It fails now (`duplicate_connection` is reported for `causes` and `part of`); all other 15 tests of the module pass. It is an ordinary unit test, not a protected one.

## After approval
1. The owner installs the text changes (requirement, contract) and ticks below.
2. One-line fix in `graph_rule_set.py`; the test turns green; run `tests/test_graph_rule_set.py`, `tests/test_graph_model_rule_set.py`, `tests/test_context_builder.py` and the acceptance rule tests.
3. Repeat the slice 1 run (`ctx.review` and any graph that was refused); the finished first run's proposals for refused graphs are lost.

## Approval
- [x] A-334 approved by the owner (Mal'Dun Finsterschreck, 2026-12-19)
