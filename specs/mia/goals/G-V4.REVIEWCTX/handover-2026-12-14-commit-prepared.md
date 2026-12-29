# Handover: G-V4.REVIEWCTX, Commit prepared, waits for the owner's push and merge (2026-12-14)

For a fresh session (Sonnet; load `dev-workflow`, `agent-app`, then `deploy-phase` + `agent-app-deploy` after the merge). Read `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/CLAUDE.md` first (the shell starts in `goal-v4`; this goal lives in its own worktree). Earlier handover: `handover-2026-12-13-implement-done.md`.

## State
| Item | Value |
|---|---|
| Worktree / branch | `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-reviewctx`, `goal/v4.reviewctx`, merges into `goal/v4` (subgoal: no version, no tag, no baseline) |
| Head | `9cbc05e0` (merge request draft) on `ed39aecb` (merge of `goal/v4` at `5ba9a218` into the branch, clean, no conflicts); 13 commits ahead of `origin/goal/v4.reviewctx`, **not pushed** |
| Merge request draft | `specs/mia/goals/G-V4.REVIEWCTX/merge-request.md` (incl. *Agent changes* table, known issues F-2 to F-6, deployment block) |
| History check | `git range-diff 5ba9a218..d50e5033 5ba9a218..HEAD`: 37 of 37 commits identical |
| Regression (`tools/regress.sh --base 5ba9a218`) | unit suite 2841 tests OK (4 skipped, 2 expected failures); acceptance: only `test_decide_guard.py` and `test_judge_calibration.py` fail (`behaviour` has no `FUNCTIONS`), both also fail at the base |
| No-code check | `bash tools/check_reviewctx_nocode.sh` exit 0 |
| `goal_check` | no frozen requirement changed; the GL1 error on the parent's Subgoals line is gone after the merge; 15 other REVIEWCTX errors (GL3 scope-item parsing, GL10 OC-5/NFR-035) are identical before and after the merge, not looked into |

## Open, in this order
1. **The owner pushes:** `git push -4 -u origin goal/v4.reviewctx` (never push from an agent session).
2. **The owner merges** in `goal-v4`: `git merge --no-ff goal/v4.reviewctx` (first `git status` there: no changes of another session).
3. **The owner updates the Phases table** in `goal.md`: Implement, Verify and Commit still show `open`; Commit gets the merge commit. Agents do not write status or sign-off lines.
4. **Refresh the living MVP:** `deploy/deploy-current.sh` (current-state deployment, no tag, not a release); record it.
5. **Slice 1 (the owner):** name the documents per field and for the review's own graph, build the graphs and the registry `ctx.fields` (`other` first, no keywords, graph `ctx.none`).
6. **Deploy:** SMOKE-REVIEWCTX-001 on a copy of the store: `python tests/smoke/smoke_reviewctx.py --files <copy of the store>`. Then SMOKE-REVIEWCTX-002 with `--host` (a real model: first `ListAgents` and message running sessions, "real run for about 20 minutes, please hold model tests").
7. **Validate:** VAL-017 to 019 and INFO-RCX-001 with the owner.
8. **Next iteration of this goal (owner's decision):** F-4 (`research.escalate@4` lacks the `parent` key) and F-5 (graph text can shape web queries via the plan output of research); also F-2, F-3, F-6 as the verification report says. Each needs a failing test first; protected test changes need an amendment.

## Things to know
- Subgoal merge: no version, no release notes, no baseline update (no eval suite was touched, no model pin changed).
- Skill and pipeline versions now: `review_full` 3 (`review.full@3`), `review_abstract` 2, `review_section` 2, `review_keywords` 3, `research` 4 (`research.escalate@4`, new node id `view.research_plan_ctx@1`, D-987).
- Unit suite takes about 11 minutes; `tools/regress.sh` one run per worktree. Do not use `pgrep -f` in a wait loop that contains the same pattern in its own command line (it matches itself).
- IDs only through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py` (spare in this goal's blocks: D-988, A-334 to A-339, TD-170 to 179).
- Never edit protected folders (`tests/acceptance`, `tests/helpers`, `tests/smoke`, `specs/mia/goals/*/test-requirements.md`); never edit Status lines or sign-off boxes; never `git push`.
