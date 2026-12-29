# Handover: G-V4.REVIEWCTX, slice 1 paused, to be continued on another day (2026-12-15)

For a fresh session. Read `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/CLAUDE.md`, then `handover-2026-12-14-slice1-started.md` (the plan of slice 1 is still valid) and `handover-2026-12-14-deploy-partial.md`. Work in the `goal-v4` worktree on `goal/v4`. Nothing is pushed (the owner: `git push -4`).

## What happened on 2026-12-15
1. **MIA did not start.** The Fedora upgrade of 2026-12-12 removed `podman-docker` (`dnf remove gpgme`), so `docker` was missing for `install_lama.py` (`"docker":"docker"` in `setup_cfg.json`). The owner reinstalled it. The `ollama` container was stale ("Up" but dead, later "Initialized") and was recreated: `podman rm -f ollama`, then `python install_lama.py setup_cfg.json` (it needs the config file as its argument). The volume `ollama` kept the models. MIA (:8585) and the living MVP (:8686) came up and answered. Memory note: `podman-docker-needed`.
2. **Models in the Ollama volume now:** `gemma4:12b-it-qat` (MP-light, id 38044be4f923), `gemma4:26b` (MP-full, 001e5dafc3c7), `gpt-oss:20b` (f38aa0c53da5, pulled by the owner; 13 GB, MXFP4), two coder variants, `llama3.2`. Digests of the two pins match `eval-spec.md`.
3. **Spike on `gpt-oss:20b`** (branch `spike/model-gpt-oss`, worktree `.claude/worktrees/model-gpt-oss`, commit `eaf290c9`, write-up `spikes/model-gpt-oss/README.md`). Feedback, no decision: 91 tok/s all in VRAM (`gemma4:26b`: 3 tok/s, spills to RAM, 154 s to load); `think=False` does not switch thinking off for gpt-oss, `"low"` does. In the context builder (same excerpts, the builder's own pipeline) gpt-oss was faster but had more refused proposals (16 % / 26 % against 9 % / 5 %), more 1 to 2 character names and only about 80 % identical proposals in a repeat run. **Slice 1 stays on `gemma4:12b-it-qat`** (the only model NFR-23 was measured on). gpt-oss stays a candidate for the full role; that needs chat and review tasks, the eval suites, a pin and a decision of the owner. No D-number was needed or taken; no MP-pin was reserved.
4. **Slice 1 was started and stopped.** The builder ran on a scratch copy of the living MVP's store and was stopped by the agent at 23:23 at the owner's wish to continue later. It had finished only the first document (the 115 byte stub, 3 proposals). The scratch store and log (`/tmp/claude-1000/s/493913344842/scratchpad/work_store`, `slice1.log`) are not kept. **The living volume was never touched.**
5. **Owner's decision:** `ctx.review` is built from `review-2026-11-29-what-is-the-impact-of-devops-2.md` (140 KB), not from the 115 byte stub (the file `...devops.md`). `slice1_build.py` now names that file (the `-3.md` file, 86 KB, was not chosen).

## Open, in this order
1. **Time and the limit.** A full run needs about 1 hour 40 minutes (10 documents at up to 10 minutes each, plus the 140 KB review). The builder reads each document only until its limit (`seconds_limit` 600 s, 300 proposals, REQ-CGB-022), so most PDFs are read only from their first pages; the record's `limit` field says so. Decide with the owner whether that is enough, or whether to change the limit (it is a requirement: no change without the owner's say-so) or the list of documents.
2. **Before the run:** `ListAgents` and message running sessions ("real run for about 2 hours, please hold model tests"; the Ollama server has no queue). Check that Ollama is up: `podman exec ollama ollama list` must work (if `podman ps` shows "Initialized" or the exec fails, recreate the container as above).
3. **Copy the store** (the volume files are not readable directly): `podman unshare sh -c "cp -r $(podman volume inspect mia-live-data-cfa9e15b-20261214-003327 --format '{{.Mountpoint}}')/db/. <dir>/ && chown -R 0:0 <dir>"` (check the volume name with `podman volume ls`; the living MVP may have been refreshed since).
4. **Run** `python -I specs/mia/goals/G-V4.REVIEWCTX/slice1_build.py <dir>` in the background (`/home/maldun/prog/Python/venvs/mia312/bin/python`); it prints one line per document and `FAILED` for one that cannot be read. Do not use `pgrep -f` with the script name in a wait loop that contains the same text.
5. **Look at the result in the copy** (`python tests/smoke/smoke_reviewctx.py --files <dir>`; proposals are not findings, so it can be green without confirmed knowledge). Report which documents hit the limit and how much of each was read.
6. **Bring the graphs into the living MVP:** open question (copy the new graph files into the volume, or import through the app with the owner's login). Decide with the owner; do not stop the MVP's containers without asking.
7. **The owner confirms or discards every proposal** in the graph editor and confirms the registry keywords of `ctx.fields`. The agent cannot confirm items.
8. Then Deploy as in the earlier handover: SMOKE-REVIEWCTX-001 green, SMOKE-REVIEWCTX-002 (real model, about 2 minutes, hold message first), the two rows of `deployment-record.md`, commit with named paths, the owner ticks Deploy done in `goal.md`; then Validate (VAL-017 to 019, INFO-RCX-001).
9. Still open from before: the REVIEWCTX branch itself (`goal/v4.reviewctx`, 13 commits, "Commit prepared") is **not merged into `goal/v4`** and the Phases table of `goal.md` still shows Implement, Verify and Commit as `open`; the owner pushes, merges and updates it (see `handover-2026-12-14-commit-prepared.md` on the branch). Next iteration: F-2 to F-6 of the verification report (F-4, F-5 first).

## Things to know
- The builder only proposes; every item stays marked proposed until the owner confirms it.
- Never `ollama pull` or `ollama rm` (denied for agents; the owner pulls), never `git push`, never edit protected folders or Status and sign-off lines. IDs only via `python3 -I /home/maldun/prog/Python/MIA/id_registry.py`.
- `setup_cfg.json` and the `docker` shim: `command -v docker` should give `/usr/bin/docker` (podman-docker). The harmless line "Emulate Docker CLI using podman" can be silenced with `sudo touch /etc/containers/nodocker`.
- Godot is a flatpak on this host; its absence from PATH is normal.

## Start prompt
```
Continue G-V4.REVIEWCTX slice 1 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4 (branch goal/v4).
Read CLAUDE.md, specs/mia/goals/G-V4.REVIEWCTX/handover-2026-12-15-slice1-paused.md and the two earlier handovers it names.
Load dev-workflow, agent-app and deploy-phase. First ask the owner the question of "Open" step 1 (time and limit),
then follow the steps. Do not push; do not touch the living MVP's volume.
```
