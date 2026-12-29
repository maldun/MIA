# Handover: G-V4.EDITPLUS Plan step 4, the red tests (2026-11-29, written ahead)

For the session after EDITPLUS's step 3 review. Branch `goal/v4.editplus`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus`. Written while step 1a is still running: check every fact against the repository. Earlier handovers on `goal/v4`: `handover-2026-11-29-g-v4-editplus-plan.md`, `-step1a.md`, `-step1b.md`, `-step2.md`, `-step3.md`.

## Preconditions (stop if one fails)
1. Steps 1a to 3 approved by the owner: high-level spec, requirements, the model links, `test-spec.md` (checks and scenarios), `test-requirements.md` (TR-EDITPLUS-…, put in place by the owner, protected); the verdicts recorded as D-rows in EDITPLUS's block (D-780 to D-809).
2. The worktree is clean.

## Merge first
Merge `goal/v4` into `goal/v4.editplus` (preview with `git merge-tree --write-tree --name-only HEAD goal/v4`). Expected conflicts: the generated block of `specs/mia/architecture.sysml` (regenerate with `python3 -I tools/gen_node_requirements_model.py .`, then `bash tools/check_sysml.sh` and `python3 -I tools/check_sysml_model.py .`) and appended rows of `specs/mia/review-log.md` (keep both). A conflict in a protected file: leave the merge open and stop with the exact command for the owner. **If CONTEXT is merged into `goal/v4` by then**, EDIT's checks use `demo.one` and `ctx.one` is editable (A-230, D-655): re-run EDIT's suites after the merge and write EDITPLUS's tests against that state (D-785); if CONTEXT is not merged, write them so they hold either way.

## What step 4 writes (staged, not installed)
Protected folders and `test-requirements.md` are denied to agents: stage everything under **`specs/mia/amendments/A-270/`** (EDITPLUS's first amendment, block A-270 to A-279, D-782) in the repository layout; a file whose mirrored path is also denied (a `test-requirements.md`) is staged flat with its target named, as A-250 did. Write `tools/apply_amendment_a270.sh` (look by default, `--report` runs the staged checks on a temporary copy, `--do` installs) and `specs/mia/amendments/A-270-note.md` (what, why, the red state, the diffs, how to install, naming every path the script writes, an empty approval box).

1. **The red tests** as the approved test spec says: page checks on the IF-104 v3 mock (style of `tests/acceptance/graph_edit_page.test.mjs`), Firefox checks (style of `tests/acceptance/test_graph_edit_browser.py`), API checks for `copy-step` if the backend is EDITPLUS's (style of `tests/acceptance/test_edit_backend.py`), the smoke check for FR-95's "live store, then copy" path on a throw-away database (D-781; as SMOKE-TRANSFER-001 on `mia_smoke`). Readable tests: ID-first description with an Example line, Given/When/Then comments, requirement markers.
2. **The joint amendment D-673:** golden 11 and 12 of IF-104 v3 corrected to an existing step (TC-IF-104-33, 34) in the contract text, both v3 mocks and both suites (Python and JS); the consumers VIEW, EDIT, CONTEXT, REPLAY named in the note for the owner's agreement, and the row for G-V4's Joint amendments table prepared.
3. **VIEW's and EDIT's protected checks** that encode the old viewer behaviour (TD-91 to TD-94) changed as step 3 named them, each with its reason in the note.
4. **The Trigger lines of TD-91 to TD-94** in `specs/mia/deferred.md` (D-783): "met: the Plan of G-V4.EDIT (D-600 (2)); carried by G-V4.EDITPLUS (D-608), closes at its merge"; staged, the owner installs.
5. **Evidence** on a scratch copy with the drafts installed (venv `/home/maldun/prog/Python/venvs/mia312/bin/python`, node 22.22.0, Firefox headless): every new check red for the right reason (assertion, a missing module or hook named), never an import or collection error; the expected values reachable with scratch-only stand-ins; one value recalculated by hand in the note; no currently green check turns red (VIEW, EDIT, CONTEXT's merged checks if any, REPLAY's if merged, IF-104 suites, node suite). The planted-defect tool has a Node runner and a baseline once REPLAY's T-01 and T-02 are merged into `goal/v4` (D-719); if not merged, say so.

## Then
Commit in plan-phase style (the merge; `test: EDITPLUS red tests (staged for A-270)`; the note and `goal.md` row), each naming paths and ending with the Co-Authored-By line. Stop with: the checks written (IDs, files), red reasons, what stays green, questions for the owner (recommended option first; decision numbers from EDITPLUS's block, none recorded by you), and the exact install commands naming every path the script writes. No `--do`, no push, no approval.

After the owner's install and the tag `plan-baseline-editplus`: step 5 (`plan.md` with tasks, the four viewer defects as one early task, D-786; the deployment section with the living MVP).

## Other sessions
CONTEXT (T-06, T-07) and REPLAY (T-02 onward) implement in their worktrees; TINY may run `tools/regress.sh`. On a PostgreSQL clash re-run that test alone once. No model runs.

## Start prompt
```
Do Plan step 4 of G-V4.EDITPLUS (the red tests) in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus
(branch goal/v4.editplus). Read CLAUDE.md, /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-11-29-g-v4-editplus-step4.md,
specs/mia/goals/G-V4.EDITPLUS/ (goal, high-level spec, requirements, test spec, test requirements) and EDITPLUS's decisions
in specs/mia/review-log.md; load dev-workflow, plan-phase and local-coder. Check that steps 1a to 3 are approved; stop if not.
Merge goal/v4 first, stage the red tests and the joint amendment as A-270, run the evidence, stop with the install commands.
Do not push.
```
