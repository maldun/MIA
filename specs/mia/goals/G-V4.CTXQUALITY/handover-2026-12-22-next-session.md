# Handover G-V4.CTXQUALITY, 2026-12-22: what to do in the next session

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`, last commit `9185e053`, **pushed** (`git status -sb`: in step with `origin`), tree clean at the time of writing (2026-12-22 00:32). This note is the order of work. The details are in `handover-2026-12-21-s1a-verify.md` (Verify checklist, measures, known reds) and `screening-step2-result.md` (the screening spike).

## State in five lines
- Slice S1a is built and measured: HR-030 met, **48 of 102** gold studies within the first 800 today, **54 of 102** with the venue tie-break (REQ-CTQ-040, approved); core term 12 of 12 (TC-CTQ-027); the age of a work is decided in code (recall 25 to 29 of 34 on q1, 33 of 34 over Q1 to Q4).
- Verify of S1a has not started.
- One red caused by this goal: `tests/acceptance/test_skill_conversion.py` (no conversion record for `review_core_term`, one line in `skill_converter.py`).
- Tried and not landed: sharper relevance text for `review_abstract` (no gain), facet checklist (stricter, not better for the review).
- Drafts waiting for the owner: `specs/mia/amendments/DRAFT-two-graph-comparison/` (inclusive and strict context graph compared in use; placeholder IDs).

## Order for the next session
1. **Fix the conversion record** (optional before Verify, the verifier would find it first): add `review_core_term` to `skill_converter.py` like the other review skills, run `tests/acceptance/test_skill_conversion.py` (the red test already exists), own commit.
2. **Verify S1a** in a fresh Sonnet session (`dev-workflow`, `verify-phase`, `agent-app-verify`), from `handover-2026-12-21-s1a-verify.md`. Live checks only after `ListAgents`.
3. **Then S1:** re-record the review corpus with the new steps (DEP-6, a new baseline), then the S1 comparison (about 7 hours per comparison, D-1015). Before the S1 run: bring the two other sessions to hold model tests.
4. **Owner decisions waiting** (none blocks 1 to 3): push after each commit; the podman secret for the live stack; moving `eval-drafts/core_term.json` into a suite; real IDs for the two-graph amendment draft; the owner's check of `reference/check-q1-opus.txt`.

## Open questions from this session (for the plan, not for today's work)
- **Two graphs compared in use** (owner's idea, 2026-12-21): same builder, same sources, only the source gate of stage 1 differs; three arms none / inclusive / strict; about 10.5 hours with one run per arm and question (12 runs). The strict gate candidate is the facet checklist at grade 2 (only stricter, unmeasured against the graph's question); a tie keeps the strict, smaller graph. It needs S2 (the builder's stage 1), which waits for the embedding-model spike and for the owner pulling the Docling image.
- **Venue citedness** is in the order only (`collect()`); a low floor (about 1.0) as a gate for the strict graph is open and belongs to the two-graph comparison. The library node `code.review_order` does not carry the venue value.
- **Check half of the gold:** the venue tie-break was never looked at on it; a single confirmation there is the owner's decision (the half was looked at once before).
- **Scope** (memory `screening-scope-by-use`): review skill inclusive, context graph builder strict; no single rule for both.

## Running things and budgets
- `podman ps` at 00:32 shows `ollama`, `open-webui`, `mia-searxng` and the `mia-live_*` stack; **the `mia-docling` container (localhost:5001) is not running** any more, so TC-CTQ-024 (reader on the owner's sample) and anything that reads PDFs through Docling needs `podman start mia-docling` or a new `podman run` from `deploy/compose.yaml` (the image is by digest; the owner pulls images).
- OpenAlex budget: $0.67 of $1 used on 2026-12-21; resets 2026-12-22 16:12 UTC (18:12 CET). TC-CTQ-028 costs about $0.25, `spikes/measure_search.py` about $0.25. Check first with `GET https://api.openalex.org/rate-limit` (key from `openalex_access.read_key()`, never printed).
- No model run is active. Other sessions at last look: "Kokoro goal handover (2)" (background) and "Continue from handover"; both were released with "done" after each real run of 2026-12-21.
- Private data (never in the repository): `~/.local/state/mia-live/ctxquality/` (`corpus-2022-11`, `search`, `screening` with the sample, the owner's labels `label-sheet.md`, `label-revised.json`, `conflicts.md`, Opus labels in `opus-blind/`, venue data).

## Rules that bit this session
- Protected material (`tests/acceptance`, `tests/helpers`, `tests/smoke`, `benchmarks`, `eval/suites`, `eval/baselines`) is never edited here; a prompt change of `review_abstract` turns `test_reviewctx_routes.py` red and needs an amendment.
- The owner's truth labels are theirs: the agent prepared sheets, never labelled; the Opus cross-check used a copy of the sheet without ticks.
- New A/D/TD IDs come only from the owner's blocks; the amendment draft uses placeholders.
- Before every task commit, run the other goals' protected acceptance modules (one by one, by exit code and unittest summary, some print a status line as the last line).
- The agent never pushes; the command is `git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality push -4`.
