# Verification report: G-V4.REVIEWCTX

Goal: G-V4.REVIEWCTX   Branch: goal/v4.reviewctx (base 81f49212, head f98913ba plus later plan commits)   Date: 2026-12-13
Reviewer: AI reviewer (Claude Sonnet 5.5, fresh session, did not implement)   Proposed verdict: **verified with open items** (no blocker in the data; slice 1 graphs and the real-model smoke are not yet verifiable; F-1 needs the owner)
Status: Proposed
Scope: data only (library/nodes, library/pipelines, skills/*.md), REQ-RCX-001 to 034, TC-RCX-002 to 014, TR-RCX-001 to 010. No eval suite is touched, so no eval criterion is decided here and no model was run.

## 1. Protected files
`git diff 81f49212..HEAD` over tests/acceptance, tests/helpers, tests/smoke, contracts, test-requirements:

| Path | Change | Amendment | Installed copy equals staged copy |
|---|---|---|---|
| specs/mia/goals/G-V4.REVIEWCTX/test-requirements.md | new | A-330 (owner ticked) | yes (cmp) |
| tests/acceptance/test_reviewctx_routes.py, test_reviewctx_editor.py, tests/helpers/reviewctx_fixtures.py, tests/smoke/smoke_reviewctx.py | new | A-331 (owner ticked) | yes |
| tests/acceptance/test_graph_loader.py, test_migration_import.py | changed | A-332 (owner ticked) | yes |
| tests/acceptance/test_stored_graph_run.py, test_run_graph_order.py, contract/test_if_301_v5_load.py | changed | A-333 (box NOT ticked, see F-1) | yes |

No other protected path changed; `contracts/` and `benchmarks/` untouched. Diff sizes of A-332/A-333 files (4 to 17 lines each) match the stated reasons in the notes (names list, oracle exclusion of the five changed skills, empty heading block). `tests/test_review_skills.py` (not protected) changed by 3 lines as stated. No skip/xfail added in the new tests (grep).

## 2. Checks re-run (this session, venv mia312)
| Check | Result |
|---|---|
| test_reviewctx_routes.py | 22 tests OK |
| test_reviewctx_editor.py | 5 tests OK |
| test_graph_loader.py (7), test_migration_import.py (3), test_run_graph_order.py (6), test_stored_graph_run.py (8), contract/test_if_301_v5_load.py (10), tests/test_review_skills.py (10) | all OK |
| `bash tools/check_reviewctx_nocode.sh` | exit 0, 63 changed files, none a product file |
| `plant_defects.py defects.json --python <venv>` | 11 defects, 0 NOT CAUGHT; baseline 0 failing |
| trace_check on goal folder, REQ-RCX entries | only "requirements.md not in architecture.sysml" class (goal-folder view); the system-wide run (`--spec-dir specs/mia`) lists REQ-RCX as "in architecture.sysml but not in requirements.md" WARN. The 700+ ERRORs of both runs are other goals' ids (HR-0xx, IF-, FR- ...) and BM-MIA-001/002; not caused by this goal (handover calls this the usual project-root class). Not compared against base: see section 6 |
| `python3 -I tools/check_sysml_model.py .` | OK ("acceptance criteria: 40") |
| `bash tools/check_sysml.sh` | 4 files, 0 errors, 0 warnings (rc 0) |
| goal_check (`--spec-dir specs/mia --parent-ref goal/v4`) | ERRORs/WARNs are other goals (GL1, GL10 on CHATPIPE/KOKORO); the parent's G-V4 Subgoals line does not list G-V4.REVIEWCTX yet (GL1: patch `parent-goal-subgoal-row.patch` is "not applied") |
| test_doc_check on the 4 new goal test/helper/smoke files | 0 errors. On `tests/test_review_skills.py` 16 errors (T1/T3, missing docstrings), pre-existing tests of that file, not touched by the goal beyond 3 lines |
| regress.sh | not re-run (instructed); handover: unit suite green except test_decide_guard and test_judge_calibration (same at base) |

## 3. Verification matrix
| Requirement | Evidence (check, file) | Result |
|---|---|---|
| REQ-RCX-001 five named graphs | TC-RCX-001 / SMOKE-REVIEWCTX-001 on the owner's store | owner/smoke, not yet verifiable (slice 1) |
| REQ-RCX-002 header and budget | TC-RCX-001; TC-RCX-002 (editor refuses rule breaks) | owner/smoke, not yet verifiable |
| REQ-RCX-003 source note per item | TC-RCX-001; editor rule `source_note` refused in test_reviewctx_editor | smoke part not yet verifiable; refusal tested green |
| REQ-RCX-004 change is a version | TC-RCX-002 `test_a_kept_change_is_a_new_version_and_a_restore_...` | met |
| REQ-RCX-005 rule-breaking change refused | TC-RCX-002 `test_a_change_that_breaks_a_rule_is_refused...` | met |
| REQ-RCX-006, 007 registry, `other` first | TC-RCX-003 (fixture); TC-RCX-001 on real store | fixture met; owner's registry not yet verifiable; `other`-first not plantable (known) |
| REQ-RCX-008 matching field reads two graphs | TC-RCX-003 `test_each_question_reads_...`; pipelines read rev/reg/fld | met |
| REQ-RCX-009 no match, ctx.none | TC-RCX-003 `..._without_a_field_reads_ctx_none`, tie test; default item `ctx.none` in registry read | met |
| REQ-RCX-010 unreadable registry | TC-RCX-004 | met |
| REQ-RCX-011 failed read, empty paragraph | TC-RCX-005; `on_error: default` on all reads (inspected) | met |
| REQ-RCX-012 existing read stage | TC-RCX-006 `test_a_graph_is_read_only_by_the_read_stage...`; nodes use `code.read_context@1` | met |
| REQ-RCX-013 no version in descriptor | TC-RCX-002 `test_no_review_pipeline_names_a_version`, `..._newest_version...`; inspected | met |
| REQ-RCX-014 confirmed only | TC-RCX-006 `test_headings_and_confirmed_text_only`; planted defect "a proposed item is read" caught | met (see F-3 on trust) |
| REQ-RCX-015 headings as data, before question | TC-RCX-006; inspected: each of 5 templates holds both headings once, question after `{{field}}`, strings exact | met |
| REQ-RCX-016 tools and max_safety stay | TC-RCX-007; inspected skills diff (only version, pipeline, steps change) | met |
| REQ-RCX-017 budget cut | TC-RCX-006 two tests; descriptors 800/400/800 | met |
| REQ-RCX-018 to 021 four review skills | TC-RCX-008; pipelines review.abstract@2, full@3, section@2, keywords@3 inspected | met |
| REQ-RCX-022 research planning | TC-RCX-009 two tests; escalate@4 diff vs @1 inspected | met |
| REQ-RCX-023 new beside old | TC-RCX-007; `git diff --diff-filter=MD -- library` empty (no old file modified or deleted) | met |
| REQ-RCX-024 record names graph and version | TC-RCX-010 first test | met by fixture; real record not model-verified |
| REQ-RCX-025 review_summary no read | TC-RCX-010 second test; review_summary files absent from diff | met |
| REQ-RCX-026 steps +3 | TC-RCX-011; skills 1 to 4 and 150 to 153 | met |
| REQ-RCX-027 seconds same | TC-RCX-011; skills diff | met |
| REQ-RCX-028 with/without | TC-RCX-012 two tests | met (INFO-RCX-001 is the owner's reading) |
| REQ-RCX-029 no program file | TC-RCX-013 tests and script; script exit 0 | met |
| REQ-RCX-030, 031 headers pass rules, budget 800 | TC-RCX-001 smoke | owner/smoke, not yet verifiable |
| REQ-RCX-032 context per step | TC-RCX-009 `test_only_the_planning_step_gets_the_graphs`; reads only inside `escalate.then` | met |
| REQ-RCX-033 new field is data | TC-RCX-014 | met |
| REQ-RCX-034 registry without confirmed item | TC-RCX-004 | met |
| SMOKE-REVIEWCTX-002, INFO-RCX-001, VAL-017 to 019 | needs the real model / the owner | not run, Deploy/Validate |

Test requirements (a): TR-RCX-001 (fake store) and 002 (scripted model) used by TC-003 to 012, 014: met (fixture file and scripted model inspected through test names and a green run). TR-RCX-003 (real library and skills): runs go through `Core` on the checkout: met. TR-RCX-004 (copies isolated): TC-007/014 on copies, defect tool restores byte for byte (git status clean afterwards): met. TR-RCX-005, 006 (smokes), 010 (owner's reading): not yet verifiable. TR-RCX-007 (exact comparisons) met by inspection of assertions. TR-RCX-008 (each check can fail): 11 planted defects, all caught. TR-RCX-009: the second no-code test plants a python change and is green. Not independently re-derived: that each of the 11 defects maps to every check TR-RCX-008 names (the planted-defect table shows plausible catches).

## 4. Data review against requirements and plan interface
- Previous files: no modified or deleted file under `library/` since the base (every `library` change is an added file). The five new nodes and five new pipelines are new ids/versions; `view.research_plan` and research.baseline/decompose/typed/escalate@1 to @3 untouched. Met.
- Skills: only `version`, `pipeline:` and `budget.steps` change; `tools`, `max_safety`, `seconds`, `model`, `status_block` equal. Steps +3 for each (1 to 4; research 150 to 153).
- Pipelines: reads `rev`, `reg`, `fld` with `on_error: default`, default `{"text": "", "event": {}, "items": []}`, registry default items `[{"graph": "ctx.none"}]`, budgets 800/400/800, `$registry.items.0.graph` as the field reference; the review read has no `version` key. Matches the interface in plan.md. Model node wires `review: $review.text`, `field: $field.text`.
- research.escalate@4 equals @1 except the three reads at the head of `escalate.then` and the plan step on `view.research_plan_ctx@1` with the two wires; the `origin` field lost its `parent` key (see F-4).
- Nodes: input schema gains `review` and `field` as required strings; the template prefix is the two headings; the rest of each template is byte-equal to the previous version except for the prefix (diffed for view.review_full; the other four by the same script check of the heading count and order, not by a full diff).
- Unspecified behaviour: none found in the prompts (no new instruction, tool or threshold); only the two headings are new prompt text, as required.
- Leak review: the reads return only what the read stage returns (confirmed items by REQ-RCX-014; the "proposed" defect is caught by four checks). The graph text reaches only the model step of each skill through the template slot, under a "data" heading; in research only the `plan` step (REQ-RCX-032). See F-2, F-3 for residual points.

## 5. Findings
| ID | Severity | Finding | Proposal |
|---|---|---|---|
| F-1 | Medium (process, P9) | Amendment A-333 is installed (commit f98913ba, authored by the owner's git identity) but its note still shows `- [ ] A-333 approved by the owner`; the handover also says "staged, not installed". The installed files equal the staged ones. The agent did not tick it. | The owner ticks the box in `specs/mia/amendments/A-333-note.md` (or confirms in the review log) so the approval is on record before merge. Check the Status/History lines after approval. |
| F-2 | Low | Graph text is separated only by its heading ("(confirmed, data)"), with no delimiter such as the `<<<...>>>` markers the same templates use for the conclusion and abstract. An instruction-like confirmed item (fixture `ALGINSTR-1`) reaches the prompt as plain text; REQ-RCX-015 only requires the headings, and tools/permissions cannot change (REQ-RCX-016), so this is within the spec. | None required. Optionally record as a Validate note (VAL-018/019): watch for review answers obeying graph text. Any delimiter would be a Plan amendment (REQ-RCX-015 wording). |
| F-3 | Low | The confirmed-only rule (REQ-RCX-014) and the budget rest on the existing read stage (`code.read_context@1`); this goal adds no filter of its own. The tests prove it with the fixture store only. The owner's store is checked only by SMOKE-REVIEWCTX-001 (0 items marked proposed), which has not run on real graphs. | Run SMOKE-REVIEWCTX-001 on a copy of the store after slice 1 before relying on it. |
| F-4 | Low (informational) | In research.escalate@4 the `origin.parent` key was dropped and replaced by a note; the old @1 `parent` pointed to research.decompose@1. The pipeline is a copy of @1, not of @3. | None, or add `parent: research.escalate@1` for traceability; no requirement covers it. |
| F-5 | Low (informational) | In research the reads happen only on the escalate branch, and the plan output (sub-questions) feeds web search. Text of the owner's confirmed graphs can therefore shape web search queries. Within REQ-RCX-022/032 and the owner's privacy stance (privacy non-issue), but it is a flow of graph text towards an external service through model output. | Note for Validate; no change. |
| F-6 | Low (test hygiene) | `tests/test_review_skills.py` (not protected, touched by T-04) fails the repo's test_doc_check (16 errors, missing docstrings/Given-When-Then comments); the errors predate the 3-line change. | Backlog. |
| F-7 | Info | `goal_check` GL1: parent `goal.md` Subgoals line does not yet list G-V4.REVIEWCTX (`parent-goal-subgoal-row.patch` not applied); D-987 (new id for a shared node) and the plan gate show owner ticks in plan.md only for the gate; D-987 confirmation is not verified by this review. | Owner applies the patch / confirms D-987 at the merge. |

No blocker. No finding needs a protected-test change.

## 6. Not verified and why
- Slice 1 graphs (REQ-RCX-001 to 005, 030, 031, and the registry on the real store): the owner builds them; SMOKE-REVIEWCTX-001 needs them.
- Any behaviour with the real model (SMOKE-REVIEWCTX-002, INFO-RCX-001, VAL-017 to 019, transcript review F): not run by instruction; no eval suite, baseline or holdout is touched, so no criterion is decided here. Pins unchanged (MP-light).
- Budgets of tokens/time/VRAM measured on the host: not measured (no model run).
- Trace check baseline comparison (errors at the base vs. now) not done; the listed errors concern other goals' ids.
- Static/security tooling (ruff, semgrep, gitleaks, pip-audit): not applicable, no code or dependency changed (no-code check green); not run.
- Regression suite (tools/regress.sh): taken from the handover, not re-run.
- Quality-model evidence (quality.md), deferrals: none specific to this goal found.

## 7. Sign-off
- [X] Verified, approved by the owner
