# A-345 – TC-KOK-017: the two review_keywords scenarios recorded again

Proposed by the agent of G-V4.CTXQUALITY, 2026-12-27, at the owner's request in chat. Status: proposed until installed with `apply.py --do --approved-by "<name>"`.

## Why

TC-KOK-017 (`tests/acceptance/kokoro/test_kokoro_references.py`, HR-015) compares what MIA asks the model with the references recorded at the cut of G-V4.KOKORO (A-351, 2026-12-20). REQ-CTQ-054, approved by the owner, changed the prompt of `review_keywords` in this goal. Since the merge `97651698` the check is red on `skill/old/review_keywords` and `skill/converted/review_keywords`. The other 35 scenarios, the store readings and the replays are as recorded.

The difference between the recorded and today's requests, in full:

- the prompt starts with "Name the core term of the question: ..." before the unchanged text about concepts and keywords,
- the answer schema has the required field `core_term` (text, 2 to 40 characters),
- so the scripted answer, and with it the result, holds `core_term`.

The core did not cause it: the change is in MIA's own `library/nodes/view.review_keywords`, version 5.

## Changes

1. `tests/helpers/kokoro_refs/references.json`: the two entries are replaced by those in `scenarios.json` (recorded twice with the functions of `tests/helpers/kokoro_corpus.py`, both times the same); the header gets `recorded_again` with this amendment, the commit, the date and the reason.

No test body, requirement or acceptance criterion changes. For these two scenarios "as at the cut" now means "as approved with REQ-CTQ-054"; every later change of the prompt still turns the check red.

Considered and not proposed: leaving the skill out of the corpus (the check would lose it), and recording all references again (it would also accept differences nobody looked at).

## Tried on throw-away copies

| Case | Result |
|---|---|
| installed | 3 tests OK; only the two entries and the header differ from A-351 |
| installed, then the `review_keywords` prompt changed | red, names both `review_keywords` scenarios |
| installed, then the `review_summary` prompt changed | red, names both `review_summary` scenarios |
| installed a second time | refused, nothing written |

## Not covered, for the owner to know

`review_core_term` has no scenario in the corpus: it did not exist at the cut. TR-KOKORO-008 asks for at least one scenario per skill. A new scenario would need a change of `kokoro_corpus.py` and is not part of this amendment.

## Install

    cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality
    python3 specs/mia/amendments/A-345/apply.py
    python3 specs/mia/amendments/A-345/apply.py --do --approved-by "<name>"

The first call is a dry run. The second one prints the commit command. Then run `tests/acceptance/kokoro/test_kokoro_references.py` (about 35 s).
