# Plan: G-V4.TINY (the `/tiny!` command, a third model profile)

**Goal:** `goal.md` of this folder   **Requirements:** `requirements.md` of this folder (REQ-RUN-050 to 060, groups TY and TM)   **Test spec:** `test-spec.md`, `test-requirements.md` (staged in A-280)   **Decisions:** D-810   **Status:** Draft (written by the agent, 2026-11-29)

Line of work `goal/v4.tiny` (worktree `.claude/worktrees/goal-v4-tiny`, from `goal/v4` at 7e20cfbb, fast-forwarded to b285b081 on 2026-11-29), merges into `goal/v4`; **unsupervised** after the plan gate, accepted by the owner at the merge (D-810 (1)). No new part, interface or dependency: a third entry in the existing profile table of `communicator.py`. No prompt, schema, skill or pipeline changes, so no skill version bump; the only model-dependent work is the informative memory run (T-03) and the smoke check (Deploy).

## Deployment and feedback (M51)
- Current-state deployment: the owner's stack (`deploy/`), refreshed after the merge into `goal/v4` as usual; `version_tiny` and `llm_options_tiny` go into `deploy/setup_cfg.compose.json` in T-01 (`llama3.2`, `{"num_ctx": 8192}`), the owner's `num_gpu: 0` stays in his local file.
- Feedback slices: none; the feature is one slice, tried by the owner with SMOKE-RUN-002.
- Living prototype: none (three tasks, below the size where one pays, `dev-workflow` M46).
- Source of each fact (P26): `requirements.md` of this folder; the generated block of `specs/mia/architecture.sysml` after the merge into N-2.4.1 (`python tools/gen_node_requirements_model.py`).

## Before the first task (the owner: the plan gate)
1. Review the two groups of `requirements.md` (TY, TM) and the scenarios of `test-spec.md`; tick the agreement box of `goal.md` and the `Accepted by` line.
2. `bash tools/apply_amendment_a280.sh --do` (red test, test requirements), expect `FAILED (failures=10, errors=1)`; commit "test: acceptance tests of G-V4.TINY (red), A-280"; tag `plan-baseline-tiny`.
3. Then Implement in a fresh session on this branch (`implement-phase`, `agent-app-implement`).

## Interface fixed by the red tests
- `Communicator(..., version_tiny=None, llm_options_tiny=None)`, `Communicator.TINY_PROFILE == "tiny"`; the profile exists only when `version_tiny` is set; `num_thread` added as for the others.
- `constants.TINY_COMMAND == "/tiny!"`; `web_app.run_chat_command` and `handle_special_commands` switch with `switch_model(comm.TINY_PROFILE)`; notes `Switched to tiny model (<name>).` / `No tiny model configured!` (today's form of `switch_model`).
- `chat_service.COMMANDS` gets `{"command": "/tiny!", "description": ..., "confirm": True}`; `tests/test_chat_backend.py:529` (the fixed command set) is updated in T-02 (not protected).
- `ollama_remote.prepare` pulls `version`, `version_light`, `version_tiny` in this order; `web_app._run_environment` names the same three.
- memory_write in tiny mode: `run_memory_skill` makes the run use the tiny profile while `comm.profile == "tiny"` (how is the agent's choice, e.g. the skill's model setting changed for that one run); every other skill is untouched.

## Tasks

### T-01 – The tiny profile, the command and the start
- Implements: REQ-RUN-050, REQ-RUN-051, REQ-RUN-052, REQ-RUN-053, REQ-RUN-055, REQ-RUN-056, REQ-RUN-057
- Green when: TC-RUN-052, 053, 054, 056, 057 (and TC-RUN-058, which follows from the switch)
- Files: `communicator.py`, `constants.py`, `web_app.py` (switch, run environment), `ollama_remote.py`, `deploy/setup_cfg.compose.json`, `README.md` (the two keys and `/tiny!`, needed by `tests/test_config.py`; under `llm_options_tiny` one line that `{"num_gpu": 0}` keeps the tiny model off the GPU, D-811 (3)), `setup_cfg.json` example if `tests/test_config.py` asks for it; unit tests of the agent for the edge inputs of `test-spec.md`
- Not: skills, library, eval material, protected tests
- Demonstrator after this task: `/tiny!` typed blind switches to llama3.2 and back; the header names it

### T-02 – Listed with confirmation, memory_write follows tiny mode
- Implements: REQ-RUN-054, REQ-RUN-058, REQ-RUN-059, REQ-RUN-060
- Green when: TC-RUN-055, 059, 060, and the whole file `tests/acceptance/test_tiny_profile.py`; `tests/test_chat_backend.py`, `tests/test_runner_model_server.py`, `node --test "tests/js/*.test.mjs"` green
- Files: `chat_service.py` (command list), `web_app.py` (`run_memory_skill`), `tests/test_chat_backend.py` (command set), `ui/REQUIREMENTS_CHAT.md` lines 29 and 159 (the command lists name `/tiny!`)
- Not: `skills/memory_write.md` (its pin stays light), `skill_digest.py`
- Demonstrator after this task: the slash list shows `/tiny!` with a confirmation; with `structured_memory` on, memory is written by llama3.2 in tiny mode

### T-03 – The informative memory run on MP-tiny
- Implements: – (INFO-MEM-TINY, D-810 (5))
- Green when: `tools/memory_dev_run.py` takes the model by pin (`--pin MP-light | MP-tiny`, names from `eval-spec.md`), the dev table of both pins is in `implementation-log.md` with digests and repeats; holdout lines unread (TR-TINY-005)
- Files: `tools/memory_dev_run.py`, `implementation-log.md` of this folder
- Before the run: `ListAgents`, message to running sessions ("real run for about 30 minutes, please hold model tests"); 21 cases × 3 repeats × 2 pins, about 126 model calls
- Eval budget: 2 runs × 21 cases × 3 repeats, about 15 s per call on MP-light: about 30 minutes in all
- Demonstrator after this task: the owner reads how llama3.2 writes memory beside gemma4:12b

### T-04 – The preflight and the managed start know the tiny model (added by D-813)
- Implements: REQ-RUN-056 (managed path, D-813 (3)); F-1 of `implementation-log.md` (D-813 (2))
- Green when: `tests/test_preflight.py` (MP-tiny expected, checked as strictly as the other pins), `tests/test_install_lama.py`
- Files: `install_lama.py` (`start_ollama` pulls `version_tiny`), `tests/test_preflight.py`, `tests/test_install_lama.py` (new)
- Not: `deploy/preflight_agent.py` (stays strict: llama3.2 is pulled on every host)

## After the tasks
- Verify in a fresh session (`verify-phase`, `agent-app-verify`): the matrix of TC-RUN-052 to 060, the inspection of REQ-RUN-058 (expression and time update read the current model), the protected files unchanged since `plan-baseline-tiny`.
- Commit: merge into `goal/v4`, requirements and checks moved into N-2.4.1's files (as RUN and RULES did).
- Deploy: SMOKE-RUN-002 on the owner's host. Validate: with G-V4.

## Plan gate
| Item                                                          | Signed by                   | Date |
|---------------------------------------------------------------|-----------------------------|------|
| Plan of G-V4.TINY (tasks T-01 to T-03, deployment, interface) | [X] Stefan Reiterer (owner) |2026-11-29      |
