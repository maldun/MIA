## G-V4.REVIEWCTX: first context graphs for the review skills and research (no version)

**Goal:** G-V4.REVIEWCTX (subgoal of G-V4; supervised)   **Branch:** goal/v4.reviewctx → goal/v4
**Accepted by:** the owner (merge by the owner; Verify signed off 2026-12-13, commit 07b5a126)
**TLS:** specs/mia/goals/G-V4.REVIEWCTX/top-level-spec.md   **HLS:** specs/mia/goals/G-V4.REVIEWCTX/high-level-spec.md
**Goal record:** specs/mia/goals/G-V4.REVIEWCTX/goal.md
**Plan:** specs/mia/goals/G-V4.REVIEWCTX/plan.md
**Verification report:** specs/mia/goals/G-V4.REVIEWCTX/verification-report.md (verdict: verified with open items; approved)
**Implementation log:** specs/mia/goals/G-V4.REVIEWCTX/implementation-log.md

### What changes
- Data only, no program code (REQ-RCX-029; `bash tools/check_reviewctx_nocode.sh` exit 0).
- Four review skills read the review's graph, the field registry and the field's graph before they judge; research reads them at the head of its `escalate` branch.
- Records, test protocols, planted defects (`defects.json`, 11 defects, 0 NOT CAUGHT) in the goal folder.
- Merge of `goal/v4` into the branch (`ed39aecb`, clean, 11 incoming EDITPLUS commits; no conflict).

### Agent changes
**Models:** no pin changes; no model was run (no eval suite touched, no baseline update after this merge).

| Skill / pipeline | Old | New | What changed |
|---|---|---|---|
| `review_full` / `review.full` | skill 2 / pipeline @2 | skill 3 / pipeline @3 | reads `rev` (`ctx.review`, 800), `reg` (`ctx.fields`, 400), `fld` (`$registry.items.0.graph`, 800); each `on_error: default`; steps + 3 |
| `review_abstract` / `review.abstract` | skill 1 / @1 | skill 2 / @2 | same reads |
| `review_section` / `review.section` | skill 1 / @1 | skill 2 / @2 | same reads |
| `review_keywords` / `review.keywords` | skill 2 / @2 | skill 3 / @3 | same reads |
| `research` / `research.escalate` | skill 3 / @1 | skill 4 / @4 | reads at the head of the `escalate` branch; skill steps 153; new node id `view.research_plan_ctx@1` (D-987: a new version of a shared node would change plan.free, plan.checked, research.decompose) |

(Node versions now: `view.review_full@3`, `view.review_abstract@2`, `view.review_section@2`, `view.review_keywords@3`.)

**Red-team / budgets:** no red-team case touched. Budget change: steps + 3 per review skill, research steps 153 (NFR-033, amended by D-983).

### Requirements implemented
REQ-RCX-001 to 034 (data part). REQ-RCX-001 to 004 and the real-model parts need the owner's graphs (slice 1) and are checked by SMOKE-REVIEWCTX-001 and -002 after the merge, not by this merge.

### Plan amendments
A-330 (test requirements), A-331 (acceptance, helper, smoke tests), A-332 (two tests follow the new versions), A-333 (three more tests follow; owner approved and installed). TLS amendments D-983 (NFR-033) and D-986 (NFR-035), approved by the owner. D-987 (shared node gets a new id): the owner's tick is in `plan.md`.

### Frozen requirements unchanged (goal_check.py --parent-ref goal/v4)
No frozen requirement is changed by this goal. `goal_check` after the merge: the GL1 error for the parent's Subgoals line is gone (the parent now lists REVIEWCTX). 15 other REVIEWCTX errors (GL3 scope-item parsing, GL10 OC-5 / NFR-035 not found in the top-level-spec at this path) are identical before and after the merge; the other errors belong to other goals.

### Resolved feedback items
None.

### Known issues / accepted deviations
- F-2: graph text is delimited only by its heading, not by `<<<...>>>` markers (Low).
- F-3: confirmed-only filter rests on the existing `code.read_context@1`; proven with the fixture only (Low).
- F-4: `research.escalate@4` lacks the `parent` key (Low). **Left for the next iteration** (owner).
- F-5: graph text can shape the web queries via the plan output of research (Low). **Left for the next iteration** (owner).
- F-6: `tests/test_review_skills.py` fails `test_doc_check` (16 errors, pre-existing; backlog).
- Known failures not from this goal: `test_decide_guard.py`, `test_judge_calibration.py` (`behaviour` has no `FUNCTIONS`; fail at the base too).
- The Phases table in `goal.md` still shows Implement, Verify, Commit as open; the owner updates it (sign-off and status lines are not written by the agent).

### Conflict resolutions
None (merge of `goal/v4`, no conflicts). `git range-diff 5ba9a218..d50e5033 5ba9a218..HEAD`: 37 of 37 commits identical (`=`); no commit changed.

### For deployment (current-state refresh)
- After the merge: refresh the living MVP (`deploy/deploy-current.sh`) so real reviews read the graphs; slice 1 (owner builds graphs and `ctx.fields`) first.
- SMOKE-REVIEWCTX-001 on a copy of the store: `python tests/smoke/smoke_reviewctx.py --files <copy of the store>`.
- SMOKE-REVIEWCTX-002 with `--host` uses a real model: first `ListAgents` and message running sessions.
