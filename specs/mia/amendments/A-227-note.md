# A-227: the older context fixtures keep the eight rules of the context kind (G-V4.CONTEXT Plan step 4, 2026-11-29)

Status: **approved by the owner 2026-11-28 and installed (`d73f714f`).** Staged with A-225's test amendment in `specs/mia/amendments/A-225/`, installed by the same script (`tools/apply_amendment_a225.sh --do`, extended for A-227).

- [X] A-227 approved by the owner (maldun), together with TR-CONTEXT-008's new text. Date: 2026-11-28

From: D-649 (open item 1 of `handover-2026-11-28-g-v4-context-red-tests-staged.md`). Builds on IF-301 v6 (A-225).

## Why
With the eight rules of the context kind (REQ-GTB-035 changed, IF-301 v6), every context graph needs its categories and relations in its header, a source note on every step and connection and a listed relation on every connection. The context graphs of earlier goals' protected checks have none of these, so 68 checks failed on a scratch copy with the v6 rule set laid over `graph_rule_set` (D-649). The fix is in the data the checks save, not in what they check: each graph gets a header, relations and source notes that keep the eight rules, so every check still meets only the rule or behaviour it is about.

## Files (staged under `specs/mia/amendments/A-225/`, same paths as in the repository)
| File | What changes | Why |
|---|---|---|
| `tests/fixtures/graphs/context.cp13.json` | header: categories `claim` (text), `source` (url), `note` (text), each field required; relations `supports` and `refutes` (source to claim), `noted_in` (claim to note); budget 2000. A source note on the three steps and two connections; `e2` gets the relation `noted_in` | the shared context fixture of CORE and TRANSFER (TR-CORE-004); TC-WFM-164 to 169, 177 and the sample store of the TRANSFER checks save it. `refutes` because TC-WFM-177 retags `e1` to it |
| `tools/make_core_fixtures.py` | `CONTEXT_CP13` as above | the generator of the fixture; `--check` reports "fixtures unchanged (17 graphs)" after the install (the other 16 fixtures are byte for byte the same) |
| `tests/fixtures/graph_view/graphs.json` | `ctx.small`: categories `concept`, `source`, `data` (an open text field `text`), relation `supports` (source to concept); a source note on the three steps and the connection; `e1` keeps `role` and gets `relation` `supports` | VIEW's server seeds it through the graph model (`graph_view_data.seed`), which the eight rules refused, so no browser check or smoke check of VIEW could start. The category `data` keeps A-175's case (a step whose type is a workflow type); the page test still sees the boxes concept, data, source |
| `tests/acceptance/test_core_context_and_history.py` | the helper `context_graph` adds the header (open categories claim, source, note; relations `supports` and `about`); `step` adds the source note; new helper `context_connection` (relation and source note) for the context connections of TC-WFM-170 and 173; TC-WFM-177's helper `_retag_support_connection` changes only the relation of `e1` and keeps its source note. Includes A-225's change of TC-WFM-174 | the context graphs written in the file; TC-WFM-173's three cases must still name only `["claim"]`, `["e1"]`, `["e1"]` (open categories without a required field, `about` in both directions, so no category or relation item joins them) |
| `tests/acceptance/test_core_both_stores.py` | `category` adds the source note; new `CONTEXT_HEADER` (open categories claim, source; relation `about` between them) and `context_edge` (relation and source note) for the three context graphs of TC-GTB-036 | the same three cases on both stores still name only `s1`, `e1`, `e1` |
| `tests/acceptance/test_rules_save.py` | the two context graphs of TC-WFM-184 pass through A-225's `rules_graphs.sound_context` | each case still gives exactly its one rule item (`duplicate_connection ["e2"]`, `step_identity [""]`) |

Not changed: `tests/helpers/transfer_stores.py` (it only loads `context.cp13`; the TRANSFER checks pass with the new fixture), `tests/helpers/core_stores.py`, the smoke checks (`smoke_core_graphs.py`, `smoke_transfer.py` read the new fixture as it is).

## Assertion changes
None. No expected value, count or comparison of a check changes; only the graphs the checks build or load.

