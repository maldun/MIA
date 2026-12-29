# Handover G-V4.CTXQUALITY, 2026-12-21 (night): slice S1a built, next is Verify

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`, last commit `f11c7006` (pushed through `f11c7006` by the owner once they push; check `git status -sb`). Earlier handover: `handover-2026-12-21-s1a-built.md`. Plan and log: `plan.md`, `implementation-log.md`.

**Phase: Verify of slice S1a.** Run it in a fresh session on Sonnet (never Haiku, never the session that built it): load `dev-workflow`, `verify-phase` and `agent-app-verify`. The verifier is a fresh reviewer: do not read this chat's reasoning, read the plan package and the code.

## What S1a is
Shared review steps (D-1017): search with the core term, snowball, order, shared reader (Docling plus pdftotext fallback), core term in the keyword plan, library nodes and wiring, deploy (Docling in the stack, OpenAlex key as podman secret). Requirements REQ-CTQ-034 to 054, groups SS, RD, OA; tasks T-S1a-01 to 07 in `plan.md`; scenarios TC-CTQ-017 to 028 in `test-spec.md`. Base of the branch: `6f70e86d` (98 commits since; `git log --oneline 6f70e86d..HEAD`).

## What changed after the earlier handover (this session, all in git)
| Commit | What |
|---|---|
| `42136e26` | `review_models._check_age` / `_age_window`: "outdated" decided from the dates in code (D-1018); `make_screeners(review_date=)`, `review_chat` passes the request's cut-off |
| `eeac5acb` | `VenueStep` and a tie-break in `order()` (OpenAlex venue 2-year mean citedness, adds min(v, 10) / 11, below one point); REQ-CTQ-040 text changed, approved by the owner in `f1be458e` |
| `6da8f87f`, `c0828cae`, `da3687d7` | `screening-step2-result.md` (the whole screening spike: Opus against the 12B, age check, sharper rule tried and reverted, facet checklist, owner label check, venue measure) and the spike scripts under `spikes/` |
| `e911be14` | draft amendment `specs/mia/amendments/DRAFT-two-graph-comparison/` (placeholder IDs, not installed): inclusive and strict context graph compared in use; nothing in S1a depends on it |
| `86c48c3c`, `f11c7006` | TC-CTQ-028 results in `implementation-log.md` |

## Measures (all in `implementation-log.md`, eval runs table)
- **HR-030 (TC-CTQ-028):** within the first 800, **48 of 102** gold studies with today's order, **54 of 102** with the venue tie-break (7 gained, 1 lost; paired sign test p = 0.035 one-sided, 0.070 two-sided). The protected test prints no count on a pass; the count comes from `spikes/measure_search.py` (live OpenAlex, about $0.25; OpenAlex spend of 2026-12-21: $0.67 of $1, resets 2026-12-22 16:12 UTC).
- **TC-CTQ-027 (core term, MP-light):** 12 of 12 with review_keywords 5 plus review_core_term 1.
- **Age check:** recall 25 to 29 of 34 on q1 alone (33 of 34 over Q1 to Q4) on the tuning half; the 12B's "outdated" reason was wrong for 9 works inside the window. Precision of the 12B screening by the owner's labels: 56 to 57% of the false includes on topic (30 sampled, second look).
- Not landed, measured and reverted or left: sharper relevance text (no gain, and it would turn `test_reviewctx_routes.py` red), facet checklist (stricter, not better for the review).

## Checks to run first (a clean environment, the venv `/home/maldun/prog/Python/venvs/mia312`)
1. `git status` clean; `git diff 6f70e86d..HEAD --stat -- tests/acceptance tests/helpers tests/smoke benchmarks eval contracts`: every change of protected material must trace to an approved amendment (A-342, A-343, A-344 are installed or approved; `reviewctx_fixtures.py`, `rules_graphs.py`, `fake_openalex.py`, `real_runs.py` and `test_reviewctx_routes.py` appear in the diff). If one cannot be traced: stop and report.
2. Every module of `tests/acceptance/` (one by one, each as a script) and `tests/test_*.py`; `node --test "tests/js/*.test.mjs"`; trace check `python3 ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests` (it reports errors of other goals, e.g. BM-MIA-001/002 and HR-008/009/013 markers; separate these from CTQ items); `python3 -I tools/check_sysml_model.py .`; `bash tools/check_sysml.sh` (no `.sysml` change in this session, but run it).
3. Agent checks: `python ~/.claude/skills/agent-app/scripts/agent_check.py --spec-dir specs/mia --eval-dir eval`.
4. Live checks only after `ListAgents` and a message to a running session ("real run for about 20 minutes, please hold model tests"): TC-CTQ-027 (MP-light) and, if the budget is there, TC-CTQ-028 with `MIA_REAL_OPENALEX=1` (check the budget first: `GET https://api.openalex.org/rate-limit` with the key header from `openalex_access.read_key()`, never print the key).

