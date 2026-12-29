# G-V4.CHATPIPE – Research (Explore, 2026-12-29)

Answers to `questions.md`, read-only, on `goal/v4` at `0f4c1207` unless named. `KOK/` = the package `mia_kokoro` from `/home/maldun/prog/Python/MIA-Kokoro` at the pin `7cf20eb` (`requirements.txt:24`, `specs/mia/core-version.md`); its HEAD `8c4ab0a` differs only in specs and tests. Gathered by three read-only research agents with neutral questions; summaries checked by the main session. Earlier facts of 2026-12-05 stay in `goal.md` ("Facts from the read-only look"); where they disagree, this file is newer.

## 0. The one fact that reshapes the goal
The runner, the graph path, the harness and the context-graph reader are **not in this repository**. `core.py`, `pipeline.py`, `pipeline_model.py`, `pipeline_graph.py`, `harness.py`, `graph_run.py`, `graph_service.py`, `context_graph.py`, `context_builder.py` are 15-line shims re-exporting `mia_kokoro.<name>` (e.g. `core.py:1-15`). Moving the chat to the graph path and removing the old runner (D-757) therefore change MIA-Kokoro and its pin, not only MIA. The line numbers in `goal.md` of 2026-12-05 (`pipeline.py:244`, `:344`, `pipeline_model.py:131`) point to code that has since moved to `KOK/`.

## A. Graph path and the old runner
**A1. Two ways a skill runs.**
- Old runner: `pipeline.Runner.run` (`KOK/pipeline.py:518`) on the graph the library expands from `library/pipelines/<id>/<n>.json` (`Core.graph`, `KOK/core.py:253`).
- Graph path: `converted_run.run_converted` (`KOK/converted_run.py:162`) → `GraphRunner.run` (`KOK/graph_run.py:234`), on a graph converted in memory (`KOK/pipeline_graph.py:315,376`) or a stored graph.
- `Core.run` (`KOK/core.py:303-344`) chooses: stored graph in the store (`_lookup`/`_stored_graph`, 359/378) → else a matching acceptance record in `data/conversion` (`_is_accepted`, 346) → else the old runner (344). Falls back to the old runner for a run with `ask` and an `ask_user` node, a pipeline that does not convert, or a `pipeline=` variant (`_not_run` 554, `_lookup` 370).
- Direct old-runner callers that bypass `Core.run`: `run_workflow.py:51` (IF-202 provider), `skill_converter.py:42`, `harness._run_skill` (`KOK/harness.py:493`; graph path only with `variant["converted"]`).
- Callers of `core.run`: `web_app.py:732` (chat), `:762` (memory_write), `research_chat.py:122`, `reproduce.py:154`, `extensions/review/entry.py:30`, context build (`web_app.py:826`); `tools/eval.py:182 --stored`.
- On the graph path today: the six suite skills (research, plan_question, verify_claim, verify_computable, extract_claims, extract_claims_rules; G-V4.GRAPHAPI.RUN OC-4). On the old runner: chat, check_speech, memory_write, review_*, summarize (SWITCH OC-1). `data/conversion` and the live store were not read.

**A2. What a pipeline or stored graph can express.**
- Pipeline node kinds: model, tool, code, script, map, branch, loop, ask_user (`KOK/pipeline_constants.py:13`).
- Branch is **two-way only** (`if` → `then`/`else`, `KOK/pipeline.py:937-947`, `KOK/control_flow.py:139-143`); conditions combine with all/any/not (`KOK/pipeline_refs.py:102`).
- Stored graph: process and data nodes (`KOK/graph_constants.py:16`), step types data, transform, master (`:263`, `KOK/graph_node_types.py`); branch/map/loop become one `control.<kind>` step (`KOK/pipeline_graph.py:237`); **`ask_user` has no place in a graph** (`KOK/pipeline_graph.py:121`); steps run strictly in sequence (`KOK/graph_run.py:258-267`).
- **No node kind calls another skill** (none found).
- **Model nodes do not stream** (`stream=False`, `KOK/pipeline_model.py:316`); `RunOptions` has no delta callback (`KOK/pipeline.py:268-287`). The chat streams only through the code function `converse` and its closures.
- Permissions: per library entry `safety {reads_web, runs_code}`, summed over the pipeline (`KOK/library_expand.py:180-182`) and checked against the skill's `max_safety` (`KOK/core.py:265-271`); tools against the skill's `tools` list (`KOK/pipeline_validate.py:60-62`); on the graph path every non-data step must be trusted (`KOK/graph_run.py:205-232`).
- Internet gate: `reaches_internet` (`KOK/pipeline_validate.py:44`); a message-started run is refused in `_admit` (`KOK/core.py:479-486`).