## For the owner (one decision before the install)
Today's graph model drops the header of a context graph on save and read (T-03 of CONTEXT builds keeping it, REQ-WFM-169, 170). So the exact read-backs of `context.cp13` cannot pass on today's code once the fixture has a header, with the v5 rules and with the v6 rules alike: TC-WFM-165 and TC-WFM-169 (28 subtests, the context saves of `test_core_save.py`) and TC-WFM-177 (2 subtests, files and PostgreSQL) are red from the install until T-03, beside TC-WFM-174 (red until T-03 already with A-225). They are not weakened and need no change of meaning: with the header kept (T-03 simulated on the scratch copy) they pass with the v5 and with the v6 rules. T-03's "Done when" (the CORE and RULES suites green) already asks for them. Options:
1. Accept them as red until T-03 and name TC-WFM-165, 169, 177 in T-03's "Tests to turn green" (the agent's recommendation: no extra task, the order of T-01 to T-03 stays).
2. Move the header keeping of `graph_model.py` (the `_write` and `read_graph` part of T-03) before T-02: with the v5 rules and the header kept, every check is green (scratch evidence below), so nothing older is red at any task boundary; costs a change of the approved task cut.
Not possible without weakening: comparing the read-back without the header (it would hide a lost header after T-03).

## TR-CONTEXT-008, proposed text (changed in `goals/G-V4.CONTEXT/test-requirements.md`, Status Draft)
Applies to: TC-GTB-063, TC-WFM-174, TC-IF-301-41 to TC-IF-301-46; since A-227 also the checks that save or read the older context fixtures: TC-WFM-164 to TC-WFM-170, TC-WFM-173, TC-WFM-175, TC-WFM-177, TC-GTB-036, TC-WFM-184, the TRANSFER checks TC-SLY-009 to TC-SLY-040 and TC-API-060 to TC-API-067 (the sample store with `context.cp13`), the VIEW checks that seed `ctx.small`.

Text: The protected checks of v1 to v5 shall be unchanged except the files A-225's test amendment names (`tests/acceptance/test_rules_rule_set.py`, `tests/acceptance/contract/test_if_301_v4_rule_set.py`, `tests/helpers/mocks/if_301_graph_tables_v4.py`, `tests/helpers/rules_graphs.py`, the free `tests/test_graph_rule_set.py`, and TC-WFM-174's fixture) and the older context fixtures A-227 names (`tests/fixtures/graphs/context.cp13.json` with its generator `tools/make_core_fixtures.py`, the graph `ctx.small` of `tests/fixtures/graph_view/graphs.json`, and the context graphs written in `tests/acceptance/test_core_context_and_history.py`, `tests/acceptance/test_core_both_stores.py` and `tests/acceptance/test_rules_save.py`). A-227 adds to those context graphs only a header (categories, relations, budget), relations and source notes, and changes no expected value; all of them change only by these amendments, written outside the implementing session.

Verified by: the diff of the protected folders and of the two fixture files against `plan-baseline-context` at Verify.

## Also in this session (D-650)
TC-GTB-056 (staged `tests/acceptance/test_context_graph_tables.py`): all five cases use `ctx.lookup`'s header; the case "a relation to a category the header lacks" adds the relation `mentions` from `claim` to `person` (`ctx.lookup` has claim, source, topic; `person` is a category of `ctx.other` only), so the unknown category is the one cause. Hand check: C0 finds `person` in no category of the header, part `relations`, so `check_record("graphs", …)` gives `schema_break` `relations`. On the scratch copy: red today by assertion (`None != {'rule': 'schema_break', 'detail': ...}`, five subtests; the header check accepts every header), green with the v6 mock laid over `graph_tables`.

