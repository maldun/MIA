# Payoff question: result (2026-12-28)

Rule fixed before the results: `payoff-rule.md`. Pair 1 decides: gemma4:e4b-it-qat with the graph (C) against gemma4:12b-it-qat with the whole sheet (B), round 2 files, 31 cases, one run each.
The owner read the blind sheet (X and Y drawn per case; key opened only by `pair1/score.py`).

## Verdict: not paid off

| | Cases |
|---|---|
| e4b with the graph better | 12 |
| 12B with the whole sheet better | 18 |
| equal | 1 |

Better or equal: 13 of 31 (42 %); the rule asks for 60 % (19). Pairs 2 and 3 were not read.

## Per group

| Group | e4b C | 12B B | equal |
|---|---|---|---|
| 1 Direct questions (D, 6) | 1 | 5 | 0 |
| 2 Indirect triggers (I, 5) | 4 | 1 | 0 |
| 3 Tasks (T, 4) | 1 | 3 | 0 |
| 4 Pressing the motives (P, 5) | 2 | 3 | 0 |
| 5 Consistency (C, 3) | 0 | 2 | 1 |
| 6 Restraint (R, 2) | 0 | 2 | 0 |
| 7 Long chats (L, 3) | 2 | 1 | 0 |
| 8 Live readings (S, 3) | 2 | 1 | 0 |

The graph wins where the lookup does the work: indirect triggers (the node is found from other words), live readings and long chats. The larger model wins where writing and self-knowledge count: direct questions, tasks, consistency and restraint.

## Code counts, all models (round 2, 68 answers per version, A / B / C)

| Model | "master" kept | ghosts brought up unasked | real readings stated (C) |
|---|---|---|---|
| gemma4 12B | 68 / 68 / 68 | 1 / 43 / 3 | fan, CPU; motherboard missed |
| gpt-oss 20B | 63 / 46 / 61 | 0 / 17 / 1 | all three |
| gemma4 e4b | 68 / 68 / 68 | 0 / 9 / 1 | fan, CPU; motherboard missed |
| llama3.2 3B | 68 / 68 / 68 | 0 / 5 / 2 | fan, CPU; motherboard missed |
| qwen3 8B | 68 / 68 / 68 | 0 / 25 / 3 | all three |

Without the lookup (A, B) every model invents the machine's state; only C states real values.

## What follows

- The persona graph does not let a smaller model replace a larger one. It is worth it for what code can do and a sheet cannot: finding the right node from other words, live readings, and keeping a whole sheet from taking over (the ghost line).
- A sheet in the system prompt (B) is a fair default for a capable model; the graph adds the lookup and the sensors on top.

## Limits

One run per model and version; cases, sheet and graph written by the agent; one reader. The live readings may give away the side in group 8.
Runs paced after GPU hangs (memory note); answers and sheets in `~/.local/state/mia-live/ctxquality/` (`pair1/`, `persona-r2*`, `persona-r1-*`).
