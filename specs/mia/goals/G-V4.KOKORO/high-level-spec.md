# High-Level Specification: G-V4.KOKORO – MIA-kokoro, the agent core as a part of its own

**Status:** Draft (Plan step 1a, 2026-12-13), for the owner's review
**Top-level spec:** `top-level-spec.md` (FR-112 to FR-121, NFR-027 to NFR-030, NFR-034, STAB-005, STAB-006; approved 2026-12-11 with FR-121 and the relaxed FR-114 confirmed 2026-12-13 (D-976); NFR-034 added by D-977 and still to confirm)   **Owner:** Stefan Reiterer   **Date:** 2026-12-13
**Basis:** goal and scope `goal.md` (step 0 decided, D-976 to D-978); Explore's decisions D-960 to D-975; the architecture preview (`architecture-preview.md`, `.sysml`, D-969, D-970); prototype round 01 on `prototype/g-v4.kokoro` (head 47fc9b3b; `rounds/01/`: report, validation, `decomposition.yaml`, `import_scan.py`); `findings.md` (18 findings). This HLS is for the whole of KOKORO; the three subgoals take their scope from it. KOKORO changes how MIA is cut, not what she does (D-964): no behaviour change, the fixes of findings 1, 7 and 9 are goals of their own.

## 1. Big parts and technology
KOKORO adds one new part, the core, by moving and cutting what exists. It adds no new technology: the core is Python 3.12 as MIA is, with the same libraries (Flask only in the optional graph web part, psycopg 3 for PostgreSQL). The one addition is the **tools of the quality standard** (DEP-5), which the owner has to approve (Q-1). The agent view of `agent-app` is not changed: KOKORO adds no prompt, skill or model step; the eval harness and the model access move into the core unchanged (OC-1).

| Part (node, as proposed by the preview) | Purpose in KOKORO | Technology | New / existing | Decided in |
|---|---|---|---|---|
| K-core, package `mia_kokoro` (today N-3, N-2.3 with the edit semantics of `graph_api_v2`, N-2.4 with the generic tools, N-4.1, N-6) | storage layer and backends, the core tables, table registration per agent, model access and the turn queue, graphs and rules, both runners, toolbox and trust, context graphs and their builder as a service, the evaluation harness, run log and replay, one set-up call | Python 3.12 | existing code, moved and cut (seams) | D-962, D-965, D-966, D-969 |
| K-graphweb (today `graph_api_v2`, `graph_api`, `graph_app`), optional part of the core | the graph and build routes and the graph pages, behind the agent's access check, no accounts | Flask, the vendored page modules | existing, moved | D-963 |
| K-mia (today N-2.2, N-2.5 and her skills and data) | everything that makes her MIA: persona, behaviour, `Communicator`, her tables, her speech rules and scorers, passed in as one `AgentParts` | Python | existing, adapted to the boundary | D-973 |
| K-web (today N-1, N-2.1 without the graph routes, N-4.2) | transport, sessions, sockets, accounts, presets, character, start-up; mounts the graph web part behind her login | Flask | existing, untouched apart from the wiring | D-968 |
| K-hello (a minimal second agent) | proves FR-112 and NFR-029; stays a small example of the core | Python | new, small | D-975 |
| The database server | outside every agent, like the model server; the core holds only the connector | PostgreSQL 16 | existing | D-971 |

The cut and the ten ports of the core's boundary (Setup, Registration, Run, Graphs, Context, Evaluation, Store, DatabaseServer, ModelAccess, AccessCheck) are in `architecture-preview.md`; step 2 installed them as `specs/mia/model/MIA_Nodes.sysml` (a supplement of `architecture.sysml`, today's node tree with ports and connections plus the cut); the IF numbers come from the register in step 4, and `decomposition.yaml` gets the new interfaces and the per-module code paths then (owner 2026-12-13).