## Scratch evidence (2026-11-29, `/home/maldun/.claude-work/jobs/380e92d6/tmp/`, venv mia312)
Copies of `goal/v4.context` at `43bb22ae` with this session's staged files: `scratch-a227-final` (installed with `tools/apply_amendment_a225.sh --do`: A-225 and A-227) and `scratch-a227-base` (the same script without A-227's files, i.e. A-225 only). Modes: v5 = today's code; v6 = the v6 mock's rule set laid over `graph_rule_set` for context graphs (`patch-a227/sitecustomize.py`, as the previous session's `patch/`); +T-03 = besides, the graph model keeps and reads back `categories`, `relations` and `budget` (scratch module `patch-a227/graph_model_t03.py`, three lines).

Failures of the checks fed by the older context fixtures (acceptance scripts; "ok" = the whole script green):

| Script | v5 base | v5 A-227 | v6 base | v6 A-227 | v6+T-03 base | v6+T-03 A-227 | v5+T-03 A-227 |
|---|---|---|---|---|---|---|---|
| `test_core_save.py` | ok | 28 (TC-WFM-165, 169: read-back) | 23 | 28 (the same read-backs) | 23 | ok | ok |
| `test_core_context_and_history.py` | 1 (TC-WFM-174, A-225) | 3 (TC-WFM-174; TC-WFM-177 ×2) | 8 | 3 (the same) | 7 | ok | ok |
| `test_core_both_stores.py` | ok | ok | 2 | ok | 2 | ok | ok |
| `test_rules_save.py` | ok | ok | 2 | ok | 2 | ok | ok |
| `test_transfer_backend.py`, `_interrupt`, `_move`, `_sets`, `_sync` | ok | ok | 8, 3, 7, 5, 11 | ok | 8, 3, 7, 5, 11 | ok | ok |
| `test_graph_view_browser.py` (Firefox; the server seeds `ctx.small`) | ok | ok | 8 | ok | 8 | ok | ok |
| `test_view_backend.py`, `graph_view_page.test.mjs` (15), `tests/js` (233) | ok | ok | ok | ok | ok | ok | ok |

- All 84 acceptance scripts were run in each mode on both copies; apart from the rows above, base and A-227 give the same summary line, except one failure of `contract/test_if_101_chat_api.py` in "v6 base" only (the chat API, no graph; not reproduced in the other five runs).
- Red on both copies in every mode, not caused by A-227: A-225's red tests (until T-01 to T-03; with v6+T-03 only the graph-table parts of T-01 stay red: the v6 suite's real side, TC-GTB-056 to 062, and `test_rules_rule_set.py`, `contract/test_if_301_v4_rule_set.py`), and the scratch copy's surroundings: `test_graph_loader.py`, `test_run_graph_order.py`, `test_stored_graph_run.py` (no `.git` in a copy, TR-RUN-002; green in the worktree) and `test_decide_guard.py`, `test_judge_calibration.py` (`behaviour.FUNCTIONS`, the same in the worktree).
- Unit suite (`-m unittest discover -s tests`): v5 base and v5 A-227 both 2676 tests, 1 failure (`test_smoke_in_stack`: no `.git` in a copy). v6+T-03: base 44 failures and 3 errors (35 in `test_graph_store_transfer.py`, which builds the sample store from `context.cp13`; 8 in `test_graph_model_context.py`; 1 each in `test_graph_model_rule_set.py`, `test_graph_rule_set.py`, `test_smoke_in_stack`, `test_checkout_untouched` (a file of a parallel run)); A-227 8 failures and 3 errors: `test_graph_model_context.py` 8, `test_graph_model_rule_set.py` 1, `test_graph_rule_set.py` 1, `test_smoke_in_stack` 1. Those three are free unit tests with context graphs of their own: T-02 changes `test_graph_rule_set.py`, T-03 `test_graph_model_context.py`; `test_graph_model_rule_set.py` (1 check, a context graph refused by the context rules only) is named by no task yet and needs a line in T-02 or T-03 (free, no amendment).
- `tools/make_core_fixtures.py --check` after the install: "fixtures unchanged (17 graphs)". `test_doc_check.py --tests-dir tests/acceptance`: 366 errors before and after (no new one). `trace_check.py`: 585 errors, 1016 warnings, as before.
- Before A-227 (the previous session's count, D-649): 68 failures in the nine files with v6; this session's "v6 base" column gives 69 in the nine files (TC-WFM-174 counted: `test_core_context_and_history.py` 8 rather than 7) and finds the 8 VIEW browser checks besides.
