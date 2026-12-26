# Plan: G-V4.KOKORO (MIA-kokoro: the agent core as a part of its own)

Sign with: M-x requirement-sign

**Goal:** `goal.md` of this folder (subgoals SEAMS, FOLDER, REPO, split D-978; records written after the owner's Agreement boxes)   **Requirements:** `requirements.md` (REQ-KOK-001 to 051, Approved; REQ-KOK-005 and 014 `Binding: fixed`, `binding-map.md`)   **Checks:** `test-spec.md` (TC-IF-406-01 to TC-IF-411-03, TC-KOK-001 to 019), `test-requirements.md` (TR-KOKORO-001 to 016)   **Reuse map:** `prototype/reuse-map.md` (signed 2026-12-13)   **Amendments installed:** A-321 to A-325, A-327, A-328, A-350

**Status:** Approved (2026-12-20, Plan step 5, written by the agent for the owner's plan gate)

Line of work `goal/v4.kokoro` (worktree `.claude/worktrees/goal-v4-kokoro`), merges into `goal/v4` after REPO; supervised, the quality slices of FOLDER run unsupervised from the start (D-978). KOKORO moves code and does not write it (D-964): every task is **structure only**, MIA's behaviour stays identical (OC-1), a defect found on the way is a finding in `findings.md`, never a fix. Refactorings come in commits of their own, characterization checks first (D-977). No model step changes, no prompt, no eval suite: `agent-app` applies only through OC-1's comparison on a scripted model.

## Deployment and feedback (M51)
- **Environment for the current-state deployment:** substitute (proposal). The living MVP (`deploy/deploy-current.sh [<commit>]`, record `specs/mia/deployment/current-state.md`) follows `goal/v4` and sees KOKORO only at its merge; pointing it at this branch would take it away from every other line. Until then the current state is (a) MIA from this branch on a throw-away files store (`python -m MIA` from the parent folder of a checkout of the commit, scripted model where the checks need one) and (b) the hello agent (K-hello, `prototype/hello_agent.py` until T-06 makes it real) run on the same store. Both work from any commit of this branch.
- **Deploy command (works from any commit, never a release):** `deploy/deploy-current.sh <commit>` at the merge into `goal/v4`; on this branch the substitute above. Early tasks: T-00 brings the prototype's seams and the hello agent in, so the substitute exists from the first task.
- **Refresh cadence:** after every green task by hand by the session that closes it (the hello agent's six steps and MIA's start on the throw-away store, one line in `implementation-log.md`); the living MVP after KOKORO's merge into `goal/v4` (post-merge hook, automatic).
- **Feedback slices:** none of their own (proposal): what users see does not change (OC-1). The owner's looks are the relax checkpoint after T-00 and the gates of SEAMS (after T-06), FOLDER (after T-18) and REPO; the hello agent is what a second agent's developer sees (OC-2).
- **Living prototype (M46):** `prototype/status.md`; first run in Explore (round 01, validated 2026-12-11); the reuse map is signed. Every task sets its `status.md` rows from `working` to `real` (task, commit, date).
- **Source of each fact (P26):** `requirements.md` of this folder → the generated block of `specs/mia/architecture.sysml` (`tools/gen_node_requirements_model.py`); links written by hand in `architecture.sysml`: `KokoroCore` (`mia.kokoro`, parts `services`, `graphWeb`), port defs and connections of IF-406 to IF-411, satisfy and allocate. `bash tools/check_sysml.sh` and `python3 -I tools/check_sysml_model.py .` after every change of a `.sysml` file.
- **DEP-6 pin (skills at the plan gate):** the installed skills carry no git data; fingerprints of 2026-12-20 (sha256 of the sorted file hashes, first 16 digits): `dev-workflow` `f974788f25245657`, `implement-phase` `fcf5116219f72438`. Installed from `my-claude-skills` commit `94813f4` (by commit date, fingerprints not reproduced; D-1031).

## Before T-00 (Plan, not a task)
1. **References at the cut (A-351, TR-KOKORO-008 to 010):** now: the corpus counted, the recording tool and the checks TC-KOK-010, 011, 017 written (red: no reference). **The cut** (owner, 2026-12-20): `goal/v4` merged into this branch once more, with every G-V4 subgoal that KOKORO waits for already in it. G-V4.CTXQUALITY, G-V4.GRAPHAPI.CODE and G-V4.GRAPHAPI.SWITCH come after KOKORO (all three in early phases, none implemented); CTXQUALITY uses the separated core as its benchmark. Like CHATPIPE, they do not hold the cut. KOKORO keeps today's trust rules (TC-KOK-012 as approved) and the old runner wired (T-05). At the cut, before T-00: the references recorded on this branch (store reading, replay corpus, model requests and results on a scripted model) and installed by the owner. No real model; protected once installed. A merge of `goal/v4` that changes MIA's requests after the recording and before T-00 means a new recording.
2. **Tag `plan-baseline-kokoro`** on the commit that holds this plan, the installed red checks and the references; the owner's plan gate signs this file.
3. Checks written later by their own amendments, before the task that turns them green starts: TC-KOK-008 (the list of MIA's words from a scan of the core's strings, before T-15), TC-KOK-009 (the core's own tests, the list from T-11 to T-16, before T-18), TC-KOK-013 (the description's place and words, during T-18), TC-KOK-016 (MIA's dependency file, at REPO). TC-KOK-014 and 019 are a person's, in Verify.

## State at the red commit (`ceca2206`, re-run 2026-12-20, venv `mia312`, no model)
| Checks | State |
|---|---|
| `tests/acceptance/kokoro/test_kokoro_core_services.py` (TC-KOK-001, 002, 007, 018) | 5 run, 5 fail: "does not exist yet (SEAMS T-02)" |
| `test_kokoro_edit.py` (TC-KOK-004, 005) | 2 run, 2 fail: SEAMS T-02, SEAMS T-03 |
| `test_kokoro_scan.py` (TC-KOK-006) | 2 run, 1 fail: 9 imports (`storage`: `chat_log`, `record_tables`; `core`, `common_operations`, `harness`: `behaviour`, `persona`, `skill_digest`, `digest_score`; `workflow_library`: `graph_api_v2`); the scan's own ability check passes |
| `test_kokoro_trust.py` (TC-KOK-012) | 2 run, 2 fail: SEAMS T-02 |
| `test_kokoro_web_part.py` (TC-KOK-003) | 1 run, 1 fail: FOLDER T-17 |
| `test_kokoro_quality.py` (TC-KOK-015) | 2 run, 1 fail: FOLDER T-11 (no package); the configuration equals A-328 |
| contract suites IF-406 to IF-410 | mock sides green; real sides skipped "not built yet (G-V4.KOKORO.SEAMS, A-321)" (4, 4, 4, 4, 3) |
| contract suite IF-411 | 3 skipped: `MIA_TEST_DATABASE_URL` not set (throw-away postgres:16, `tools/contract_postgres.sh`) |

## Task list
| Task | Subgoal | Implements | Green when | Depends on |
|---|---|---|---|---|
| T-00 Foundation slice and relax checkpoint (M52) | SEAMS | the fixed requirements REQ-KOK-005, 014 (measured, not built) | the list of fixed requirements that fail on the prototype's seams; the owner's batch decision | references at the cut |
| T-01 Storage layer on the agent's table sets | SEAMS | REQ-KOK-007, 008, 010, 011, 013, 015 | TC-IF-411-01, 02, 03; IF-102 suites unchanged; `storage` gone from the scan | T-00 |
| T-02 AgentParts per instance, registry, set-up | SEAMS | REQ-KOK-001 to 006, 009, 012, 014, 042, 045 | TC-IF-406-01 to 04, TC-IF-407-01 to 04 (real), TC-KOK-001, 002, 012 (first test) | T-01 |
| T-03 Edit semantics, builder runs, library restore | SEAMS | REQ-KOK-016 to 019, 031, 032, 033 | TC-IF-408-01 to 04 (real), TC-KOK-004, 005; `workflow_library` gone from the scan | T-02 |
| T-04 Model access, core and harness without MIA's modules | SEAMS | REQ-KOK-020 to 025, 035 | TC-IF-409-01 to 04 (real), TC-KOK-006 | T-02 |
| T-05 MIA's process calls the set-up | SEAMS | REQ-KOK-011 (MIA's side), FR-113 | the 8 protected files of A-322 green; root suite as at the cut | T-02, T-04 |
| T-06 K-mia as one AgentParts, her AccessCheck, the hello agent | SEAMS | REQ-KOK-040, 041, 044; HR-015, HR-016 | TC-KOK-018; TC-KOK-010, 011, 017 (SEAMS gate) | T-03, T-05 |
| T-11 Package `mia_kokoro`, graph machinery | FOLDER | REQ-KOK-034 (start), 046 (on the moved part) | gate clean on the package except `audit`; moved modules' unit tests green | SEAMS gate |
| T-12 Pipelines and skills conversion | FOLDER | REQ-KOK-046 (moved part) | the same for its modules | T-11 |
| T-13 Context graphs | FOLDER | REQ-KOK-046 (moved part) | the same; TC-IF-408 real side still green | T-11 |
| T-14 Storage backends | FOLDER | REQ-KOK-046 (moved part) | the same; TC-IF-411 and the IF-102 suite on PostgreSQL green | T-11 |
| T-15 Generic tools | FOLDER | REQ-KOK-037, 038, 046 | the same; TC-KOK-008 | T-11, TC-KOK-008 installed |
| T-16 Plan and research code, the sandbox | FOLDER | REQ-KOK-042 (sandbox), 046 | the same; TC-KOK-012 (second test) | T-11 |
| T-19 The rest of the core (core, harness, library, set-up, registry, model access, common operations, graph edit and service) | FOLDER | REQ-KOK-034, 046 | the same; TC-KOK-006 over the package | T-16 |
| T-17 Graph web part on IF-410 | FOLDER | REQ-KOK-026 to 030, 036 | TC-IF-410-01 to 03 (real), TC-KOK-003; TC-KOK-006 over the package | T-11 to T-16 |
| T-18 Description, FOLDER's closing checks | FOLDER | REQ-KOK-034, 039, 043, 046, 047, 048, 049 | TC-KOK-007, 009, 013, 015 (except `audit`, see below); TC-KOK-010, 011, 017 again | T-17 |
| T-21 to T-23 Own repository, MIA names the version | REPO | REQ-KOK-046, 050, 051; OC-1, OC-5 | TC-KOK-016; TC-KOK-015, 010, 011, 017 in the new repository | FOLDER gate; written when REPO starts |

Every check in exactly one task's "Green when"; the OC-1 checks TC-KOK-010, 011, 017 are re-run (not re-assigned) at each gate. **TC-KOK-015 stays red on `audit`** until the dependency goal moves Flask 3.1.0, lxml 5.3.0, requests 2.32.3 (owner, 2026-12-19, `A-328-note.md` decision 3): T-18 is done with every other gate line clean and `audit` named as the only finding; Verify records it as open if the dependency goal has not run.

**Size.** SEAMS 7 tasks, FOLDER 8, REPO 3: each subgoal at or under the limit of about 8; no further split proposed (the FOLDER slices were cut by part, D-978).

## Rules for every task
- **Must not touch:** protected material (`tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `benchmarks/`, `contracts/`, `eval/suites/`, `eval/baselines/`, `specs/mia/test-requirements.md`, `stages.yaml`, `plausibility.yaml`, `deferred.md`, `decomposition.yaml`) and the A-328 files (`ruff.toml`, `pyrightconfig.json`, `tools/quality_gate.sh`, `requirements-core.txt`); a needed change there is an amendment, and the task stops and reports.
- **Behaviour:** structure only (D-964); a behaviour difference found by a check is a finding, and the task stops.
- **Done when:** the task's checks green, every other check as at the red commit (no new failure; the root suite `<venv python> -m unittest discover -s tests`, the JavaScript suite `node --test "tests/js/*.test.mjs"`, the PostgreSQL tests), the `status.md` rows set to `real`, the hello agent and MIA started on a throw-away store (refresh line in `implementation-log.md`), one commit per task with the requirement IDs.
- **Ability to fail (TR-KOKORO-005, 012, 014):** a check that passes at its first run on the task's code is shown able to fail (one planted defect, logged).
- **Quality on the code a SEAMS task changes:** the gate's tools on the changed files (no gate over the root, the package does not exist yet); in FOLDER the whole gate on the package after each task.

## Tasks

### T-00: Foundation slice and relax checkpoint
- Implements: nothing new; measures the fixed requirements REQ-KOK-005 (TC-KOK-001) and REQ-KOK-014 (TC-IF-407-03, TC-KOK-002 second test) on the prototype's seams
- Tests to turn green: none required; result is the list of fixed requirements that fail or cost too much
- Touches: the 14 root modules the prototype changed (rebased from `prototype/g-v4.kokoro` at `47fc9b3b`, applied cleanly per the reuse map), `graph_api_v2.py` merged by hand, `prototype/hello_agent.py`, `prototype/same_change_both_ways.py`
- Reuses: every reuse-map row with a SEAMS task (keep and adapt), as `working`
- Depends on: the references at the cut (Before T-00, item 1)
- Demonstrator after this task: the hello agent runs on this branch beside MIA (prototype state)
- Done when: the whole fixed test set ran on the rebased code and its result is in `implementation-log.md`; the root suite shows no failure the prototype did not have (round 01: 2835 run, 1 failure fixed); the owner decided the proposed amendments for the failing list in one batch (relax checkpoint)
- Notes: the rebase is one commit "prototype: seams of round 01 (working)", so every later task's diff shows only its own change

### T-01: Storage layer on the agent's table sets
- Implements: REQ-KOK-007, 008, 010, 011, 013, 015
- Tests to turn green: TC-IF-411-01, 02, 03 (`MIA_DB_PYTHON=… bash tools/contract_postgres.sh`); the import scan no longer names `storage`; IF-102 suites and `tests/test_storage_postgres.py` unchanged
- Touches: `storage.py`, `core_tables.py`, `storage_files.py`, `storage_postgres.py` (name space only), their unit tests
- Reuses: reuse map "Tables and storage layer" (adapt): tables in the agent's AgentParts, name space = agent name, no global registry, no default by name (D-971, D-973)
- Depends on: T-00
- Demonstrator after this task: two agents on one throw-away PostgreSQL server keep a record of one name apart, and MIA's records keep their plain names
- Notes: `chat_log` and `record_tables` leave `storage` (MIA hands her tables in, T-06 makes that her TableSet)

### T-02: AgentParts per instance, registry, set-up
- Implements: REQ-KOK-001 to 006, 009, 012, 014, 042, 045
- Tests to turn green: TC-IF-406-01 to 04 and TC-IF-407-01 to 04 (real sides), TC-KOK-001, TC-KOK-002 (both), TC-KOK-012 first test (`trusted_code`, IF-406 v2)
- Touches: `agent_registry.py`, `mia_registrations.py`, `kokoro_setup.py`, `common_operations.py` (no listeners on `FUNCTIONS`), `toolbox.py` (`trusted_code_off`), the notice bus
- Reuses: reuse map "Agent parts, registry" and "Set-up function" (adapt), D-973
- Depends on: T-01
- Demonstrator after this task: the hello agent is built by `build(...)` with its own parts; a trusted transform can be switched off
- Notes: undocumented owner decisions of 2026-12-14 (notice bus, `AccessCheck` object, `trusted_code`) get D numbers before this task starts

### T-03: Edit semantics, builder runs, library restore
- Implements: REQ-KOK-016 to 019, 031, 032, 033
- Tests to turn green: TC-IF-408-01 to 04 (real side), TC-KOK-004, TC-KOK-005; `workflow_library` gone from the scan; IF-203 v5 suite green
- Touches: `graph_edit.py`, `graph_service.py`, `workflow_library.py`, `context_builder.py` (the builder runs), `graph_api_v2.py` (re-exports go, D-975)
- Reuses: reuse map "Seams the prototype made" (keep) and "Workflow library" (adapt)
- Depends on: T-02
- Demonstrator after this task: the same change of `cp2.multi` gives one result as a route request and as a core call (`same_change_both_ways.py`)

### T-04: Model access, core and harness without MIA's modules
- Implements: REQ-KOK-020 to 025, 035
- Tests to turn green: TC-IF-409-01 to 04 (real side), TC-KOK-006 (the scan clean)
- Touches: `pipeline_model.py`, `core.py`, `harness.py`, `common_operations.py`, `communicator.py` (switches to ModelProfiles, D-975)
- Reuses: reuse map "Model profiles" (keep) and "Core run and the harness" (adapt)
- Depends on: T-02
- Demonstrator after this task: the hello agent runs a skill through ModelAccess; no MIA module is imported by the core
- Notes: MIA's targets `text_rules` and `digest` go through her AgentParts; MIA words left in the core are findings (finding 6, D-961)

### T-05: MIA's process calls the set-up
- Implements: REQ-KOK-011 on MIA's side; FR-113 for her start
- Tests to turn green: the 8 protected files that need MIA's wiring (A-322); the root suite as at the cut
- Touches: `web_app.py` (calls the set-up in a task of its own), `tools/eval.py`, the old runner
- Reuses: reuse map "Process, network and host" (keep)
- Depends on: T-02, T-04
- Demonstrator after this task: MIA starts from this branch through the core's set-up and answers as before

### T-06: K-mia as one AgentParts, her AccessCheck, the hello agent
- Implements: REQ-KOK-040, 041, 044 (checked at the SEAMS gate); HR-015, HR-016
- Tests to turn green: TC-KOK-018; TC-KOK-010, 011, 017 against the references at the cut
- Touches: MIA's modules of the reuse map rows "persona, chat …", "records, memory …", "Accounts and sessions" only where a seam needs it; `prototype/hello_agent.py` made real
- Reuses: reuse map rows with task T-06 (keep)
- Depends on: T-03, T-05
- Demonstrator after this task: MIA and the hello agent on one store; MIA's requests and results equal the references (OC-1 at the SEAMS gate)
- Notes: closes SEAMS; the SEAMS gate is the owner's

### T-11 to T-16: FOLDER, one slice per part (unsupervised, accepted at FOLDER's gate, D-978)
Each moves its reuse-map row into `mia_kokoro/` (structure only), brings the moved modules to zero gate findings (refactorings in commits of their own, characterization checks first), keeps the flat-layout import fallback only where a protected check needs it, and leaves the whole suite as before. `kc.module(...)` finds the moved modules without a change of any check.
- **T-11** graph machinery (`graph_model` … `schema_check`, keep+tests: unit tests for `schema_check`; `constants` is split: the names the core uses move to `mia_kokoro/constants.py`, MIA's stay in the root `constants.py`, owner 2026-12-20); creates the package; TC-KOK-015's gate test runs from here on (red only on `audit`).
- **T-12** pipelines and skills conversion (keep+tests: unit tests for `skill_store`, `run_log`; `skill_converter` stays with MIA, it holds MIA's skill tables, owner 2026-12-21; its unit tests `tests/test_skill_converter.py` exist now).
- **T-13** context graphs (keep); TC-IF-408 real side stays green.
- **T-14** storage backends (keep); TC-IF-411 and the IF-102 suite on PostgreSQL stay green.
- **T-15** generic tools (keep; D-965); TC-KOK-008 (installed before the task).
- **T-16** plan and research code, the sandbox (keep+tests: unit test for `research_score`); TC-KOK-012 second test (sandbox, `FOLDER T-16`).
- **T-19** (added 2026-12-22, owner: a slice of its own after T-16; runs before T-17) `core`, `harness`, `workflow_library`, `pipeline_model`, `common_operations`, `agent_registry`, `kokoro_setup`, `graph_service`, `graph_edit`: no T-row moved these SEAMS modules, and REQ-KOK-034 needs them in `mia_kokoro`. Same method as T-11 to T-16.
- Demonstrator after each: the hello agent imports the moved part from `mia_kokoro`; MIA unchanged.
- Any amendment stops the slices (D-978).

### T-17: Graph web part on IF-410
- Implements: REQ-KOK-026 to 030, 036
- Tests to turn green: TC-IF-410-01 to 03 (real side), TC-KOK-003; TC-KOK-006 over the package
- Touches: `graph_api_v2.py`, `graph_api.py` into the package (Open question 7, owner 2026-12-22: the subpackage `mia_kokoro/web`, the one place of the core that may import Flask), MIA's AccessCheck from her accounts (T-06)
- Reuses: reuse map "Graph web part" (adapt)
- Depends on: T-11 to T-16
- Demonstrator after this task: the graph pages served through the core's web part with MIA's accounts deciding access

### T-18: Description and FOLDER's closing checks
- Implements: REQ-KOK-034, 039, 043, 046, 047, 048, 049
- Tests to turn green: TC-KOK-007, 009, 013, 015 (all gate lines but `audit`); TC-KOK-010, 011, 017 again
- Touches: the developer description of the core (place decided with TC-KOK-013's amendment), the hello agent as its example
- Depends on: T-17, TC-KOK-009 and 013 installed
- Demonstrator after this task: a developer description from which the hello agent is built; MIA on the package equals the references (OC-1 after stage 1)
- Notes: closes FOLDER and stage 1; TC-KOK-014 (a developer from the description alone) is Verify's

### T-21 to T-23: REPO (stage 2)
Detailed 2026-12-24, when REPO started (D-1032 to D-1035); approved by the owner in chat on 2026-12-24, recorded by Claude at their request (D-1036). Line of work `goal/v4.kokoro.repo`. Implement starts after G-V4.DEPS has merged and been taken into this line (D-1035). The rules for every task above hold; the core is structure only.

### T-21: The core stands on its own, still inside MIA
- Implements: REQ-KOK-050 (the core's side: it reports its version)
- Tests to turn green: the root suite, the acceptance and contract suites as before; TC-KOK-010, 011, 017
- Touches: `mia_kokoro/` where it reads through its parent folder (`kokoro_setup` default root, `storage_postgres` schema folder `deploy/db`, `harness_suite` input paths, `converted_run` check paths): MIA hands her root in, files the core owns move into the package; a project file (`pyproject.toml`) with the dependencies of `requirements-core.txt` and the package data; the version report (from the installed distribution's record of its commit, no number written by hand)
- Depends on: G-V4.DEPS merged
- Demonstrator after this task: the core, installed with pip from a copy of its folder into an empty environment, builds the hello agent with no file of MIA present
- Notes: every reader of `deploy/db` is listed before the files move

### T-22: The repository MIA-Kokoro
- Implements: REQ-KOK-046, 047 in the new repository
- Tests to turn green: TC-KOK-015 there; the core's own tests there
- Touches: a local clone beside MIA; `git subtree split --prefix=mia_kokoro` merged onto the one commit of `main` (D-1033); the core tests (D-1034); the gate's configuration files and their deny rules; README and LICENSE (MPL-2.0, D-1023)
- Depends on: T-21
- Demonstrator after this task: a fresh clone of MIA-Kokoro checks itself with the same gate
- Notes: **only the owner pushes**; the task ends with the command handed over and the pushed commit id recorded

### T-23: MIA names one version of the core
- Implements: REQ-KOK-040, 041, 044 again; REQ-KOK-050, 051; OC-1, OC-5
- Tests to turn green: TC-KOK-016 (new, installed before the task); TC-KOK-010, 011, 017 on the pinned core
- Touches: MIA's requirements (the pin), removal of `mia_kokoro/` and of the tests that moved, `deploy/Containerfile` (its base image has no git), `stages.yaml` (the paths of the five `conv-*` stages and the version stage), `ruff.toml`, `pyrightconfig.json`, `tools/quality_gate.sh`, `tools/check_licence_headers.py`, `specs/mia/architecture.sysml` (34 lines with `mia_kokoro/` paths), `decomposition.yaml` (IF-406 to 411, D-1031); the 45 stand-in modules at the root stay
- Depends on: T-22 and the owner's push
- Demonstrator after this task: the container stack runs MIA on the pinned core
- Notes: protected tests that open `mia_kokoro/` by path (`tests/acceptance/kokoro/`, `test_graph_loader`, `test_run_graph_order`, `test_eval_platform`, `test_graph_records`, `test_migration_writers`, `tests/helpers/kokoro_core.py`) change by one owner amendment, drafted before T-23; a newer commit on `main` must not change what MIA runs (HR-019). TC-KOK-019 stays Verify's.

The build backend of the project file is `setuptools` (D-1036). The image gets the core from the commit's source archive; versions are recorded in `specs/mia/core-version.md` (D-1037). **Open for the owner:** installing the amendments A-373 (at the start of T-23) and A-374; A-375 is drafted after T-22.

### T-24: The core ships the files its parts use (after the parent's Verify, F-3)
- Requirements: REQ-KOK-052, REQ-KOK-053; TC-KOK-020 (protected, A-379, red before the task)
- Files: the list in `core-default-files.md`, moved unchanged (D-964) into the package in MIA-Kokoro
- Touches: MIA-Kokoro (package data, default directories, loading of more than one directory), MIA's pin and lock, `skills/`, `library/`, readers of the moved files and their tests
- Unchanged: MIA's model requests, results, record readings and replays (TC-KOK-010, 011, 017)
- After it: the affected part of the parent's Verify is repeated, before KOKORO merges into `goal/v4`

## Open for the owner before the plan gate
- DEP-6: done, commit `94813f4` (D-1031).
- The substitute for the current-state deployment and "no feedback slices of their own" (both proposals).
- D numbers: done, D-1025 to D-1031 (`../../review-log.md`).
- The Agreement boxes in `goal.md`, then the subgoal records SEAMS, FOLDER, REPO; `decomposition.yaml` entries for IF-406 to 411 now or at REPO (`A-321-note.md`).
- `Status:` of `test-spec.md` and `test-requirements.md`.
