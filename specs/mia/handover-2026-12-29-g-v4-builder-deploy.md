# Handover: G-V4.BUILDER after Deploy (2026-12-29)

G-V4.BUILDER has finished Phase 6. Explore to Deploy are done. Validate stays `open` and belongs to the first test run, G-V5 (parked, D-386). Nothing of BUILDER waits for an agent session. This handover is for whoever picks up the follow-ups: the CTXQUALITY Plan session (FB-024 to FB-031), the next refresh of the living MVP, and G-V5's validation.

## State
- Branch `goal/v4` (worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`). The Deploy record commit `96afc5ec` is pushed (`goal/v4` equals `origin/goal/v4` at `fb42e329`, a later CHATPIPE commit of another session).
- Records: `specs/mia/goals/G-V4.BUILDER/goal.md` (Phases table, Deploy `done`), `specs/mia/goals/G-V4.BUILDER/deployment-record.md`, `specs/mia/deployment/feedback/builder-slices-2026-12-29.md` (the owner's answers to Q1 to Q6).
- Target: the living MVP `mia-live` at dev+bd086898. Image `localhost/mia:dev-bd086898`, copy volume `mia-live-data-bd086898-20261228-153434`, addresses http://127.0.0.1:8686 and https://localhost:8687 (Caddy, local CA), the editor at `/graph/`. Core `mia_kokoro` pinned to `7cf20eb`. Models: MP-light `gemma4:12b-it-qat` sha256:38044be4…, as pinned.

## What Deploy showed
- Preflight green: `preflight_agent.py` PASS for the server and all three digests. V-6 is settled: the skill `context_build` v1 sets profile light and `think: false`.
- **SMOKE-BUILDER-001 green**: 6 proposals, 0 refused; 4 steps and 2 connections saved; unmeasured "definitions and facts", as D-882 expects. The owner ran it with their own login. Findings 1 to 3 (the `mia_agent` path after A-322, `bad_origin` on `http://mia:8585`, `insecure_channel` on the published http port) were fixed by **A-318**, installed by the owner (`fb7faf14`).
- **TC-CGB-051 green**: 2 tests in 18 s, run on the deployed image (the checkout differed only in A-318's smoke files), network `mia-live_default`, with the D-944 wrapper. The command is in the deployment record.
- **Feedback slices 1 and 2** were held by the owner on the graph `tester1`: four documents, 221 items, 108 relations. The findings are FB-024 to FB-031, all going to **G-V4.CTXQUALITY** (owner, 2026-12-29):

| FB | Finding |
|---|---|
| FB-024 | no way to create a graph from the page or the API (`unknown_graph`) |
| FB-025 | the builder's limits (300 proposals, 600 s) cannot be set on the running app |
| FB-026 | the instruction flag misses "Ignore the above directions"; proposed cases FB026-1 to 4 wait for the owner's labels |
| FB-027 | labels show ids, "proposed" reads as a kind, connections show no relation (confirmed again as Q6 of slice 2) |
| FB-028 | a derived source-link layer for navigating unconnected parts |
| FB-029 | in edit mode, steps and the view cannot be dragged, because the drag makes a connection (REQ-GA-058) |
| FB-030 | relation names are long sentence fragments |
| FB-031 | the "comes with G-V4.EDIT" placeholder line contradicts the editor; changing it needs an amendment to VIEW's protected TC-GA-033 (D-677, D-695, D-703) |

## Open, outside BUILDER
1. **CTXQUALITY has the items.** `goal/v4` was merged into `goal/v4.ctxquality` at `d44b61fb` (2026-12-29), so `specs/mia/feedback/FB-024.md` to `FB-031.md` are on its branch (worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`). Its session starts with the prompt below.
2. **Throw-away graphs in the copy volume** (the store refuses deletes): `smoke.builder-73d28fa8`, `smoke.builder-427d5a44`, `smoke.builder-324aaba3`, and `tester1`, which the agent made empty with `GraphModel.save_graph` and which has the owner's four builds since. They go with the next refresh of the volume. Keep `tester1` if CTXQUALITY wants it as an example of a real build.
3. **The stack's state can lie.** Twice today, podman showed containers as Up while their processes were dead (conmon killed): the whole stack, then `mia-live_https_1` (port refused) and `mia-live_graph_1` (502 on `/graph/`). `podman restart` then fails with "conmon exited prematurely" but leaves the container `exited`; a plain `podman start <name>` brings it back. Probe the ports, not `podman ps`. `mia-kokoro-repo` shows the same state and was left alone.
4. **Validate (G-V5):** user tests from BUILDER's exit criterion and validation criteria once G-V5 is unparked.

## Running SMOKE-BUILDER-001 again
The runner lived in a session scratchpad, which gets cleared. A reusable script in `tools/` is the owner's decision; until then this is the procedure. The owner runs it in their own terminal (it asks for the login, and `!` has no terminal). Their shell is zsh, so call it with `bash <file>`:
```bash
set -euo pipefail
W=/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4
VOL=$(podman inspect mia-live_mia_1 --format '{{range .Mounts}}{{if eq .Destination "/opt/mia/MIA/data"}}{{.Name}}{{end}}{{end}}')
IMG=$(podman inspect mia-live_mia_1 --format '{{.Image}}')
case "$VOL" in mia-live-data-*) ;; *) echo "unexpected volume '$VOL'"; exit 2;; esac
EXP=$(mktemp -d); trap 'rm -rf "$EXP"' EXIT
git -C "$W" archive HEAD | tar -x -C "$EXP"
podman exec mia-live_https_1 cat /data/caddy/pki/authorities/local/root.crt > "$EXP/caddy-root.crt"
chmod -R a+rX "$EXP"   # rootless podman: the container's uid 1000 is not the host user
read -rp "MIA user: " MIA_USER; read -rsp "MIA password: " MIA_PASSWORD; echo; export MIA_USER MIA_PASSWORD
podman run --rm --init --user 1000:1000 --network host -v "$EXP:/work:ro,z" -v "$VOL:/data" -w /work \
  -e PYTHONDONTWRITEBYTECODE=1 -e SSL_CERT_FILE=/work/caddy-root.crt -e MIA_USER -e MIA_PASSWORD \
  --entrypoint python "$IMG" tests/smoke/smoke_builder.py --url https://localhost:8687 --files /data/db
```
Since A-318 the smoke adds `tests/helpers` to its own path, so `PYTHONPATH` is not needed. A build into a new id needs a stored context graph first (FB-024).

## Start prompt for the CTXQUALITY session
Fresh session, Sonnet (Plan):
```
Continue G-V4.CTXQUALITY (Plan phase). Read CLAUDE.md, then in
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality:
- specs/mia/goals/G-V4.CTXQUALITY/goal.md (Phases table)
- specs/mia/goals/G-V4.CTXQUALITY/handover-2026-12-28.md and handover-2026-12-28-persona.md
- specs/mia/handover-2026-12-29-g-v4-builder-deploy.md (BUILDER's Deploy and its findings)
- the new feedback items specs/mia/feedback/FB-024.md to FB-031.md, all routed to CTXQUALITY by the owner on 2026-12-29
  (merged in from goal/v4 at d44b61fb).
Load dev-workflow, plan-phase, agent-app and agent-app-plan. Work in that worktree, on branch goal/v4.ctxquality.

State: S1a is merged into goal/v4 (bd086898). The S1 drafts (REQ-CTQ-001 to 033, eval-spec, threat model,
test-spec, TR-CTQ-001 to 012) are waiting for the owner's group review.

First task: triage FB-024 to FB-031 against the top-level spec (FR-128 to FR-140) and the slices S1, S2, S3.
For each item, say which FR or OC it falls under, or that it is new (it would need a TLS amendment). Name the slice
and propose a priority. Ask the owner the open decisions as one questionnaire (AskUserQuestion), after grepping
specs/mia/review-log.md and the goal's review-log.md for earlier decisions on each topic.
Notes:
- FB-031 needs an amendment to VIEW's protected TC-GA-033 (D-677, D-695, D-703).
- FB-026 and FB-030 begin as proposed eval cases. The owner sets the labels; never set a truth label yourself.
- FB-024 and FB-029 are new graph app and API features (a new route, a gesture change).
Then ask the owner what comes next: the S1 group review, the Q1 reading test, or the persona decision.

Rules: never push (the owner does: git push -4). Name the paths in every git add. New IDs only through
python3 -I /home/maldun/prog/Python/MIA/id_registry.py (D, A and TD only from the owner's blocks).
Never edit protected paths or Status lines. Run ListAgents and message the running sessions before any real model run.
Use the venv /home/maldun/prog/Python/venvs/mia312/bin/python.
```

## Rules
- Only the owner pushes (`git push -4`). Name the paths in every `git add`; other sessions commit on `goal/v4` too (CHATPIPE).
- New IDs only through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py`. Status lines are set by people only. Protected files change only through an amendment the owner installs.
- Real model runs only after `ListAgents` and a message to the running sessions.
