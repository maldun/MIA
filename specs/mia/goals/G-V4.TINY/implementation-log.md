# Implementation log: G-V4.TINY

Goal: G-V4.TINY   Line of work: goal/v4.tiny   Supervision: unsupervised (accepted by the owner at the merge, D-810 (1))

Start (2026-11-29): tag `plan-baseline-tiny` present (0936b4cd); `tests/acceptance/test_tiny_profile.py` red at dfe44005 with `FAILED (failures=10, errors=1)`, as the handover expects.

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 The tiny profile, the command and the start | done | see `git log` ("feat: T-01 the tiny profile, the command and the start") | TC-RUN-052, 053, 054, 056, 057, 058; `tests/test_tiny_profile_edges.py` (4 unit tests) | F-1 (preflight), F-2 (managed start) for the owner |
| T-02 Listed with confirmation, memory_write follows tiny mode | done (TC-RUN-060 waits for A-281) | see `git log` ("feat: T-02 listed with confirmation, memory_write follows tiny mode") | TC-RUN-055, 059; TC-RUN-060 green only with A-281 (scratch run); `tests/test_tiny_memory_mode.py` (4 unit tests); `test_chat_backend.py`, `test_runner_model_server.py`, JS tests | A-281 proposed (F-4); deviation: none from the touch list |
| T-03 The informative memory run on MP-tiny | done | see `git log` ("feat: T-03 the informative memory run on MP-tiny") | `tests/test_memory_dev_run.py` (4 unit tests); INFO-MEM-TINY table below | informative only, no decision (D-810 (5)) |
| T-04 The preflight and the managed start know the tiny model (D-813) | done | see `git log` ("feat: T-04 the preflight and the managed start know the tiny model") | `tests/test_preflight.py` 8 OK, `tests/test_install_lama.py` (2 unit tests), `test_config.py` OK | closes F-1, F-2 |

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

## T-02: Listed with confirmation, memory_write follows tiny mode

**What was done**
- `chat_service.COMMANDS`: `/tiny!` with a description and `confirm` true (REQ-RUN-054); the page's confirmation is generic over the list, the JS tests stay green.
- `web_app.py`: a context variable `_profile_instead`, read by the profile lookup of `pipeline_model`; `run_memory_skill` sets it to `tiny` while `comm.profile == "tiny"` and resets it in `finally` (REQ-RUN-059). Why there and not in the skill's setting: memory_write runs on one of three paths (old runner, converted graph, stored graph; the last two re-read the skill file or take the graph's own `descriptor.model`), and all three end in this lookup. A context variable reaches the runner's worker threads (`pipeline.py` copies the context) and no other run, so every other skill keeps its profile (REQ-RUN-060).
- `tests/test_chat_backend.py`: the fixed command set names `/tiny!`, which needs a confirmation. `ui/REQUIREMENTS_CHAT.md` lines 29 and 159 name `/tiny!`.
- Unit tests `tests/test_tiny_memory_mode.py`, written first (red on the memory case): summarize with all its inputs stays on light in tiny mode; the tiny memory run does not leak into the next run, also not when it raises; in light mode memory stays on light without `num_gpu`.

**Tests green (my runs, feedback only):** `tests/acceptance/test_tiny_profile.py` 10 of 11 (TC-RUN-060 see F-4; with A-281 applied to a scratch copy, run from the job folder: 11/11 OK); `test_tiny_memory_mode.py` 4/4; `test_chat_backend.py` 43 OK; `test_runner_model_server.py` 10 OK; `node --test "tests/js/*.test.mjs"` 233 pass.

**Regression set (2026-11-29, `tools/regress.sh --base dfe44005`, after T-02's edits):** unit suite 2684 tests, failures=6, errors=4: the 5 of `test_preflight.py` (F-1, red at the base too) and 5 in `test_shutdown.py` / `test_shutdown_database.py`, which pass alone on this branch and on a clean checkout of dfe44005 (15 + 5 OK each); another session ran `regress.sh` in parallel at the same time (job 0c1f13f9), so this is taken as interference, not a regression. Acceptance: red only `test_decide_guard.py`, `test_judge_calibration.py` (known, G-V3.REPORT F-3) and `test_tiny_profile.py` (TC-RUN-060, F-4). Four scripts red in the base export pass now (`test_graph_loader`, `test_rules_rule_set`, `test_run_graph_order`, `test_stored_graph_run`); none got worse.

**Open for the run record:** the run record of a memory_write run in tiny mode still names the skill's profile `light` (the model call event takes the skill's setting); the model that answered is in the environment (REQ-RUN-057), not in the step. See open questions.