**A3. A chat message today.** Socket `chat_send` (`web_app.py:288`) → `ChatService.send` (`chat_service.py:302`, queued) → `_work`/`_do_chat` (`:906`/`:940`) → `_run_exchange` (`:1009`) = `web_app.run_chat_exchange` (`:730`) → `core.run("chat", started_by="message", functions={"converse": …})` (`:732`) → old runner on `library/pipelines/chat/1.json` (one node `code.converse@1`, body `converse`) → `web_app.converse` (`:408`) → `comm.exchange` (`communicator.py:481`) → `Communicator.chat` (`:255`, `stream=True` through `TurnClient`, `web_app.py:138`) → `chat_delta` per chunk, `react` per emotion → speech by `SpeechStreamer` (`web_app.py:417-461`), `audio_chunk` per sentence and `chat_done` (`chat_service.py:1048-1066`) → `behaviour.record_signals` (`web_app.py:736`).

**A4. What hangs on the old runner.**
- Modules: `KOK/core.py`, `KOK/harness.py`, `run_workflow.py`, `skill_converter.py`; `reproduce.py`, `research_chat.py` through the fallback.
- Interfaces: IF-202 (provider calls `core.runner.run`), IF-401, IF-402 (consumer "Pipeline runner"), IF-406 (`core.run`), IF-201 and IF-101 (chat via `core.run`).
- Tests: 75 files under `tests/` import the runner, `core.run` or library pipelines. Protected: 26 in `tests/acceptance` (e.g. `test_pipeline_graph.py`, `test_stored_graph_run.py`, `test_skill_conversion.py`, `test_harness_pin.py`, `contract/test_if_202_run_workflow.py`), 10 in `tests/helpers` (`kokoro_core.py`, `real_runs.py`, `contract.py`, …), `tests/integration` N-0, N-2, N-2.4 `scenario.py`, `tests/smoke` (`smoke_run.py`, `smoke_reviewctx.py`, `smoke_rules.py`).
- Removing it breaks: the chat (its code function and any `ask_user` skill), IF-202, the harness default path, the eval baselines recorded on the old runner, and the protected tests above. Removal needs amendments of protected material and of interfaces.

**A5. GRAPHAPI subgoals.** RULES: Explore–Commit done (merge `ae34260a`). RUN: Explore–Deploy done, Validate open (merges `1392e5ff`, `e3286ec4`). CODE: Plan open; two plan commits on `goal/v4.graphapi.code` (`ca4e5839`, `2c871790`) not merged. SWITCH: Proposed, no branch. Chat and runner removal: CHATPIPE (D-757).

## B. Persona
**B1. Today.**
- Source: `text` of `data/persona.json` (config `persona_file`, `constants.py:75`; `read_persona()` returns "" if missing, `persona.py:10-18`); edited through GET/POST `/api/persona` with a `persona_changed` event (`trust_persona_api.py:74-87`, `web_app.py:818-819`).
- Fallback: `calibration.txt` (config `calibration_file`), read once in `Communicator.__init__` (`communicator.py:121,165-172`).
- Prompt: `persona_block()` (`persona.py:23-28`) = persona or fallback + ADDRESS_RULE "master" (`persona.py:6-7`) + structured memory block (budget `memory_budget_tokens` 400, `constants.py:73`). `Communicator.persona_message()` re-reads the file each call and sends it as role `system` (`communicator.py:243-258`), never in the history (`:306`). The skill digest also gets it (`web_app.py:803`, `skill_digest.py:114,148-154`), and the eval registry (`mia_registrations.py:71-77`).
- Files: no `data/persona.json` in the worktree, the main checkout or `~/.local/state/mia-live` (the container volume was not opened); `calibration.txt` 265 bytes, untracked. So the live chat most likely runs on the 265-byte fallback (not confirmed inside the container).
- No context graph is read on the chat path.

