# Spike: a personal graph for the chat (plan, Draft, rule not fixed until the cases are corrected)

**Question:** with the same token budget, does a graph built by a workflow bring the needed memory records into the prompt more often than today's word matching or search by meaning?

**Cases:** `cases.txt` (invented). Each message is one stored record; extraction of the record text itself is not tested here.

**Link building, two ways:** (S) one model step, free names; (W) workflow: code finds mentions, code takes clear patterns, the model picks only among found mentions and a fixed relation list.
**Measure 1:** links against `links:`, precision and recall, per way.

**Retrieval arms,** budget 200 tokens (about a third of the records, so that selection matters):
words (today's `MemoryRecords`), meaning (`nomic-embed-text`, only if pulled), graph S, graph W, graph from the corrected links (ceiling).
Graph: words first, then records of the entities named in the question or the matched records, and one link further; replaced records are dropped in all graph arms.
**Measure 2:** questions of 20 with all `needs:` records in the block. Counted by code, no judge.

**Pass:** graph W gets at least 4 more questions than the better of words and meaning, and its link precision is at least 0.9. If the ceiling arm does not reach that margin either, a graph is not worth building for this.

**Limits:** invented and written by the one who builds the script; English only; 40 records; one run, temperature 0; answers are not judged. MP-light `38044be4f923`, `num_ctx` 8192.

**Seen before the rule is fixed (dry run, no model, 2026-12-28):** questions of 20: words 11, graph with no links (names only) 13, graph with the code patterns alone 14, graph with the corrected links 17. Code patterns: 9 of 17 links, all right. The patterns and the cases were written by the same hand, so these numbers are optimistic.
**Fairer test:** add cases of your own to `cases.txt` (some messages and 8 or more questions) without looking at `run.py`; they are reported separately.
