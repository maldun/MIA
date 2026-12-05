# Handover: G-V4.BUILDER Implement can start (2026-11-29)

Replaces `handover-2026-11-29-g-v4-builder-plan.md` (kept as history). Read `CLAUDE.md`, this file and `specs/mia/goals/G-V4.BUILDER/plan.md`.

## Where
- Line of work `goal/v4.builder`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder` (off `explore/builder-workflow`, `goal/v4` merged at `f410b920`). Plan gate ticked by the owner 2026-11-29 (D-880), tag `plan-baseline-builder` (local). Nothing pushed: the owner pushes (`git push -4 -u origin goal/v4.builder && git push -4 origin plan-baseline-builder`).
- The sample pages and the oracle's source live on `spike/builder-samples` (worktree `.claude/worktrees/builder-samples`).

## The plan package (all in `specs/mia/goals/G-V4.BUILDER/`)
`goal.md` (OC-1 to OC-5), `top-level-spec.md` (amended D-520, D-523, D-527, D-534, D-872; all boxes ticked), `prior-art.md`, `high-level-spec.md` (HR-001 to HR-015), `requirements.md` (60 approved), `test-spec.md`, `test-requirements.md` (TR-BUILDER-001 to 010), `formal.yaml` (budgets, confirmed), `page-interface-note.md` (editor hooks), `plan.md`. System files changed: `architecture.sysml` (agent view, IF-106/107), `threat-model.md` (TB-context, THR-014 to 016), `eval-spec.md` (section G-V4.BUILDER), `decomposition.yaml` (N-6, A-290, A-291), `deferred.md` (TD-150). Decisions D-520 to D-539 and D-870 to D-881 in `specs/mia/review-log.md`.

## Design in five lines (read the decisions for the why)
1. The builder is MIA's own: spike C's option 1 ported unchanged (chunker, prompts, schemas, the spike's name and quote comparison, the strict relation rule), so the owner's marks carry over (D-521 (2), D-525, D-872).
2. A file tool: `tools/build_context.py <files or folder>` and 'Build from file' in the editor call one route (IF-106); a build saves the proposals as items marked `proposed` in a new version of the chosen context graph; the owner confirms in the editor; steps never read a proposed item (D-534).
3. Context per model step as a stage detail: a data node `descriptor.context` wired into the read stage `code.read_context`, whose text feeds a `{{context}}` slot of the model node (D-529, D-530). No runner change; limits by a time gate in the workflow.
4. Instruction-like text is flagged with `check.injection_signals`, whose shared phrase list gains the builder's phrases (D-874); spotlighting is deferred (TD-150).
5. Quality: NFR-23 by the owner's marks, carried over by the equivalence EV-builder_equiv (REQ-CGB-028, 029): the n6 sample (items and relations, MP-light) carries over; sample A (definitions and facts) is not reproduced (D-882); sample B (MP-full) is not marked.

## State of the checks
| Tests | Amendment | State |
|---|---|---|
| contract IF-106, IF-107 | A-291 | mock side green, real side skipped |
| part 1: TC-CGB-005 to 030, 039 to 048, 052 | A-292 | red (not implemented) |
| part 2: TC-CGB-001 to 004, TC-API-090 to 095 | A-293 | red by assertion; TC-API-094 green (a guard) |
| TC-CGB-024 equivalence | A-295 | stage 4, only with `MIA_BUILDER_EQUIV=1` |
| part 3: TC-GA-200 to 208, TC-CGB-050 | A-294 (not written) | after CONTEXT's merge: the condition of the plan gate |
| TC-CGB-049, 051, SMOKE-BUILDER-001 | – | written in T-09 from their approved scenarios |

Stubs on the line: `context_builder.py` (raises NotImplementedError), `tools/build_context.py` (exit 3), `graph_api_v2.create_app(..., build=None)`. The interface the tests fix: `tests/acceptance/builder_common.py`.

## First thing to do
1. **T-01 is done (D-882, 2026-11-30):** items and relations reproduce 13 of 13 (the n6 sample's marks carry over); definitions and facts 2 of 13, the difference stays in a re-run, so sample A does not carry over: (MP-light, definitions and facts) is unmeasured and the definitions step does not run until a new sample is marked. **A-296** (the measured pairs of today in the tests) must be installed by the owner before T-03; set `context_builder.MEASURED` to MP-light with items and relations only. Preflight: after every re-creation of the Ollama container, re-run the items part of REQ-CGB-029 (`plan.md`).
1a. **Open decision for the owner first (D-884):** the definitions step is not reliably deterministic (the A2 run differs from T-01's two identical runs in 2 of 13 documents), so exact equivalence cannot carry marks for definitions and facts. Ask the owner, as a questionnaire, which way: (a) measure the flip rate first (the definitions step three more times on the 13 documents in fresh processes, about 60 min, sessions told), (b) mark A2 anyway (`spike/builder-samples`: draw with `python3 -I spikes/lightrag/make_marking_nfr23.py A2 spikes/lightrag/nfr23-run/a2-light-df specs/mia/explore-skill-rework/forms/nfr23-a2-marking.html`, seed 20261130 fixed in section 7 of the sample plan) and change the rule for this kind to samples of the builder's own runs (requirements, eval-spec and tests by amendment), (c) take definitions and facts out of this goal (FR-98, D-382: a TLS amendment). Items and relations are not affected; T-02 can start in parallel, since its checks for definitions are the spike's and stay as they are.
2. Then **T-02** (`plan.md`), test first against the installed red tests; the planted defects of TR-BUILDER-009 at its end.
3. T-05, T-06 and T-08 need CONTEXT merged into `goal/v4` and `goal/v4` merged into this line: **ask the owner before that merge** (D-521 (4) rule), then write A-294 (editor checks against CONTEXT's IF-104 mock, hooks of `page-interface-note.md`; TC-CGB-050) for the owner's install.

## Numbers
Decisions D-885 to D-889 (block D-870 to D-889, D-881). Amendments: A-294 is reserved for part 3 of the red tests; A-296 staged (D-882); A-297 to A-299 free (block A-290 to A-299). Deferrals TD-151 to TD-159. Red-team RT-025 to RT-029 (RT-020 to 024 used). REQ-GA-209 to 219, TC-GA-209 to 219; REQ-API-096 to 099, TC-API-096 to 099; REQ-CGB-047 and up (new prefix); VAL-016 and up. THR-013 is CODE's; THR-017 and up need a check of every branch first.

## Rules this session learned
- Protected files change only by an amendment the owner installs (`tools/apply_amendment_aNNN.sh --do`, the command on one line). Generate install scripts without `__pycache__` files (A-292 needed a fix).
- Run red tests in a scratch copy of the repository with the drafts laid over it before staging; check `test_doc_check.py --tests-dir <folder>` (an `Example:` line at a line start, a comment in every test body).
- Recompute expected values with the oracle (`tests/helpers/builder_oracle`), never with the product (P11).
- Model runs: `ListAgents`, tell the running sessions, then run; TINY, TRANSFER and goal-v4-b1 were told for T-01. Facts about the machine come from the machine (`/sys/class/drm/card1/device/mem_info_vram_*`, `ollama ps`).
- Ideas for later goals noted in `goal.md`: step-skills (D-529, D-530), Claude as a builder model (D-873).

## Start prompt
```
Start Phase 3 (Implement) of G-V4.BUILDER. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/handover-2026-11-29-g-v4-builder-implement.md,
then specs/mia/goals/G-V4.BUILDER/plan.md. Work only in .claude/worktrees/goal-v4-builder. Load dev-workflow, implement-phase,
agent-app and agent-app-implement. T-01 is done (D-882), A-296 is installed. First put the open decision of D-884 to the owner as a
questionnaire, then do T-02, test first. Ask before merging goal/v4. No model runs without telling the running sessions first. Next free decision D-885. Do not push.
```
