# Handover G-V4.CTXQUALITY, 2026-12-20 evening: slice S1a planned, scenarios in draft

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`, phase **Plan**. Last commit `15fdabd2`. Never push (the owner pushes, `git push -4`).

**The owner is gaming:** the other two sessions ("Kokoro goal handover", "Continue from handover (4)") were asked at the end of this session to start no model runs until the owner says otherwise. Start no Ollama run, eval or GPU work before the owner lifts that. Ollama still had `llama3.2` loaded (not by this session).

## What happened in this session (after `handover-2026-12-20-plan-spikes-paused.md`)

The owner's strategy (workflow-review section 1): review the review workflow step by step, Opus as the reference per step, tune the local steps, only then the whole run. All evidence is in `workflow-review.md` sections 8 to 11.

1. **Reading (step: full text).** Reader comparison on the 20 Q1 sample papers: today's reader finds 11 of 19 introductions and 9 of 20 conclusions; reader B (pdftotext plus rules) and Docling plus B's rules each find 19 of 19 (w20 is the owner's outlier). Stop rule guarded against an early "References" line (w09). The owner checked and ticked all 20 entries of `reader/expected.json` (locked, SHA-256 `5b4d40f2…a5b5`). D-1016: Docling plus B's rules is the reader.
2. **Search.** amaro-2025 cites only 11 of its 134 references in our corpora: the search, not the index, was the gap (OpenAlex holds 100 of amaro's 102 included studies). Gold for the search: `search/gold-amaro-included.json` (102 studies, split tune/check by the owner's rule, locked, SHA-256 `332bef21…92b2`). Experiments 1 to 5 (`spikes/search_experiment*.py`):
   - keyword plus the core concept ("DevOps") on OpenAlex, default search 50 plus title-and-abstract 200;
   - seeds = found works with DevOps in the title; snowball back and forward by the cut-off; links counted;
   - order by links + 2 x queries + 5 x DevOps in title; the first 800 go to screening.
   - Result within 800: tuning half 32 of 51, **check half 22 of 51** (looked at once, now used up), today's search 5 and 3. Keyword source matters little (12B 32, Opus 34, standard names 29); the order is now the bottleneck.
3. **OpenAlex.** Without a key about 100 searches a day per IP (a review makes about 80). The owner made a free account; the key is in the GNOME keyring (`secret-tool lookup service openalex user mia`; $1 a day: search $0.001, list $0.0001, lookup free). The spikes send it only as a header. About $0.67 used on 2026-12-20.
4. **Decisions:** D-1015 (comparison limits 800/100/2 h, about 7 h per comparison), D-1016 (reader), **D-1017** (search and reading become shared steps, used by the review workflow and the CTXQUALITY workflows, built before the S1 baseline), **D-1018** (improvements of the review skill need no amendment: its requirements are open, a change-log line plus a green measure; protected material, pins, tools and services still go to the owner). Memory: `review-skill-improvements-no-amendment.md`.
5. **A-342 installed** by the owner (`f3cf4d5e`): FR-141 (TLS), slice S1a and OC-15 (goal), HR-030 (measure: at least 45 of 102 within the first 800), HR-031 (one version per shared step), DEP-12 (OpenAlex with key), eval-spec cost about 7 h, N-2.3 REQ-WFM-018 reworded (TC-WFM-018 to be re-verified). Files: `specs/mia/amendments/A-342/`.
6. **Requirements S1a approved** by the owner (groups SS, RD, OA): REQ-CTQ-034 to REQ-CTQ-054 (054 "core concept first" added at the owner's request). The review tool left some statuses at Draft; they were set by hand (check Status lines after every `mark`).
7. **Architecture:** parts `SearchStep`, `SnowballStep`, `OrderStep`, `ReadStep`, `OpenAlexAccess` in the agent view and, with `ReviewKeywordStep`, in `TaskRuntime` (N-2.3); FR-141 in the context view; mirror regenerated (`tools/gen_node_requirements_model.py` got the new subjects). Parser 0 errors, model check OK, trace check clean for the new items. `decomposition.yaml` unchanged (code paths come with the first task).
8. **Scenarios and test requirements (Draft):** TC-CTQ-017 to TC-CTQ-028 in `test-spec.md` (section "Scenarios of slice S1a"), TR-CTQ-013 to TR-CTQ-018 in `test-requirements.md`; every S1a requirement names its checks.

## Next steps
1. **Owner review** of the S1a scenarios and test requirements (Emacs, `req_review.py next`; groups of scenarios, setup-kind TRs in detail).
2. Red tests for TC-CTQ-017 to 026 (fake OpenAlex, fake keyring, fictional texts; TC-CTQ-024 skips without the private files), then tasks for S1a in `plan.md` (deploy: the key as a podman secret `/run/secrets/openalex_key`, decided in that task).
3. Implement S1a (test first), then TC-CTQ-027 (keyword eval, real model, after telling the sessions) and TC-CTQ-028 (measure, live OpenAlex, at most $0.50).
4. Then S1: re-record the corpus with the new steps (DEP-6, a new baseline), and go on with the step-by-step review: abstract screening, Opus against the 12B model.

## Still open
- The owner's check of the Opus references: `~/.local/state/mia-live/ctxquality/reference/check-q1-opus.txt` (part 1, the go on / stop verdicts, is the target for stage A triage).
- Placement of the benchmark per graph (workflow-review section 7: S3 or its own goal; recommended own goal).
- The "second field" question for S3.
- Per-skill timing in `spikes/measure_review_corpus.py` is empty (the model.chat wrapper did not hook in).
- Pre-existing check noise, not caused here: goal_check GL10 for every CTXQUALITY OC (it looks for the FRs in `specs/mia/top-level-spec.md`), trace errors on TC-WFM-018 (no scenario, no TR).

## Private files (never in the repository)
`~/.local/state/mia-live/ctxquality/`: `corpus-2022-11/`, `gold-findings-amaro-2025.txt` (47 findings), `reader/` (pdfs, A/B/C, expected.json), `reference/` (Opus references, check sheet), `search/` (gold, experiment-1 to 5 results, `keywords-opus.json`, `cache-exp2/`). The scholar response cache is in the worktree's `data/cache/scholar`.
