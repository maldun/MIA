# Goal G-V4.CHATPIPE – The chat answers through the pipeline runner and skill files (DRAFT)

Proposed 2026-12-05 by the owner (maldun) after a read-only Explore look by the agent. Draft: no requirements, IDs or tests exist yet. Decision numbers (D-) and amendment numbers (A-) come from the owner's blocks and are not set here (`D-TBD`, `A-TBD`).

- Kind: subgoal
- Parent: G-V4
- Statement: A chat message is answered by a chat pipeline: a router picks one sub-skill from the input, the sub-skill streams the answer in the chat window, and later changes to the chat are made by editing skill files.
- Exit criterion: OC-1 to OC-4 below (to confirm in Plan)
- Supervision: supervised
- Accepted by: [X] Stefan Reiterer (owner)
- Line of work: goal/v4.chatpipe (to be cut from `goal/v4` after G-V4.BUILDER is merged)
- Subgoals: G-V4.CHATPIPE.EMOTION, then G-V4.CHATPIPE.RECORD, then G-V4.CHATPIPE.LEARN (owner 2026-12-05: "four goals in this order"; this goal is the first of the four, slice 1)
- Depends on: G-V4.BUILDER merged into `goal/v4` (`read_context`, owner decision 2026-12-05, D-TBD)
- Order (owner 2026-12-28, D-757): after G-V4.BUILDER is closed, G-V4.GRAPHAPI.CODE and G-V4.GRAPHAPI.SWITCH (which leaves the chat to this goal); this goal moves the chat to the graph path and removes the old runner as its last task. Its Explore may start earlier (no code). Earlier order: **after G-V4.KOKORO, both stages** (owner 2026-12-05, later the same day; D-TBD; this replaces the earlier "after BUILDER, before KOKORO"): the router and call-node design is built once, against the final layout of MIA-kokoro
- Status: Proposed

## Owner's decisions of 2026-12-05 (from the Explore questionnaire; record numbers D-TBD)
1. First slice = rule router + sub-skill files; `Communicator` keeps persona (persona changed 2026-12-29, D-758: a context graph with lookup, see the decisions of 2026-12-28 below), history, dreaming, emotion mapping and voice callbacks. A decision pipeline for emotions inside `Communicator` may be considered later (candidate slice 2, not in slice 1). The owner added: MIA keeps giving "emotion forgotten"; the pipeline could catch it so that the punishment and the apology are retired. That is slice 2's purpose (see scope and open decision 5).
2. Router: rule router first. A model router is a later option, after a routing suite is labelled by the owner.
3. Internet skills: a per-session setting allows or forbids them (default **off**, see "Open: internet setting"). This changes REQ-RUN-001 and needs an amendment; nothing is built on it before the owner approves it.
4. Order: after BUILDER merge (done) and **after KOKORO, both stages** (owner 2026-12-05, replacing the earlier "before KOKORO"). The tolerant reading of the emotion word is not done as a quick fix; it waits for EMOTION.
5. The three larger directions the owner added are their own goals, in this order after slice 1: EMOTION (silent repair, new emotions that grow, auto-add after repeats with undo), RECORD (recorded sessions with the existing thumbs as feedback), LEARN (weights on the edges of the chat graph, debating nodes; starts with a spike). Their records are `../G-V4.CHATPIPE.EMOTION/goal.md`, `../G-V4.CHATPIPE.RECORD/goal.md`, `../G-V4.CHATPIPE.LEARN/goal.md`.
6. TTS (speech) stays as it is.
7. Consequence for slice 1: the chat must become a stored graph with real edges (router to sub-skills), because LEARN stores its weights on those edges; today the chat is one code node and not a converted skill.

## Owner's decisions of 2026-12-28 (D-757)
1. Order and split as in the Order line: the chat leaves G-V4.GRAPHAPI.SWITCH and moves to the graph path here; removing the old runner is this goal's last task.
2. Live sensor readings (CPU temperature, fan, motherboard, read by code) are in scope; they need a read permission for a chat step, planned explicitly (Explore and Plan).
3. The personal knowledge graph stays out, a goal of its own later.
4. **Decided 2026-12-29 (D-758):** the persona becomes a context graph with lookup in this goal (spike `goal/v4.ctxquality`, `specs/mia/goals/G-V4.CTXQUALITY/spikes/persona/`, results `result-same-model.md` and `result-payoff.md`), replacing `calibration.txt`. This changes decision 1 of 2026-12-05 (`Communicator` no longer keeps the persona text) and G-V4's "persona out" (FR-5 now partly in G-V4). Explore decides whether it goes into slice 1 or its own slice right after the router; the 31 spike cases are the start of a persona suite, labelled by the owner, holdout split before any prompt.