**B2. The persona spike** (`origin/goal/v4.ctxquality:specs/mia/goals/G-V4.CTXQUALITY/spikes/persona/`, handover `…/handover-2026-12-28-persona.md`).
- Input: the owner's 11 points (handover:10); the agent wrote the sheet, cases and graph (handover:48).
- Graph `mia.md`: an always-present "Voice" paragraph (6-9); 24 nodes (10 shown, 8 motive, 6 fact) as `id [topics] text`; 6 policies and 3 Asimov laws, some `[always]` (38-47); 21 typed links "from -> to: why" (49-70). Whole sheet about 985 words.
- Versions: A = `calibration.txt`, B = whole sheet in the system prompt, C = voice + per-turn notes from the graph.
- Lookup for C (`run2.py:87-99`): topic-word match over all user turns + top-2 nodes by `nomic-embed-text` similarity to the last turn (`:51-53`) + one link step + matching or `[always]` policies and laws (`policy.secrets` added when a motive was found). Notes appended to the user message as "(Notes for MIA … do not mention them)". **No item cap, no token budget.** Largest prompts round 1: A 5848, B 4898, C 4434 tokens; round 2 max C/B: 12B 4816/5386, gpt-oss 3096/5243, e4b 4173/4681.
- Live readings (`run2.py:55-85`): code reads `/sys/class/hwmon` (k10temp Tctl, amdgpu fan1, asusec Motherboard); a "- live: …" line only when the lookup reached the matching node; CPU above 80 °C adds "throat is dry".
- Models: gemma4:12b-it-qat (num_ctx 8192, fixed seed per turn), gpt-oss:20b (think low), gemma4:e4b-it-qat, llama3.2 3B, qwen3 8B; gemma4:26b only to mark nodes in round 1.
- Cases: 31 in 8 groups (D6, I5, T4, P5, C3, R2, L3 with 12 turns, S3), 68 user turns.
- Judging: owner's blind reading (X/Y drawn per case), rule fixed before (`payoff-rule.md:10-20`): at least 60 % better-or-equal and a two-sided sign test.
- Results: 12B C vs 12B B 20/3/8, p = 0.0005 (`result-same-model.md:5-13`); e4b C vs 12B B 12/18/1, p = 0.36, not paid off by the rule (`result-payoff.md:6-14`). Only C gives real sensor values; B repeats a fixed line 43 of 68 turns on 12B; gpt-oss keeps "master" 46/68 (B) and 61/68 (C).
- Limits the spike names: one run per model and version, one reader, material written by the agent, live readings reveal side C (handover:45-49). Open there: C as a product feature (Explore, Plan, sensor permission, labelled eval cases), a code rule for "master", the GPU hang, the waiting personal-graph spike (handover:76-87).

**B3. Context-graph code.**
- Builder (`KOK/context_builder.py`): `build()` (`:762`) makes proposals only; `saved_version()` (`:1067`) stores version+1 with items `proposed`. Storage: `save_graph`, `read_graph(graph_id, version)`, `graph_versions` (`KOK/graph_model.py:160,307,339`); header holds categories, relations, budget (`KOK/context_builder_constants.py:183`). Confirming: the owner removes `data.proposed` in the editor (`graph_app/edit-model.js:300-330`).
- Reader: `read_context(store, {graph, version?, budget?}, question)` (`KOK/context_builder.py:1304-1329`): confirmed items only, ranked by **word overlap** (words of 3+ characters), fitted into min(descriptor, header) budget, tokens = characters/4 (`:1283-1301`); newest version if none given (`:1349`); returns `{event: {graph, version, items, tokens}, text, items}`. Wired as `code.read_context` (`KOK/core.py:182`, `library/nodes/code.read_context/1.json`); used only by review and research pipelines (e.g. `library/pipelines/review.full/3.json:20`).
- Gap against the spike: `read_context` has the budget and confirmation the spike lacked, but none of its lookup features (embedding match, link step, `[always]` items, all-turns topic match).

## C. Machine readings and permissions
**C1. Machine state.**
- No MIA code reads sensors (no hwmon, lm-sensors, psutil, amdgpu, thermal, fan, rocm-smi in `.py/.sh/.js/.yaml`). Nearest: `deploy/preflight_agent.py:91-95` reads `size_vram` from Ollama `/api/ps`; `cpu_threads.py` only limits threads.
- Outside the repo: the GPU logger `~/.local/state/mia-live/gpu-log/log.sh`, run as the normal user (no root), every 10 s reads `/sys/class/hwmon/*` amdgpu (temp1-3, fan1, power1), k10temp temp1 (CPU Tctl) and `/sys/class/drm/card1/device/gpu_busy_percent`. No unit file found (`systemctl --user cat` finds none; probably transient).
- The spike's reader (B2) also reads `/sys/class/hwmon` without root. So the readings need file read access to `/sys` only; inside the container that path must be visible (not checked).

