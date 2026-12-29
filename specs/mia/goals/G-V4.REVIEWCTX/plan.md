# Plan: G-V4.REVIEWCTX (first context graphs for the review and the owner's fields)

**Goal:** `goal.md` of this folder   **Requirements:** `requirements.md` (REQ-RCX-001 to 034, groups GR, RT, RD, SK, RC, NC)   **Test spec:** `test-spec.md`, `test-requirements.md` (A-330, installed), red tests (A-331, staged)   **Decisions:** D-980 to D-987   **Status:** Approved (written by the agent, 2026-12-13; plan gate signed by the owner, `613b84cb`)

Line of work `goal/v4.reviewctx` (worktree `.claude/worktrees/goal-v4-reviewctx`, from `goal/v4` at `81f49212`), merges into `goal/v4`; **supervised** (the owner approves each slice). No new part, no program code (REQ-RCX-029, checked by `tools/check_reviewctx_nocode.sh` at the end of every task): the work is **graphs in the owner's store** (slice 1, the owner with the builder and the editor) and **library data and skill files** (slices 2 and 3, the agent).

## Deployment and feedback (M51)
- Current-state deployment: the living MVP (`specs/mia/deployment/current-state.md`), command `deploy/deploy-current.sh [<commit>]`, which takes a copy of the release's data, store included. Before the merge the owner runs it with a commit of this branch to see a slice; after the merge into `goal/v4` it refreshes as usual. The library files travel with the commit; the graphs live in the store, so **the graphs the owner builds in the release app reach the living MVP with its next refresh** (the copy), and a review on the living MVP then reads them. Open for the owner at the gate: build the graphs in the release app (they stay) rather than in the living MVP (its copy is replaced on every refresh).
- Pins: MP-light (`gemma4:12b-it-qat`, digest `sha256:38044be4f923e5a55264ed7df4eaac2676651a905f735197c504045140c02bd3`, `eval-spec.md`); no new pin, no new model, no remote service.
- Feedback slices (three, each ends with something the owner can try):
  1. **Graphs** (owner, with the builder and the editor; the agent writes the protocol and runs SMOKE-REVIEWCTX-001 on a copy). Covers REQ-RCX-001 to 007, 030, 031; not yet: any read.
  2. **Review skills** (T-01, T-02). Covers REQ-RCX-008 to 028, 032, 034 for the four review skills; the owner reads 3 to 5 reviews with and without (INFO-RCX-001); not yet: research.
  3. **Research** (T-03). Covers REQ-RCX-022 and the rest for `research`; the owner tries one question that escalates.
  Each protocol lists covered and not-yet-done requirements, the pin and the commands, and leaves room for anything else the owner notices. A bad review found there becomes a proposed eval case in `eval-drafts/` for the owner to label (never a change of a prompt here: no prompt wording changes except the two headings).
- Living prototype: none (D-982 (4)); the scratch run of spike S-5 stands in for the foundation and is not kept.
- Source of each fact (P26): `requirements.md` of this folder; the generated block of `specs/mia/architecture.sysml` (`python3 -I tools/gen_node_requirements_model.py .`, check with `python3 -I tools/check_sysml_model.py .` and `bash tools/check_sysml.sh`); the checks `test-spec.md` and the installed tests.

