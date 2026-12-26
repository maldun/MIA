# Research: G-V4.KOKORO, the whole system revisited (Explore, 2026-12-11)

Read-only. Worktree `.claude/worktrees/kokoro-explore`, branch `explore/kokoro` = `goal/v4` at `7297ed1c`. Scope widened by the owner on 2026-12-11 to the whole system: storage, model layer, harness, pipeline runner, graph tools, context builder, web interface. The core / MIA / web cut is meant to follow from it. Five scoped read-only surveys (import graph, storage and model layer, runner and harness, web layer, spec model and OC-1 evidence). The main session re-checked the surprising claims (marked ✓). Nothing was run except greps and an `ast` import scan; no model, no test suite, no holdout.

Starting point, unchanged: D-756 (core apart from the web interface, done in one go after the other subgoals, two stages, proof by equivalence), the two stages, and OC-1 and OC-2 of `goal.md`.

## 1. Import structure

- 121 root modules. 10 import Flask: `web_app`, `accounts_api`, `chat_api`, `chat_ops_api`, `files_api`, `graph_api`, `graph_api_v2`, `items_api`, `presets_api`, `trust_persona_api`. No module imports `flask_socketio` directly.
- **Core closure** (seeds: `core`, `pipeline`, `pipeline_model`, `pipeline_graph`, `graph_run`, `toolbox`, `graph_model`, `graph_tables`, `graph_rule_set`, `context_builder`, `storage*`, `harness`): 50 modules over static imports, 57 counting imports inside functions.
- **MIA-specific modules pulled in statically:**
  - `behaviour` (`core.py:10`, fallback `:22`);
  - `chat_log` (`storage.py:21` ✓, for `utc_now` only);
  - `persona`, `skill_digest`, `digest_score` (`harness.py:22`, fallbacks `:25`, `:26`, `:31`, `:35`).
- **The core reaches Flask through one import inside a function (✓):** `core.py:11` → `skill_converter.py:22` → `workflow_library.WorkflowLibrary.restore_graph` (`workflow_library.py:246`) → `graph_api_v2` (imports Flask `g`, `graph_api_v2.py:17`) → `accounts_api`, `api_sessions`, `internal_auth`. This is also the only import cycle: `graph_api_v2` ↔ `workflow_library`.
- `constants` is used by 14 modules and mixes core defaults (`skills_dir`, `library_dir`, `conversion_dir`, `constants.py:37-46`) with MIA's (commands `/light!`, `/full!`, `/tiny!` at `:133-135`, `ui/` paths).
- **First look of 2026-12-01:** it said 45 modules and no Flask module. The difference is the import inside a function above and the new modules of BUILDER and REPLAY.

## 2. Storage (IF-102, IF-301, IF-302)

- **One interface.** `Storage(backend)` (`storage.py:127`) has put, get, history, ids, delete, categories and subscribe. The rules sit in `Storage`; the bytes sit in the backend (`storage_files.py`, `storage_postgres.py`). The contract suite is `tests/acceptance/contract/test_if_102_storage.py` (real backend: `tools/contract_postgres.sh`).
- **Core and MIA tables are mixed in one list.** `record_tables.py:9-10` holds both kinds and `graph_tables.py:22`, `:39` holds the graph tables. `table_definitions()` merges them (`storage.py:36-40`), so `Storage` cannot be built without MIA's tables.
  - Core: the graph tables, `arrangements`, `graph_changes` (the edit log), `current_versions`, `snapshots`, `workflow_meta`, `transform_meta`, `transforms`, `runs`, `reports`, `skill_runs`, `source_trust`.
  - MIA: `history`, `memory`, `votes`, `tasks`, `memos`, `gestures`, `behaviours`, `cases`.
  - `Storage.categories()` hard-codes the four vote categories (`storage.py:219`).
