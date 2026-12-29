Status: Draft (date 2026-12-27)
Approved by: –

# Result: screening with and without a context graph

Plan: `experiment-graph-with-without.md`. MP-light `38044be4f923`, temperature 0, 2026-12-27. 197 papers (65 in amaro-2025's list, 132 not). Graph: 55 items confirmed by the owner; fields sha256 `06f85ce0712aef43`. Noise check: 0 of 30 decisions changed. No failed calls.

## Verdict by the fixed rule: **not decided**, for both graph forms

| Arm | Balanced accuracy | Recall | Passed |
|---|---|---|---|
| A none | 0.765 | 0.969 | 121 |
| B DevOps names | 0.792 | 0.985 | 117 |
| D DevOps with sentences | 0.769 | 0.985 | 123 |
| C placebo names | 0.757 | 0.969 | 123 |
| C2 placebo with sentences | 0.780 | 0.969 | 117 |

| Difference | Value | 95 % interval | Papers passed only by the first / only by the second |
|---|---|---|---|
| B − A | +0.027 | +0.004 to +0.053 | 2 / 6 |
| B − C | +0.034 | +0.011 to +0.061 | 2 / 8 |
| D − A | +0.004 | -0.015 to +0.023 | 3 / 1 |
| D − C2 | -0.011 | -0.034 to +0.012 | 6 / 0 |
| C − A | -0.008 | -0.034 to +0.019 | 5 / 3 |
| C2 − A | +0.015 | -0.012 to +0.042 | 1 / 5 |

- **Names (B):** both intervals (B − A, B − C) are above 0, but B − A is 0.027, under the 0.05 fixed as the least useful difference. It rests on 8 papers: without losing a listed study, the graph rejected 6 more of the others and passed 1 more of them.
- **With sentences (D):** no difference from no graph, and not better than unrelated sentences.
- **Size of chance effects:** unrelated text moved the score by −0.008 (C) and +0.015 (C2).
- **Little room on recall:** every arm finds 63 or 64 of the 65 listed studies.

## Papers where B and A differ (for the owner's reading)

| Title | List | Change |
|---|---|---|
| Quantifying Cloud Performance and Dependability: Taxonomy, Metric Design, and Emerging Challenges | in the list | passed only with the graph |
| Ohjelmistoalan pk-yrityksen mobiilikehityksen jatkuva integraatio | not in the list | passed only with the graph |
| Middleware-Oriented Deployment Automation for Cloud Applications | not in the list | passed only without |
| Audition: a DevOps-oriented service optimization and testing framework for cloud environments | not in the list | passed only without |
| Characterizing DevOps by Hearing Multiple Voices | not in the list | passed only without |
| Continuous A/B Testing in Containers | not in the list | passed only without |
| Multi-Cloud DevOps Adoption - Tools and Techniques | not in the list | passed only without |
| A validated model for the scoping process of quality requirements: a multi-case study | not in the list | passed only without |

## Limits
- One subject, one graph, one step; nothing about the written review.
- "Not in the list" is not the same as irrelevant.
- The graph holds some generic items ("the papers", "respondents"); the builder had read about half of two sources.
- The script sends the product's prompt and applies its age rule, but calls the model directly, not through the pipeline.

Files: `~/.local/state/mia-live/ctxquality/graph-experiment/` (`run.py`, `calls.jsonl`, `result.json`, `fixed-fields.json`, `placebo.py`).
