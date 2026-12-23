# Reuse map: G-V4.KOKORO

Sign with: M-x requirement-sign

<!-- Plan's review of what of the prototype is kept (dev-workflow/references/prototyping.md section 7). Rows are file groups (127 root files in the table, each in exactly one row, checked by a script), because KOKORO moves code and does not write it: the decision per group is what the quality slices of FOLDER and the seams of SEAMS do with it. Task IDs: the subgoals SEAMS, FOLDER (one slice per moved part) and REPO exist as records after Plan; their tasks get T-nn in plan.md. -->

Mode: review as usual (take-over mode of 2026-12-11)
Reviewed by: Mal'Dun Finsterschreck
Date: 2026-12-13
Prototype branch: `prototype/g-v4.kokoro` at `47fc9b3b` · Foundation: to be rebased onto `goal/v4.kokoro` when the plan gate is signed (14 of the 15 changed root modules apply cleanly on this branch; `graph_api_v2.py` changed on both sides and is merged by hand)
Share kept: of the 46 modules in the core closure (13046 lines) 38 are kept as they are or with tests (10798 lines, about 83 %), 8 adapted to the boundary (2248 lines); none rewritten, none dropped. The 81 files outside the closure stay with MIA or K-web. · Split re-evaluated: kept as the preview and the HLS cut it (K-core with K-graphweb, K-mia, K-web, K-hello); the open Q-7 rows are decided (core code, MIA skills, 2026-12-13)

