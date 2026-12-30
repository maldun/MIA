# Handover G-V4.CTXQUALITY, 2026-12-30 (Implement: slice S1b built, Verify of S1b next)

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`. Local commits are pushed by the owner (`push -4`). Supersedes `handover-2026-12-30-s1b-backend.md`; its "Facts and traps" still hold. Details of every task: `implementation-log.md`, section "Slice S1b, page tasks".

## Done
- T-S1b-04 (`b4cf301a`) New graph form, T-S1b-06 (`cc7afe57`) Shift-drag, T-S1b-05 (`2cb603c9`) labels, T-S1b-07 (`f39c1cce`) later lines, T-S1b-08 regression; regression fix `e3cb751a`; model `53216aed`.
- Amendments: A-348 (title in place of a missing name; installed and agreed by the owner), A-410 (fake DOM; approved by the owner, executed by the agent). Decision D-1087. Feedback FB-032 (label field per category, later).
- Numbers: block A-410 to A-419 given by the owner on 2026-12-30, A-411 next; D-1089 next (check the register).

## Before Verify
1. **Core pin:** done. MIA names `b753f19` (D-1088), the shared venv `mia312` holds it.
2. **Image with the pinned core:** `localhost/mia:ctxq-e761dd82`. The six container browser modules name `localhost/mia:latest` (older core): run copies that name the new image, or let the owner retag. Start them one or two at a time.
3. **Next step: finish the checks on the merge of master (`50278285`).** 62 of 63 quick modules are OK on it. Still to run, about 15 minutes at most, with `/home/maldun/prog/Python/venvs/mia312/bin/python` from this worktree:
   - `tests/test_mock_server_isolation.py`: no result yet, it needs more than 90 s; give it no short limit (up to 4 minutes for each of two tests), run it in the background.
   - `tests/test_deploy_current.py`: about 2 to 3 minutes, throw-away stack, no model.
   - `tests/test_delivery_on_stack.py`: about 1 minute, loads a chat model for a short time: `ListAgents` and a message to the sessions first; a skip is no pass (then check that `ollama` answers on port 11434).
   All three were OK before the merge (log).
4. Verify in a fresh session on Sonnet (`verify-phase`, `agent-app-verify`); no eval criterion belongs to S1b.

## For the verifier
- Behaviour no requirement names is listed per task in the log (Escape closes the form, "relation: none", no relation labels in a playback, selection box of a Shift-drag from empty ground).
- TC-GA-163 failed twice in early runs of T-S1b-06 and never again (23 passes); suspected timing weakness of its helper, not proven.
- `tests/js/graph-new-form.test.mjs` was red first only as a whole module; TR-CTQ-024 asks that each protected check can fail.

## Open for the owner
- A look at the page at 1280 x 800: a connection's relation line needs scrolling in the selection box; long names (limit 50) make the whole picture small; a new graph can be below the visible part of the list.
- Carried over: the Status of REQ-API-107 after A-408 (and now of REQ-GA-215 after A-348); the "waiting" State text of rows A-400 to A-409 in `goals/G-V4/goal.md`; FR-153 against FR-152 and the scope of FR-153; a deferral for "two server processes create one ID" (TD-180 to 189); the note "editor plus `from_version` 0" with the next amendment of IF-302 or IF-104.
- **Containers at boot:** a container with the policy `unless-stopped` whose mounted folder is gone makes `podman-restart.service` fail, and systemd then kills Ollama and the live MIA (`podman ps` still says "Up"; `podman start <name>` brings them back). The policy of 13 left-over containers is "no" since 2026-12-30 (owner's yes). Open: the same for `mia-test-db-129618_db_1`, which mounts `deploy/db` of this worktree (do it before the worktree is removed); and a finding of its own: test stacks start with `unless-stopped`, and a stopped run leaves them behind.
