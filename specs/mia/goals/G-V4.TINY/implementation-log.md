# Implementation log: G-V4.TINY

Goal: G-V4.TINY   Line of work: goal/v4.tiny   Supervision: unsupervised (accepted by the owner at the merge, D-810 (1))

Start (2026-11-29): tag `plan-baseline-tiny` present (0936b4cd); `tests/acceptance/test_tiny_profile.py` red at dfe44005 with `FAILED (failures=10, errors=1)`, as the handover expects.

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 The tiny profile, the command and the start | done | see `git log` ("feat: T-01 the tiny profile, the command and the start") | TC-RUN-052, 053, 054, 056, 057, 058; `tests/test_tiny_profile_edges.py` (4 unit tests) | F-1 (preflight), F-2 (managed start) for the owner |

## T-01: The tiny profile, the command and the start

**What was done**
- `communicator.py`: `TINY_PROFILE = "tiny"`, keys `version_tiny`, `llm_options_tiny` (`num_thread` added as for the others); the profile exists only when `version_tiny` is not None.
- `constants.py`: `TINY_COMMAND = "/tiny!"`, `MODEL_TINY_KEY = "version_tiny"`.
- `web_app.py`: `/tiny!` in `handle_special_commands` and `run_chat_command` through `switch_model(comm.TINY_PROFILE)`; `_run_environment` names `version`, `version_light`, `version_tiny`.
- `ollama_remote.prepare` pulls the three in this order (`pull_missing` already skips None).
- `deploy/setup_cfg.compose.json`: `version_tiny` `llama3.2`, `llm_options_tiny` `{"num_ctx": 8192}`. `setup_cfg.example.json`: `version_tiny` null (optional: no tiny profile and no pull on a fresh checkout), `llm_options_tiny` `{"num_ctx": 8192}` (`tests/test_config.py` requires every key the code reads). `README.md`: both keys (with the `{"num_gpu": 0}` line, D-811 (3)) and `/tiny!`.
- Unit tests `tests/test_tiny_profile_edges.py` (edge inputs of `test-spec.md`): `/tiny!` on tiny unloads nothing, no `llm_options_tiny` gives only `num_thread` (or None), `version_tiny` None gives no profile, `default_profile` "tiny" works like "light".

**Tests green (my runs, feedback only):** `tests/acceptance/test_tiny_profile.py` 8 of 11 (TC-RUN-055, 059, 060 belong to T-02); `test_tiny_profile_edges.py` 4/4; `test_config.py`, `test_ollama_remote.py`, `test_cpu_threads.py`, `test_model_pins.py`, `test_chat_backend.py`, `test_runner_model_server.py` OK; `node --test "tests/js/*.test.mjs"` 233 pass.

**Deviations:** `setup_cfg.example.json` changed (the plan allows it "if `tests/test_config.py` asks for it"; it does).

## Findings

### F-1 – The preflight fails since MP-tiny is in `eval-spec.md` (pre-existing at `plan-baseline-tiny`; for the owner)
- Seen: `tests/test_preflight.py` 5 failures, the same on a clean checkout of dfe44005 (before any T-01 change). `deploy/preflight_agent.py` reads every pin of the `eval-spec.md` table, so P2 `MP-tiny llama3.2:latest not present on the server` FAILs on every server without llama3.2 (the fake servers of the test, and a host that never pulled it); `Pins` asserts exactly `["MP-full", "MP-light"]`.
- Effect: `deploy/preflight.sh` fails on the owner's host until llama3.2 is pulled; the unit suite is red in `test_preflight.py`.
- Outside the task's files (`deploy/preflight_agent.py`, `tests/test_preflight.py` are in no task of `plan.md`): not changed (CLAUDE.md stop rule). Proposal: the preflight checks MP-tiny only where the configuration sets `version_tiny` (or reports it as WARN, not FAIL, since no criterion is decided on MP-tiny, D-810 (3)); `test_preflight.py` adds MP-tiny to the expected pins and to the fake servers. A small extra task (T-04) or a line in Verify; the owner decides.
- Test: `tests/test_preflight.py` (existing, red) covers it.

### F-2 – The managed Ollama start does not pull the tiny model (for the owner)
- `install_lama.start_ollama` (the `ollama_managed: true` path) pulls `version` and `version_light` only; REQ-RUN-056 is met on the `prepare` path (`ollama_managed: false`, the owner's compose stack) that TC-RUN-057 checks.
- Outside the task's files: not changed. Proposal: add `version_tiny` to the list in `start_ollama` (one line, test with a recording `subprocess.Popen`). The owner decides whether REQ-RUN-056 covers the managed path.

## Open questions for Verify
- `default_profile: "tiny"` starts on the tiny model (falls out of the profile table, as for "light"); no requirement names it. Unit test `test_tiny_can_be_the_default_profile` fixes today's behaviour.
