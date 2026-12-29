# Handover: G-V4 T-LIVE-01, the living MVP (2026-11-29)

For whoever continues or finishes T-LIVE-01: the session that receives its report, or a fresh session if the background run ended without one. Read `CLAUDE.md` and this file.

## State (when this was written)
- Decisions: D-750 (a living MVP of MIA: the head of `goal/v4`, `dev+<commit>`, on a fresh copy of the live store, refreshed after each merge, a task of G-V4 itself), D-751 (port 8686 on loopback; the copy in the same backend as the live store, files today; the hook only on local merges of `goal/v4.*` branches in the `goal/v4` worktree, not on pulls). Both at the end of `specs/mia/review-log.md`.
- Plan: `specs/mia/goals/G-V4/plan.md`, task T-LIVE-01, approved by the owner (`a7163206`, 2026-11-29). G-V4's own decision block: D-750 to D-779; next free D-752.
- A background agent started T-LIVE-01 on 2026-11-29 in its own worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-live`, branch `goal/v4.live` (from `goal/v4` at `c8b4075d`, before the plan's sign-off commit). Its result is not known at the time of writing: check the branch, not this file.

## How to pick it up
1. `git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-live log --oneline goal/v4..goal/v4.live` and `git -C … status --short`:
   - one commit `feat(deploy): T-LIVE-01 …`, worktree clean: the task is done; go to "Finish".
   - no commit, changes in the worktree: an interrupted run. Do not throw the changes away; read them, run its test, and continue in a fresh session with the start prompt below (it says to continue, not restart).
   - no worktree or branch: the run did not start; start it with the prompt below.
2. Containers: `podman ps -a --filter label=io.podman.compose.project=mia-live` shows the living MVP, if a refresh ran; `ss -ltn | grep 8686` its port.

## What the task must deliver (plan.md, T-LIVE-01)
- `deploy/deploy-current.sh [<commit>]`: image from a clean checkout of exactly that commit in a temporary worktree (`localhost/mia:dev-<short>`, `:dev`), `--pull=never`; the live store copied with the whole-store move of `graph_store_transfer.py` into the living MVP's own store (read only on the live store); compose project `mia-live` on 127.0.0.1:8686 (an override file or env, the release behaviour of `deploy/compose.yaml` unchanged); wait until it answers; smoke checks without a model; rewrite `specs/mia/deployment/current-state.md`. A failed build or smoke leaves the previous instance running.
- `dev+<commit>` on the page and in `--version`; the release build keeps its tag.
- `tools/hooks/post-merge-living-mvp` (not installed by the agent: agent configuration is the owner's, M20).
- `specs/mia/goals/G-V4/prototype/status.md` brought up to date with what is real on `goal/v4` (with merge commits); EDIT marked as not merged until it is.
- Test first: a shell or Python test on a throw-away store, port and compose project (image from a commit, copy taken, page with `dev+<commit>`, source store unchanged by checksum, a second run replaces the first, a broken commit leaves the old one running).
- Must not: write the live store or the release instance's volumes or containers; pull; add a dependency; touch protected material; push; merge into `goal/v4`.

## Finish (after the task's commit)
1. Review: the diff of `goal/v4.live` against `goal/v4`; the test run; the real refresh recorded in `current-state.md` (commit, URL http://127.0.0.1:8686, result). A short independent check by a fresh reviewer is advisable before the merge (Verify always applies, M14): it reruns the test and confirms the live store's checksums.
2. The owner installs the hook (in the `goal/v4` worktree, which is where merges into `goal/v4` happen; the hooks folder is shared by all worktrees of the repository, so the hook itself must check that the branch is `goal/v4` and the merged branch a `goal/v4.*`):
   ```
   cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4
   install -m 755 tools/hooks/post-merge-living-mvp "$(git rev-parse --git-common-dir)/hooks/post-merge"
   ```
   (only after the merge below, so the file exists on `goal/v4`; if a `post-merge` hook exists already, chain them instead of overwriting.)
3. The owner merges, in the `goal/v4` worktree (`git status --short` empty first, no other session mid-commit):
   ```
   git merge --no-ff goal/v4.live -m "Merge branch 'goal/v4.live' into goal/v4"
   git push -4 origin goal/v4
   ```
   Then remove the worktree: `git worktree remove /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-live` and `git branch -d goal/v4.live`.
4. Record in G-V4's `goal.md` (Phases: Implement, Deploy rows: T-LIVE-01 and the current-state deployment) and add the call `deploy/deploy-current.sh` as the last step of the merge handovers (EDIT's merge `handover-2026-11-29-g-v4-edit-merge.md`, CONTEXT's later). After EDIT's merge the hook refreshes the living MVP with EDIT in it.

## Start prompt (only if the task has to be started or continued)
```
Implement (or continue) G-V4 T-LIVE-01, the living MVP, in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-live
(branch goal/v4.live; create it from goal/v4 if missing). Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-live-t01.md,
specs/mia/goals/G-V4/plan.md (T-LIVE-01) and D-750, D-751 in specs/mia/review-log.md; load dev-workflow, implement-phase
and deploy-phase. If the worktree holds uncommitted work, continue it; do not start over. Never write the live store.
Next free decision D-752. Do not push, do not merge into goal/v4.
```
