# Spike: does reading whole papers in pieces find more on Q1? (2026-12-28)

Not part of S1a's verdict. Rule fixed before the first model call: `~/.local/state/mia-live/ctxquality/q1-reading/plan.md` (script `run.py`, outputs `out-a.md`, `out-b.md`, `result.json`, every call in `calls.jsonl`).

**Verdict by the rule: not passed.** Of the 15 Q1 lines of the gold findings, the condensed output states 1 with today's reader and 3 with pieces; at least 3 more were asked.

| | (a) today's reader | (b) pieces |
|---|---|---|
| Lines stated, condensed (30 entries) | 1 of 15 | 3 of 15 |
| Lines stated, before condensing | 1 of 15 | 3 of 15 |
| Entries before condensing | 173 | 470 |
| Condensed output, characters | 4266 | 3841 |
| Model time, 20 papers | 710 s | 1281 s |

**Set-up:** 20 papers, seed 20261228, from 184 full-text works of the Q1 corpus: all 4 that abstract screening graded 3, and 16 of 57 graded 2. MP-light `38044be4f923`, `num_ctx` 8192; judge `gemma4:26b` `001e5dafc3c7`; 944 calls, none failed.

**Seen on the way:** today's reader skipped sections in 9 of the 20 papers (48 of 247 sections; it reads the first 12).

**Limits:**
- Both ways cover little. The test does not say whether the papers do not say these things, the findings are lost in reading, or the judge is strict. Nobody has spot-checked the judge.
- One run, one question, 20 papers that are not the gold review's.
- The difference of 2 lines is too small to tell the two ways apart.
- In (b), one paper yielded 177 findings; 9 of them did not fit its condense step and were dropped.
- A first start failed before any call: the `ollama` container was dead; restarted with the owner's agreement.
