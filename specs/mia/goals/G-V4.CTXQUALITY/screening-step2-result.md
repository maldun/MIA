# Abstract screening, step 2: Opus against gemma4:12b-it-qat (2026-12-21, uncommitted)

Sample: `~/.local/state/mia-live/ctxquality/screening/sample.json` (66 gold, 66 hard and 66 easy negatives), question q1, criteria of keywords.json. 12B = the real `review_abstract@2` skill through the core, MP-light, 198 of 198 done, 492 s. Opus = subagent, same question and criteria, told the review date 2022-11 (the 12B skill is not).

| | recall of gold | false include (all / hard) |
|---|---|---|
| 12B | 50/66 (tune 25/34) | 32/132 (27/66 hard) |
| Opus | 22/66 (tune 9/34) | 9/132 (9/66 hard) |

Agreement 135 of 198. Raw: `screening/local-12b.json`, `screening/opus.json`.

## Findings
1. 12B misses: 15 of 16 are reason `outdated` (works from 2016-2020). The skill does not know the review date, so "older than 5 years" is judged against an unknown today; gold works from 2018-2020 are lost. Fix candidate: pass the review date (or compute `outdated` in code from the date).
2. Opus recall is low for the opposite reason: 42 of 44 misses are `off_topic`. Amaro's 102 include many studies that a strict reading of q1 calls marginal (Opus grade 1). Gold is "amaro included", not "answers q1 strictly"; so Opus is not a recall reference here, only a precision one.
3. 12B false includes: 22 of 32 are grade 2, so it is lenient on topic; 27 of 32 are DevOps hard negatives.
4. Opus used no `maybe` at all.
5. Caveat: positives only cover gold works in the cache with an abstract (66 of 102); negatives are "not included by amaro", not proven irrelevant.

## Next (needs the owner's choice, nothing changed yet)
- Add the review date to the skill input (bump skill and pipeline version), re-run on the tune half only.

## Review-date fix (2026-12-21): no gain
`make_screeners(..., review_date=)` adds "Review date: 2022-11-30 (criteria about age count back from this date)" to the criteria; `review_chat` passes `request.until`. Test `test_the_abstract_prompt_names_the_review_date_when_given` green. Re-run on the tune half (34 gold, 132 negatives, 12B, `screening/local-12b-date.json`):

| | recall | false include (hard) | misses by reason |
|---|---|---|---|
| before | 25/34 | 32/132 (27) | outdated 9 |
| with date | 24/34 | 34/132 (27) | outdated 9, off_topic 1 |

The date does not help. The nine `outdated` misses are works from 2017-2019, inside the 5-year window of 2022-11 (cut-off 2017-11), and their own statements often grade them 2 (relevant): the 12B uses "outdated" as a loose reason code, not from the dates. Next candidate: decide `outdated` in code from the work's year and the review date (the model only judges topic), then keep the model's `exclude/outdated` only when the code agrees.

## Age decided in code (2026-12-21)
`review_models._check_age` / `_age_window`: the number of years comes from the review's `outdated` criterion, the cut-off from the review date; a work inside the window is never `outdated` (grade >= 2 -> include, else exclude/off_topic), a work outside it always is. Year without month counts as inside for the whole year. Applied offline to the recorded 12B answers, tune half (no new model run, deterministic):

| answers | recall | false include (hard) |
|---|---|---|
| model alone (`local-12b.json`) | 25/34 | 32/132 (27) |
| + code age check | 29/34 | 45/132 (40) |
| with date line (`local-12b-date.json`) + code age check | 29/34 | 45/132 (38) |

Recall +4 (the 5 remaining misses are grade 1 / off_topic: topic judgement, not age). Cost: +13 false includes, almost all DevOps hard negatives that the model had only rejected because of the wrong `outdated`; they are inside the window, so topic strictness is now the open point. Screening is followed by full-text reading, so recall is the more important side; the owner may weigh this differently. The date line in the criteria is redundant with the code check and can go.

## Sharper relevance rule (view.review_abstract@3, tried and reverted 2026-12-21)
Grade 2 required a statement about the aspect the question asks about; grade 1 = same field or the topic's words only. Tune half, 12B, code age check applied (`screening/local-12b-v3.json`, 427 s):

| | recall | false include (hard) |
|---|---|---|
| @2 + age check | 29/34 | 45/132 (40) |
| @3 + age check | 28/34 | 42/132 (37) |