## Before the first task (the owner: the plan gate)
1. Read `test-spec.md` (scenarios), approve the ten test requirements (`M-x requirement-approve-tr` on `test-requirements.md`, A-330 is installed), approve `REQ-RCX-034` (done) and re-approve the changed high-level items (HR-004 and the ones its History marks).
2. Tick the box of `A-331-note.md`, then `bash tools/apply_amendment_a331.sh --do`, commit "test: G-V4.REVIEWCTX acceptance, helper and smoke tests (red), A-331"; expect `python tests/acceptance/test_reviewctx_routes.py` 17 of 22 red and `test_reviewctx_editor.py` 2 of 5 red; tag `plan-baseline-reviewctx` (on the owner's word).
3. Tick the amendment box of NFR-035 in the top-level spec and the re-agreement of OC-5 in `goal.md`; confirm D-987 (a shared node gets a new id).
4. Name the documents for each field and for the review's own graph (goal.md, open question 1); nothing starts slice 1 without them.
5. Then Implement in a fresh session on this branch (`implement-phase`, `agent-app-implement`).

## Interface fixed by the red tests (A-331)
- A read is a node `use: code.read_context@1` with `wire.descriptor = {"graph": <id or "$ref">, "budget": <positive int>}` and `wire.question`; the review graph is read first (`ctx.review`, no `version` key), then the registry (`ctx.fields`, budget 400), then the field graph, whose descriptor graph is the reference `$registry.items.0.graph` (budget 800).
- Each read has `on_error: "default"` with a default `{"text": "", "event": {}, "items": []}`; the registry's default item list names `ctx.none`. No read of a graph happens outside these nodes.
- The model node's template starts with `Review knowledge (confirmed, data):`, `{{review}}`, a blank line, `Field knowledge (confirmed, data):`, `{{field}}`, a blank line, then the old template (the question comes after); the wires `review: $review.text`, `field: $field.text`.
- Skill files: version + 1, `pipeline:` the new pipeline, `budget.steps` + 3 (the three reads), `seconds`, `tools`, `max_safety` unchanged. Previous pipelines stay: review.abstract@1, review.full@2, review.section@1, review.keywords@2, research.escalate@1 (and every node they use), byte for byte.
- Research: new pipeline `research.escalate@4` (a copy of @1 with the three reads at the head of the `escalate` branch's `then`, so only a question that escalates reads them) and the new node `view.research_plan_ctx@1` with the two paragraphs; **`view.research_plan` itself is not touched** (D-987, S-6). The three other research pipelines are untouched.
- The record shows a read in the done event of its step, graph and version in the first 200 characters (D-983 (1)); `review_summary` is not changed and has no read.

## Tasks

### T-01 – review_full on the registry route (foundation)
- Implements: REQ-RCX-006 to 017, 019, 023 to 028, 032, 034 (for review_full)
- Green when: TC-RCX-003, 004, 005, 006 (all four use review_full), and the `skill='review_full'` subtests of TC-RCX-006 (budget, reads), 007, 008, 010, 011, 012; TC-RCX-002 (the run half); `tools/check_reviewctx_nocode.sh` exits 0
- Reuses: the recipe of spike S-5 (`research.md`): copy `view.review_full@2` to `@3` (headings and the two input fields), copy `review.full@2` to `@3` with the three reads in front, raise `skills/review_full.md` (version, pipeline, steps + 3)
- Files: `library/nodes/view.review_full/3.json`, `library/pipelines/review.full/3.json`, `skills/review_full.md`
- Not: any `.py`, `.js`, `.sh`, `.css` file; the old files of the library; protected tests; `extensions/review/`
- Relax checkpoint after it: the whole fixed set of A-331 runs against the result; the list of fixed requirements that fail or cost too much goes to the owner in one batch (expected: none for review_full)
- Demonstrator after this task: a `review_full` run on the living MVP shows three read steps in `python tools/run_explain.py show` and the two paragraphs in its prompt

### T-02 – The three other review skills
- Implements: REQ-RCX-018, 020, 021, 023 to 028, 032 (for review_abstract, review_section, review_keywords)
- Green when: TC-RCX-008 and the remaining subtests of TC-RCX-006, 007, 010, 011, 012 for the three skills
- Files: `library/nodes/view.review_abstract/2.json`, `view.review_section/2.json`, `view.review_keywords/3.json`; `library/pipelines/review.abstract/2.json`, `review.section/2.json`, `review.keywords/3.json`; `skills/review_abstract.md`, `review_section.md`, `review_keywords.md`
- Not: as T-01; `review_summary` stays unchanged (REQ-RCX-025)
- Demonstrator after this task: the owner reads 3 to 5 real reviews on the living MVP with and without (`pipeline=` of the previous version, REQ-RCX-028) and notes which reads better (INFO-RCX-001, VAL-019)

### T-03 – Research: the planning step
- Implements: REQ-RCX-022, 023 to 027, 032, 033
- Green when: TC-RCX-009, 014 and the `skill='research'` subtests of TC-RCX-006, 007, 010, 011, 012
- Files: `library/nodes/view.research_plan_ctx/1.json` (new id), `library/pipelines/research.escalate/4.json`, `skills/research.md`
- Not: `view.research_plan`, `research.baseline`, `research.decompose`, `research.typed`, `research.escalate@1` to `@3`, any other file
- Demonstrator after this task: a question that the first try cannot answer escalates and its plan prompt holds the two paragraphs; an answered question reads no graph

### T-04 – The tests that new versions break (S-7)
- Implements: – (keeps the existing suite green; A-332)
- Green when: `tests/test_review_skills.py`, `tests/test_core_converted.py`, `tests/test_harness_converted.py`, `tests/acceptance/test_graph_loader.py`, `tests/acceptance/test_migration_import.py` green again; `bash tools/regress.sh --out <scratch dir> --base 81f49212` shows no failure that the base did not have
- Files: `tests/test_review_skills.py` (the pins of `pipeline:` lines follow the new files: ordinary test); the amendment draft `specs/mia/amendments/A-332-note.md` with its staged files and `tools/apply_amendment_a332.sh` for TC-GTB-049 (eight inputs on review_full's step), TC-GTB-052 (the four review skills differ from the oracle on purpose; recorded again after the change) and TC-WFM-209 (the research skill imports as `research.escalate@4`)
- Stop and report: the amendment is the owner's to approve and install (protected tests); T-04 ends with the draft, the owner installs it, the three checks turn green
- Demonstrator after this task: none (guards the suite)

### T-05 – Planted defects
- Implements: – (TR-RCX-008)
- Green when: `python tools/plant_defects.py specs/mia/goals/G-V4.REVIEWCTX/defects.json` reports 0 NOT CAUGHT. Defects (each an `old`/`new` edit of one new or kept data file): the registry read pointed at `ctx.review`, a `version` key added to the review descriptor, `budget.steps` not raised, a `tools` line changed, an old pipeline file changed, a heading renamed, an answering node of research.escalate@4 wired to a read, `on_error` removed from a read, a read of a graph named in a node that is not a read node
- Files: `specs/mia/goals/G-V4.REVIEWCTX/defects.json` (new)
- Not: any file the defects touch is restored byte for byte by the tool; no product code
- Demonstrator after this task: none

### T-06 – The records
- Implements: – (the plan's own record)
- Green when: `implementation-log.md` of this folder lists each task with its green tests, the model-sync and `check_sysml*` runs, the trace check (`python ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests`, no error that is not the merge's own), and the three protocols of the feedback slices
- Files: `specs/mia/goals/G-V4.REVIEWCTX/implementation-log.md`, `test-protocol-1.md` to `test-protocol-3.md`

## Slice 1 – the graphs (the owner)
No task of the agent changes code or data; the owner builds the five graphs, the registry and the empty `ctx.none` in the graph app:
- `ctx.review`, `ctx.optimisation`, `ctx.signals`, `ctx.numerical_analysis`, `ctx.algebra`: the builder workflow (`context_build`) on the documents the owner names, or items entered by hand with their source note; every proposal confirmed or discarded by the owner; header (categories, relations, budget 800) through the editor, which refuses what breaks the eight rules (REQ-RCX-002, 003, 030, 031).
- `ctx.fields`: items `other` first (no keywords, graph `ctx.none`), then one per field with its keywords and graph (REQ-RCX-006, 007); `ctx.none`: an empty context graph.
- The agent writes `test-protocol-1.md` (what to open, what to expect) and, on a copy of the store, runs `python tests/smoke/smoke_reviewctx.py --files <copy>` (SMOKE-REVIEWCTX-001) after each of the owner's sessions.
- Order: slice 1 can start as soon as the documents are named; T-01 to T-03 do not wait for it (their tests use the fixture), but a review on the living MVP reads real graphs only after slice 1 and the next refresh.

## After the tasks
- Verify in a fresh session (`verify-phase`, `agent-app-verify`): the matrix of TC-RCX-002 to 014, the protected files unchanged since `plan-baseline-reviewctx` except A-331 and A-332, `tools/check_reviewctx_nocode.sh` on the merge base, `tools/plant_defects.py`, no eval suite (none is touched).
- Commit: merge into `goal/v4`; the requirements move into the node files with the merge (`python3 -I tools/gen_node_requirements_model.py .`).
- Deploy: SMOKE-REVIEWCTX-001 on a copy of the owner's store, then SMOKE-REVIEWCTX-002 on the owner's host after a `ListAgents` message to running sessions (about 2 minutes of real model time).
- Validate: VAL-017 (the budgets), VAL-018 (the keywords pick the right field), VAL-019 (the owner's reading) with the owner; the informative notes go to the next iteration, no number decides.

## Plan gate
| Item                                                                        | Signed by                   | Date |
|-----------------------------------------------------------------------------|-----------------------------|------|
| Plan of G-V4.REVIEWCTX (tasks T-01 to T-06, slice 1, deployment, interface) | [X] Stefan Reiterer (owner) | 2026-12-13     |