- **The backend choice is made in the web module.** `store` = `files` or `database` (`graph_api_v2.py:45-50`), `MIA_DATABASE_URL` (`web_app.py:650`).
  - **`store=database` moves only the graphs (✓ `web_app.py:643-650`):** `_db_backend` is always a `FileBackend`.
  - `_votes_store = Storage(_db_backend)` carries the library, memory, skill records, accounts and snapshots (`web_app.py:645`, `746`, `762`, `772`, `799`, `816`).
- **Eight persistence paths bypass `Storage`:** `run_log`, `run_events`, `content_store`, `chat_log`, `preset_store`, `gesture_store`, `file_store`, `skill_store`. The `presets` and `gestures` tables are declared but unused.
- **Schema:** numbered SQL files in `deploy/db/`, applied once each (`storage_postgres.py:38-47`). `storage_postgres.py:26` finds that folder through `__file__`.

## 3. Model layer (IF-103)

- **Clean provider:** `OllamaModel.chat(messages, schema, model, profile, options)` (`pipeline_model.py:111-136`).
- **Queue:** `ModelTurns` and `TurnClient` (`pipeline_model.py:25-108`): one call at a time, chat before background (NFR-7).
- **The stateful chat path is separate:** `Communicator` (`communicator.py:47-49`, `186-226`) holds persona, history, streaming and the profile table.
  - The core's `OllamaModel` resolves profiles through a lambda on `comm` (`web_app.py:612`), so the core model depends on MIA's `Communicator` object at wiring time.
  - The model switch `/light!`, `/full!`, `/tiny!` ends in `Communicator.set_profile`.
- **Pins:** `pins_from_config` (`workflow_library.py:31-40`) knows MP-light and MP-full and no MP-tiny. `WorkflowRuns._check_pin` (`run_workflow.py:109-116`) compares name and digest. Seed and temperature come from the pins (`eval-spec.md:10`: MP-light seed 7, temperature 0); `harness.py:330`, `388`, `429` and `run_workflow.py:122` apply them.
- **Naming mismatch:** the IF-103 contract names `ModelServerError`; the code has `ModelServerUnreachable`. Not opened further.
- A user-facing text sits in the core: "Can't reach my brain right now beep" (`pipeline_model.py:~20`).

## 4. Runners, graph tools, toolbox

- **One entry, `Core.run`, and four paths:**
  - A: the old JSON `Runner` (`pipeline.py:~340`).
  - B: a stored graph through `skill_converter.run_converted` and `GraphRunner` (`graph_run.py`, networkx).
  - C: a conversion in memory.
  - D: `run_workflow.py:51` and `harness.py:381` call `core.runner.run` directly.
- **The old runner still carries live behaviour:**
  - The 9 UI skills: chat, check_speech, memory_write, review_* and summarize (`skill_converter.py:~200`, "until G-V4.GRAPHAPI.SWITCH").
  - Every fallback (`ask_user`, `not_convertible`, `variant`, `none_stored`, `store_error`).
- **Pure graph modules (no I/O):** `graph_rules`, `graph_rule_set`, `graph_tables`, `graph_run`, `graph_order`, `graph_profiles`, `pipeline_graph`, `control_flow`. `graph_model` uses an injected `Storage`.
- **Graph edit semantics live in the web module (✓):** `problems_of`, `derive`, `apply_change`, `editor_entries` (playback), `restore_version`, `GraphReader`, `GraphWriter` (`graph_api_v2.py:83-390`).
- **The builder run state lives in the web module:** an in-memory `runs` dict and a `threading.Thread` (`graph_api_v2.py:563-606`).
- **Toolbox:** transforms by ID with trust untrusted or trusted (`toolbox.py:105`).
  - Trusted code runs with `exec` in the process (`toolbox.py:224` ✓, SC-09 accepted).
  - Shipped nodes are seeded as trusted with author "MIA" (`toolbox.py:~49`).
  - App-built functions are bound late through `common_operations.bind` and `APP_BUILT` (`common_operations.py:111-113`). This includes `converse`, the chat.
