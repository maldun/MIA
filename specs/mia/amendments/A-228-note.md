# A-228: a field list that contradicts itself is not in the field language (G-V4.CONTEXT T-01, 2026-11-29)

Status: **approved by the owner 2026-11-30 and installed (`59cb3dea`).** Staged in `specs/mia/amendments/A-228/`, installed by `bash tools/apply_amendment_a228.sh --do`.

- [X] A-228 approved by the owner (maldun). Date: 2026-11-30
- [X] Agreed for G-V4.EDIT (the field lists of the `kinds` answer use the field language; the editor's own lists are well formed). Date: 2026-11-30

From: D-652 (T-01 open question Q-1, `goals/G-V4.CONTEXT/implementation-log.md`). Builds on IF-301 v6 (A-225).

## Why
The v6 text says only that an unknown `input` is "not the field language". The mock accepted field lists that contradict themselves and built a schema that contradicts itself (`a` a string with properties) or one that is no schema (`above` `"0"`): then every step of that category is refused as `schema_break` `type` and rule C0 (`header`) says nothing, so the owner sees a refused step and no word about the category. T-01's `fields_to_schema` raises `ValueError` for these lists, so C0 names `categories.<id>`, as for an unknown `input` (D-652: keep the stricter reading). Only the answers of v6 operations for such lists change; no v1 to v5 answer changes, no golden value of 37 to 42 changes.

## Files (staged under `specs/mia/amendments/A-228/`, same paths as in the repository)
| File | What changes |
|---|---|
| `contracts/IF-301-graph-tables.md` | the field language: one paragraph naming the contradicting lists; golden 38: five lists that raise `ValueError`; decision 22; the v6 history row names A-228 |
| `tests/helpers/mocks/if_301_graph_tables_v6.py` | `fields_to_schema` raises in the same cases; the docstring's list of interpretations says the contract fixes it now |
| `tests/acceptance/contract/test_if_301_v6_context.py` | TC-IF-301-42 (golden 38): five subtests, each list raises `ValueError`, on the mock and the real side |

## Assertion changes
TC-IF-301-42 gets five new assertions (`assertRaises(ValueError)`); no existing assertion changes. Covered requirement unchanged: REQ-GTB-063 ("the JSON schema the field-language table of IF-301 v6 gives"; its criterion names golden 38).

## Evidence
Scratch copy of `goal/v4.context` at the T-01 commit, script run with `--do`: see the review-log entry D-652.