| Module / file group | Requirement IDs | Decision | Task | Reason and evidence | Stand-in for |
|---|---|---|---|---|---|
| Seams the prototype made (graph edit semantics, builder runs) (`graph_edit`, `graph_service`) | FR-116, HR-006 | keep | T-03 | seam 1 of the prototype, sound; runs the same change both ways (same_change_both_ways.py); the re-exports in graph_api_v2 go (D-975). IF-203 v5 | IF-203 v5 mock |
| Tables and storage layer (`storage`, `core_tables`) | FR-114, FR-121, HR-004 | adapt | T-01 | tables come in the agent's AgentParts with the agent's name as name space, no global registry, no default by name (D-971, D-973); clock owned by the layer. IF-102 v10; 45 PostgreSQL tests pass on the prototype | IF-102 v10, IF-407 mocks |
| Agent parts, registry and MIA's registrations (`agent_registry`, `mia_registrations`) | FR-114, HR-001 | adapt | T-02 | one AgentParts per instance, no globals, no listeners on `common_operations.FUNCTIONS`, no default by name (D-973); MIA's registrations move into K-mia | IF-407 mock |
| Set-up function (`kokoro_setup`) | FR-115, HR-002 | adapt | T-02 | hands the AgentParts to each instance and changes no other module's state (D-973); web_app.py (955 lines wired at import time) calls it in a task of its own | IF-406 mock |
| Model profiles as a value, model access (`pipeline_model`) | FR-115, HR-005 | keep | T-04 | seam 3, sound; Communicator switches to it so there is one source (D-975); ModelAccess port IF-409 | IF-409 mock |
| Core run and the harness (`core`, `harness`, `common_operations`) | FR-112, FR-113, HR-003 | adapt | T-04 | `core.py` drops its import of `behaviour`; the harness drops `persona`, `skill_digest`, `digest_score` (MIA's targets `text_rules` and `digest` go through AgentParts); common_operations keeps the core's functions only (finding 6) | IF-407, IF-409 mocks |
| Workflow library (`workflow_library`) | FR-116 | adapt | T-03 | drops its import of `graph_api_v2` for the restore (finding 2); IF-203 v5 | IF-203 v5 mock |
| Graph machinery (model, rules, run, order, profiles, tables, rule set, toolbox, events) (`graph_model`, `graph_rules`, `graph_rule_set`, `graph_order`, `graph_profiles`, `graph_run`, `graph_tables`, `toolbox`, `events`, `control_flow`, `schema_check`, and the core's part of `constants`: split 2026-12-20, MIA's names stay in the root `constants.py`) | FR-116, HR-006 | keep+tests | T-11 | meets its requirement, unit tests exist for all but `constants` and `schema_check`; moved structure-only (D-964) with quality slice (NFR-034) | – |
| Pipelines and skills conversion (`pipeline`, `pipeline_graph`, `skill_store`, `snapshot_store`, `library`, `run_log`; `skill_converter` stays with MIA, owner 2026-12-21) | FR-112, FR-113 | keep+tests | T-12 | unit tests exist except `skill_converter`, `skill_store`, `run_log`; no defects known; the skill files themselves follow `skills-library-owners.md` | – |
| Context graphs (`context_builder`, `context_graph`) | FR-112, HR-007 | keep | T-13 | builder runs and read_context are seam 1; IF-408 mock | IF-408 mock |
| Storage backends (`storage_files`, `storage_postgres`) | FR-121, HR-004 | keep | T-14 | unit tests and the IF-102 suite on PostgreSQL; unchanged by the seams | IF-411 suite |
| Generic tools: claims, verification, evidence, metrics, number gate, checks (`checks`, `extraction`, `verification`, `evidence`, `metrics`, `number_gate`) | FR-112, FR-113 | keep | T-15 | generic (D-965); unit tests exist; MIA words in them are findings, not changes (D-961, D-964) | – |
| Plan and research code (Q-7: core code, MIA skills) (`plans`, `research`, `research_score`, `web_tools`, `sandbox`, `eval_platform`) | FR-112 | keep+tests | T-16 | owner 2026-12-13: the code stays in the core as generic functions; the skill files and library entries stay with MIA; `research_score` has no unit test | – |
| Graph web part (routes of the graph pages) (`graph_api_v2`, `graph_api`) | FR-120, HR-008 | adapt | T-17 | becomes K-web on IF-104: the AccessCheck port IF-410 replaces the `owner_check` handed in; `graph_api_v2` loses its re-exports (D-975); where it lives is Open question 7 and decided with the subgoal FOLDER | IF-410 mock |
| Accounts and sessions (the guard K-web asks) (`accounts`, `accounts_api`, `api_sessions`, `first_account`, `internal_auth`) | FR-120 | keep | T-06 | MIA's accounts; she provides the AccessCheck (IF-410); not in the core closure | IF-410 mock |
| MIA's persona, chat, behaviour and speech (`behaviour`, `persona`, `communicator`, `chat_api`, `chat_log`, `chat_ops_api`, `chat_service`, `expression_llm`, `expressor`, `moods`, `gesture_store`, `research_chat`, `trust_persona_api`, `audio_router`, `speak`, `speech_service`, `speech_stream`, `speech_text`, `voice_effects`, `voice_lab`, `voice_lines`, `workflow_voice`, `play_media`, `pose_model`) | FR-113, FR-118 | keep | T-06 | K-mia: everything that makes her MIA; passed in as one AgentParts; `Communicator` switches to ModelProfiles (D-975) | – |
| MIA's records, memory, digest and runs of her skills (`record_tables`, `memory_records`, `digest_score`, `skill_digest`, `skill_record`, `skill_runs`, `skill_run_observer`, `preset_store`, `presets_api`, `items_api`, `content_store`, `file_store`, `files_api`, `source_trust`, `task_monitor`, `task_registry`, `run_events`, `run_report`, `run_workflow`, `run_explain`, `reproduce`, `report_tex`, `scholar`, `pdf_text`, `searxng_control`, `sandbox_runner`, `tool_calls`, `extension_loader`) | FR-114, FR-118 | keep | T-06 | K-mia: her tables (`record_tables` becomes her TableSet), her scorers, her extensions and report tools; not in the core closure | – |
| Migration and transfer of stored graphs (`graph_migration`, `graph_import`, `graph_store_transfer`, `storage_copy`, `migrate`) | FR-118 | keep | T-06 | MIA's moves between stores; not in the core closure; a second agent does not need them now | – |
| Process, network and host (`web_app`, `__main__`, `__init__`, `config`, `mia_logger`, `utils`, `version`, `cpu_threads`, `ollama_remote`, `model_gate`, `model_class`, `broker`, `shutdown`, `tailscale_serve`, `tls_proxy`, `install_lama`) | FR-115 | keep | T-05 | MIA's application and host wiring; `web_app.py` calls the set-up function (task of its own); the core needs none of them (import scan: none reached) | – |

**Tasks named in the table (provisional, confirmed when `plan.md` is written; one task is one session)**
- T-01 (SEAMS): storage layer on the agent's table sets with name spaces; core tables; IF-102 v10; TC-IF-407-03, TC-IF-411-03 turn from skipped to run
- T-02 (SEAMS): AgentParts per instance, registry without globals, set-up function; IF-406, IF-407 real side
- T-03 (SEAMS): graph edit semantics and builder runs as core modules, library restore without the web module; IF-203 v5, IF-408 real side
- T-04 (SEAMS): model access (IF-409) and the core and harness without MIA words
- T-05 (SEAMS): `web_app`, `tools/eval.py` and the old runner call the set-up with MIA's parts (the 8 protected files of A-322)
- T-06 (SEAMS): MIA's parts handed in as one AgentParts (K-mia), AccessCheck of her accounts (IF-410)
- T-11 to T-17 (FOLDER): one slice per moved part (rows above), each with its quality work (NFR-034), unsupervised from the start, accepted at FOLDER's gate

**Evidence behind the decisions**
- Import scan on the prototype (`rounds/01/import_scan.py`): the core closure is 46 modules, static and with imports inside functions, none of them MIA or web; no Flask. The two by-name defaults are not seen by the scan and are removed by D-973 (A-322 amends the protected tests).
- Root unit tests on the prototype: 2835 run, 1 failure (fixed in the next commit), 0 errors; before the seams 2832 run, 2 failures, 1 error (podman and deploy, not the seams). PostgreSQL storage tests: 45 pass. JavaScript tests: 386 pass.
- Hello agent (`prototype/hello_agent.py`) and same change both ways (`prototype/same_change_both_ways.py`): run on the prototype with a scripted model.
- Protected suites run without MIA's defaults (A-322): 36 of 117 files fail, 21 are fixed by the helper, 8 need MIA's wiring in `web_app`, `tools/eval.py` and the old runner (a task of SEAMS).

**Not decided by this map (the owner's review or later steps):** where the graph web part lives (Open question 7, with FOLDER); the MIA words still in the core (finding 6: a behaviour change is out of KOKORO, D-961); whether a module of K-mia also becomes a default of the core when a second agent needs it.

Stand-ins (prototyping.md section 10): the prototype's seams stand in for IF-102, IF-203 and IF-406..IF-409 only through the mocks and contract suites of A-321, written from the contracts and not from the prototype code; an adapted module keeps serving, its interface unchanged, until its replacement exists, and the contract suite then runs against both.

Rules: default to `keep`; kept code is a `working` part, not approved, until its task has made it `real` (acceptance tests first, a test that passes at first run is shown able to fail, tidy for readability, one copy). The prototype's own tests are never protected checks unless the plan re-approves them.
