# Implementation log: G-V4.BUILDER

Goal: G-V4.BUILDER   Line of work: goal/v4.builder   Supervision: supervised

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 | done | e12db789 | REQ-CGB-029 run (D-882) | items and relations 13 of 13; definitions and facts not reproduced (D-882, D-884) |
| T-02 | done | (this commit) | TC-CGB-005 to 011, 013 to 016, 052; `tests/test_context_builder.py` | TC-CGB-012 needs `build` (T-03); planted defects below; A-297 drafted |

## Findings
| Finding | Task | Covered by test |
|---|---|---|
| The planted defect "the name check against the chunk instead of the document" (TR-BUILDER-009) is caught by no check: every scripted quote lies in its own chunk | T-02 | TC-CGB-052 edge, A-297 (drafted) |
| A reply whose proposal lacks a required field would crash option 1's checks (KeyError); the builder refuses the chunk as bad_reply | T-02 | `tests/test_context_builder.py` |

Planted defects of T-02 (`tools/plant_defects.py specs/mia/goals/G-V4.BUILDER/defects/t02-checks.json`, 2026-12-01): names compared by case
and spaces only -> TC-CGB-013; quote without normalisation -> TC-CGB-014; item quote without its name -> TC-CGB-015; one relation end only ->
TC-CGB-016; check against the chunk -> NOT CAUGHT before A-297, caught by the A-297 test on a scratch copy.

## Plan amendments
### A-297: TC-CGB-052 checks a quote from another chunk (REQ-CGB-028, REQ-CGB-014, TR-BUILDER-009)
- Found in: T-02
- Problem: TR-BUILDER-009's defect "the name check against the chunk" made no check fail.
- Decision: an edge case of TC-CGB-052 (chunk 2's reply quotes chunk 1); the oracle accepts it.
- Kind: amendment
- Change of the fixed set (M52): tighten
- Evidence: the plant report above; green on T-02's code, red with the defect (scratch copy)
- Status: proposed
- Patch: `specs/mia/amendments/A-297/`, note `specs/mia/amendments/A-297-note.md`, install `bash tools/apply_amendment_a297.sh --do`

## LLS change log (open requirements, M52)
| Date | Task | Requirement | Change (added, changed, dropped) | Why | Fixed item it still serves |
|---|---|---|---|---|---|

## Stop conditions hit
| Date | Task | Condition | Escalated to | Outcome |
|---|---|---|---|---|
| 2026-12-01 | T-02 | a finding needs a changed protected test | owner | A-297 drafted |

## Unspecified behavior (decisions no requirement covers)
| Decision | Where in code | Proposed requirement or amendment |
|---|---|---|
| The ending of a document's name is compared without case (`NOTES.MD` is Markdown) | `context_builder.read_document` | open question for Verify; REQ-CGB-007 names the endings in lower case |
| A reply that does not fit the schema (a missing required field, a wrong type) refuses its chunk as bad_reply, where option 1 ignored a missing list and crashed on a missing field | `context_builder._ask`, `_fits` | covered by REQ-CGB-018 and TC-CGB-017 (edge) |
| The model's reply is read as JSON when the model layer gives text | `context_builder._ask` | none needed (IF-103 mock gives a dict, the real layer text) |

## Decisions
- Option 1's code is copied into `context_builder.py` (not imported from the oracle): the oracle is test material (P11); kind names stay `entity` before the merge so the list equals the oracle's (TC-CGB-052).
