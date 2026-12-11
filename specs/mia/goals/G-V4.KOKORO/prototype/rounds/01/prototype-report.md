# Prototype report: G-V4.KOKORO, round 01

Status: Prototype (reviewable draft, no product guarantees until parts are `real`) · Location: `specs/mia/goals/G-V4.KOKORO/prototype/rounds/01/` · Worktree and branch: `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-kokoro`, `prototype/g-v4.kokoro` · Level: MVP · Date: 2026-12-11
Scope: FR-112, NFR-029 (a minimal second agent on the core alone); FR-114, FR-115, NFR-027 as far as that agent needs them; FR-116 for one change made both ways; FR-113 as an indication; FR-120 as a mock-up · Budget: at most 4 hours (used: about 3 hours of agent work, the two unit-test runs of 13 and 17 minutes included) · Authorization: `rounds/01/run.md` · Status table: `specs/mia/goals/G-V4.KOKORO/prototype/status.md` (updated with this round)

## Question
Can an agent other than MIA run on the core alone (no web, no persona, no voice), and can the couplings of findings 2, 3, 4, 5, 6 and 14 be cut in the flat layout without a protected test changing and without MIA's behaviour changing?

## Hard requirements (top-level only)
| ID | Outcome (from the TLS) | Met? |
|---|---|---|
| FR-112 | a minimal agent on the core alone runs a stored graph, changes and versions graphs, builds a context graph, confirms and reads back, evaluates, opens the store | yes at prototype level: `prototype/hello_agent.py`, scripted model; the owner tries it (`validation.md`) |
| FR-113 | MIA's behaviour identical on the separated core | indication only: root unit tests, base against after (below); no protected test changed; replay or model-call comparison not done |
| FR-114 | nothing of MIA's character, chat, page or records in the core | partly: the core closure reaches no MIA or web module and no MIA table is in the core. Left: a few MIA words and defaults (list under Findings) |
| FR-115 | one step sets the core up from the agent's settings | yes for the agent: `kokoro_setup.build`; no for MIA: `web_app.py` still wires itself |
| FR-116 | same result for a change, whoever asks | yes for one change: `prototype/same_change_both_ways.py` (route and core give the same version, the same refusal with the same rule, the same record) |
| FR-120 | the graph pages offered to any agent | mock-up only: `graph-pages-walkthrough.md` |
| NFR-027 | no coupling from the core to MIA or the web | yes for imports, by the scan (below); the by-name defaults are a known hole |
| NFR-029 | developer description of one page | draft: `developer-description.md` |

## What was built
Commits on `prototype/g-v4.kokoro` (all before the docs commit): `8e2500ac` graph edit and builder runs, `55a2397a` tables, `243bf847` registrations, `eeed4a70` profiles, set-up and hello agent, plus the test-config fix and the FR-116 script (see `git log`). Status of each part is in `status.md` (`working` or `mock`, none `real`).