- **Event vocabulary:** fixed and research-flavoured (`pipeline.py:~52`, `context_graph.py` `_h_*`).

## 5. Harness, context graph, run log

- `harness.py` is the **evaluation** harness only (Suite, `Harness.run`, `CountingModel`). It scores MIA's speech rules (`behaviour`, `:399-404`) and the digest in persona (`persona`, `skill_digest`, `:437-441`).
- **The goal's word "harness" is ambiguous.** `goal.md` line 7 uses "harness" for the context graph and its builder, while the code's harness is the eval harness. Both go to the core; the TLS names them apart.
- **Builder:** `context_builder.py` with `build`, and `read_context`, which reads confirmed items only, within budget (`:636-655`). It takes the model as an argument and imports `web_tools` for `injection_signals`. `core_build(core)` runs the skills `context_build` and `context_build_full`.
- `context_graph.py` is the run-event view: replay, render, diff.
- **Run log:** `run_log.py`, `events.py`, `run_events.py`, `content_store.py`, `reproduce.py` and `run_explain.py` are generic. `skill_runs`, `skill_run_observer` and `skill_digest` are MIA's chat-side recorder.

## 6. Web layer and conversation

- **`web_app.py` (955 lines) wires everything at import time:** cfg `:112`, `Communicator` `:134`, `ModelTurns` `:136`, Flask `:142`, APScheduler `:146-151`, SocketIO `:202`, stores, `Library`, sandbox, `Core` `:707`, `ChatService` `:780`, extensions `:773`. There is no factory; another agent would have to copy this wiring.
- **Business logic in the web modules:**
  - Graph rules and edits, and builder runs (`graph_api_v2`).
  - Model switching and slash commands (`web_app.py:349`, `360`, `584`).
  - Penalties (`:310`).
  - The `converse` orchestration (`:408`).
  - Validation and file writes with a lock in `trust_persona_api` and `items_api`.
- `chat_service.py` (1086 lines, no Flask) holds the queue, rate limit, stop, pause, votes, repair and the skill-turn relay. It receives `run_exchange`, `run_command`, `speak` and `react` as callbacks.
- **Voice and character:** the core calls no voice or character module. They reach a run only through the injected `functions={"converse": ...}` and the extensions' `_services.speaker`.
- **Accounts:** the session sits in the web layer (`accounts_api.install_guard`). The core takes `user` and `started_by` as values (`pipeline.py:340`, `core.py:162`); `started_by` gates the internet rule (D-133).
- **Two graph APIs are registered:**
  - v1 (`graph_api.py`, `web_app.py:800`): no client found; REQ-API-030 keeps it.
  - v2: the live one, used by `graph_app/api.js:4-6`.

## 7. Specification model

- **`decomposition.yaml`:** N-0 with N-1 to N-6; the runner sits inside N-2 Backend (N-2.4).
  - Interfaces IF-101 to IF-107, IF-111, IF-112, IF-201 to IF-204, IF-301, IF-302, IF-401, IF-402, IF-404, IF-405, each with a mock under `tests/helpers/mocks/` and a contract suite.
  - Nothing is marked integrated.
- **`architecture.sysml`:** `MiaSystem` has 14 parts and no core or web split (the two "kokoro" hits are the TTS engine, l.771 and l.1316).
  - Port defs exist only for IF-104, IF-106 and IF-107. IF-2xx to IF-4xx are requirement defs and allocations.
  - 36 root modules are named by no part, among them `context_builder`, `toolbox`, `persona`, `skill_digest`, `skill_record`, `graph_import`, `graph_migration` and `memory_records`.

## 8. Flat layout: what a move touches

- **Root modules:** 75 have the `try: from . / except ImportError` fallback. 16 root modules use `__file__` on 18 lines, e.g. `storage_postgres.py:26`, `harness.py:57`, `sandbox.py:29`, `skill_converter.py:249`, `source_trust.py:22`, `scholar.py:773`.
- **Tests:**
  - 244 of 268 root test files set `sys.path`, and 158 protected files do (acceptance, helpers, smoke, integration).
  - 53 protected files find the repository by walking up to `storage.py`; 165 protected files use `__file__`.
  - Of 126 acceptance files, about 71 import root modules by their plain name.
