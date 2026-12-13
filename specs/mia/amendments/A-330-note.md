# A-330: test requirements of G-V4.REVIEWCTX, TR-RCX-001 to TR-RCX-010 (G-V4.REVIEWCTX, 2026-12-13)

Status: **Proposed** (Plan step 3, written by the agent; staged under `specs/mia/amendments/A-330/`, nothing installed). The owner approves it and installs it with `tools/apply_amendment_a330.sh --do`. The agent may not write `specs/mia/goals/*/test-requirements.md` (deny rule), so the file is staged for the owner, as the earlier subgoals' test requirements were.

- From: Plan step 3 of G-V4.REVIEWCTX; every check of `test-spec.md` needs at least one test requirement (M41).
- Requirement: none changes; the file is new. All ten items are `Status: Draft`; the owner approves them afterwards (`M-x requirement-approve-tr`).

## What and why
One new file, `specs/mia/goals/G-V4.REVIEWCTX/test-requirements.md`, ten product-specific items (no catalog exists):
- TR-RCX-001 to 006 (setup): the fake store, the scripted model, the real `skills/` and `library/`, isolated copies, the smoke on a copy of the store, the smoke on the owner's host.
- TR-RCX-007 (unit): exact comparisons.
- TR-RCX-008, 009 (setup): the planted-defects list and the no-code script, both able to fail.
- TR-RCX-010 (setup): the owner's reading is informative.
TR-RCX-008 names `specs/mia/goals/G-V4.REVIEWCTX/defects.json`, which the red-test task writes; until then the list is a plan.

## Install (the owner, on `goal/v4.reviewctx`)
```
bash tools/apply_amendment_a330.sh             # look (the file is new, so "MISSING: --do creates it")
bash tools/apply_amendment_a330.sh --report    # the same, readable
bash tools/apply_amendment_a330.sh --do        # install
git add specs/mia/goals/G-V4.REVIEWCTX/test-requirements.md specs/mia/amendments/A-330-note.md specs/mia/amendments/A-330 tools/apply_amendment_a330.sh
git commit -m "plan: A-330 test requirements of G-V4.REVIEWCTX"
```

## Approval
- [ ] A-330 approved by the owner
