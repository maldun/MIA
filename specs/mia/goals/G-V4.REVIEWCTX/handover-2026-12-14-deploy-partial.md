# Handover: G-V4.REVIEWCTX, Deploy partial, blocked on slice 1 (2026-12-14)

For a fresh session (Sonnet; load `dev-workflow`, `agent-app`, `deploy-phase` + `agent-app-deploy`, later `validate-phase` + `agent-app-validate`). Read `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/CLAUDE.md` first. The branch `goal/v4.reviewctx` is merged into `goal/v4` (`cfa9e15b`); work from the `goal-v4` worktree now. Earlier handover: `handover-2026-12-14-commit-prepared.md`.

## State
| Item | Value |
|---|---|
| Line of work | `goal/v4` (worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`), head `57199ffe` (deployment record), 43 commits ahead of `origin/goal/v4`, not pushed |
| Living MVP | `dev+cfa9e15b`, refreshed 2026-12-14 00:33 by the post-merge hook; record `specs/mia/deployment/current-state.md`; volume `mia-live-data-cfa9e15b-20261214-003327` (copy of the release data) |
| Deployment record | `specs/mia/goals/G-V4.REVIEWCTX/deployment-record.md` (partial: preflight PASS, SMOKE-001 red as expected, SMOKE-002 not run) |
| Preflight | Ollama 0.40.5 up; digests equal the pins: MP-full `gemma4:26b` 001e5dafc3c7, MP-light `gemma4:12b-it-qat` 38044be4f923, MP-tiny `llama3.2:latest` a80c4f17acd5; no pin or option changed |
| SMOKE-REVIEWCTX-001 | red: the store has 0 graphs (ctx.review, ctx.optimisation, ctx.signals, ctx.numerical_analysis, ctx.algebra, ctx.fields, ctx.none all missing). Not a defect of the build: slice 1 is not done |
| Smoke eval | none (no eval suite touched, data-only goal) |

## Open, in this order
1. **Slice 1 (the owner):** name the documents per field and for the review's own graph, build the five graphs and the registry `ctx.fields` (`other` first, no keywords, graph `ctx.none`) in the MVP's store; steps in `test-protocol-1.md`.
2. **Re-run SMOKE-REVIEWCTX-001** on a copy of the store. The volume files are not readable directly (rootless podman): copy with
   `podman unshare sh -c "cp -r <volume>/_data/db/. <dir>/ && chown -R 0:0 <dir>"`, then
   `/home/maldun/prog/Python/venvs/mia312/bin/python tests/smoke/smoke_reviewctx.py --files <dir>` (exit 0 = green). Use a fresh copy after the owner's edits; temp dir `$CLAUDE_JOB_DIR/tmp/store_copy`.
3. **SMOKE-REVIEWCTX-002** (`--host --files <dir>`, real model, about 2 minutes): first `ListAgents`, message running sessions ("real run for about 2 minutes, please hold model tests"; the Ollama server has no queue). Informative figures only (seconds of the new and previous pipeline, tokens of the graph text).
4. **Complete the deployment record:** fill the two smoke rows, commit with the named path.
5. **The owner** ticks Deploy done in the Phases table of `goal.md` (Implement, Verify, Commit, Deploy still show `open` there; agents do not write status lines).
6. **Validate:** VAL-017 to 019 and INFO-RCX-001 with the owner; freeze the deployed version and pins during validation (no pulls, no skill edits on the target).
7. **Next iteration of this goal (owner's decision):** F-4 (`research.escalate@4` lacks the `parent` key) and F-5 (graph text can shape web queries via the plan output); F-2, F-3, F-6 as in the verification report. Failing test first; protected test changes need an amendment.

## Things to know
- Real reviews read the graphs only after slice 1; until then the new skills run with empty graph reads (`on_error: default`).
- Other containers running on the host (`mia-livetest-fed4d1_*`, `ollama`, `open-webui`) belong to other sessions or the owner; do not stop them.
- IDs only via `python3 -I /home/maldun/prog/Python/MIA/id_registry.py` (spare: D-988, A-334 to A-339, TD-170 to 179).
- Never edit protected folders or Status/sign-off lines; never `git push` (the owner: `git push -4`).
