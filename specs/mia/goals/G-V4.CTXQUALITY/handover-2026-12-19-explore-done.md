# Handover: G-V4.CTXQUALITY, Explore done, Plan next (2026-12-19)

For a fresh session on Sonnet. Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality` (from `goal/v4` at `64fa91b9`). Nothing is pushed (the owner pushes: `git push -4 -u origin goal/v4.ctxquality`).

## State
- TLS **approved** by the owner on 2026-12-19: `top-level-spec.md` (FR-128 to FR-140, NFR-036 to NFR-040, STAB-008, STAB-009; agent profile; decisions D-1000 to D-1005 in section 9).
- Research: `research.md` (R-1 builder today, R-2 how the review reads a graph, R-3 slice 1 findings and the owner's sample rating, R-4 the DevOps sources as text, R-5 prior art round 3, R-6 implications).
- Context view: `architecture.sysml` (passes `bash tools/check_sysml.sh`).
- No goal record (`goal.md`) yet, no HLS, no prototype (D-1003 (4)).

## Decisions to build on
- D-1001: literature logs give claims only, with the work as provenance; the measure is done mostly by a model judge, the owner rates drawn samples, plus a gold review; criteria rank and hide, the owner confirms every item.
- D-1002: an embedding model (through Ollama, the owner pulls) and a structure-aware document reader are both in scope; the gold review is held out from the graph; whole documents are read in the background; measure first.
- D-1003: slice 1 of G-V4.REVIEWCTX (the five graphs) moves into this goal (FR-139, S3); the judge model is decided by a spike; no prototype.
- D-1004: a stricter judge is acceptable; the owner's labels are fallible; disagreements get a second look; refine in rounds.
- D-1005: three slices inside this subgoal (S1 measure and baseline; S2 stages 1 to 3; S3 second pass and the five graphs); the gold review for the DevOps question is `amaro-2025-mapping-devops-capabilities-slr.pdf`.
- Owner's quality bar (TLS, quality notion): a good proposal is a **finding on the topic**; proposals are of three kinds (source, finding, concept); "in this study" findings only with the cited work named; sources for a graph should have little off-topic content (FR-140); "unsure" is a valid outcome of the criteria.

## Inputs
- Owner-rated sample: `/home/maldun/.local/state/mia-live/slice1/sample60-rating.org` (F 37, O 10, S 6, V 3, ? 4; rows 28 and 45 corrected by the owner). Agent's earlier verdicts: `sample60-claude-verdicts.json` (agreement 37 of 60, kappa about 0.27, the agent mostly stricter). Items and passages: `sample60.json`. These are spike material, not eval cases: they were seen while designing.
- DevOps sources: `/home/maldun/Documents/mia-reviews/devops-sources-2026-12-19/` (five PDFs; amaro-2025 is the gold review, never a graph source). Text extraction check: `research.md` R-4.
- The devops-2 review: `/home/maldun/Documents/mia-reviews/2026-11-29-devops-impact/review-2026-11-29-what-is-the-impact-of-devops-2.md`.

## Plan, in this order
1. Step 0: `goal.md` for G-V4.CTXQUALITY (parent G-V4) with outcome criteria, scope table, the three slices, supervision; the parent's subgoal row is the owner's to approve.
2. Spikes (`spikes.md`, throwaway code in `spikes/`): (a) judge model: gemma4:12b-it-qat, gemma4:26b, gpt-oss:20b against the owner's sample ratings, 3 repeats, strict and lenient disagreement counted separately (D-1004); (b) document reader: GROBID and Docling on the four DevOps papers against pypdf (references removed, headers, hyphenation, DORA's tables). Results become ASM entries.
3. HLS: technology, the two new dependencies (owner approves each), the measure per outcome, hard bounds (safety limits of a build, comparison repeats).
4. S1 first: eval spec of the review comparison (suite with people-labelled truth and a holdout, decision rule, repeats, false-alarm budget fixed before any data), baseline on today's builder.

## Open for the owner
- REVIEWCTX goal record: note that slice 1 moved here (D-1003 (2)); REVIEWCTX's Deploy and Validate wait for S3; `goal/v4.reviewctx` is still not merged into `goal/v4`.
- A-334: the approval box in `specs/mia/amendments/A-334-note.md` (on `goal/v4`; fix `4f9ec22e` is installed).
- Gold reviews for the four fields: named when a field graph is compared.

## Rules
- IDs only via `python3 -I /home/maldun/prog/Python/MIA/id_registry.py`; D-numbers from D-1006 (block D-1000 to 1019), A-340 to 349, TD-180 to 189.
- `ListAgents` and a message to running sessions before any real model run; the Ollama server has no queue.
- Never `ollama pull`/`rm`, never `git push`, never edit protected material; do not touch the living MVP's volume.

## Start prompt
```
Plan G-V4.CTXQUALITY in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality (branch goal/v4.ctxquality).
Read CLAUDE.md, then specs/mia/goals/G-V4.CTXQUALITY/handover-2026-12-19-explore-done.md, top-level-spec.md (approved) and research.md.
Load dev-workflow, agent-app, plan-phase, agent-app-plan. Start with step 0 (goal.md), then the two spikes.
Do not push; do not touch the living MVP's volume.
```
