# Handover: G-V4.CONTEXT merges `goal/v4` after EDIT's merge (2026-11-29)

For a session of its own, or the start of the Plan step 4 part 2 session (`handover-2026-11-29-g-v4-context-red-tests-page.md`, precondition 1). Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`. One commit: the merge; no test or product change besides the conflict resolution.

## Precondition
EDIT is merged into `goal/v4` by the owner (EDIT's Commit, `handover-2026-11-29-g-v4-edit-commit.md` on `goal/v4.edit`). Check: `git merge-base --is-ancestor goal/v4.edit goal/v4` (with EDIT's last commit), and EDIT's `goal.md` Commit row. Stop if not.

## Preview (2026-11-29, `git merge-tree`, nothing written)
Against `goal/v4` today (6 commits, docs only): no conflict. Against `goal/v4.edit` (69 commits, an approximation of `goal/v4` after EDIT's merge):
1. **`graph_model.py`, `read_graph`'s return** (the only code conflict). EDIT (REQ-WFM-172) reads a graph of a kind the program does not know: `_member_tables(kind)`, `member(tables, pin)` through the new `_pinned`, and the kind line `{} if workflow else {"kind": kind}`. CONTEXT's T-03 (`c115bffc`, REQ-WFM-170) reads the header through `_header(data, kind)`. Resolution, keeping both:
   ```python
           node_tables, edge_tables = _member_tables(data["kind"])
           kind = {} if data["kind"] == "workflow" else {"kind": data["kind"]}        # a workflow graph keeps the shape it had before (REQ-WFM-157)
           return {"id": header["id"], **kind, **_header(data, data["kind"]),
                   "nodes": [member(node_tables, pin) for pin in data["nodes"]], "edges": [member(edge_tables, pin) for pin in data["edges"]]}

       def _pinned(self, tables, pin):
           ...   # EDIT's method unchanged
   ```
   Effect: a context graph reads with its kind and its `categories`, `relations`, `budget`; a graph of an unknown kind reads with its kind and the three base header fields only (`_header` adds the context fields for `context` alone). Check that `member` above the return is EDIT's two-argument form and that the module docstring keeps EDIT's REQ-WFM-172 line.
2. **`specs/mia/deferred.md`** (protected): conflicts only against `goal/v4.edit` as it is now (TD-96 to 99 here, TD-120 there). EDIT's Commit resolves the same conflict on its side (`goal/v4`'s TD-96 to 99, then TD-120), so after EDIT's merge the file should merge cleanly. If it still conflicts, do not write it: stop, leave the merge open and hand the owner
   `{ git show goal/v4:specs/mia/deferred.md; } > specs/mia/deferred.md && git add specs/mia/deferred.md`
   (this branch adds no deferral; `goal/v4`'s file is the whole truth), with the check `grep '^## TD' specs/mia/deferred.md | tail -5` ending TD-96, 97, 98, 99, 120.
3. **Possible, not in the preview:** `specs/mia/architecture.sysml` and the node files, because EDIT's Commit moves its requirements into the node files and regenerates the model block, and A-229 regenerated it here. Keep both sides' hand-written text; regenerate the block (`python3 -I tools/gen_node_requirements_model.py .`); `bash tools/check_sysml.sh`, `python3 -I tools/check_sysml_model.py .`. `specs/mia/review-log.md`: both sides append rows; keep both in number order.

## After the merge commit ("Merge branch 'goal/v4' into goal/v4.context")
Run on the venv `/home/maldun/prog/Python/venvs/mia312/bin/python` (feedback, not verification):
- `tests/test_graph_model_context.py`, `tests/test_graph*.py`;
- `tests/acceptance/test_context_*.py`, `test_core_*.py`, `test_rules_*.py`, the IF-301 contract suites (v1 to v6);
- EDIT's `tests/acceptance/test_edit_backend.py` (REQ-WFM-172, the unknown kind, now through `_header`), the IF-104 v1 to v3 suites;
- the node suite (`node --test "tests/js/*.test.mjs"` plus acceptance and contract `.mjs`);
- the unit suite alone (`-m unittest discover -s tests`), not at the same time as the acceptance loop (`mia.log`).
Known red, not CONTEXT's: `tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py`. Any other red: a finding, test first; stop and report if the fix is outside `graph_model.py`'s conflict lines.

Log the merge in `specs/mia/goals/G-V4.CONTEXT/implementation-log.md` (a line under T-03: merged `goal/v4` with EDIT, resolution as above, checks run) and update the Implement row of `goal.md`: T-04 to T-06 wait for Plan step 4 part 2.

## Numbers
CONTEXT: next decision D-655 (stay below D-660); amendment: ask the owner (A-230 free on 2026-11-29); deferrals: no block yet (EDIT TD-120 to 129, MIGRATION TD-100 and up).

## Start prompt
```
Merge goal/v4 into goal/v4.context in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context.
Read CLAUDE.md and specs/mia/handover-2026-11-29-g-v4-context-merge-v4.md; load dev-workflow.
Check first that EDIT is merged into goal/v4; stop if not. Resolve as the handover says, never write
protected files, run the listed checks, log the merge. Do not push.
```
