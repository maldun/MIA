# A-332: two protected tests follow the new skill versions (G-V4.REVIEWCTX, T-04, 2026-12-13)

Status: **Proposed** (written by the agent; staged under `specs/mia/amendments/A-332/`, nothing installed). The owner approves it and installs it with `tools/apply_amendment_a332.sh --do`.

- From: Implement T-04 of G-V4.REVIEWCTX; finding S-7 of `specs/mia/goals/G-V4.REVIEWCTX/research.md`. The new node, pipeline and skill versions of T-01 to T-03 (data only, REQ-RCX-018 to 023) make three protected checks fail by their own design.
- Requirement: none changes; no product behaviour changes. Only what the three checks expect of the review and research skills moves with the data.

## What changes (two files, three checks)
| Check | Why it failed | Change |
|---|---|---|
| `tests/acceptance/test_graph_loader.py` TC-GTB-049 | the step of review_full now has eight incoming data edges (the two reads `review` and `field` added) and one ordering edge with a role, no name | the expected names list gets `field` and `review`; the ordering edge is left out of the names |
| `tests/acceptance/test_graph_loader.py` TC-GTB-052 | the converted graphs of the four review skills and of research are new (three read steps), so they differ from the oracle recorded at goal/v4 | `CHANGED_SINCE_ORACLE` (as A-300's `ADDED_SINCE_ORACLE`): these five are not compared with the oracle but must break no rule and pass the run check with their inputs supplied; the other 12 skills and the 500 random graphs are compared as before |
| `tests/acceptance/test_migration_import.py` TC-WFM-209 | the research skill imports as `research.escalate@4`; no RUN fixture exists for it (the fixtures are checked against commit 45260553) | `research` expects graph `research.escalate@4`, version 1, with steps and connections equal to what the converter makes of that pipeline with the skill's seconds; the five other skills still use their fixtures |

Also changed, not protected (committed in T-04): `tests/test_review_skills.py` pins the new `pipeline:` lines.

## Check
With the staged copies in place: `test_graph_loader.py` OK (7), `test_migration_import.py` OK (3), `test_review_skills.py` OK, and all 27 tests of A-331 still green. The staged files were run from their staged location.

## Install (the owner, in the worktree `goal-v4-reviewctx`)
```
bash tools/apply_amendment_a332.sh --report
bash tools/apply_amendment_a332.sh --do
git add tests/acceptance/test_graph_loader.py tests/acceptance/test_migration_import.py specs/mia/amendments/A-332-note.md specs/mia/amendments/A-332 tools/apply_amendment_a332.sh
git commit -m "test: A-332 two protected tests follow the new review and research skill versions"
```

## Approval
- [ ] A-332 approved by the owner