## T-03: The informative memory run on MP-tiny

**What was done**
- `tools/memory_dev_run.py --pin MP-light | MP-tiny` (default MP-light, as before): model name and digest from the pin table of `eval-spec.md` (the parser of `deploy/preflight_agent.py`, not a copy), options from the profile's configuration key (`llm_options_light`, `llm_options_tiny`); every profile of the skill resolves to the pinned model, as memory_write in tiny mode does; a server digest that differs from the pin stops the run. The server address now comes from `ollama_remote.ollama_url` (MIA_OLLAMA_HOST, `ollama_host`, then address and port), as MIA's own.
- Unit tests `tests/test_memory_dev_run.py`, written first (4 errors before the change): name, digest and options per pin; missing options are None; MP-full and pins outside the table are refused; digest prefix match.

## Eval runs

| Date | Suite / split | Skill, pipeline | Pin, digest | Options (base) | Repeats | Cases | Model calls | Model seconds |
|---|---|---|---|---|---|---|---|---|
| 2026-11-29 18:40 | memory sample (`eval-drafts/memory_sample.jsonl`) / dev | memory_write v7, memory.write@5 (temperature 0.2 of the skill) | MP-light gemma4:12b-it-qat, 38044be4f923 = pin | `{"num_ctx": 8192}` | 3 | 21 | 57 (6 runs refused before the model) | 68 |
| 2026-11-29 18:41 | the same / dev | the same | MP-tiny llama3.2:latest, a80c4f17acd5 = pin | `{"num_ctx": 8192}` (compose value of `llm_options_tiny`; the local config has none, so a scratch copy added it; the model ran on the GPU, no `num_gpu`) | 3 | 21 | 57 (6 refused) | 45 |

Conditions (TR-TINY-005): dev lines only (the tool skips other lines before parsing; holdout lines not read), 3 repeats per case and pin, the skill's temperature, no seed set (fresh per call); other sessions told before the run (ListAgents, 3 sessions). Feedback, not a decision: no criterion is decided on MP-tiny (D-810 (3)).