## Owner's decisions of 2026-12-29 (D-760, D-761; second Explore)
1. Cut in three parts, each a subgoal with its own record in Plan, after G-V4.GRAPHAPI.CODE: the chat graph (slice 1), the persona graph with live readings, the old runner removed (D-760 (1)).
2. The chat is a graph stored on its own; its steps and functions are MIA's (IF-407); the core changes only to remove the old runner (D-760 (2)). The choice among kinds of answer: a MIA function and two-way branches (D-760 (3)). The sensor read permission is declared in MIA with a new trust boundary TB-machine (D-760 (4)).
3. Persona after slice 1, as steps of the chat graph (D-761 (1)); spike cases to the dev split only, a fresh holdout by the owner (D-761 (2)); lookup with embeddings as in the spike (D-761 (3)); living prototype at level MVP, run 01 after the TLS is approved (D-761 (4)).
4. Order kept (owner 2026-12-29, after the CODE re-check showed the chat graph could run without CODE): the prototype run 01 waits until BUILDER, CODE and SWITCH are done, so the chat is built cleanly on the graph path once (BUILDER: context graphs and reader; CODE: real trust of steps instead of the seeded trust of every library node; SWITCH: `memory_write` and `check_speech`, which every chat turn uses, on the graph path). Confirms D-757; no new decision number.
5. Top-level spec of this goal: `top-level-spec.md` (FR-143 to FR-151, NFR-043 to NFR-047, STAB-011 to STAB-013); research: `research.md`, which corrects the code references of 2026-12-05 below (the runner and the context reader now live in the core, MIA-Kokoro).

## Planned slice: a second model backend (owner, chat 2026-12-29; not yet logged as D-numbers)
The owner chose a seam with two backends (Ollama and llama.cpp) behind the model-server contract, mostly in MIA-Kokoro, and wants it here because better models can raise the chat's quality and the recorded chat is a place for comparisons and benchmarks. Explore note with the measurements, the options and the owner's answers: `model-server-seam/note.md` (scripts and log beside it).
- **When:** it waits like the rest of this goal (BUILDER, CODE, SWITCH first, owner 2026-12-29). Only Explore may run earlier; no code, no image or contract change before the goal starts.
- **Content:** IF-103 v1 and the core's model-access contract (IF-409) get a backend field and a backend-neutral presence check; pins get `backend` and `digest` (GGUF file hash for llama.cpp); MP-full on llama.cpp with the expert layers of the model kept on the CPU (`--n-cpu-moe`); first version without swap (one `llama-server` for MP-full, the other pins on Ollama).
- **Benchmarks:** same chat turns on both backends and on MP-light as control, judged on the recorded sessions (RECORD) or a suite the owner labels; the speed table in the note says nothing about quality.
- **Open:** IDs and blocks (none yet; the owner gives them when the goal starts), pin identity, fixed context per server, swap, and a possible split into a subgoal if another goal needs MP-full sooner (questions 2 to 4 of the note are proposals awaiting the owner).

## Outcome criteria (technology independent, to confirm in Plan)
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given a chat message, when MIA answers, then the answer comes in the chat window as it is written, in her voice and with her reactions, and no status card shows for a normal chat turn | FR-145 (owner 2026-12-05) |
| OC-2 | Given messages of the kinds the owner really sends (greeting, explanation, expression or voice request, question about a run, memory), when MIA answers, then the kind of answer fits the message, and an answer to a question she asked is never taken for a new topic | FR-144 (owner chat log, 62 plain messages) |
| OC-3 | Given a skill file of the chat, when the owner edits it, then the next answer follows the edit without a change of program code | FR-143 (owner 2026-12-05) |
| OC-4 | Given the owner's confirmed context graph, when a chat answer needs it, then only confirmed items within a stated token share are given to the model, the history never pushes the answer out of the model's window, and the chat records which graph and version it read | FR-146, FR-147, FR-41 (via BUILDER), measured overflow risk |