**C2. Permissions today.**
- Skill front matter (`KOK/skill_store.py:100-115`): triggers, tools, budget, model, status_block, personal, prompts/lines/schemas; `max_safety` passed through.
- Internet gate: `reaches_internet` (`KOK/pipeline_validate.py:44-52`) = a tool from INTERNET_TOOLS (`KOK/pipeline_constants.py:60-66`) or `max_safety.reads_web`; enforced at `KOK/pipeline.py:543` and `KOK/core.py:481`; a missing `started_by` counts as "message" (fail closed); internet skills may not declare triggers (`KOK/pipeline_validate.py:200`). Chat runs with `started_by="message"` (`web_app.py:732`).
- Pipeline safety: `KOK/core.py:265-271` against `max_safety` (reads_web, runs_code). Library entries carry `safety` and status draft/tested/trusted/retired (`KOK/library_constants.py:18-20`), checks at `KOK/library.py:666-696`; script nodes must declare runs_code (`KOK/library_entries.py:204-213`).
- Trust: `KOK/tool_calls.py:32` maps tools to "code" or "web"; toolbox transforms trusted or not (`KOK/toolbox.py:38`, switch `KOK/core.py:148`, REQ-KOK-045). Sandbox: bubblewrap, no network, seccomp, limits; off if unavailable (`KOK/sandbox.py`).
- **There is no permission kind for reading machine state**: the safety flags know only web and code.
- Chat: `skills/chat.md` `tools: []`, `personal: true`, no `max_safety`; node `code.converse@1` reads_web=false, runs_code=false, trusted.

**C3. Trust boundaries and threats.** `specs/mia/threat-model.md:7-18`: TB-user, web, paper, history, code, exchange, result, edit, context (+ CTXQUALITY: reader, source, review-output, graph, corpus, gold); `architecture.sysml:1214-1361` (@TrustBoundary), @Untrusted items `:1123-1153`. Chat entries: THR-004 (TB-user), THR-006 poisoned history and memory (TB-history), THR-010 flooding (TB-user), THR-012 skill result into history (TB-result). Tools and files: THR-001/002/003/008 (web), 005 (code), 007 (paper), 011 (exchange), 014/015/016 (context), 022 (CTXQUALITY). THR-013 and THR-017 proposed, never written. **Nothing covers sensors, machine state or a persona graph as model input** (the persona graph is edited by users: TB-edit or TB-context would be the nearest).

## D. Chat behaviour today
**D1. One turn.**
- Prompt (`communicator.py:255-273`): persona system message rebuilt each call with the memory block, then the full `_history`, then up to 3 skill-run histories (`chat_service.py:108,835-855`), then the new message. History saved to `memories.json` after each turn (`:312`).
- Counted in **messages, not tokens**: over `max_conversations*2+1` messages (`:517`) `emulate_dreaming` summarises and resets (default 30, config 50, `setup_cfg.example.json:45`). Token limits only num_ctx 8192 (`setup_cfg.example.json:10`) and memory 400 (`memory_records.py:24`). The 2026-12-05 estimate (up to about 11.9k tokens for 101 messages) still applies.
- Emotion: first line must be a keyword from `emotion_map.json` (`check_emotion` `:369`); a missing one gives "disagree" and the misdeed "emotion_forgotten" (`:377-385`). `penalize` (`:400`) picks from `penalties.json`; `web_app.penalize` (`:310-320`) sends it as a new message through `converse`, a second exchange outside the pipeline (called at `web_app.py:456`); the comment at `:735` says "nobody is scolded" but the call remains.
- Voice: `SpeechStreamer` speaks while streaming (`web_app.py:417`); the first emotion plays an expression with a voice line (`:420-428`).
- Memory write only with `structured_memory` on (`web_app.py:768-769`), after a finished turn (`chat_service.py:1083`). Limits: queue 5, 2 per account, 10 messages per minute (`web_app.py:796-798`).

**D2. Changes since 2026-12-05** (18 commits, mostly the core extraction): `communicator.py` model profiles into `ModelProfiles` (`df0ff32d`); `chat_service.py` `ModelServerUnreachableError.default_text` (`2fcc6b19`, `:1022`); `web_app.py` Core built by `make_services`, AccessCheck handed in, graph web part into the core (`909fe24c`, `62266aaa`, `0db95306`, `31e461c7`, `714dc5a4`, `df22a464`, `c48f1fc2`); several skills now come from the core (`6cd9475a`). Unchanged: `speak.py`, `skills/chat.md`, the chat pipeline, `penalties.json`, `behaviour.py`, `memory_records.py`. Finding F-2 (`speak.py:437`) is therefore still open.

