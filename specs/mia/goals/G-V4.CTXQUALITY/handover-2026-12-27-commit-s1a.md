# Handover G-V4.CTXQUALITY, 2026-12-27: S1a verified, next is Commit

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`, pushed through `ea930dfb`. **Commit phase of slice S1a:** merge into `goal/v4` (load `dev-workflow`, `commit-phase`, `agent-app-commit`). No version and no tag: a slice of a subgoal.

## State
- **Verify:** `verification-report-s1a-rerun.md` (at `89a09660`), proposal "verified with accepted deviations", **approved by the owner on 2026-12-27**. The first report `verification-report-s1a.md` ("not verified", `1875f58f`) led to the fixes.
- **After the verified commit:** `bd69ce4a` A-347 (threat model only), `639ef0cc` (`tests/test_deploy_current.py` removes all its networks, N-06; 3 tests OK), report commits. No product file changed.
- **Against `goal/v4` (`cc6cdc28`):** 0 behind; a trial merge was clean at `24ac9bbf` (118 ahead), later commits are docs only. `goal/v4` is in step with its upstream.
- **Real runs on `89a09660`:** TC-CTQ-027 12 of 12 (MP-light `38044be4f923`, Ollama 0.40.5); TC-CTQ-028 OK; TC-CTQ-024 OK with the Docling limits.

## Experiment after Verify: does a context graph help screening?
A spike, not part of S1a's verdict; it goes into the merge as two docs: `experiment-graph-with-without.md` (plan) and `experiment-graph-result.md` (Draft, not approved). **Not decided** by its fixed rule: graph names +0.027 balanced accuracy over no graph (below the 0.05 asked), names with sentences no gain. Found on the way, not fixed: the prompt gets only an item's name, and MP-light extracts no definitions or facts. Scripts and data: `~/.local/state/mia-live/ctxquality/graph-experiment/`.

## Open, to decide before or at the merge
| Item | What |
|---|---|
| Transcript review | the report makes its verdict depend on a person doing it and lists it as not done; no record since. Ask the owner: done or waived |
| Accepted deviations | the approval covers F-05 to F-11 and N-01 to N-05, N-07, N-08; put them into the merge request. N-01: the Docling container can call `mia` (tried, answered 200), no login in the default configuration |
| History | `commit-phase` asks for one commit per task; the 118 commits are pushed and hold merges of `goal/v4`. Rewriting needs a force push: ask the owner first |
| A-345 | `installed.txt` says `approved by YOUR NAME`; the owner has not confirmed in writing (F-07) |
| Phases table | `goal.md` still shows Plan `open` and Implement, Verify `open` |

## For the merge
- Re-run the checks on the merged tree. Run from a `git worktree`, stub `tailscale` first in `PATH`, then the venv's `bin`.
- Six browser modules fail with the old `localhost/mia:latest` and pass with `localhost/mia:dev`.
- Real model runs only by the main session, after `ListAgents`. Call the eval classes by their full names (`CoreTermInTheKeywordStep`, `SearchMeasure`).
- **Living MVP:** a merge into `goal/v4` is followed by `deploy/deploy-current.sh`. It now starts `docling` (image at the DEP-4 digest is local; `pull_policy: never`) on an internal network, up to 8 GB memory. The OpenAlex key is used only where the podman secret `openalex_key` exists. Tell the owner before refreshing.
- Model baselines: no suite of this slice exists yet, so none to record.

## After the merge
S1 (review comparison, N-4.3): first re-record the review corpus with the new steps, then the comparison runs (about 7 hours each; `ListAgents` first). Its tasks go into `plan.md`.

## Host notes
- After a reboot the `ollama` container showed "running" while dead; `podman restart ollama` then `podman start ollama` brought it back.
- Older test networks `mia-livetest-*_default` and `mia-vpb005-*_default` are still on the host.

## Where to start
Fresh session, Sonnet: "Read `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality/specs/mia/goals/G-V4.CTXQUALITY/handover-2026-12-27-commit-s1a.md` and start the Commit phase of S1a."