No useful change (-1 recall, -3 false includes), so not landed. It would also have turned `tests/acceptance/test_reviewctx_routes.py` red (the previous-pipeline test compares prompts of review.abstract@1 and the current one; protected, needs an amendment for any prompt change of the skill). The 12B's topic leniency is not a wording problem of the grade text; the next levers are a second look (as for the core term) or Opus for this step.

## Facet spike (throwaway, 2026-12-21; `spikes/facets_spike.py`, `screening/facets.json`, `screening/facets-12b.json`)
The 12B breaks q1 into two facets (DevOps capabilities; software life cycle processes) plus the relation; per abstract one structured call (a yes/no with a copied quote per facet and for the relation, 352 s for 166 abstracts); code computes the grade (all facets and relation 3, all facets 2, one 1, none 0). Quote checks in code change nothing. Tune half, age check applied:

| rule | recall | false include (hard) |
|---|---|---|
| today's skill + age check | 29/34 | 45/132 (40) |
| facets grade >= 2 + age | 5/34 | 8/132 (8) |
| facets grade 3 + age | 0/34 | 3/132 (3) |

Gold patterns (facet 1, facet 2): (yes, no) 25, (yes, yes) 5, (no, no) 4. The facet check is very strict, and it exposes a flaw in the measure: **the gold is amaro's 102 included studies for all four research questions (Q1 to Q4)**, which share the DevOps-capability facet and differ in the process facet (technical, management, organizational, categories). Against q1 alone a management-process study is rightly not relevant, so recall against q1 is bounded; this also lowers Opus's recall (42 of 44 misses off_topic) and every earlier recall figure in this note. Fix of the measure: grade every work against Q1 to Q4 and count it as included when any question accepts it.

## Q1 to Q4 union measure (2026-12-21; `spikes/screening_union.py`, 12B, tune half = 34 gold + 132 negatives, code age check on all)
A work counts as included when any of Q1 to Q4 accepts it. Today's skill and the facet approach were each run for all four questions (`screening/local-12b-q*.json`, `facets-12b*.json`).

| rule | recall | false include (hard) | precision |
|---|---|---|---|
| skill, q1 / q2 / q3 / q4 alone | 29 / 27 / 28 / 32 of 34 | 45 / 34 / 41 / 45 of 132 | – |
| **skill, union** | **33/34** | 56/132 (49) | 37% |
| facets grade >= 2, union | 10/34 | 16/132 (16) | 38% |
| facets, any facet addressed, union | 31/34 | 63/132 (53) | 33% |
| skill AND facets >= 2 | 10/34 | 16/132 | 38% |

Findings: (1) The earlier recall figures were bounded by q1: the skill with the age check finds 33 of 34 gold studies once all four questions count, so recall is not the problem. (2) The facet checklist does not separate better: at the same precision (about 38%) it loses two thirds of the gold; loosened to any facet it is worse than the skill. It is not a better grader on this gold. (3) The remaining problem is precision: 49 of 66 DevOps hard negatives still pass the union. The negatives are "not included by amaro", so some are probably on topic (a proper check needs a person to label a sample of the false includes). (4) Prevalence in this sample is 34 to 132; real candidate lists are much longer and mostly easier negatives.

