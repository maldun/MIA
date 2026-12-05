# Follow-up proposal: the builder logs how a passage deviates from the source (draft, 2026-12-05)

Status: **proposal, nothing applied**. Source: the owner's wish while marking TC-CGB-054 ("add the verbatim check to the workflow the builder uses, to autocheck if a deviation from the source was identified and to log it"). Decisions (questionnaire, 2026-12-05, both as recommended): (1) a passage that leaves words out stays **refused**; the check only reports what it accepts; (2) a **record field and a run event**, as a **follow-up** after V-12 and V-15, so the Verify of BUILDER does not restart. Proposed by Claude Sonnet 5.5 (the verifying session); the numbers come from the shared register (`REQ-CGB-048`, `REQ-CGB-049`, `TC-CGB-057`, `TC-CGB-058`, `TC-GA-211`, reserved 2026-12-05). **Not allocated:** the amendment number (A-block of the owner, BUILDER's is used up) and the decision number.

## What the code does today (read, not changed)
`context_builder.check` accepts a proposal when `norm(quote) in norm(text)` (`norm` lower-cases, turns `-`, `_` and every other non-word character into a space) and the name checks hold. So a passage that differs from the document only in case, punctuation or markdown characters is accepted, and **the record does not say so**; a passage with words left out is refused as `quote_not_in_document`. On the TC-CGB-054 sample: 117 of 120 passages are verbatim, 3 differ only in characters (`classify.py` of `sample-054/`).

## Requirements (EARS, draft)
### REQ-CGB-048 – Each passage of an accepted proposal says whether it is verbatim
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1   Group: DC   Parent: HR-012 (NFR-23)   Priority: Should   Status: Draft
- Text: The check step of the Context-graph builder shall give each passage of every accepted proposal a `passage_match`: `verbatim` when the passage stands in the document as given, runs of white space aside, otherwise `changed` with the characters in which it differs from the document (case, punctuation, other characters).
- Rationale: the comparison of REQ-CGB-014 to 017 is deliberately loose; the owner can skip the check of verbatim passages and look at the changed ones (marking of TC-CGB-054, 2026-12-05). A passage with words left out is still refused (REQ-CGB-016, 017 unchanged).
### REQ-CGB-049 – The run records the deviations
- Text: When the check step ends, the Context-graph builder shall record one event of kind `quote_check` in the run's events with the number of passages per `passage_match` and the ids of the proposals that have a changed passage.
- Rationale: as REQ-CGB-037 for the read stage; the run log and `run_explain.py` then show a drift of the model's quoting over runs.

## Contract, code and tests (what the amendment would touch)
| Part | Change |
|---|---|
| IF-107 (`contracts/IF-107-builder-result.md`, v0 to v1) | a proposal object gets `passage_match`: a list parallel to `passages`, each `{"match": "verbatim" or "changed", "changes": [text, ...]}` (`changes` empty for `verbatim`); rule 5: same length as `passages`. Mock `tests/helpers/mocks/if_107_builder_result.py` and the contract suite follow. |
| `context_builder.py` | `check` stays as it is; a function next to it gives the match of a passage (exact comparison after squashing white space; for `changed` a character diff, as `sample-054/classify.py` shows it); `node_check_chunk` or `node_merge` attaches it; a new node or the merge step emits the `quote_check` event through `common_operations` as `context_read` is (`_event`). |
| Saved mark | the proposed mark `{run, document, sha256, passages, original}` (D-942 (1), A-303) gets `passage_match`, so the editor can show it. |
| Editor (`graph_app/editor.js`, source panel) | a changed passage is shown as "changed" with its differing characters; verbatim shows nothing extra (TC-GA-211). |
| Tests (protected, by amendment) | **TC-CGB-057** (unit, exact): a verbatim passage, one differing in case and punctuation, one in markdown characters: `passage_match` and `changes` as stated; a passage with a word left out stays refused `quote_not_in_document`; a proposal with two passages gets two entries. **TC-CGB-058** (integration, through Core): a build leaves one `quote_check` event in the run's events with the counts and ids. **TC-GA-211** (JS): the source panel of a proposed item shows a changed passage and its characters, a verbatim one nothing. The existing tests for REQ-CGB-014 to 018 and TC-CGB-003 (record shape) stay green. |
| Task | one task T-10 of BUILDER after V-12 and V-15 (Implement test first), then a short re-Verify of the fix commits. |

## Effect on TC-CGB-054
None now: the sample uses `classify.py` of `sample-054/`. Once the field exists, the exemption of items becomes the field (`verbatim` or `changed`) and `classify.py` goes.

## For the owner
1. An amendment number and a decision number from your blocks (also needed for V-12 and the one-line REQ-CGB-037 amendment).
2. Whether `changed` should also be marked in the editor beside the proposed mark (TC-GA-211) or only logged.