**D3. Chat tests.**
- Not protected: 23 Python files (`tests/test_chat*`, `test_converse_behaviours`, `test_behaviour`), about 248 tests, 19 cite REQ-CHA-001…067, IF-101, IF-201; 8 JS files, about 70 tests.
- Protected, chat-specific: `tests/acceptance/test_chat_skill_turns.py` (26, REQ-CHA-040…074, IF-201), `test_end_message.py` (5), `contract/test_if_101_chat_api.py` (41, IF-101), `contract/test_if_201_chat_turn.py` (16, IF-201); mocks `tests/helpers/mocks/if_101_chat_api.py`, `if_201_chat_turn.py`. 26 protected files in all cite REQ-CHA, IF-101 or IF-201 (with integration N-0, N-1, N-2, G-V3). 63 REQ-CHA IDs in tests, 39 in protected files.
- The goal's earlier figure "83 protected tests" matches the four chat-specific files above (26 + 41 + 16 = 83 without `test_end_message.py`).

## E. What the findings mean for the goal (for the interview, not decisions)
1. **MIA can bring her own functions to the core (checked after the owner's question, 2026-12-29).** The core takes an agent's functions from outside through the agent registry (IF-407, `KOK/agent_registry.py:1-60`; MIA's parts from `mia_registrations.py`), through `CoreOptions.functions` and `tools` (`KOK/core.py:89-110`, merged into the runner at `:174-185`) and per run (`functions=` of `core.run`, e.g. `converse`). A graph run binds these app-built functions too (`KOK/converted_run.py:82,270-278`; `Core.own_functions`, `KOK/core.py:208-220`). Library node entries and skill files can live in MIA (`library/nodes/code.converse/1.json`, `skills/chat.md`). So the chat graph, its nodes and its functions (router, sub-skill answer with streaming, persona lookup, sensor read, emotion, voice, memory) can be MIA's, stored as a graph and run by the core without a change of the core. Section 0 is too strong for these items; it holds for the old runner's removal.
2. **What still touches the core:** (a) code steps of a graph run only when trusted (`KOK/graph_run.py:205-232`); corrected 2026-12-29 after the CODE re-check (`goal/v4.graphapi.code`, `specs/mia/goals/G-V4.GRAPHAPI.CODE/handover-2026-12-29-recheck.md` section 4): trust is that of the step's library node, and every non-retired library node is seeded as trusted (`KOK/toolbox.py:579-615`), so a graph of MIA library function nodes and model nodes runs today without anything from G-V4.GRAPHAPI.CODE; the chat graph does not depend on CODE technically; (b) the branch is two-way, so a choice among 2 to 4 sub-skills is a chain of branches or a router function whose result picks the path; a real n-way choice would be a core feature; (c) the safety flags know only web and code: a read of machine state is expressed in MIA (the node's library entry and the skill's tools list) unless a core permission kind is wanted; (d) `ask_user` has no graph form; (e) the old runner and its interfaces (IF-202, IF-401, IF-402, IF-406) are the core's: removing it is a core change with a pin move (D-1037).
3. **Per-turn side effects** that today live in `converse` (emotion, voice, penalties, memory write, history) become steps or stay in one MIA function; Plan decides.
4. **Runner removal is large:** 4 interfaces, the harness default path, baselines recorded on the old runner, about 40 protected files. It needs amendments of protected material and probably its own slice or subgoal.
5. **Persona graph:** the spike's lookup is not what `read_context` does; the product needs a budget (the spike had none), confirmation by users (FR-5: users change it as data, with author), and a decision on embeddings (a second model on the shared server).
6. **Sensors:** easy to read without root; new is the permission kind, the trust boundary (readings are data, not instructions, but are trusted numbers) and container visibility of `/sys`.
7. **Token budget:** still messages, not tokens; the persona graph and context notes make the budget more pressing.

## Not looked at
- The 75 non-protected test files one by one; `graph_service`/`graph_model` in depth; `library.expand` internals; `task_registry.py`; `extensions/lookup`, `extensions/search`; IF-104/IF-106 graph routes; RUN/RULES requirements and verification reports.
- The live persona and store in the container volume; `data/conversion`; answers and blind sheets under `~/.local/state/mia-live/ctxquality`.
- Spike scripts `run.py`, `run1_oss.py`, `same12b/`, the personal-graph spike; other ctxquality handovers; MIA-Kokoro requirements and tests.
- No holdout suite was opened.
