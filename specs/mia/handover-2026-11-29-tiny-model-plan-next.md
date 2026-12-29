# Handover: the `/tiny!` command (a third model profile), Plan next (2026-11-29)

New small feature, decided by the owner in FB-10 (`specs/mia/feedback/FB-10.md`, "Decision / reason"). Not related to MIGRATION's fix round; work in a separate worktree.

## What the owner wants
A chat command `/tiny!` that switches MIA to a small model (first candidate `llama3.2`, 3B, already installed) for chat **and light tasks**, and back with `/light!` or `/full!`. The skills keep their pinned models. The tiny model runs where its options say (GPU by default; for gaming the owner adds `"num_gpu": 0` in `deploy/setup_cfg.local.json`).

## Facts from the code (`goal/v4` at 4b543041, read 2026-11-29)
- `communicator.py`: profiles `full` (`version`, `llm_options`) and `light` (`version_light`, `llm_options_light`) in `self._profiles`; `set_profile` switches and unloads the old model (`keep_alive=0`); `default_profile` picks the start profile.
- Commands: `constants.py:132-133` (`LIGHT_COMMAND`, `FULL_COMMAND`); `web_app.handle_special_commands` and `run_chat_command`; `chat_service.py:73` lists the commands with descriptions and `confirm`.
- Specified: REQ-RUN-002/003 (TC-RUN-002, 003 in `tests/test_runner_model_server.py`; JS `tests/js/confirm.test.mjs`): the switch asks for confirmation and applies to all users. `tests/test_chat_backend.py:529` fixes the command set. `ui/REQUIREMENTS_CHAT.md` lines 29, 75, 159, 179 (commands, header shows the model).
- `version_light` is the pin MP-light (`constants.MODEL_LIGHT_KEY`): it must not be reused for the tiny model. `ollama_remote.pull_missing` pulls only `version` and `version_light`; `web_app.py:627` lists the pinned names.
- Eval criteria measured on MP-light that the tiny mode leaves: REQ-CHA-054 (persona of skill turns), REQ-RUN-007 (first text within 10 s, benchmark), the `short` result digest (`eval-spec.md` line 175).

## For Plan to decide (questionnaire to the owner)
1. Goal code and scope: a subgoal of G-V4 (e.g. `G-V4.TINY`, branch `goal/v4.tiny`, worktree `.claude/worktrees/goal-v4-tiny` from `goal/v4`); its scope row in `goals/G-V4/goal.md` is the owner's.
2. Which light tasks use the tiny model besides chat (memory writing, the persona summary of a skill run, the time update, the voice text)? For each: a check on the tiny model, or "not measured in tiny mode" accepted by the owner.
3. The new pin (MP-tiny) in `eval-spec.md`, and whether any criterion is decided on it.
4. Config keys (`version_tiny`, `llm_options_tiny`), pulled at start like the others or only on first use.
5. Confirmation and all-users behaviour as for `/light!` (REQ-RUN-002/003), and the header text.

## Start prompt
> Plan and implement the `/tiny!` command (FB-10) as a small feature. Read `CLAUDE.md`, `specs/mia/feedback/FB-10.md` and `specs/mia/handover-2026-11-29-tiny-model-plan-next.md`; load `dev-workflow`, `plan-phase`, `agent-app`, `agent-app-plan`. Create the worktree `.claude/worktrees/goal-v4-tiny` on a new branch `goal/v4.tiny` from `goal/v4`. Plan step 0 first: propose the subgoal and ask the owner the open points of the handover as one questionnaire; then a short plan with requirements next to REQ-RUN-002/003 and red checks, the owner's gate, then Implement in a fresh session. Before any real model run, check `ListAgents` and tell running sessions. Do not push; hand the owner `git push -4`.