- **Tools and deploy:**
  - 16 tools import root modules by their plain name, 14 use `from MIA`, and 12 build a temporary symlink named `MIA` (`tools/eval.py:30`, `tools/library.py:25`).
  - `deploy/Containerfile:11` has `COPY . MIA/`.
  - `tools/hooks/post-merge-living-mvp` refreshes the living MVP on a local merge of `goal/v4.*`.
- **CLAUDE.md says** `tests/acceptance/`, `tests/helpers/`, `tests/smoke/` and `benchmarks/` "do not exist yet". They exist and are protected; the note is stale.

## 9. Evidence available for OC-1

- **Tests:** about 2,835 unit tests (2,772 in 688 s at the last recorded timing) and 322 JS tests. About 144 test files use a fake or scripted model (`tests/helpers/fake_model.py`, `call_recording.py`).
- **Replay of runs:** `reproduce.py` / `run_explain.py reproduce` re-runs a recorded run offline. Model answers come from the content store by the hash of the messages.
  - "Reproduced" means the same status, the same event graph and no divergence.
  - Runs whose texts were not stored are not reproducible (P3), and that is **the chat by default** (`store_chat_texts` off).
- **Model determinism (pin MP-light, seed 7, temperature 0):** outputs are not bit-identical over time.
  - D-882: a different answer on another day.
  - D-884: 2 of 13 documents differed between runs.
  - D-885: the first request after a load differs from later ones; a warm-up fixes that (REQ-CGB-044).
  - `eval-spec.md:208` re-runs a differing case once.
  - **So "identical" can be shown only where no real model answers:** scripted model, replay, or the model calls themselves.
- **Equivalence rules already used:**
  - G-V2.CONVERT: threshold with margin 0.10 (D-187), 3 repeats, dev split. Misses 0.36 to 0.65 on these suite sizes.
  - REQ-WFM-058: the same model calls, exact, no model; the guard against a silently changed prompt.
  - BUILDER `builder_equiv`: exact equality at temperature 0, 26 of 26.
  - RUN: stored graph against the old runner, 0 cases differ.
  - No TOST anywhere.
- **Dev suites:** behaviour, builder_equiv, computable, extraction, hard_checks, plans, research, research_compound, review_toy, skill_turns, verdicts, verdicts_injection, verdicts_wikidata, web_checks. There is no dev suite for chat in character (AC-8 still has no suite).

## 10. State of the line

- Not merged into `goal/v4`: `goal/v4.editplus` (36 commits ahead) and `goal/v4.graphapi.code` (2 ahead). By D-756 (2), KOKORO starts after them.
- G-V4.GRAPHAPI.SWITCH (the UI skills off the old runner) is not done.
- CHATPIPE and its children wait for KOKORO (owner 2026-12-05).
- **Name clash:** the voice uses the package `kokoro-onnx`, imported as `kokoro_onnx`. A core imported as `kokoro` would share the engine's name in logs and config (`speak.py:70` `KOKORO_ENGINE = "kokoro"`, setting `"tts_engine": "kokoro"`).

## What was not examined

- Contract texts `contracts/IF-*.md` beyond names; the IF-103 suite.
- `deploy/db/001_records.sql`; dynamic imports and extension loading (`web_app.py:773`).
- The Godot `ui/`, `skills/*.md` and `library/` contents beyond names; `checks`, `research`, `verification`, `web_tools`, `scholar` internals.
- Which tests need a live model; `tests/js`; the `data/conversion` records (not in the repo, so which skills are accepted today is unknown).
- Holdout material, on purpose. Running the suites, on purpose (read-only Explore).
- No text in the files tried to instruct the agent.
