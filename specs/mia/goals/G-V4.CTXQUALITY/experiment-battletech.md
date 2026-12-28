Status: Draft (date 2026-12-27)
Approved by: –

# Experiment: does a BattleTech context graph make `lookup` better?

A spike; no product change. Files: `~/.local/state/mia-live/ctxquality/battletech/`.

- **Questions:** 17 of the owner's (`questions.json`). **Graph:** 31 items with a sentence each, no dates or specifications, confirmed by the owner (`confirm.org`).
- **Arms:** A `lookup` as it is (`research` skill, live web, MP-light `38044be4f923`); B the first search query rewritten by the model without the graph; C rewritten with the graph. The answer step is the same in all three and sees only the pages. 3 runs per arm and question, arms interleaved, own SearXNG container.
- **Score (by code, fixed before the first run):** the share of the reference facts (`facts.py`, sarna.net, 2026-12-27) found in the answer; per question the mean of 3 runs. The wording of a fact can be missed: the same for every arm.
- **Rule:** the graph helps only if C is at least 0.10 above A **and** above B in the mean over questions, and the 95 % bootstrap interval over questions is above 0 for both differences. Otherwise not decided, or "hurts" if C − B is below 0 with its interval. One run of the set; no change of facts or rule afterwards.
- **Limits:** facts come from a model's reading of the Sarna pages (owner may spot-check); web results vary; a fact count does not see wrong statements.

## Stopped, and a second design (2026-12-27)
The first run was stopped by the owner after 17 of 153 runs: the queries with and without the graph were nearly the same, so the graph had almost no way to act. No verdict.

**Page map** (`run_map.py`, `map.json`, output `runs-map.jsonl`): the names in the question choose a sarna.net page, which code puts first among the three pages read. No model sees a graph. **More room:** 12 passages a page instead of 2, 16 000 instead of 6 000 characters, answers up to 4 000 characters and 20 quotes.

- **Arms:** A as it is, M map, R room, MR both; 17 questions, 2 runs each.
- **Rule, fixed before the run:** an effect is the mean over questions of the share of facts, map = ((M − A) + (MR − R)) / 2, room = ((R − A) + (MR − M)) / 2. "Helps" if the effect is at least 0.10 and its 95 % bootstrap interval over questions is above 0.
- **Known bias:** the reference facts come from the mapped pages. This tests whether pointing at the right page gets its facts into the answer, on the owner's premise that sarna.net is right.
- **Search limit hit (2026-12-27):** the page-map run was stopped after 6 runs; Brave, Google and DuckDuckGo refused further requests. Those runs are set aside (`runs-map.spoiled.jsonl`). `run_map.py` now searches each query once for all arms and runs, 20 s apart, and stops on a failed search.

## Third design: local pages, no web search (2026-12-27, owner's idea)
At most 200 sarna.net pages (cut to 60 by the owner before the first run: slow mobile link) crawled once (`crawl.py`: the mapped pages and their links, one request per 5 s, robots.txt obeyed). `run_local.py` runs `lookup`'s own steps on them.
- **Arms:** K pages chosen by word match (BM25) over all pages, the baseline without a graph; M page map; KR and MR the same with more room. 17 questions, 2 runs.
- **Rule, fixed before the run:** map = ((M − K) + (MR − KR)) / 2, room = ((KR − K) + (MR − M)) / 2 over the share of facts; "helps" if the effect is at least 0.10 and its 95 % bootstrap interval over questions (10 000 resamples, seed 20261227) is above 0.
- **Limits:** one wiki; the facts come from the mapped pages; says nothing about `lookup` on the open web.

## Fourth test: reading the page in pieces (2026-12-28)
`pieces.py`: the mapped page (as `lookup` fetches it, at most 30 000 characters) cut into pieces of about 3 000 characters; one call per piece lists facts with a quote; code keeps facts whose quote is in the piece and orders them by year. No graph text, no search. 17 questions, one run.
- **Rule, fixed before the run:** helps if the share of facts is at least 0.10 above both M and MR of the third design and the 95 % bootstrap interval of each difference is above 0.
- **Caution:** the list is not length-limited, and a longer text hits more patterns (the whole page scores 0.98). Length and the number of dropped quotes are reported with the score; whether the list reads as an answer is the owner's judgement.

## Results (2026-12-28; gemma4:12b-it-qat 38044be4f923, num_ctx 8192, 60 pages)
### Third design: local pages, no web search (136 runs, 2 per arm)
| Arm | Share of facts | "unknown" of 34 | mean answer chars |
|---|---|---|---|
| K word match | 0.390 | 13 | 737 |
| M page map | 0.435 | 8 | 873 |
| KR word match, more room | 0.397 | 10 | 840 |
| MR page map, more room | 0.401 | 8 | 869 |

Page map effect +0.024 (95 % -0.025 to +0.068), more room -0.013 (-0.045 to +0.022). By the rule **neither helps**. One K run failed (the model hit the token repeat limit) and counts as no facts. In run 1 the mapped page was cited by K in 10 of 17 questions, by M in 13.

Where facts are lost (mapped page, mean share): whole page 0.98, two passages given to the model 0.44, twelve passages 0.87, final answer about 0.40.

### Fourth test: page in pieces (17 runs)
Share of facts **0.801**; above M by +0.367 (+0.254 to +0.465), above MR by +0.400 (+0.291 to +0.494). By the rule **it helps**.
- Lists are long: median 2868 characters (399 to 11481), mean 3766; facts per 1000 characters 2.14 against 4.8 to 5.5 for the arms. Part of the gain is length.
- 741 facts kept, 15 dropped (quote not in the piece). The check shows a quote is on the page, not that the fact follows from it or that the page is right (one kept statement about Laura Davion is garbled on the Sarna page itself).
- 79 s per question on average (up to 170 s) against about 25 s.
- One clear miss: Clans, 2 of 16, although the fetched text holds 15; 9 facts kept from 12 pieces.
- Not judged: whether the list reads as an answer. One run per question, the mapped page given, one wiki.

## Fifth test: condensing the facts into a timeline (2026-12-28)
`condense.py`: one more call per question turns the facts of the fourth test into at most 20 dated entries of at most 160 characters; code drops entries with a number that no fact has and orders by year. 17 questions, one run, same model.
- **Rule, fixed before the run:** helps if the share of facts is at least 0.10 above M of the third design with the 95 % bootstrap interval above 0. Reported besides: the loss against the uncondensed list, length, dropped entries, extra time.

### Results
| | Share of facts | mean chars | facts per 1000 chars |
|---|---|---|---|
| Uncondensed list (fourth test) | 0.801 | 3766 | 2.14 |
| Timeline, as fixed (`condense.py`) | **0.706** | 1264 | 5.58 |
| Timeline, date check corrected after the run (`condense2.py`) | 0.737 | 1299 | 5.70 |

As fixed: above M by +0.271 (95 % +0.150 to +0.376), so by the rule **it helps**; below the uncondensed list by -0.096 (-0.160 to -0.041). The date check of the fixed script dropped correct entries whose dates the model wrote as `2788-01-01` (15 entries dropped); the corrected script ignores month and day there (7 dropped, +0.302 over M), found after seeing the result, so it is not the rule's verdict. Month and day are then unchecked. One call and about 15 s more per question. Clans stays at 0 to 2 of 16.
