# Implementation log of G-V4.CTXQUALITY

## Slice S1a

| Date | Task | Commit | Note |
|---|---|---|---|
| 2026-12-20 | T-S1a-01 OpenAlex access | 9b83eb2c | key from the keyring or a 0600 secret file, header only; budget 429 not retried |
| 2026-12-20 | T-S1a-02 search step | a3ed8180 | queries with the core term, two OpenAlex searches per query |
| 2026-12-20 | T-S1a-05 core term | 1182fd32 | review_keywords 4; TC-RCX-012 and TC-RCX-013 red → A-343 (installed, fbe382c6) |
| 2026-12-20 | T-S1a-03 snowball, order, collect | 5f5bb2c6 | at most 200 citing works per seed, as in the experiments |
| 2026-12-20 | T-S1a-04 reader | b3886dd4 | TC-CTQ-024 green on the owner's host (docling-serve-cpu 1.43.0, sha256:9d7a8094…51ad53) |
| 2026-12-20 | T-S1a-06 library and wiring | 3c4af6d5 | owner: steps at top level (review_steps_core.py), the review calls them directly |
| 2026-12-21 | T-S1a-07 deploy | 1459263c | docling in the stack; OpenAlex key as podman secret overlay `deploy/compose.openalex.yaml` (mode "0400" quoted: unquoted YAML gave 0256) |
| 2026-12-21 | T-S1a-07 TC-CTQ-027 | affb0e03 | see the eval runs below |

**Known red, not this goal's:** `tests/acceptance/test_decide_guard.py` and `test_judge_calibration.py` crash on import (`module 'behaviour' has no attribute 'FUNCTIONS'`), the same on the goal's base commit 6f70e86d.

## Eval runs (dev, real model)

| Date | Check | Versions | Pin | Result |
|---|---|---|---|---|
| 2026-12-21 | TC-CTQ-027, 4 DevOps questions × 3 runs, temperature 0 | review_keywords 4, review.keywords@4 | MP-light gemma4:12b-it-qat 38044be4… | FAIL: 0 of 12 "DevOps", 12 of 12 "DevOps capabilities"; the four outputs proposed as eval cases (`eval-drafts/core_term.jsonl`, to be labelled by the owner); the owner chose to sharpen prompt and requirement |
| 2026-12-21 | TC-CTQ-027, same | review_keywords 5, review.keywords@5 | MP-light gemma4:12b-it-qat 38044be4… | PASS: 12 of 12 "DevOps" |
| 2026-12-21 | TC-CTQ-027, same | review_keywords 5 + review_core_term 1 (second look and code check, 12ba93a5) | MP-light gemma4:12b-it-qat | PASS: 12 of 12 "DevOps", 175 s; the run does not say how often the code fallback acted, and the four questions cannot show a gain over @5 (owner's wider eval cases needed) |
