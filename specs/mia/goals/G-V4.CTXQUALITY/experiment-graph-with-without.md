Status: Draft (date 2026-12-27)
Approved by: –

# Experiment: does a context graph help abstract screening?

A spike for G-V4.CTXQUALITY, before the long comparison runs of S1. No product change, no protected file, no eval suite. It does not replace the owner's reading (INFO-RCX-001, VAL-019): it measures screening decisions, not written text.

## Question
With the same papers, criteria and model, does the screening step decide better when it reads a confirmed DevOps graph than when it reads none, and better than when it reads unrelated text of the same size?

## Data
- Papers: `~/.local/state/mia-live/ctxquality/screening/sample.json`, 198 with abstracts; 66 are among amaro-2025's included studies (positive), 132 are not.
- Left out of the score: the one item that is also a graph source ("A Survey of DevOps Concepts and Challenges"); arXiv 2211.04101 is not in the sample.
- Questions, criteria: the four of `corpus-2022-11/keywords.json`. A paper **passes** when any of the four decides include or maybe.
- Limit of the label: "not among the 102" is not the same as irrelevant. All arms share this error, so it blurs a difference and does not create one.

## Arms
Each call is `view.review_abstract@2`, MP-light pinned by digest, temperature 0. Only the field text differs; the review text is empty in every arm (`ctx.review` was built from our own review).

| Arm | Field text |
|---|---|
| A none | empty |
| B DevOps | the confirmed DevOps graph, rendered by the product's `read_context`, budget 800 |
| D DevOps with sentences | the same confirmed items, each as name and its source sentence, same budget of 800 (fewer items fit); rendered by the script, the product does not do this today |
| C placebo | unrelated items (beekeeping) as names, rendered the same way |
| C2 placebo with sentences | the same unrelated items with sentences, the control for D |

Arm D was added by the owner on 2026-12-27, before any screening call: the product renders only an item's name (`source` is left out), and MP-light extracts no definitions or facts.

## The graph
- Sources: arXiv 1909.05409, arXiv 2211.04101, DORA 2024. **Not amaro-2025 or amaro's metrics review**: amaro-2025 is where the labels come from.
- Proposals by the builder (`context_build`): 621 items, 375 relations (2026-12-27; the 600 s limit left 22 of 44 chunks of arXiv 1909.05409 and 27 of 58 of DORA unread). **The owner confirms** from a filtered list of 60 (`graph-experiment/confirm.org`), keeping findings and terms, no titles of works.
- Stored in a throwaway copy of the store, not in the living MVP.
- Fixed before the first screening call: the graph version and the placebo. No change after results are seen.

## Measure and decision (fixed now)
- Primary: balanced accuracy of pass, (recall on positives + share of the others rejected) / 2.
- Also reported: recall and number passed per arm; papers whose decision changed, with direction.
- Arm D is judged by the same rule as B, with C2 as its placebo (D − A, D − C2). C2 was added by the agent before any screening call: C is shorter than D, so it could not control for D's extra text.
- Difference of B to A and of B to C: paired bootstrap over the papers (10 000 resamples, seed 20261227, within positives and negatives), 95 % interval.

| Result | When |
|---|---|
| Helps | both intervals (B − A, B − C) are above 0 and B − A is at least 0.05 |
| Hurts | the interval of B − A is below 0 |
| Not decided | anything else |

- Noise: before the arms, 30 papers of arm A run twice. More than 2 changed decisions: stop, the model is not repeatable enough for one run per arm.
- One run. No new seed, graph or metric to turn "not decided" into "helps".

## Cost
At most 4 180 calls (197 papers × 4 questions × 5 arms, plus the noise check) at about 5 s: **at most about 6 hours** of Ollama; a paper stops at the first question that passes it. `ListAgents` and a hold message first.

## Steps
| # | Who | What |
|---|---|---|
| 1 | agent | build proposals from the three sources into a copy of the store |
| 2 | owner | confirm the items |
| 3 | agent | script and placebo in `~/.local/state/mia-live/ctxquality/graph-experiment/`; check that the graph text reaches the prompt |
| 4 | agent | noise check, then the five arms |
| 5 | agent | result file beside this one; owner reads a sample of changed decisions |

## What the result can say
- Helps: for this subject, this graph and this step, the graph is worth more work; it says nothing yet about other fields or the written text.
- Hurts or not decided: with about 196 papers an effect smaller than about 0.04 is likely missed. It is a reason to question the graph's content or the way it is read before S3 rebuilds the graphs.