New files (all in the worktree):
- `graph_edit.py` (pure edit semantics: `problems_of`, `derive`, `apply_change`, `editor_entries`, `keep`, `restore_version`, `NotFound`, `Refused`), `graph_service.py` (`GraphReader`, `GraphWriter`, `steps_of`, and `BuilderRuns`: the builder run state with its thread, out of the Flask module).
- `core_tables.py` (the core record tables and their checks), `agent_registry.py` (functions and evaluation targets an agent registers), `mia_registrations.py` (MIA's: her speech functions, the `text_rules` and `digest` targets, moved out of `harness.py` as they were), `kokoro_setup.py` (settings in, services out).
- `prototype/hello_agent.py`, `prototype/same_change_both_ways.py`, `rounds/01/import_scan.py`, the two one-page drafts and `decomposition.yaml`.

Changed: `graph_api_v2.py` (routes only; re-exports the moved names, so every caller and test keeps its import), `workflow_library.py` (imports `graph_edit`, not the web module: the only import cycle is gone), `storage.py` (own `utc_now`; core tables plus registered `TableSet`s; `Storage(backend, tables=...)`), `record_tables.py` (MIA's tables plus the union view it always had; `table_set()`), `graph_migration.py` (uses `core_tables`), `pipeline_model.py` (`ModelProfiles` value, `OllamaModel.from_profiles`), `core.py`, `common_operations.py`, `harness.py` (no import of MIA modules), `tests/test_config.py` (see Findings).

Seams, one by one:
| Finding | State | How |
|---|---|---|
| 2 edit semantics and the import cycle | done | `graph_edit.py`; `workflow_library` no longer imports `graph_api_v2` |
| 14 builder run state | done | `graph_service.BuilderRuns`; the blueprint calls it (`service=` lets a caller hand one in) |
| 3 storage | done, one hole | `utc_now` is the layer's own; core tables apart from MIA's; `storage.register_tables`; MIA's tables arrive through `record_tables.table_set`. Hole: a `Storage` given no tables, with nothing registered, loads `record_tables` by its name (`storage.DEFAULT_AGENT_TABLES`) so that every existing caller and protected test sees the same tables. `kokoro_setup` switches it off |
| 4 model profiles as a value | done in the core, MIA not switched | `ModelProfiles`, `OllamaModel.from_profiles`. `Communicator` still holds its own table and `web_app.py` still wires the model with a lambda on it |
| 6 MIA inside the core | partly done | `core.py`, `common_operations.py` (so `toolbox`) and `harness.py` no longer import `behaviour`, `persona`, `skill_digest`, `digest_score`; they come through `agent_registry`, loaded by name as the default (`agent_registry.DEFAULT_AGENT`). Not done: the defaults `user="mia"`, author "MIA", the text "Can't reach my brain right now beep", `converse` in `APP_BUILT`, the UI skills in `skill_converter`. They need either a behaviour change or a decision on the registry's shape |
| 5 set-up function | done for agents; MIA not switched | `kokoro_setup.build`; `web_app.py` (955 lines, import-time wiring) is left as it is: switching it is not a small change |

## Findings
- The cut works in the flat layout. No protected file was edited, and none broke.
- The registrations need a default: protected tests build `Storage(backend)`, `Core(...)` and read `common_operations.FUNCTIONS["apply_rules"]` with no wiring, so the core cannot simply forget MIA's parts. The prototype loads them by a module name held in a variable (invisible to an import scan, visible here) and an agent switches that off. Stage 1 can remove the default once MIA's own wiring registers her parts, but that touches protected tests that rely on it (see open questions).
- `common_operations.FUNCTIONS` is now a small `dict` subclass: a missing name asks the registry to load the default parts once. It exists only because of the protected test `test_skill_binding` (`ops.FUNCTIONS["apply_rules"]` with no Core).
- Two registries (`storage.register_tables`, `agent_registry`) and the module switches are one idea in three places; a single `AgentParts` with tables, functions and targets is the likely shape.
- `tests/test_config.py` scans the source for settings read with `settings.get(...)` and failed on `kokoro_setup`'s own settings (`root`, `data_dir`, `database_url`, `author`). I added them to its `NOT_OPTIONS` list, the way `measured` was added for `context_builder`. A root unit test, not protected; the owner may prefer another name for the variable.
- The base run had three environment failures (podman in `test_sandbox`, the deploy and smoke tests) that did not fail in the after run: the two suites ran at the same time on one machine, so I count them as noise, not as an effect of the seams.
- Runs differ in length (13 against 17 minutes) because the two runs overlapped.

## Assumptions and choices the prototype made
| ID | Assumption or choice | Alternatives | Evidence |
|---|---|---|---|
| ASM-1 | moved names stay importable from `graph_api_v2` (re-export) so no caller changes | change every caller and protected test | acceptance tests IF-104 v2, v3, edit, view, builder, replay green |
| ASM-2 | the agent's tables and functions are registered per process, MIA's loaded by name as default | per-instance parameter on every constructor; remove the default | `Storage(backend, tables=[...])` is per instance, the function and target registry is per process |
| ASM-3 | `skill_runs` and `source_trust` are core tables; accounts and presets are MIA's | accounts as core | definitions equal to the base set, checked |
| ASM-4 | hello agent uses the shipped `verify_claim` skill (the `summarize` skill is a UI skill, refused by the importer until GRAPHAPI.SWITCH) | a skill file of its own | `graph_import.import_skill` answers `refused` for `summarize` |

## Modules (the agent's split) and specification written during the run
| Module (sub-node) | Interfaces | Why it is its own unit (what will probably be reworked) | State |
|---|---|---|---|
| K-core | IF-102, IF-103, IF-301, IF-302, P-1 set-up, P-2 registration, P-3 graph services | the part another agent reuses | working |
| K-mia | uses P-1, P-2 | everything that makes her MIA; her default registration is the open hole | working |
| K-web | IF-101, uses P-1, P-3, IF-104 | untouched | not changed |
| K-graphweb | IF-104, IF-106 | optional part, guard supplied by the agent | working (routes only) |
| K-hello | uses P-1 to P-3 | the proof | working |

| Document | Where (in the worktree) | State | Basis of its main decisions |
|---|---|---|---|
| developer description | `rounds/01/developer-description.md` | Draft | seen (the script runs) |
| graph pages walk-through | `rounds/01/graph-pages-walkthrough.md` | Draft, text only | assumed (nothing run) |
| light decomposition | `rounds/01/decomposition.yaml` | Draft, P-1 to P-3 have no register ID | assumed |

The TLS was not changed (fingerprint in `run.md`).

## Proposed TLS changes (the agent only proposes; the owner decides)
| Item | Why | Proposal |
|---|---|---|
| FR-114 outcome ("no name of MIA, no emotion words") | the core still holds a few MIA words and defaults (`user="mia"`, author "MIA", "Can't reach my brain right now beep", `converse` in `APP_BUILT`) | nothing to change in the outcome; Plan lists them as the remaining seams of KOKORO.SEAMS |
| FR-113 | "identical" needs a comparison of model requests and replay; unit tests are an indication only | none; keep as in the TLS |

## Prototype tests (run once here; the developer's carry-over decision below decides what happens)
| Question | Command (repeatable) | Result |
|---|---|---|
| Root unit tests, base (unchanged commit `9cfb426e`, a copy of the tree) | `python -m unittest discover -s tests -p "test_*.py"` (the `-t .` form of the brief does not work: `tests/` is no package; the protected folders are not entered) | 2832 run, 2 failures, 1 error (`test_sandbox` podman parallel, `test_smoke_in_stack`, `test_deploy_current` setUpClass), 4 skipped, 2 expected failures; 778 s |
| Root unit tests, after (HEAD before the `test_config` fix) | same | 2835 run, 1 failure (`test_config.Example.test_every_option_the_code_reads_is_in_the_example`, caused by this run, fixed in the next commit: that file passes, 14 tests), 0 errors, 4 skipped, 2 expected failures; 1040 s. The three base problems did not recur |
| Protected suites touched by the seams, run read-only one file at a time | `python tests/acceptance/<file>.py` for `test_edit_backend`, `test_view_backend`, `contract/test_if_104_v2_graph_api`, `contract/test_if_104_v3_graph_api`, `test_builder_route`, `test_builder_end_to_end`, `test_context_api`, `test_replay_*`, `contract/test_if_102_storage`, `contract/test_if_302_record_tables`, `contract/test_if_301_v2_graph_tables`, `test_skill_binding`, digest tests | all pass after the seams (graph edit and builder seam; tables, registrations and model seams) |
| PostgreSQL storage tests | `tests/test_storage_postgres.py` | 45 passed after the table seam |
| JavaScript tests | `node --test "tests/js/*.test.mjs"` | before 386 pass, after 386 pass, 0 fail |
| Import scan of the core closure | `python rounds/01/import_scan.py . <seeds>` (seeds in the command below) | see next section |
| Hello agent | `python prototype/hello_agent.py` | runs, six steps (below) |
| Same change both ways | `python prototype/same_change_both_ways.py` | identical |

Import scan, seeds `core, pipeline, pipeline_model, pipeline_graph, graph_run, toolbox, graph_model, graph_tables, graph_rule_set, context_builder, storage, storage_files, storage_postgres, harness, workflow_library` (before) and the same plus `graph_edit, graph_service, graph_import, kokoro_setup, agent_registry` (after); MIA and web modules are the list in the script (persona, behaviour, chat_log, record_tables, accounts, `*_api`, speech, voice and so on):
- Before: 46 modules over static imports, reaching `behaviour`, `chat_log`, `digest_score`, `persona`, `record_tables`, `skill_digest`. With imports inside functions: 54 modules, also `graph_api_v2` and through it Flask, `accounts_api`, `api_sessions`, `internal_auth`, `accounts`.
- After: 47 modules, static and with imports inside functions: no MIA or web module, no Flask. Checked at run time too: after `hello_agent.py` ran, none of `flask, web_app, communicator, persona, behaviour, chat_log, skill_digest, digest_score, record_tables, mia_registrations, accounts, graph_api_v2` is in `sys.modules`.
- Not seen by the scan: the two by-name defaults (`agent_registry.DEFAULT_AGENT`, `storage.DEFAULT_AGENT_TABLES`). A process that does not switch them off loads MIA's parts.

Hello agent output (scripted model, temporary store):
```
(f)  store opened at /tmp/hello-agent-...; 20 tables, the agent's own 'notes' present, MIA's 'votes' absent; note read back: "the agent's own table"
(a)  graph verify.single@1 version 1 stored (saved); run r-...: done, from the stored graph verify.single@1@1, verdict 'supported', model calls so far 1
(b)  saved as version 2 (1 entry in the record, kinds ['before_the_record', 'derived']); a broken copy was refused rules_broken: ['connection_endpoints']; versions now 2
(c)  build 6c3862d1: done; 1 proposed item(s) ['Hello Agent'], every one marked proposed: True
(d)  read before confirming: 0 item(s); confirmed Hello Agent as version 3; read after: 1 item(s): [1] Hello Agent
(e)  harness ran 3 case(s) of hello_dev: statuses ['pass', 'pass', 'pass']; model calls in all 6
```

A failed test means the requirement changes before the plan gate. Items no test covered get a waiver (reason, deciding person) at the plan gate.

## Carry-over (the developer decides)
| Item (requirement, spec text, decision, code, scenario) | Where | Decision: adopt / adapt / drop / stand-in | Reason |
|---|---|---|---|
| graph edit semantics and builder runs as core modules | `graph_edit.py`, `graph_service.py` | adopt | seam 1, sound; the re-exports in graph_api_v2 go later (D-975) |
| core tables apart from MIA's, `TableSet` registration, storage clock | `core_tables.py`, `record_tables.py`, `storage.py` | adapt | tables come in the agent's AgentParts with its name as name space, no global registry (D-971, D-973) |
| `ModelProfiles` value | `pipeline_model.py` | adopt | seam 3; Communicator switches to it so there is one source (D-975) |
| registry of functions and targets, MIA's registrations | `agent_registry.py`, `mia_registrations.py` | adapt | one AgentParts per agent, per instance, no globals, no default by name (D-973) |
| set-up function | `kokoro_setup.py` | adapt | hands the AgentParts to each instance; changes no other module's state (D-973) |
| second agent and same-change script | `prototype/hello_agent.py`, `prototype/same_change_both_ways.py` | adopt | start of Plan's checks for FR-112, FR-116 (D-975) |
| developer description | `rounds/01/developer-description.md` | adapt | starting text for NFR-029 (D-975) |
| graph pages walk-through | `rounds/01/graph-pages-walkthrough.md` | adapt | starting text for FR-120 (D-975) |
| light decomposition | `rounds/01/decomposition.yaml` | adapt | merged with the architecture preview, D-970 (D-975) |
| import scan | `rounds/01/import_scan.py` | adopt | start of the coupling check for NFR-027; must also catch names loaded by string (D-975) |

This table decides the specs, decisions and scenarios that enter Plan; the code is decided per module in Plan's reuse map. The decision cells record the owner's answers of 2026-12-11 (D-973, D-975).

**Decided by:** Mal'Dun Finsterschreck
**Date:** 2026-12-11

## Open questions for Plan
1. Default registrations: keep MIA's parts loaded by name for existing callers, or make MIA's wiring register them and change the protected tests that build `Storage`, `Core` and read `common_operations.FUNCTIONS` bare? The second needs a protected-test amendment (not made here).
2. One registry (`AgentParts` with tables, functions, targets) instead of two, and per instance or per process.
3. Switching `web_app.py` and `Communicator` to `kokoro_setup` and `ModelProfiles`: a task of its own (955 lines wired at import time).
4. The MIA words still in the core (list under finding 6): which are behaviour changes and so out of KOKORO (D-961)?
5. FR-113 evidence beyond unit tests: compare model requests and replay on the seamed code.
6. The sub-node interface names P-1 to P-3 need register IDs, and the architecture model needs port defs for them (finding 10b).
7. Where the graph web part lives and who guards it (walk-through).

## Effect on the TLS
No outcome looked unreachable. FR-112, FR-115 and FR-116 are shown at prototype level; FR-113, FR-117 to FR-119 and the pinned-version outcomes are not touched; FR-114 is not fully met yet (list above); FR-120 is described, not built. Proposed split: unchanged. KOKORO.SEAMS is feasible as a first slice; the by-name defaults are the main open design point.
