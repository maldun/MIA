# Research G-V4.REVIEWCTX (Explore, 2026-12-13)

Read-only, scoped; by a scout subagent on branch `goal/v4.reviewctx` at `6f7b5d6f`. No model run, no test run, no holdout opened. Paths are relative to the repo root. Facts are unchecked by a run.

## Facts
| # | Question | Finding | Evidence |
|---|---|---|---|
| R-1 | What is the review skill today? | Five skill files (`review_abstract` v1, `review_full` v2, `review_keywords` v2, `review_section` v1, `review_summary` v1), each pinned to a pipeline of ONE model step (`use` a `view.review_*` node), status draft. No pipeline has a context input. | `skills/review_*.md:3`; `library/pipelines/review.*/N.json`; `library/nodes/view.review_*/` |
| R-2 | Where is the multi-step review? | In code, not in a graph: `run_review` → `plan_keywords` → `make_screeners` → `ReviewRun.run`; model calls through `run_skill(name, inputs)`, inputs carry no graph reference. | `extensions/review/review_chat.py:229,271,309,313`; `review_stages.py:233,326`; `review_models.py:18-55` |
| R-3 | Can a step name a stored context graph today? | Yes, by D-529 (replacing D-527's field): a data node `descriptor.context` = {graph, version, budget} wired into the read stage `code.read_context`, whose text feeds the model step. The run records graph and version in a `context_read` event. | `library/nodes/code.read_context/1.json`; `context_builder.py:636,655,674`; `common_operations.py:84-85,111-117`; `specs/mia/goals/G-V4.BUILDER/requirements.md:25,535` |
| R-4 | Is it used by any review step or shipped workflow? | No. No `descriptor.context` or `code.read_context` in `library/`, `skills/`, `extensions/review/`, fixtures. | grep by the scout |
| R-5 | Does naming a graph in the review need code? | Probably not for the graph itself: a new `view.review_full@3` (input `context` in its template), a pipeline `review.full@3` with a `code.read_context` step and a descriptor literal, a skill version bump, and a re-import of the skill graph. **Unverified**; and whether the review code's `run_skill` path accepts the changed pipeline unchanged is not checked. | `pipeline_graph.py:130-134`; `graph_run.py:12`; `skill_converter.py`, `graph_import.py` |
| R-6 | Stored shape and rules | Header {kind "context", categories, relations, budget}; items are nodes with `data.source`; "confirmed" = no `proposed` key. **Eight** rules (header, step_identity, connection_endpoints, duplicate_connection, category, budget, source_note, relation); the "seven" of D-634 is older. | `graph_model.py:56`; `graph_rule_set.py:34`; `G-V4.CONTEXT/requirements.md:181`; sample `tests/fixtures/graphs/context.cp13.json` |
| R-7 | Ways to fill a graph without code | Graph editor (header as JSON text, copy from another graph), builder skill `context_build` on documents, owner confirms with "confirm all proposed". | `graph_app/editor.js`; `skills/context_build.md`; `library/pipelines/context.build/1.json` |
| R-8 | Owner's store | 0 context graphs at CONTEXT's Deploy; SMOKE-CONTEXT-001 to be re-run after MIGRATION's import (unverified against the database). | `specs/mia/handover-2026-11-30-g-v4-lines-evening.md:10`; D-863 |
| R-9 | Fields of expertise on record | Only RV52: applied mathematics (optimisation, signals, numerical analysis, algebra). | `ui/REQUIREMENTS_RESEARCH.md:67` |
| R-10 | Review evidence | Suite `eval/suites/review_toy` (7 cases, fictional corpus, offline); no review baseline in `eval/baselines/`. | scout listing |

## Findings for the goal
- **F-1 (risk to OC-2 and OC-4):** the review's workflow is code (R-2) and no review step reads a graph (R-4). Making the review skill read a context graph is a change of library data (R-5), which OC-4 allows only if "library files" count as data. If the code path must pass the graph, a code change is needed and the owner decides.
- **F-2:** the field graphs need no review change to exist and be browsed (OC-1); only OC-2 and OC-3 touch the review.
- **F-3:** `review_toy` is a fictional corpus, so it cannot judge whether a mathematics graph helps a real review; the quality notion must come from the owner.

## Not looked at
Case contents, `world.json`, holdout suites, test bodies, `review_models`/`review_chat` beyond the call sites, the live store.

## Spike R-5 (Plan, 2026-12-13): can a review step read a graph with library files only?
Throwaway, in memory, fake model, no Ollama, nothing written to the repo (the copy of `library/` and `skills/` lived in a temporary folder and was removed). Exploratory evidence, not a verification; the code of the spike is not kept.
- **Set-up:** a copy of `library/` and `skills/` with three data changes: node `view.review_full@3` (input `context`, one template paragraph), pipeline `review.full@3` (step `code.read_context@1` with the descriptor `{graph, budget}` as a literal wire, its `text` into the model step), skill `review_full` version 3 pinned to the new pipeline. A fake graph store held a context graph with two confirmed items and one item marked proposed. Run: `Core.run("review_full", ...)` on the old runner (no stored graph for `review.full@3`).
- **Result:** the pipeline passes `Core.check()`; the run ends `done`; the one model prompt holds both confirmed items and not the proposed one; the read step's `done` event in the run record names graph, version, item count and tokens inside the first 200 characters (`{"graph": "ctx.review", "version": 1, "items": 2, "tokens": 8}`). There is no event of kind `context_read` on this path (the old runner has none); FR-126 is met in the done-event form (D-983).
- **Finding S-1:** the skill's `budget.steps: 1` stopped the run ("budget exceeded: steps") because the read step counts as a step; the skill file must say `steps: 2`. That is a data change, but it raises a limit of the skill (NFR-033 wording, D-983).
- **Not shown:** a real model; the stored-graph (converted) path of the review; the other three review skills and the research skill (a planning step `view.research_plan@1` exists in `research.escalate@1`, read from files only); the protected tests that count skill files and versions (BUILDER's A-310 changed such counts once, so Plan expects the same kind of amendment here).

## Spike S-2 (Plan, 2026-12-13): a registry graph chooses the field (D-986)
Throwaway, in memory, fake model, as S-1; nothing kept. Pipeline copy with four reads: `ctx.review`; the registry `ctx.fields` read with the question; the graph named by `$registry.items.0.graph` wired into the descriptor of a third read; a model node with two graph paragraphs. The registry held three items in this order: `other` (no keywords, graph `ctx.none`, empty), `optimisation` (keywords gradient, convex, minimiser, descent, Lagrange) and `algebra` (group, ring, field, module, homomorphism).
- **Result:** `Core.check()` passes; "Does gradient descent converge on convex functions?" put the review text and the optimisation text into the prompt, "Is every finite group a ring?" the review text and the algebra text, "Poetry of the Renaissance" the review text alone; adding one graph `ctx.chemistry` and one registry item made a matching question read it, with no file of the pipeline changed. The old runner resolves `$registry.items.0.graph` inside a nested descriptor (`pipeline.py` `resolve`, `lookup`).
- **Finding S-3:** `code.pick_field` is not available on the old runner (it is registered for converted pipelines only); the dotted reference replaces it. The read stage ranks by word overlap and keeps ties in graph order (`context_builder.py:636-650`), which is why the item `other` must come first.
- **Not shown:** real questions and real keywords; two fields with equal overlap beyond the tie rule; the converted path.

## Spike S-4 (Plan step 3, 2026-12-13): the failure cases of the registry route
Throwaway, in memory, as S-2, with `"on_error": "default"` and a default value on each of the three read nodes (empty text; for the registry the default item list names `ctx.none`).
- **Result:** the run ended `done` in all seven cases. Normal: both paragraphs filled. Registry with no item, registry with only a proposed item, registry read raising, field graph read raising, field graph missing: the field paragraph empty, the review paragraph filled. Review graph read raising: the review paragraph empty, the field paragraph filled. A wire reference that cannot be resolved (`$registry.items.0.graph` on an empty registry) is caught by the `on_error` of the node that holds it (`pipeline.py`, the try around the node, lines 452 to 462).
- **Consequence:** REQ-RCX-010, 011 and the new REQ-RCX-034 are met by library data (`on_error` and `default` in the pipeline file); no code.