| Measure (rough word match of the tool; the owner's labels are the truth) | MP-light | MP-tiny |
|---|---|---|
| recall of wanted records | 51/51 (100 %) | 20/51 (39 %) |
| extra records | 13 | 39 |
| stored in the 18 runs that expect nothing | 0 | 5 |
| replaced right (update cases) | 3/3 | 0/3 |
| cases right (majority of repeats) | 21 of 21, Wilson low 0.85 | 11 of 21, Wilson low 0.32 |
| cases that differ between repeats | 3 | 15 |

What the owner may want to read (raw predictions were in the job's scratch folder, not kept): on MP-tiny memory_write invents facts (MEM-S01: "owns a boat"), takes a third person's preference as the user's (MEM-S29), stores trivia from a sensitive message (MEM-S30: "owns a router", "likes to reset a router") and does not replace old records. All of these are existing dev cases that fail, so no new draft case; no prompt change (out of scope, and no criterion on MP-tiny). The owner's decision D-810 (2) (memory_write follows tiny mode) stands as decided; whether to keep `structured_memory` on in tiny mode is the owner's call in Validate.

Kept for a later goal as FB-11 (`specs/mia/feedback/FB-11.md`, the raw predictions and tables in `specs/mia/feedback/FB-11-runs/`), at the owner's request.

## T-04: The preflight and the managed start know the tiny model (D-813)

**What was done**
- `install_lama.start_ollama` pulls `version_tiny` after `version` and `version_light` (None skipped), D-813 (3).
- `tests/test_preflight.py`: the fake servers hold every pin (`PINNED`, with llama3.2:latest at the MP-tiny digest); `Pins` expects MP-full, MP-light, MP-tiny and compares `version_tiny` of the compose config with the pin (`llama3.2` read as `llama3.2:latest`, as Ollama does); the PASS count is 4 (server and three digests). `deploy/preflight_agent.py` unchanged: it stays strict (D-813 (2)).
- Unit tests `tests/test_install_lama.py` (new; the script parses its command line on import, so the test gives it one): red on the tiny pull before the change.

**Tests green (my runs, feedback only):** `test_preflight.py` 8 OK (5 red before, F-1), `test_install_lama.py` 2 OK, `test_config.py` 14 OK.

## Findings

### F-1 – The preflight fails since MP-tiny is in `eval-spec.md` (pre-existing at `plan-baseline-tiny`; decided D-813 (2), fixed in T-04)
- Seen: `tests/test_preflight.py` 5 failures, the same on a clean checkout of dfe44005 (before any T-01 change). `deploy/preflight_agent.py` reads every pin of the `eval-spec.md` table, so P2 `MP-tiny llama3.2:latest not present on the server` FAILs on every server without llama3.2 (the fake servers of the test, and a host that never pulled it); `Pins` asserts exactly `["MP-full", "MP-light"]`.
- Effect: `deploy/preflight.sh` fails on the owner's host until llama3.2 is pulled; the unit suite is red in `test_preflight.py`.
- Outside the task's files (`deploy/preflight_agent.py`, `tests/test_preflight.py` are in no task of `plan.md`): not changed (CLAUDE.md stop rule). Proposal: the preflight checks MP-tiny only where the configuration sets `version_tiny` (or reports it as WARN, not FAIL, since no criterion is decided on MP-tiny, D-810 (3)); `test_preflight.py` adds MP-tiny to the expected pins and to the fake servers. A small extra task (T-04) or a line in Verify; the owner decides.
- Test: `tests/test_preflight.py` (existing, red) covers it.

### F-2 – The managed Ollama start does not pull the tiny model (decided D-813 (3), fixed in T-04)
- `install_lama.start_ollama` (the `ollama_managed: true` path) pulls `version` and `version_light` only; REQ-RUN-056 is met on the `prepare` path (`ollama_managed: false`, the owner's compose stack) that TC-RUN-057 checks.
- Outside the task's files: not changed. Proposal: add `version_tiny` to the list in `start_ollama` (one line, test with a recording `subprocess.Popen`). The owner decides whether REQ-RUN-056 covers the managed path.

### F-3 – The tag `plan-baseline-tiny` is on the first install of A-280, not on the approved one (decided D-813 (4): the owner moves it)
- `plan-baseline-tiny` = 0936b4cd (the A-280 install before D-811); the red-test commit with the approved test is dfe44005. Between them `tests/acceptance/test_tiny_profile.py` changed (+4 -1, the `num_gpu` check of D-811 (1)), so a protected-file diff against the tag in Verify shows a change that is in fact approved.
- Proposal (owner): `git tag -f plan-baseline-tiny dfe44005`, then `git push -4 -f origin plan-baseline-tiny` (the tag is on origin).

### F-4 – TC-RUN-060 is red for every implementation: the test omits the input `sentences` (A-281 approved, D-813 (1); installed by the owner)
- Seen: `core.run("summarize", {"text": ...})` ends with `unknown reference $input.sentences` before any model call, so `self.model_client.chats` stays empty.
- Recomputed without the product (P11): `library/pipelines/summarize/1.json` wires `"sentences": "$input.sentences"`; every other caller passes it (`tests/test_library.py:486` `{"text": ..., "sentences": 2}`). The skill and pipeline are outside the goal ("Not: skills, library").
- Proposal A-281 (kind: none, scenario and requirement unchanged): one line, `{"text": ..., "sentences": 2}`. Staged in `specs/mia/amendments/A-281/`, installed by `bash tools/apply_amendment_a281.sh --do` (dry run: 1 file differs, +1 -1). With it the whole file passes on T-02's code (scratch run, 11/11). Until the owner decides, REQ-RUN-060 is covered by the unit test `test_a_skill_in_tiny_mode_keeps_its_profile`.

## Open questions for Verify
- `default_profile: "tiny"` starts on the tiny model (falls out of the profile table, as for "light"); no requirement names it. Unit test `test_tiny_can_be_the_default_profile` fixes today's behaviour.
- The run record of memory_write in tiny mode names the skill's profile `light` in its `model_call` events, while the tiny model answered (T-02). The model is traceable through the run environment (REQ-RUN-057). Naming the substituted profile in the step would need a change in the runner (`pipeline.py`, `skill_converter.py`), outside TINY's files.
- `trace_check.py` reports the markers REQ-RUN-050 to 060 of `tests/acceptance/test_tiny_profile.py` as unknown requirements: the checker reads the nodes, not `goals/G-V4.TINY/requirements.md`; they move into N-2.4.1 at the merge (plan, "Commit"), as RUN's and RULES' did.