## Known red and findings (decide in Verify)
- **`tests/acceptance/test_skill_conversion.py` is red and the cause is this goal:** the skill `review_core_term` (added in `12ba93a5`) has no conversion record or reason in `skill_converter.py` (`REASON_OF` names the other review skills; `review_core_term` has 0 hits). Failures: `test_every_skill_names_its_form_and_a_verdict_or_a_reason` and `test_a_skill_with_neither_a_record_nor_a_reason_is_named` (both list `review_core_term`). The test is protected and correct; the fix is a line in `skill_converter.py` (not protected). Needs a test first (the red test is the test), then the fix, in its own commit.
- **Not this goal's, same on the base commit:** `tests/acceptance/test_decide_guard.py` and `test_judge_calibration.py` crash on import (`module 'behaviour' has no attribute 'FUNCTIONS'`). Worth a finding in the main line.
- Several acceptance modules print their last line as a status text (`start`, `order of 177 graphs ...`, `TC-GTB-047 ...`) and exit 0: judge by exit code and the unittest summary, not the last line.
- `review_core_term` second look, `review_keywords` 5, the code check `checked_core_term`: owner approved (REQ-CTQ-054 `04beddff`).
- The library node `code.review_order` does not carry the venue value (only `collect()` fetches it); the review calls `collect()` directly (owner, 2026-12-20). Not a defect; note it in the report.

## Open for the owner (not blocking Verify)
- Push: `git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality push -4` (the agent never pushes).
- Podman secret for the live stack: `secret-tool lookup service openalex user mia | podman secret create openalex_key -`.
- Core-term cases `eval-drafts/core_term.json`: moving them into a suite (dev or holdout) is the owner's decision.
- The amendment draft `DRAFT-two-graph-comparison` (strict and inclusive context graph compared in use; owner's answers recorded in its README) needs real IDs from the owner's blocks before it goes into the plan.
- Scope decision (memory `screening-scope-by-use`): review skill inclusive, context graph builder strict.
- Still open from before: the owner's check of `reference/check-q1-opus.txt`; benchmark-per-graph placement; the second-field question; the per-skill timing gap in `measure_review_corpus.py`; re-recording the corpus with the new steps (DEP-6, a new baseline) as the first S1 step after Verify; the abstract-screening step stays as it is.

## Running things
- Container `mia-docling` (docling-serve-cpu, localhost:5001) from the earlier session; `podman stop mia-docling` when not needed.
- No model run is active. Other sessions were released ("done") after each of this session's real runs.

## Where the evidence is
`screening-step2-result.md` (screening spike), `implementation-log.md` (tasks, eval runs), `spikes/` (throwaway scripts: `search_experiment*.py`, `measure_search.py`, `screening_*.py`, `facets_spike.py`, `venue_fetch.py`), private data under `~/.local/state/mia-live/ctxquality/` (corpus, gold, screening samples and labels, search logs; copyrighted or personal, never in the repository).
