# Spike: gpt-oss:20b against the pinned models (2026-12-15)

Not a verification and no decision: one excerpt pair, no truth labels, feedback only.
Host: RX 7800 XT 16 GB, Ollama 0.40.5 in podman, `gpt-oss:20b` (id f38aa0c53da5, MXFP4, 20.9B, 13 GB).

## Speed (`speed.py`, one German prompt, num_ctx 8192, temperature 0, seed 7)
| Model | think | tok/s | Where | Load |
|---|---|---|---|---|
| gpt-oss:20b | "low" | 91 | all in VRAM (12.7 GB) | 19 s |
| gpt-oss:20b | False | 91 | same | 0 s |
| gemma4:26b | False | 3.0 | mostly CPU (spills) | 154 s |

`think=False` does not switch thinking off for gpt-oss (646 chars of thinking); `"low"` does (24 chars).

## Context builder (`compare.py`)
The builder's own `context_builder.build`, only the model behind MP-light changes. Text: pages 5-14 of
Skriptum_Lineare_Algebra_1.pdf (la1) and pages 10-19 of nonlin-opt.pdf (nlo), `pdftotext -layout`.
| | light gemma4:12b-it-qat | gpt-oss:20b |
|---|---|---|
| Time la1 / nlo | 198 s / 88 s | 194 s / 52 s (repeat 89 s / 47 s) |
| Refused by the builder's quote checks | 9 % / 5 % | 16 % / 26 % |
| Items with 1-2 character names | 14 of 49 / 6 of 36 | 22 of 57 / 16 of 34 |
| Same proposals in a repeat run (gpt-oss) | not tested | 97 of 122 / 45 of 56 |

Shared proposal names between the models: 23 (la1), 9 (nlo). Not judged which side is right.
Not done: a second run of the light model, truth labels, more documents, chat or review tasks.

## Result
For the builder (slice 1 of G-V4.REVIEWCTX) the light model stays: fewer refusals, less noise, and the only model
NFR-23 was measured on (`MEASURED` in `context_builder.py`). gpt-oss remains a candidate for the full role
(fits in VRAM, 30x faster than gemma4:26b here); that needs chat and review tasks and the eval suites, and a pin and decision from the owner.

`rec_*.json` hold passages of the owner's scripts: not committed.
