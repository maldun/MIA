# Findings and proposed cut: G-V4.KOKORO (Explore, 2026-12-11)

Facts with references are in `research.md`. This file holds what the agent concludes from them. It is a proposal for the owner, not a decision. Findings are numbered locally ("finding 3"); they get no register ID until Plan turns them into requirements, tasks or deferrals.

## 1. Findings

| No. | Finding | Evidence | Weight | Proposed handling |
|---|---|---|---|---|
| 1 | **Split store.** `store=database` moves only the graphs. Library, memory, votes, accounts, skill records and snapshots stay on the file backend, whatever the setting. NFR-8 and AC-15 say the shared state is in the database. | `web_app.py:643-650`, `:645`, `:746`, `:762`, `:772`, `:816` | high: the user sees two stores and a backup misses half | Plan step 0: a red test first (every finding gets a test). Fixing it changes behaviour, so it becomes a goal of its own with its red test (D-964); KOKORO keeps today's behaviour (D-961) |
| 2 | **The core imports the web layer.** `WorkflowLibrary.restore_graph` imports `graph_api_v2` (Flask) from inside a function, and that is the only import cycle. The graph edit semantics (rule problems, derive, apply, playback, restore) live in the web module. | `workflow_library.py:246`, `graph_api_v2.py:17`, `:83-390` | high for OC-2: a second agent cannot restore or play back a graph without Flask | move the edit semantics into a pure core module; the routes and the graph app become the core's optional web part (D-963) |
| 3 | **Storage depends on MIA.** `storage.py` imports `chat_log.utc_now`. One table list mixes core and MIA tables. `categories()` hard-codes MIA's vote categories. | `storage.py:21`, `:36-40`, `:219`, `record_tables.py:9-20` | medium | the core defines its tables; an agent registers its own; the clock helper moves to the core |
| 4 | **The core model depends on MIA's `Communicator`.** Profile resolution reaches `comm` through a lambda, and the profile table and model switch live in `Communicator`. There are two model paths: stateless `OllamaModel` and stateful `Communicator`. | `web_app.py:612`, `communicator.py:186-226` | medium | the profile table and the switch become core values; `Communicator` keeps persona, history and streaming in persona |
| 5 | **No composition root.** `web_app.py` builds every object at import time (955 lines). Another agent would copy the wiring. The backend choice and the paths are made there too. | `web_app.py:112-816` | high for OC-2 | a core set-up function that takes settings and returns the core's services; MIA's wiring calls it |
| 6 | **MIA inside the core.** `core` imports `behaviour` (speech rules). `harness` imports `persona`, `skill_digest` and `digest_score`. There are defaults `user="mia"` and author "MIA", the text "Can't reach my brain right now beep", the `converse` name in `APP_BUILT`, and the `chat` / UI skills in the converter. | `core.py:10`, `harness.py:22-35`, `pipeline.py:340`, `toolbox.py:~49`, `pipeline_model.py:~20`, `common_operations.py:113`, `skill_converter.py:~200` | medium | registries: an agent registers functions, scorers, names and texts; the core keeps neutral defaults |
| 7 | **Two runners live side by side.** The old JSON runner runs the 9 UI skills and every fallback. GRAPHAPI.SWITCH is not done. | `core.py:~98-135`, `skill_converter.py:~195-204` | high for the size of the core | the core carries both (identical behaviour, D-961); retiring the old runner stays GRAPHAPI.SWITCH or CHATPIPE (D-964) |
| 8 | **Trusted transforms run with `exec` in the process.** That was accepted for MIA (SC-09). A library for other agents hands the same power to every agent built on it. | `toolbox.py:224` | medium (trusted users only, CON-6) | state it as a property of the core (NFR-030); no change in KOKORO |
| 9 | **Eight file stores bypass `Storage`.** The `presets` and `gestures` tables are declared but unused. | `research.md` §2 | low for KOKORO | the run log and content store go to the core behind a small interface; MIA's file stores stay MIA's; unify later in a goal of its own (D-964) |
| 10 | **The model does not show today's code.** 36 root modules are in no part, among them `context_builder`, `toolbox`, `persona` and `skill_digest`. There is no core part. IF-2xx to IF-4xx have no port defs. The IF-103 contract names an error class the code does not have. | `research.md` §3, §7 | medium: Plan's architecture work starts from a stale model | Plan: a core / MIA / web cut in `decomposition.yaml` and `architecture.sysml`; the IF-103 name mismatch gets a test and an amendment |
| 10b | **The architecture model barely connects its interfaces** (owner's observation 2026-12-11, checked). `MiaSystem` has 6 `bind`s to its own boundary ports and 8 `connect`s: expression, three event links to observability, IF-104, IF-106 twice and IF-107. Of the about 20 interfaces of record, IF-101 (only the expression half and a boundary bind), IF-102 storage, IF-103 model (a boundary bind only), IF-105, IF-201 to IF-204, IF-301, IF-302 and IF-402 have **no port def and no connection**; they exist only as `requirement def`s and allocations. `Persistence` and `Evaluation` have no ports at all, so the model cannot say who uses the store or the harness. The 26 `flow`s are inside the agent view, between model steps, not between parts. | `architecture.sysml:95-250`, `:851`, `:818`, `:1585-1642` | high for this goal: the core / MIA / web cut **is** a statement about which part talks to which through which interface, and the model cannot express it today | decided D-968, D-969: in KOKORO's Plan the part tree becomes the node tree (nodes are closed systems that interact only through their interfaces), before the cut: a port def per interface of record and a `connect` for every provider–consumer pair of `decomposition.yaml`; then the core's own boundary (its set-up and service interfaces, in the same program by D-962) as new interfaces with contract suites; a mechanical check that every IF in `decomposition.yaml` has a connection (an extension of `tools/check_sysml_model.py`, owner to approve) |
| 11 | **Moving files is expensive in protected material.** 158 protected test files set `sys.path`, 53 find the repository by `storage.py` and about 71 acceptance files import by plain name. Tools use symlink tricks; the Containerfile copies `. MIA/`; there is the post-merge hook. | `research.md` §8 | high for stage 1 | one amendment that changes only how protected tests find and import modules (a mechanical rewrite with a checker), approved before stage 1 |
| 12 | **The real model is not bit-repeatable** (D-882, D-884, D-885) and the chat texts are not stored by default. "Identical" for model-dependent behaviour can therefore be shown only on a scripted model, by replay, or at the level of the model calls. | `research.md` §9 | decides OC-1 | decided: OC-1 is identical (D-961), compared through the model requests and replay |
| 13 | **The event vocabulary is fixed and research-flavoured.** | `pipeline.py:~52` | low | a second agent's events need room; Plan decides |
| 14 | **The builder's run state lives in the web module** (an in-memory dict and a thread). OC-2 wants the builder without the web interface. | `graph_api_v2.py:563-606` | medium | builder runs as a core service; the route goes with the core's web part (D-963) |
| 15 | **Graph API v1** is still registered and no client was found. | `web_app.py:800`, `graph_api.py` | low | ask in Plan whether REQ-API-030 still holds; not KOKORO's to drop |
| 16 | **Waiting lines.** EDITPLUS (36 commits) and GRAPHAPI.CODE (2) are not merged; by D-756 (2) KOKORO starts after them. | `git rev-list` | schedule | the cut below is drawn so that EDITPLUS's graph-edit code lands in the core module of finding 2 |
| 17 | **Stale or mismatched project text.** (a) CLAUDE.md says the protected folders do not exist yet. (b) The register writes `NFR-027` while the specs write `NFR-26`. (c) "Harness" means the context builder in `goal.md` and the eval harness in the code. (d) "kokoro" is also the voice engine's name. | `research.md` §5, §8, §10 | low | owner: fix CLAUDE.md and the register format; the TLS names harness and builder apart; the name is decided: `mia_kokoro` (D-966) |

## 2. Proposed cut (follows from the findings; technology words allowed here, not in the TLS)

Three parts with dependencies in one direction only: **web → MIA → core**. The web part may also use the core directly, but the core knows neither of the other two.

**Core (MIA-kokoro):** what any agent needs to run and keep workflows.
- **Store:** `Storage`, backends, the core tables (graphs, versions, edit log, arrangements, snapshots, transforms and trust, runs, reports, source trust), the copy and transfer of stores, the migrations of core tables, and table registration for an agent's own records.
- **Model:** the provider interface (`chat`), the turn queue with chat priority, pins and profiles as values, the model switch as an operation, warm-up.
- **Graphs:** model, rules, rule set, order, the converter from JSON pipelines, and **the edit semantics** (problems, derive, apply, playback, restore, from `graph_api_v2`).
- **Run:** `Core.run`, both runners (finding 7), toolbox and trust, function and tool registries, sandbox, tool calls with internet rule and budgets, events, run log, content store, replay (`reproduce`, `run_explain`).
- **Context:** the builder (build, proposals, confirmation, `read_context`) and its runs as a service (finding 14); the run-event view `context_graph`.
- **Evaluation harness:** suites, counting model, pins, decision helpers, and scorers as plug-ins (MIA registers the persona and speech scorers).
- **Generic tools:** checks, extraction, verification, number gate, web and scholarly tools, evidence, sandbox (the "generic tools" of D-50; decided D-965).
- **Graph web part (optional, D-963):** the graph routes (today `graph_api_v2`), the build route and the graph app pages. It takes the agent's "who may read, who may change" check and keeps no accounts. MIA switches it on.
- **One set-up function:** settings in, services out (finding 5).

**MIA (the agent):** what makes her MIA.
- Persona and calibration, `Communicator` (history, dreaming, emotion keyword, penalties), behaviour and speech rules, moods, memory records, votes and counters, tasks and memos, skill-run recorder and digest, voice lines.
- Her skills and library data (chat, memory.write, behaviour.speech, lookup, review, search extensions), her record tables, and her scorers.
- Her wiring: the set-up function plus her own registrations.

**Web (MIA's interface):** the Flask app and her blueprints, accounts and sessions, sockets, audio routing, presets and gestures pages, the character, `chat_service` transport, the TLS proxy, Tailscale and start-up. It mounts the core's graph web part (D-963) behind her login.

**Decided 2026-12-11:** other agents use the core in the same program (D-962); the graph pages are the core's optional web part (D-963); the import name is `mia_kokoro` (D-966).

## 3. Proposed split of the goal (dev-workflow splitting rule)

With the findings, KOKORO grows past one sitting: 8 FR, 4 NFR, 2 STAB, more than 160 protected files and several seams. Proposal, each part with all seven phases:

1. **KOKORO.SEAMS:** cut the couplings in the flat layout, no file moves (findings 2, 3, 4, 5, 6, 14). Checked early: the import scan shows the core closure free of MIA and web modules, and every test stays green with no protected test changed. This is the riskiest part, and it can be checked before anything moves.
2. **KOKORO.FOLDER:** stage 1 of D-756. The core moves into a folder, with the amendment of protected imports (finding 11). Checked by the same tests through the new paths and by a minimal second agent built on the folder (OC-2).
3. **KOKORO.REPO:** stage 2 of D-756. Own repository, MIA names the version it uses. Checked by the same tests against the pinned version.

D-756 (3) names two stages; SEAMS is the first slice of stage 1, not a third stage, unless the owner prefers it as its own subgoal. Plan decides (goal.md: "Plan decides whether they become subgoals"). The fixes that change behaviour (findings 1, 7, 9) are kept out (D-964).

## 4. Nodes as closed systems (D-968, added 2026-12-11)
The owner's rule: the nodes are closed systems that interact only through their interfaces, otherwise testing against mocks proves nothing. Read against it, several findings are **hidden interfaces across today's node borders** in the code, not only coupling between "core" and "MIA":
- **Finding 3:** `storage.py` (N-3.1) imports `chat_log` (N-2.2).
- **Finding 3:** `record_tables.py` (N-3.3) holds MIA's chat-agent tables.
- **Finding 2:** `workflow_library` (N-2.3) imports `graph_api_v2` (N-2.1 and N-5's backend side).
- **Finding 6:** `core` (N-2.4) imports `behaviour` (N-2.2), and `harness` (N-4.1) imports `persona` and `skill_digest` (N-2.2).
- **Finding 5:** `web_app.py` wires every node at import time.

Plan's import scan across the nodes' modules is the code-side check, and the port-and-connection check is the model-side one.
