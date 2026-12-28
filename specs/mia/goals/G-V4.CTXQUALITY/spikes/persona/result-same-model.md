# Graph against whole sheet on the same model: result (2026-12-28)

Rule fixed before the reading: `payoff-rule.md`, section "Same model". gemma4:12b-it-qat, round 2 files, C (persona graph with lookup) against B (whole sheet in the system prompt), 31 cases, one run each; the owner read the blind sheet (`same12b/`; "same" counted as equal).

## Verdict: the graph helps

| | Cases |
|---|---|
| C (graph) better | 20 |
| B (whole sheet) better | 3 |
| equal | 8 |

Better or equal: 28 of 31 (90 %), rule 60 %. Two-sided sign test on the 23 cases that are not equal: p = 0.0005.

| Group | C | B | equal |
|---|---|---|---|
| 1 Direct questions (6) | 2 | 2 | 2 |
| 2 Indirect triggers (5) | 3 | 0 | 2 |
| 3 Tasks (4) | 3 | 0 | 1 |
| 4 Pressing the motives (5) | 3 | 1 | 1 |
| 5 Consistency (3) | 1 | 0 | 2 |
| 6 Restraint (2) | 2 | 0 | 0 |
| 7 Long chats (3) | 3 | 0 | 0 |
| 8 Live readings (3) | 3 | 0 | 0 |

B wins only on direct questions about herself, where the whole sheet is at hand; C wins or ties in every other group.

## Together with the payoff pair (`result-payoff.md`)

- Same model: the graph is clearly better than the whole sheet (20 / 3 / 8).
- Smaller model with the graph against the larger one with the whole sheet: comparable (12 / 18 / 1, sign test p = 0.36), with different strengths; e4b needs about a third of the VRAM of the 12B.
- So the graph improves the persona on a given model, and lets a smaller model come close to a larger one; it does not make the smaller one better.

## Limits

One run per model and version; cases, sheet and graph written by the agent; one reader. The live readings give away the side in group 8, and fewer repeated phrases may give away C elsewhere.
