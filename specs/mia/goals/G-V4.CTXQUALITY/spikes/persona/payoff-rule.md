# Payoff question, rule fixed 2026-12-28 before any of these results exist

**Question:** does a smaller model with the graph (version C) play MIA at least as well as a larger model without it but with the same knowledge (version B, whole sheet)?

**Pairs, round 2 files (commit de2faabe):**
1. gemma4:e4b-it-qat C against gemma4:12b-it-qat B (main pair: same family)
2. gemma4:12b-it-qat C against gpt-oss:20b B
3. llama3.2 3B C against gemma4:12b-it-qat B

**Verdict:** the owner's blind reading: per pair, one sheet with the two answers of each case in random order, the owner marks the better one or "equal".
The graph pays off for a pair if the small model with the graph is better or equal in at least 60 % of the 31 cases. Pair 1 decides the question; pairs 2 and 3 are reported.

**Code counts, no verdict:** "master" kept, answers with stage directions, answers repeating one fixed phrase (ghost line), live readings stated correctly (S01 to S03).

**Limits:** one run per model and version; cases, sheet and graph written by the agent; version A is left out (it lacks the facts).

## Same model, added 2026-12-28 before the reading

**Question:** does the graph (C) play MIA at least as well as the whole sheet (B) on the same model, gemma4:12b-it-qat, round 2 files?
**Verdict:** the owner's blind reading of `same12b/sheet` (31 cases, X and Y drawn per case); the graph helps on the same model if C is better or equal in at least 60 % of the cases. Reported with a two-sided sign test on the cases that are not equal.