## Precision label check (owner's labels, 2026-12-21; `screening/label-sheet.md`, scorer `spikes/screening_label_sheet.py`)
30 of the 56 union false includes (seeded sample, model verdicts hidden), labelled by the owner: **in 16, out 12, unsure 2**; 16 of 28 decided (57%) are works the owner would screen in. Hard negatives only: 15 of 26 in.
Estimate for the whole union false-include set (small sample, wide interval, about 37% to 75%): about 32 of 56 are on topic. Then true precision of skill + age check is about (33 + 32) / (33 + 56) = 73%, not the 37% the gold implies. The gold (amaro's 102) is too narrow a truth for precision; the 12B's topic leniency is smaller than it looked.

## Opus cross-check and the owner's second look (2026-12-21; `screening/opus-blind/`, `screening/conflicts.md`, `screening/label-revised.json`)
Opus labelled the same 30 works blind (a copy of the sheet without ticks): in 7, out 13, unsure 10. Against the owner's first labels: exact agreement 10 of 30, both decided 9 of 19, 10 direct in/out conflicts. The owner went through the 10 conflicts and wrote reasons (`conflicts.md`):
- Changed to Opus's verdict: 2 and 3 (in to out), 15 (out to in). 17 re-rated unsure (too vendor specific).
- Kept with a reason: 4 (peripheral DevOps still matters for a literature review), 7 (DevOps by definition is fast, frictionless change), 25 (education is a life cycle too, though not a software one), 19 (a tool application, not DevOps capabilities).
- 12 and 22: the owner had no information on the publication type (Opus calls 22 a thesis); the first label stays, the type criterion is open.

| labels | in | out | unsure | on topic among decided | exact agreement with Opus | in/out conflicts |
|---|---|---|---|---|---|---|
| owner, first | 16 | 12 | 2 | 16/28 (57%) | 10/30 | 10 |
| owner, second look | 15 | 12 | 3 | 15/27 (56%) | 13/30 | 6 |

The estimate of the 12B's precision does not move with the second look (about 56 to 57%, so about 70% true precision of skill + age check, against 37% by the gold). The six conflicts left are about two things, not about the model: how broad "about DevOps capabilities" is for a literature review (4, 7, 25: the owner is inclusive, Opus strict), and the source-type criterion, which the abstract often cannot decide (12, 22).

## Scope decision (owner, 2026-12-21, in chat)
In a literature study it is better to be inclusive (review skill); for the context graph builder the screening should be stricter so the graph is not cluttered. Consequence: no single rule for both. The review skill stays as it is (inclusive, recall first); the builder needs its own stricter gate, measured on precision. The facet checklist (same precision as the skill by the gold, far lower recall) is a candidate for the builder, not for the review.

## Facet checklist against the labelled works (2026-12-21, offline; the 30 labelled union false includes, best facet grade over Q1 to Q4)
| facets best grade | owner (second look) in / out / unsure | Opus blind in / out / unsure |
|---|---|---|
| >= 2: pass (8) | 4 / 2 / 2 | 4 / 0 / 4 |
| < 2: fail (22) | 11 / 10 / 1 | 3 / 13 / 6 |
| >= 3 (relation stated) | 0 works | 0 works |

Reading: against Opus the facet check separates well (no "out" among the 8 passes, 13 of 22 fails are "out"); against the owner it separates only weakly (4 of 6 decided passes are "in" = 67%, against 11 of 21 = 52% among the fails; n is too small to call it) and it drops 11 of the owner's 15 "in". So the facet grade at >= 2 is a strictness knob that follows Opus's strict reading, not the owner's inclusive one. The relation check never fired (0 of 30, 0 of 4 questions on the earlier runs), so grade 3 is unused as built. Limits: the sample holds only works the 12B skill let through (selected on its leniency), no gold positives; the truth asked was "screen in for the review", not "belongs in the graph".

## Venue measure (2026-12-21; `spikes/venue_fetch.py`, `screening/venue.json`; OpenAlex source `summary_stats.2yr_mean_citedness`, about $0.001)
Tune half, 166 works: 163 have a primary source and a value (3 missing, all negatives). The value is today's, not the one at publication. Gold works: 18 journal, 16 conference.

| group | n | median citedness | q25 to q75 |
|---|---|---|---|
| gold (amaro included) | 34 | 3.63 | 2.36 to 7.02 |
| hard negatives (DevOps, not included) | 66 | 1.29 | 0.29 to 2.96 |
| easy negatives (random) | 66 | 2.82 | 0.85 to 7.69 |
| owner "in" | 15 | 1.48 | 0.39 to 3.27 |
| owner "out" | 12 | 0.94 | 0.31 to 9.90 |

Separation (AUC): gold against hard negatives 0.77, gold against easy negatives 0.59, owner "in" against owner "out" 0.50 (no separation).

Floor as a gate (works without a value pass):

| floor | gold lost | hard negatives cut | easy negatives cut | owner "in" lost | owner "out" lost |
|---|---|---|---|---|---|
| 0.5 | 3/34 | 28/66 | 15/66 | 4/15 | 5/12 |
| 1.0 | 4/34 | 30/66 | 18/66 | 4/15 | 5/12 |
| 2.0 | 7/34 | 38/66 | 27/66 | 10/15 | 6/12 |
| 3.0 | 12/34 | 51/66 | 34/66 | 11/15 | 7/12 |

Reading: venue citedness is a real but modest signal against the DevOps look-alikes (AUC 0.77, partly because amaro's studies were selected from a published review, so they sit in better venues), and no signal on the owner's own in/out labels. As a gate it costs recall at every useful floor (1.0 already loses 4 of 34 gold and 4 of 15 owner "in"; 2.0 loses 7 of 34 and 10 of 15). So: not a gate for the review (inclusive, recall first). Use it as an ordering feature in OrderStep, where the 100-full-text cap makes the order matter. For the strict graph variant at most a low floor (about 1.0), measured in the two-graph comparison, not decided here.