### Key decisions and alternatives
| Decision | Alternatives considered | Rationale | Record |
|---|---|---|---|
| The core is a package that agents import in their own process | a service with its own interface | one program, no second process to run, test and secure; trust rules stay in-process (HR-007) | D-962 |
| The core carries the graph pages as an optional web part, with the agent's access check handed in | the pages stay MIA's; the core keeps accounts | any agent gets the pages; the core still knows no account (HR-010) | D-963 |
| The import name is `mia_kokoro` | `kokoro` (also the voice engine's name, finding 17d) | no clash with the voice | D-966 |
| One `AgentParts` value per agent, no module globals | MIA's parts loaded by name as the default registration | two agents in one program must not share parts; protected tests that use the default are amended (Plan, step 5) | D-973 |
| The database server outside every agent; own records per agent name space, core records shared | one store per agent; MIA's tables in the core | FR-121; MIA's records keep their names, no conversion (FR-118) | D-971, D-972 |
| Quality work inside KOKORO is structure-only and applies to all code that moves into `mia_kokoro` | quality as a later goal; only new code | the files are touched anyway when they move; a defect found becomes a finding, never a fix here | D-977, D-964 |
| Stage 1 is a folder in the MIA repository, stage 2 the repository MIA-Kokoro; SEAMS is the first slice of stage 1 | SEAMS as a third stage | the riskiest part is checked before any file moves | D-756 (3), D-978 |
| "Identical" is shown by comparing model requests and replay on a scripted model, not by unit tests alone | unit tests as proof; the real model | the real model is not bit-repeatable (finding 12) | D-961, D-882 |

## 2. Dependencies
| ID | Kind | What | Pin / version | Why we need it | If it fails or changes | Used by | Update policy | Contract tests (what we rely on) |
|---|---|---|---|---|---|---|---|---|
| DEP-1 | tool | Python | 3.12 (venv `/home/maldun/prog/Python/venvs/mia312`) | the whole core | as MIA | HR-001 to HR-014 | compatible range 3.12 to < 3.15 | the whole test suite on 3.12 |
| DEP-2 | library | Flask | as `requirements.txt` | the optional graph web part only | the core's own checks run without it (HR-004) | HR-004, HR-010 | as today | the IF-104 suites |
| DEP-3 | service | PostgreSQL 16 with psycopg 3; podman for the throw-away test server | postgres:16 (local image, never pulled); psycopg as `requirements-db.txt` | the shared store of FR-121 | the tests on PostgreSQL skip with a message | HR-002, HR-008, HR-009, HR-015, HR-016 | exact image, psycopg as today | IF-102 contract suite (`tools/contract_postgres.sh`) |
| DEP-4 | interface | the model provider behind IF-103 (ModelAccess), with the scripted fake model server of the test suite as the provider of every check of the core | as in the repository; no model, no model server and no model pin is a dependency of the core | the core takes any provider that meets IF-103, so another agent can use another model or server (owner, 2026-12-13) | the core's checks run on the fake server; nothing of the core waits for a real model | HR-002, HR-015, HR-016 | as today | IF-103 contract suite |
| DEP-5 | tools (dev only) | the quality tools of the standard: formatter, linter, two type checkers, complexity and constants checks, secret scan, dependency audit (names and versions as the implementation skill lists them) | approved by the owner 2026-12-13 (D-978 (6)): ruff, pyright, ty, complexipy, bandit, gitleaks, pip-audit, autopep8, pip-tools; exact versions pinned with hashes in the first task (`requirements-dev.txt`), shown to the owner before they are installed | OC-3 | the gate cannot run; OC-3 is not decided | HR-012, HR-017 | exact pin with hashes; updated only by the owner | each tool run on a file with a known finding (the gate catches it) |
| DEP-6 | process | the revised implementation skill and its conventions (`my-claude-skills`, installed 2026-12-13) | the skills repo commit at the plan gate, recorded in `plan.md` | the written standard of HR-012 | the standard changes under the work; a later change is adopted by an amendment | HR-012, HR-017 | pinned per goal | – |
| DEP-7 | tool | Node.js (`node --test`) | as installed (VIEW's DEP-7) | the page module checks of the graph web part | as today | HR-010 | as today | `tests/js/*.test.mjs` |
| DEP-8 | repository | https://github.com/maldun/MIA-Kokoro.git, branch `main` | one commit at `d16365bf`; nothing pushed before stage 2 | stage 2 | stage 2 waits; stage 1 holds | HR-001, HR-011, HR-019 | the owner pushes; MIA names a tag or commit (HR-011) | the HR-015 comparison against the named version |
| DEP-9 | interface | the interfaces of the record that the core provides or consumes: IF-102, IF-103, IF-104, IF-105, IF-106, IF-107, IF-202, IF-203, IF-301, IF-302, IF-401, IF-402 | as in `specs/mia/decomposition.yaml` | what the core is made of | the contract suites fail | HR-006 to HR-010, HR-014 | frozen; the core's new boundary ports get new IF numbers in step 4 | the contract suites and mocks of each |

Ollama and the model pins are MIA's dependencies, not the core's (owner, 2026-12-13): the core is checked on the scripted model, and MIA's own runs show it on the real one.

One new dependency (DEP-5), one new repository (DEP-8) and one new part. DEP-6 is a process pin, not a library.

## 3. High-level requirements

Hard bounds: **none proposed.** No user task of KOKORO depends on a time limit, and MIA behaves as before (OC-1); the prototype found no bound. Proposed to the owner as Q-6.

### Shape of the core (FR-112, FR-114, FR-115, NFR-027)

### HR-001 – The core is a Python package of its own, used in the same program
- Kind: constraint
- Parent: FR-112, FR-119
- Text: The core shall be the Python package `mia_kokoro`, which an agent imports and calls in its own process, without a service of its own between them.
- Rationale: D-962 (agents use the core in the same program), D-966 (the import name); stage 1 puts it in a folder of the MIA repository, stage 2 in the repository MIA-Kokoro (D-756 (3)).
- Depends on: DEP-1, DEP-8
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-002 – One set-up call builds the core's services
- Kind: rule
- Parent: FR-115
- Text: When an agent calls the core's set-up with its settings (store, model, paths, which parts are on), the core shall return its services ready to use, and the agent shall not construct any of them itself.
- Rationale: Finding 5: today `web_app.py` builds every object at import time; a second agent would copy that wiring. The prototype's `kokoro_setup.build` shows it works (round 01).
- Depends on: DEP-1, DEP-3, DEP-4
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-003 – An agent hands in what is its own as one value
- Kind: rule
- Parent: FR-114
- Text: The core shall take everything an agent brings (its name, record tables, functions, the targets of its evaluations) as one `AgentParts` value handed to the set-up, and shall hold no agent's parts in a module-level variable.
- Rationale: D-973: no globals, so two agents in one program do not see each other's parts. Protected tests that rely on the old module-level default are amended in Plan (an amendment the owner installs, never the agent).
- Depends on: DEP-1
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-004 – The core imports nothing of MIA and nothing of the web interface
- Kind: constraint
- Parent: NFR-027
- Text: The code of `mia_kokoro` shall not import, directly or through a function body, any module of MIA's agent or web part, nor Flask outside the optional graph web part.
- Rationale: NFR-027; D-968 (nodes are closed systems). The import scan of the prototype found 47 modules free of MIA and web modules in round 01 and still shows the known holes of HR-005.
- Depends on: DEP-1
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-005 – A default that names MIA can be replaced by every agent
- Kind: rule
- Parent: FR-114
- Text: Where the core has a default that names MIA (a user name, an author, a fallback text), it shall take the value from the agent's settings, and a second agent that replaces it shall see none of MIA's defaults.
- Rationale: D-974: FR-114 is relaxed so that such a default may stay when every agent can replace it.
- Depends on: DEP-1
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### Behaviour and stored data (FR-116 to FR-118, FR-120, FR-121, NFR-028)

### HR-006 – One implementation of the graph edit semantics
- Kind: rule
- Parent: FR-116
- Text: The core shall hold the one implementation of the rule check, derive, apply, playback and restore of a graph change, and the graph routes of the web part shall translate to it and add no rule of their own.
- Rationale: Finding 2: the edit semantics live in the web module `graph_api_v2`; FR-116 asks for the same result whoever asks. The prototype's `same_change_both_ways.py` shows route and core give the same version, refusal and record.
- Depends on: DEP-1, DEP-9
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-007 – The trust rules and their reach are the same for every agent and are stated
- Kind: rule
- Parent: FR-117, NFR-030
- Text: The core shall apply its trust rules (trusted, untrusted, the internet rule, the budgets) to every agent, shall let an agent switch trusted code off, and its description shall say that a transform the owner marks trusted runs with the agent's own rights.
- Rationale: Finding 8: trusted transforms run with `exec` in the process (SC-09, accepted for MIA, CON-6 trusted users). The property is stated, not changed (D-964).
- Depends on: DEP-1, DEP-9
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-008 – Everything stored before the separation is read unchanged
- Kind: rule
- Parent: FR-118
- Text: The core shall read every record written before the separation under its old name and in its old form, and shall convert nothing.
- Rationale: FR-118; STAB-005. The store layout and the table names do not change in KOKORO (finding 1 is a goal of its own, D-964).
- Depends on: DEP-1, DEP-3, DEP-9
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-009 – Several agents on one store, each with its own records
- Kind: rule
- Parent: FR-121
- Text: When more than one agent uses one store, the core shall keep each agent's own records (the same kind and name for different agents) apart under the agent's name space, share the core records (graphs, versions, edit records, trust marks, context graphs), and deliver a change notice of an agent's own records to that agent only.
- Rationale: D-972 (MIA's records keep their names through a default name space) and D-971 (the database server sits outside every agent; the core holds only the connector).
- Depends on: DEP-3, DEP-9
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-010 – The graph pages are an optional part that takes the agent's access check
- Kind: rule
- Parent: FR-120
- Text: Where an agent switches the graph web part on, the core shall serve the graph pages and routes behind the agent's own check of who may read and who may change, and the core shall keep no accounts.
- Rationale: D-963; the declared port AccessCheck is the one arrow from the core to the agent. The web part keeps IF-104 and IF-106 unchanged (graph-pages-walkthrough.md).
- Depends on: DEP-2, DEP-9
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### Version, quality and description (FR-119, NFR-034, NFR-029)

### HR-011 – MIA names the version of the core she uses
- Kind: rule
- Parent: FR-119
- Text: After stage 2, MIA shall name one version of the core by a tag or commit of the repository MIA-Kokoro, and shall move to another only by an owner's decision recorded in the repository.
- Rationale: FR-119; the repository https://github.com/maldun/MIA-Kokoro.git, branch `main`; only the owner pushes.
- Depends on: DEP-8
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-012 – One written quality standard with automatic checks, and only the named exceptions
- Kind: constraint
- Parent: NFR-034
- Text: The code of `mia_kokoro` shall meet the standard of the implementation skill's 'Readable code' and 'Secrets and secure coding' sections as installed on 2026-12-13, as set down in the configuration files of the repository, and the checks of DEP-5 shall run on it in every task and in Verify without a raised limit, a suppression comment or an excluded file, other than the per-file exceptions of amendment A-368 and the run of a trusted transform's code as a function object in `mia_kokoro/toolbox.py` (amendment A-370).
- Rationale: D-977 and OC-3. The standard is the skill's, not ours to invent; the configuration files (formatter, linter, type checkers, complexity limits, constants check) are protected from agent edits (the skill's deny rules), so the owner installs them in an amendment.
- Note: none of the tools of DEP-5 is installed on this host or in the venv yet; adding them is a dependency the owner approves (CLAUDE.md), see Q-1.
- Depends on: DEP-5, DEP-6
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13; A-395 2026-12-26: the exceptions of A-368 and A-370 named, as in OC-3 and REQ-KOK-046 (Verify F-7)

### HR-013 – A description of the core that is enough to build an agent
- Kind: rule
- Parent: NFR-029
- Text: The core shall come with a developer description of its set-up, its registration, its ports and its trust property, and its examples shall run as written.
- Rationale: NFR-029; the prototype's `developer-description.md` and `graph-pages-walkthrough.md` are the start (D-975).
- Depends on: DEP-1
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-014 – Recorded runs replay after the separation
- Kind: rule
- Parent: NFR-028
- Text: The core shall replay a run recorded before the separation to the same result, and shall name a run that was not replayable before as such.
- Rationale: NFR-028; research §9: the real model is not bit-repeatable and chat texts are not stored by default, so only runs with stored texts replay.
- Depends on: DEP-1, DEP-9
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-015 – Measure: OC-1, MIA behaves identically
- Kind: measure
- Parent: FR-113, FR-116, FR-118, NFR-028, STAB-005
- Text: After each stage, MIA on the separated core shall give the same results as before it for the same inputs, models and stored graphs.
- Method: On a scripted model (deterministic replies, the fake model server of the test suite) a fixed set of MIA scenarios (chat turns, each skill, a workflow run, a graph change, a context build, an evaluation run) runs before the separation (on `goal/v4` at the cut) and after each stage; the model requests (messages, schema, profile, options) and every result and record are written to files and compared byte for byte; recorded runs with stored texts are replayed with `tools/run_explain.py reproduce`; all protected suites run read-only one file at a time. A real model is used only indirectly, through MIA (Ollama with her pinned models, her own dependency), for a smoke run; a real run never decides (D-882, D-884, D-885).
- Metric: 0 differences in the model requests and results of every scenario; every replayable recorded run gives its recorded result; 0 protected tests changed except by the amendments of Plan; the number of scenarios is set in step 3 from the corpus of recorded runs (a guess until then: at least one per skill and per route group).
- Rationale: FR-113 says identical (D-961); research §9 shows why only a scripted model, replay or the model calls can show it.
- Reference: Fedora host, Python 3.12, the fake model server, a throw-away files store and a throw-away postgres:16 (DEP-3).
- Detail in: the test requirements of KOKORO.SEAMS (step 3); reused unchanged by FOLDER and REPO
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-016 – Measure: OC-2, a second agent on the core alone
- Kind: measure
- Parent: FR-112, FR-115, FR-117, FR-120, FR-121, NFR-029, NFR-030
- Text: A minimal second agent shall run workflows, read and change graphs, build and read a context graph, evaluate and open the store on the core alone, beside MIA, on one store.
- Method: The 'Hello Agent' of the prototype (`hello_agent.py`, six steps, a scripted model) as K-hello, run with and without MIA in the program; an agent (fresh context, no MIA code, only the developer description of HR-013) builds a second minimal agent; a check that the optional graph web part serves a second agent's graphs behind its own check; a check that a transform marked trusted by one agent is not trusted by the other.
- Metric: 6 of 6 steps pass for the hello agent; 0 records of MIA seen by it and 0 of its own seen by MIA for the same kind and name; the fresh-context agent succeeds without reading MIA's code (one run at stage 1 and one at stage 2, each with a different fresh agent); 0 questions to the owner.
- Rationale: OC-2 and NFR-029's outcome; FR-121's outcome.
- Reference: as HR-015; Flask test client for the web part.
- Detail in: the test requirements of KOKORO.FOLDER (step 3)
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-017 – Measure: OC-3, the quality gate is clean
- Kind: measure
- Parent: NFR-034
- Text: The code of `mia_kokoro` shall pass every automatic check of the standard with no finding, no raised limit and no exception other than the per-file exceptions of amendment A-368 and the run of a trusted transform's code as a function object in `mia_kokoro/toolbox.py` (amendment A-370).
- Method: The checks of DEP-5 with the repository's configuration (formatter in check mode, the linter with its rule families for docstrings, types, security and constants, two type checkers, the complexity and size limits, the constants check, the secret scan, the dependency audit) run on `mia_kokoro` in every task, in Verify and again at stage 2 in its own repository. Plan records the finding counts of the code to be moved (the baseline) before any change; the characterization checks of HR-015 stay green after every refactoring commit (structure only, D-977); `refactor_check.py` shows that no check file changed.
- Metric: 0 findings in each tool; 0 suppressions beyond those of A-368 and A-370; 0 limits raised against the configuration the owner installed; the baseline counts recorded in step 4 and the counts after each slice reported against them.
- Rationale: OC-3 and D-977; how many findings there are today is unknown until the tools run (Q-2).
- Reference: as HR-015, plus the tools of DEP-5 at their pins.
- Detail in: the test requirements of KOKORO.FOLDER and KOKORO.SEAMS (step 3)
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13; A-395 2026-12-26: the exceptions of A-368 and A-370 named, as in OC-3 and REQ-KOK-046 (Verify F-7)

### HR-018 – Measure: OC-4, nothing of the core changes with MIA or the web page
- Kind: measure
- Parent: FR-114, NFR-027
- Text: A change or removal of MIA's persona, chat, voice, character or web page shall need no change in the core, and the core's own checks shall still run.
- Method: The import scan (static, with imports inside functions, and at run time after the hello agent ran: no loaded module of MIA, Flask or the voice) on the core's closure; the core's own test suite run in a tree from which MIA's agent and web modules were removed; the check that a default naming MIA is replaced by a second agent's settings (HR-005).
- Metric: 0 imports of an MIA or web module in the closure; 100 % of the core's own tests run and pass without MIA's modules; 0 MIA defaults seen by the second agent.
- Rationale: NFR-027's outcome and FR-114's relaxed outcome (D-974).
- Reference: as HR-015; the scan `import_scan.py` of round 01.
- Detail in: the test requirements of KOKORO.SEAMS (step 3)
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-019 – Measure: OC-5, MIA runs on exactly the named version
- Kind: measure
- Parent: FR-119, STAB-005
- Text: After stage 2, MIA shall run on exactly the version of the core she names and shall move to another only on purpose.
- Method: A check that the installed core's version equals the one named in MIA's repository; HR-015's comparison run against the pinned version; a check that a newer commit of MIA-Kokoro does not change what MIA runs until the owner changes the named version; a recorded run of the earlier version replays.
- Metric: installed version equal to the named one in 1 of 1 checks; 0 differences as HR-015; 0 unrequested version moves.
- Rationale: OC-5 and STAB-005 after an update.
- Reference: as HR-015, plus a local clone of the repository MIA-Kokoro (nothing is pushed before stage 2).
- Detail in: the test requirements of KOKORO.REPO (step 3)
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

### HR-020 – Measure: STAB-006, a rebuilt core keeps the accepted results
- Kind: measure
- Parent: STAB-006
- Text: A core module rebuilt from the specification by a fresh agent without the code shall keep MIA's accepted results.
- Method: At the end of KOKORO.REPO a rebuild run by the binding rules of M52 (`dev-workflow/references/binding.md`): one core module of the owner's choice is removed, rebuilt from the fixed requirements, the contract suites and the accepted cases by a fresh agent that has not seen the module, and HR-015's comparison is run again.
- Metric: 0 differences as HR-015 after the rebuild; the fixed requirements that the rebuild had to be told twice are listed for the binding map.
- Rationale: STAB-006; decided in Validate against the STAB items (binding).
- Reference: as HR-015.
- Detail in: the binding map and the test requirements of KOKORO.REPO (step 3)
- Status: Approved
- History: Drafted 2026-12-13 (Plan step 1a); Approved in batch in Emacs on 2026-12-13

## 4. Split proposal
### Nodes (decomposition)
New nodes, as the preview and the prototype's `decomposition.yaml` cut them: K-core (with K-graphweb as an optional part), K-mia, K-web, K-hello; nodes are closed systems and talk only through their interfaces (D-968). The tree of `specs/mia/decomposition.yaml` and the folders of the old nodes N-1 to N-6 stay as they are through SEAMS and FOLDER (owner 2026-12-13): `decomp_check.py` requires a node's folder below its parent's, so a re-parenting would move 100 requirement files and change 226 citing files, 34 of them protected. The cut lives in the model (`MIA_Nodes_Cut`) and in the goal records; the new interfaces and the per-module code paths enter `decomposition.yaml` by the amendments of step 4 (a protected file, drafted under `specs/mia/amendments/`, never installed by the agent), and the folders move once, at REPO, when the core's specification leaves with the core. The interfaces that change or appear: the ten ports of the core's boundary, with IF numbers from the register, contract suites and mocks decided by the parent first (step 4).

### Goals and subgoals
| Proposed goal / subgoal | Outcome it delivers | Top-level items | Why this cut | How it is checked |
|---|---|---|---|---|
| G-V4.KOKORO.SEAMS (first slice of stage 1, no file moves) | nothing visible: MIA as before, the core no longer reaches into MIA or the page | FR-113 to FR-116, NFR-027, NFR-028, (NFR-034 on the code it changes) | the riskiest part; checkable before anything moves | HR-015 (comparison), HR-018 (import scan), HR-017 on the changed code |
| G-V4.KOKORO.FOLDER (stage 1) | another agent can be built on the core inside MIA's repository; the moved code meets the standard | FR-112, FR-117, FR-118, FR-120, FR-121, NFR-029, NFR-030, NFR-034, STAB-005 | OC-2 shown with the hello agent | HR-016, HR-017, HR-015 |
| G-V4.KOKORO.REPO (stage 2) | the core lives in MIA-Kokoro, MIA names the version she uses | FR-119, STAB-005, STAB-006, NFR-034 held again | the owner's push and a repository of its own | HR-019, HR-020, HR-017, HR-015 |

Expected slices of FOLDER, one per moved part, each moved, tidied and behaviour-checked together (D-978): Store, Model access, Graphs and rules, Run and toolbox, Context, Evaluation and generic tools, Graph web part, Set-up. The quality baseline (HR-017) is recorded in step 4, before any slice.

## 5. Integration with the existing system
- Changed: the modules of the core (moved and cut, not rewritten); `web_app.py` (it calls the set-up instead of building the services); `storage.py`, `core.py`, `harness.py`, `workflow_library.py` (the seams of findings 2, 3, 4, 6); `graph_api_v2.py` (the edit semantics move out, the routes stay and translate); `record_tables.py`, `agent_registry.py` (MIA registers as an agent).
- Unchanged: the store layout, the table names, IF-101, IF-104 and IF-106 content, MIA's own skills and library data (chat, memory, speech rules, voice lines, behaviours), the character and the voice. Voice and character are MIA's for certain: the core calls no voice or character module, they reach a run only through the functions the agent hands in (research §6). Not every skill file and library entry is MIA's, however: the files the core's own parts use (the context builder's `context_build*.md`, the generic checks, extraction and verification skills, `library/source_trust.json`) are generic, and which of them travel with the core is open (Q-7).
- Protected tests: 158 files set `sys.path` and about 71 import by plain name (finding 11). Stage 1's move needs **one amendment** for the protected imports (FOLDER); the D-973 amendment (no module globals) is drafted in step 5; both are installed by the owner.
- **CHATPIPE** (and EMOTION, RECORD, LEARN) come after KOKORO's two stages (owner 2026-12-05). The chat path (findings 18 to 20 of the validation: FB-018 to FB-020) is touched by both; whichever work reaches `goal/v4` second takes the other in first.
- Current-state deployment: the living MVP `mia-live` is refreshed after each merge into `goal/v4` (D-750); KOKORO's slices reach it as they merge. Its owner-side data stays untouched.

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| Q-1. The tools of the quality standard (DEP-5) are not installed on this host or in the venv, and `requirements.txt` has none | OC-3 cannot be decided; CLAUDE.md says no dependency without approval | **tools approved by the owner 2026-12-13 (D-978 (6));** still to do: the exact pins with hashes (`requirements-dev.txt`, shown to him first) and the configuration files (`ruff.toml`, `pyrightconfig.json`, complexity and constants settings), which are protected, so he installs them as an amendment |
| Q-2. The baseline of findings is unknown until the tools run | OC-3 may be far from zero; the cost of the slices is not estimable | step 4 first task: run the tools read-only on the code to be moved and record the counts; the slice cut is checked against them; if the baseline is far larger than a sitting per part allows, propose a split (FOLDER.QUALITY) |
| Q-3. "Identical" without bit-repeatable models | OC-1 could not be decided | HR-015: scripted model, request comparison, replay (D-961); a real run only as a smoke |
| Q-4. HIDDEN: N-2.2 `Communicator` calls the model directly, but IF-103 is declared for N-2.4 only | either an interface is missing or the chat should go through N-2.4 (touches CHATPIPE) | **decided (owner 2026-12-13):** one ModelAccess port of the core that the runner and MIA's `Communicator` both use; the chat behaves as before (OC-1); routing the chat through the runner stays CHATPIPE's |
| Q-5. The moved code may hide defects (finding list 1, 7, 9) | a quality fix could change behaviour and break OC-1 | D-964, D-977: structure only; findings written down; characterization checks before each refactoring |
| Q-6. Hard bounds | – | none proposed (section 3); the owner confirms |
| Q-7. Which skill files and library entries are generic and travel with the core (the context builder's skills, the generic checks and verification skills, the source-trust list), and which stay MIA's | the core could not build a context graph or check a claim for a second agent without them; a wrong cut moves MIA's behaviour (OC-1) | step 2 lists every file of `skills/` and `library/` with its owner part from the code that loads it, as the first item of the reuse map; the owner decides the list; default: files used only by a core-owned part go with the core as its default library, an agent may replace them |
| Quality slices as unsupervised tasks (D-978) | any amendment inside a slice stops it | the plan states which tasks are such slices and what stops them (step 5) |
| 160+ protected test files need path changes at the move | a long amendment, a risk of a wrong one | one script-driven amendment with a before-and-after run of every protected suite |

## Approval
Reviewed item by item with the owner (review log: `../../review-log.md`). The approval of the whole document is the owner's: tick the box (in Emacs `C-c C-c` on the line) or say so in the chat; the agent then sets the status to Approved and never before.

- [X] Approved by maldun (owner). Date: 2026-12-13