## Scope
| Item | In/Out | Reason |
|---|---|---|
| Chat pipeline with rule router and 2 to 4 sub-skill files | in | the owner's wish |
| Streaming through the existing `converse` code node (parametrised by the chosen sub-skill) | in | keeps the runner unchanged in slice 1; reconsider streaming model nodes in Plan now that KOKORO comes first |
| Token budget for history, memory, context block, sub-skill prompt | in | history is counted in messages today (`communicator.py:479`) and can pass `num_ctx` 8192 |
| Read of the owner's context graph (`read_context`) | in | after BUILDER merge |
| Router eval suite and answer-quality cases | in | labelled by the owner; agents never label |
| Moving persona, history, dreaming, emotion, voice out of `Communicator` | out | stateful, protected by IF-101, IF-201 and `test_chat_skill_turns` |
| Emotion catch in the pipeline: a step that finds a missing or unknown emotion keyword and repairs it silently, so that the "emotion forgotten" punishment and apology (`penalties.json`, `Communicator.penalize`, `web_app.penalize`) can be retired | out of slice 1, named slice 2 (owner 2026-12-05: "in the future"); the baseline already wants it (BF-2, baseline-requirements.md §173) | the penalty is not retired before the catch is measured on the owner's cases |
| Model router | out (later option) | one more blocking call against the 10 s first-text target (REQ-RUN-007) |
| Streaming model nodes | out for now, open for Plan | new runner capability; the earlier reason (collision with KOKORO) is gone because KOKORO comes first |
| Internet skills chosen from a chat message | out until the amendment is approved | REQ-RUN-001, D-133 |

## First requirement groups (IDs are reserved in Plan through `id_registry.py`)
1. Router: rule choice, answers to a pending question bypass the router, only skills marked internet-free are offered.
2. Sub-skill files: small talk, explain, expression or voice, status of a run, memory; each is a skill file the owner can edit.
3. Token budget: history in tokens, memory 400, context block, sub-skill prompt, answer reserve; the split is fixed in Plan.
4. Context read: confirmed items only, within budget, run record names graph and version.
5. No regression: IF-101, IF-201, `test_chat_skill_turns` (83 protected tests) stay green; `converse` keeps its signature.
6. Internet setting (only after the amendment): default off, per session, set by the owner only.

