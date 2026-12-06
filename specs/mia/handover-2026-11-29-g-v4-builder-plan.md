# Handover: G-V4.BUILDER Plan can start (2026-11-29)

Replaces `handover-2026-11-24-g-v4-builder-plan-waits.md` (kept as history; read it for the full Plan order and the sources). Read `CLAUDE.md` and this file.

## The wait of D-521 (1) is over
- **G-V4.GRAPHAPI.RUN:** plan approved (2026-11-25), merged into `goal/v4` (`1392e5ff`, 2026-11-28): the run of a stored graph (D-473) is on `goal/v4`.
- **G-V4.CONTEXT:** plan gate ticked by the owner (`plan.md` on `goal/v4.context`); IF-301 v6 (header with `categories`, `relations`, `budget`, eight context rules, the field language) is installed there; T-01 to T-03 done. Plan step 4 part 2 (page and API red tests) and T-04 to T-07 still follow; **CONTEXT is not merged into `goal/v4`** (it waits for EDIT's merge). BUILDER plans against CONTEXT's approved interfaces: read them from `goal/v4.context` (`contracts/IF-301-graph-tables.md` v6, `specs/mia/goals/G-V4.CONTEXT/requirements.md`); BUILDER's Implement needs CONTEXT merged.

## Start the line (D-521 (4))
```
cd /home/maldun/prog/Python/MIA
git worktree add .claude/worktrees/goal-v4-builder -b goal/v4.builder explore/builder-workflow
cd .claude/worktrees/goal-v4-builder
git merge goal/v4          # preview 2026-11-29: no conflict (explore/builder-workflow is 287 commits behind, holds D-520, D-521)
```
Ask the owner before merging anything from `goal/v4.context` (not final; D-521 handover: "only through git, after asking which branches are final").

## Still open, in the order the Plan needs it
1. **Step 0 (owner's gate):** OC-1 to OC-5 confirmed; split check recorded in `goal.md` (9 top-level items: FR-41, FR-42 with FR-98 to FR-105, FR-110; NFR-23 to NFR-25; recommendation: keep together); `Depends on` checked against RUN's merged and CONTEXT's approved interfaces.
2. **Samples A and B are not marked** (D-521 (3)): the owner marks them **during Plan, before step 4**. Drawn on `spike/builder-samples` (worktree `.claude/worktrees/builder-samples`): A, definitions and facts, `gemma4:12b-it-qat`, 120 cards (settles D-382); B, items and relations, `gemma4:26b`, 128 cards (settles D-384). Pages `specs/mia/explore-skill-rework/forms/nfr23-a-marking.html`, `nfr23-b-marking.html`; `specs/mia/goals/G-V4.BUILDER/nfr23-sample-plan.md` section 6 says "Marks: (the owner's; not yet given)". Offer the pages early (they take time); results go into section 6 and decide NFR-23's evidence (at least 91 right, at most 4 invented per sample of at least 120).
3. **Step 1a** HLS part: N-6 as a workflow in the backend container (D-520), the page in the web app reached from the graph viewer (D-381), dependencies, hard bounds only (FR-103's limits as settings).
4. **Decomposition:** N-6 into `decomposition.yaml` (protected: an approved amendment); interfaces to N-2.4.1 (runner, RUN's IF on `goal/v4`), N-3.2 (context tables, IF-301 v6) and N-5 (viewer), each with mock and contract suite before code. `architecture.sysml`: `ContextGraphBuilder` still says "its own standalone node N-6" (fix per D-520).
5. **Step 1b** requirements (EARS, batches of 5 to 7) refining FR-98 to FR-105, FR-110; the SysML agent view (`@ModelStep` per builder step, documents `@Untrusted`, TB-context `@TrustBoundary`).
6. **Agent-app material — BUILDER is the first subgoal of G-V4 with a model step:** eval suite from the owner's marks (spike C option 1, the n6 sample, samples A and B) with a holdout split; model pins (`gemma4:12b-it-qat` default, `gemma4:26b` by choice, NFR-24; `num_ctx` 8192) in `specs/mia/eval-spec.md`; NFR-23 criteria with the bar fixed; the equivalence check of D-521 (2) (the workflow gives the same proposals as `option1.py` / `option_df.py` on the same documents, model and settings) as a criterion with its test requirements; threat model and red-team cases for NFR-25 (instruction-like text, "confirm all items", text asking to ignore the checks); budgets (tokens, time per document, VRAM) checked with Z3.
7. Test spec with scenarios, test requirements, red tests (staged with an apply script; the owner installs), `plan.md` with a deployment section (M51: the living MVP of D-750 on port 8686 shows `goal/v4`).

## Interplay with the other lines (2026-11-29)
- The Ollama server is shared and has no queue: before any eval or spike run look at `ListAgents` and tell running sessions. The living MVP (G-V4 T-LIVE-01) uses no model in its smoke checks.
- EDIT's Commit and merge, CONTEXT's merge of `goal/v4`, REPLAY's and EDITPLUS's Plans run in parallel; BUILDER touches `review-log.md`, `architecture.sysml`, `decomposition.yaml`, `eval-spec.md`: whoever merges second resolves.
- FR-104 (steps read the confirmed part within their budget) uses CONTEXT's `budget` in the header (IF-301 v6, REQ-WFM-169 to 171 on `goal/v4.context`).

## Numbers
Decisions: BUILDER's block D-520 to D-539, **next D-522**. Amendments: the old note "A-176" is stale (VIEW took it); proposed block **A-280 to A-289** (free on every branch, 2026-11-29; the owner confirms at step 0). Deferrals: proposed **TD-140 to TD-149** (free). Top-level items: FR-111, NFR-26 next. Taken elsewhere: G-V4 D-750 to 779; EDITPLUS (proposed) D-780 to 809, A-270 to 279, TD-130 to 139; EDIT TD-120 to 129; MIGRATION TD-100 and up.

## Start prompt
```
Start Phase 2 (Plan) of G-V4.BUILDER. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/builder-workflow/specs/mia/handover-2026-11-29-g-v4-builder-plan.md,
then handover-2026-11-24-g-v4-builder-plan-waits.md, specs/mia/goals/G-V4.BUILDER/top-level-spec.md and goal.md, and
D-379 to D-391, D-473, D-520, D-521 in specs/mia/review-log.md. Create the line as the handover says and work only in
.claude/worktrees/goal-v4-builder. Load dev-workflow, plan-phase, agent-app, agent-app-plan and decomposition.
Do step 0 and stop at its gate with a questionnaire (including the number blocks and when the owner marks samples A and B).
No model runs without telling running sessions first. Next free decision D-522. Do not push.
```
