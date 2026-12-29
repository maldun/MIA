# Handover: G-V4.TINY Commit done, merged into `goal/v4`; next Deploy (2026-11-29)

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`, branch `goal/v4` (the owner pushes, with `git push -4`). TINY's branch `goal/v4.tiny` is merged and gets no more commits. This file replaces `handover-2026-11-29-tiny-commit-next.md`, which is kept as history. Start a fresh session. Read `CLAUDE.md`, this file, and from `specs/mia/goals/G-V4.TINY/`: `goal.md` (exit criterion, Phases), `plan.md` (Deploy line), `test-spec.md` (scenario SMOKE-RUN-002), `verification-report.md` (N-4), `merge-request.md` (Known limitations). The node files of N-2.4.1 are the source of the requirements and checks now. Then load `dev-workflow`, `deploy-phase`, `agent-app`, `agent-app-deploy`: TINY changes which model runs, so the agent additions apply.

## Before Deploy starts (the owner)
- [x] "Merge" in `specs/mia/goals/G-V4.TINY/merge-request.md` ticked by the owner (2026-11-29, committed with this handover).
- [ ] `git push -4 origin goal/v4.tiny goal/v4` (from `goal-v4`; nothing after `7752f431` is pushed yet).

## State
| Item | State | Where |
|---|---|---|
| Commit | done: merged by the owner at `7752f431`, the acceptance of the unsupervised goal; TR-TINY-001 to 004 installed (`3c87e9bb`, D-815); Commit row `181ae54d` | `goal.md` Phases, `merge-request.md` |
| Checks after the merge | trace 587 on `goal/v4` (unchanged against before TINY); unit suite 2719 OK; acceptance red only the two known; TINY 11/11; JS 279 pass | `merge-request.md` |
| Living MVP | refreshed by the post-merge hook to `dev+7752f431` (`a24e8ad7`), so `/tiny!` is reachable there now: http://127.0.0.1:8686, https://localhost:8687. It is the current state, **never a release** (D-750), and it does not count as Deploy | `specs/mia/deployment/current-state.md` |
| Release stack `mia` (8585/8586) | stopped (all `mia_*` containers exited, image `localhost/mia:g-v4-view`); the last release record is v0.2.1 | `specs/mia/deployment/deployment-record.md`; check `podman ps -a` yourself |
| Model server | host Ollama 0.40.5 (container `ollama`), `llama3.2:latest` present at the MP-tiny digest `a80c4f17acd5…` (read 2026-11-29 from `/api/tags`); gemma4:12b-it-qat and gemma4:26b at their pins | read it again: facts come from the machine |
| Configuration | `deploy/setup_cfg.compose.json` already sets `version_tiny: "llama3.2"`, `llm_options_tiny: {num_ctx: 8192}`; `deploy/setup_cfg.local.json` is this machine's file (not in git) | |

## Deploy (a subgoal: no version, no tag)
TINY has a user surface (`/tiny!`, the header), so Deploy is not empty. Steps by `deploy-phase` and `agent-app-deploy`:
1. **Ask the owner first** (questionnaire): where SMOKE-RUN-002 runs. Recommended: build an image from the `goal/v4` head with the scripted build (as VIEW, `localhost/mia:g-v4-tiny`) and start the release stack with it, rollback the previous image `localhost/mia:g-v4-view`. Also ask whether this build carries the smoke checks still waiting for "the next deployable G-V4 build": SMOKE-RUN-001 (`tests/smoke/smoke_run.py`, RUN's Deploy is `deferred`) and EDIT's Deploy (`open`, SMOKE-EDIT-001). Search `review-log.md` for earlier decisions on these first.
2. **Before any model run**, `ListAgents` and a short message to running sessions (the Ollama server is shared, no queue). SMOKE-RUN-002 loads and unloads models on the GPU.
3. **Preflight**: `deploy/preflight.sh` and `deploy/preflight_agent.py --pins specs/mia/eval-spec.md`. **N-4:** the preflight is strict and checks every pin of `eval-spec.md`, so it needs `llama3.2:latest` at the MP-tiny digest on every host, even where `version_tiny` is null. This is the owner's decision D-813 (2): write it into the Deploy record and into `deploy/README.md` (a short note, e.g. in "An Ollama that exists already" or "Notes").
4. **SMOKE-RUN-002** (TR-TINY-004; scenario in N-2.4.1's `test-spec.md`). It is the owner's check in the browser plus `ollama ps`, with no script. The agent prepares and records it:
   - with `structured_memory` on and gemma4:12b-it-qat loaded: `/tiny!`, confirm, write "I live in Graz." Expect: `ollama ps` shows llama3.2 and no gemma4, the header shows llama3.2, an answer comes, the Memory tab gets at most "lives in Graz";
   - `/light!`: `ollama ps` shows gemma4:12b-it-qat and no llama3.2;
   - CPU step (D-811 (2)): `"llm_options_tiny": {"num_gpu": 0}` (with `num_ctx`) in `deploy/setup_cfg.local.json`, restart mia, `/tiny!` and one message: `ollama ps` shows llama3.2 at `100% CPU` and no gemma4. **Remove the local setting afterwards** and restart.
5. **Agent deployment** section of the record: pins on the target (MP-light, MP-full, MP-tiny with digests), preflight, smoke eval: none (TINY decided no criterion; no suite touched), rollback with model and skill versions (unchanged).
6. Deployment record (`specs/mia/deployment/deployment-record.md`, a new section as VIEW and TRANSFER did), then the Deploy row in TINY's `goal.md` (done, with the smoke result and the record).

## Watch out
- If the smoke check fails: every finding gets a failing test first, then the fix, on a new branch off `goal/v4` (not `goal/v4.tiny`).
- Known and not a new finding: FB-12 (N-1, the memory_write run record names the profile `light` in tiny mode) and FB-11 (memory_write on MP-tiny is weaker; workaround while gaming: `structured_memory` off).
- Before a stack restart, check `ListAgents`: other sessions (CONTEXT, REPLAY, EDITPLUS, the migration test stack `mia-migtest`) use the same host and Ollama.
- A merge of another `goal/v4.*` branch in `goal-v4` starts the living-MVP refresh again (one gemma4:26b call); do not run the smoke check at the same time.

## Then
Validate with G-V4: the owner uses `/tiny!` in daily use (OC-1 to OC-4), FB-11's workaround while gaming.

## Numbers
- TINY block: D-810 to 819 (used up to D-815), A-280 to 289 (up to A-282), TD-140 to 149 (none used).
- Next free in TINY's block: D-816, A-283, TD-140. Check IDs: SMOKE-RUN-003 is next. Feedback: FB-12 is the newest.

## Rules
- Do not push. Hand the owner `git push -4`.
- Name the paths in every `git add`; `git status` shows no other session's changes before a commit (the post-merge hook commits `current-state.md` by itself).