## Facts from the read-only look (details in the Explore notes of the reply of 2026-12-05)
- Plain chat already runs `core.run("chat")` (`web_app.py:717-724`); `library/pipelines/chat/1.json` has one code node `code.converse@1`. Slash commands are already routed by rule in `chat_service.py` (entry `None` = plain chat).
- No router node and no sub-skill call node; `branch` is two-way (`pipeline.py:244-247`). Model nodes do not stream (`pipeline_model.py:131`).
- Gate gap: `reaches_internet(skill)` is checked on the top-level skill only (`pipeline.py:344-345`); a sub-skill call node must repeat the check with `started_by` inherited.
- Owner's live data (sizes only): no persona file (fallback `calibration.txt`, 265 characters), history 50 messages, 23.5k characters, about 5.9k tokens (chars/4), `max_conversations` 50 = up to 101 messages, about 11.9k tokens at today's average: over `num_ctx` 8192. No context graph exists in the live store.
- "Emotion forgotten" today: when the answer has no emotion keyword, `Communicator.empty_emotion` (`communicator.py:339-346`) sets the emotion to `disagree`, so the character shows disagreement for a formatting slip; then `penalize` (`communicator.py:362-377`) picks a scolding from `penalties.json` and `web_app.penalize` (`web_app.py:309-319`) feeds it back as a new message through `process_message`, which is a whole extra model exchange ending in an apology. The baseline (`baseline-requirements.md` §173, BF-2, CT-3) already calls this a disagreement between requirements and code and wants silent repair. **Count (2026-12-05, read-only, owner's data folder, logs end 2026-11-20):** 14 of the 74 plain assistant answers in `data/chat_log.jsonl` (19 %) show the visible text `disagree!` plus the placeholder `emotion_forgotten`; by day 1, 1, 1, 1, 7 (of 15 on 2026-11-08), 2, 1. `mia.log` has 142 "Emotion forgotten" lines, but they are 10 identical 13-line bursts plus 2 partial ones, none in a minute with a chat row: test-suite runs, not real cases. No scolding or apology text is in the chat log or the run logs (0 hits); the penalty message does not reach the page, so the page shows only the placeholder. `check_emotion` (`communicator.py:331-334`) accepts only a first line that is exactly a keyword of the emotion map, so a near miss such as a keyword with `!` counts as forgotten (inference from this code and the visible text, not tested). Another 24 answers have no emotion stored (17 of them on 2026-10-28, the yes/no day); I cannot tell forgotten from not stored.
- Owner's chat log (10 days, 94 user messages): 32 slash commands (review 16, lookup 8, search 6, research 2); 62 plain messages: greeting 15, explain 15, yes/no 21 (8 answer a pending question), expression 5, command-like without slash 5, memory 1; median plain message 12 characters.

## Open decisions
| # | Question | Recommended |
|---|---|---|
| 1 | Internet setting: amendment of REQ-RUN-001 (draft in `specs/mia/amendments/draft-chatpipe-internet-setting/`). **Owner 2026-12-05: decide later in Plan.** If it is approved then, the switch lasts one session and is off at the next start. Until then slice 1 has no internet skills from chat and the draft is not installed | default off, per session, set by the owner only |
| 2 | Which context graph does the chat read, and does small-talk memory stay with the structured memory (REQ-CHA-011)? | the owner's documents graph; memory unchanged |
| 3 | Token split for 8192 | answer 1000, persona 300 to 600, memory 400, context up to 600, sub-skill prompt up to 300, history the rest |
| 4 | Sub-skill list for slice 1 | small talk, explain; add expression, run status and memory after the first labelled routing suite |
| 5 | Slice 2, "emotion forgotten": how the pipeline catches a missing or unknown emotion keyword, and when the punishment is retired | rule-based silent repair first (no extra model call): classify the text or fall back to `neutral`, record the miss as a signal (REQ-CHA-014 style), keep it out of the history; retire the penalty only after the owner has labelled cases and the miss rate with the repair is measured. Alternative: one silent retry call (costs a second answer). Not recommended: keeping the scolding as "optional character behaviour" as the default |
| 5a | Retiring the punishment changes tests and requirements: `tests/test_chat_backend.py`, `test_converse_behaviours.py`, `test_behaviour.py` mention penalties (5 places, not protected); CT-3 and BF-2 of `baseline-requirements.md` already say penalties never show as user messages and never stay in the history; I did not check the wording of IF-101 and IF-201 for it | amendment only if a protected test names the penalty; otherwise ordinary tasks |
| 6 | Labels: about 40 to 60 routing cases and the answer-quality cases | the owner labels; drafts go to `specs/mia/eval-drafts/` |

## Findings for Plan (noted for this goal, not yet a requirement or test)
| # | Finding | Evidence |
|---|---|---|
| F-1 | A chat turn waits without a limit when the model server hangs: the owner saw MIA hang for about 4 minutes with no answer and no error. Plan should state a timeout for model calls of the chat and what the owner sees when it fires (and a failing test first, per the project rules). The hang itself was a GPU driver reset, not MIA code | 2026-12-12 (from `journalctl`): chat request at 17:23:33; `llama-server` task 42 never finished; amdgpu ring timeout at 17:27:16, MES hang, two GPU resets (MODE1) 17:27:18 to 17:27:28, `llama-server` aborted (core dump); after Ollama reloaded the model at 17:27:30, the next calls worked |
| F-2 | `speak.py:437` still sets `os.environ["HSA_OVERRIDE_GFX_VERSION"] = "11.0.0"` hard-coded in its `--debug` start; remove it (the override is now opt-in only, see branch `fix/rocm-gfx-override`) | 2026-12-12: the 11.0.0 override ran gfx1100 code on the gfx1101 card and was the likely cause of the GPU hangs of 2026-12-05 and 2026-12-12; the debug start runs Kokoro on the CPU, so this line is dead weight, not a live risk |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done (draft), in review | read-only look 2026-12-05; second Explore 2026-12-29 after D-757 and D-758: `questions.md`, `research.md`, `top-level-spec.md`, `architecture.sysml`, prototype run 01 prepared (D-760, D-761); the owner approves the TLS as the Explore gate |
| Plan | open | after BUILDER merge: requirements, router eval suite, budget check, amendment decision |
| Implement | open | – |
| Verify | open | – |
| Commit | open | – |
| Deploy | open | empty expected: subgoal without release |
| Validate | open | moves to G-V5 if the owner keeps that rule |
