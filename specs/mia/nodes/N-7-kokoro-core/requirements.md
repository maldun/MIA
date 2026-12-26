# Requirements: MIA-kokoro core (N-7, high level)

**Parent:** `specs/mia/requirements.md` (top level N-0)   **Decomposition:** `specs/mia/decomposition.yaml`   **Status:** Draft (A-376, 2026-12-25)

The core installed in MIA as one commit of MIA-Kokoro (D-1032, D-1037). This file holds only its interfaces towards MIA and the database server; what the core
does is required below, moved here from goal G-V4.KOKORO (A-391, A-394). Top-level spec (FR-112 to FR-121, NFR-027 to NFR-030, NFR-034, STAB-005, STAB-006) and
high-level spec (HR-001 to HR-020): `specs/mia/goals/G-V4.KOKORO/top-level-spec.md` and `high-level-spec.md`.

## Requirements

### IF-406 – Core set-up
- Level: high   Subject: KokoroCore
- Text: The core shall provide an agent with the set-up interface IF-406 as specified in contracts/IF-406-core-setup.md (one call builds the core's services from the agent's settings).
- Rationale: interface between sibling nodes, decided by N-0 (decomposition.yaml; A-376, D-1031, D-1038); refines FR-112, FR-115 of goal G-V4.KOKORO
- Parent: NFR-8
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract checks of test_if_406_core_setup.py pass against the mock (stage 1) and the provider (stage 2)
- Verified by: TC-IF-406-01..04
- Status: Approved
- History: A-376 (2026-12-25); Approved in batch in Emacs on 2026-12-25

### IF-407 – Agent registration
- Level: high   Subject: KokoroCore
- Text: The core shall take an agent's own parts through the registration interface IF-407 as specified in contracts/IF-407-agent-registration.md (tables, functions, scorers and texts, one name space per agent).
- Rationale: interface between sibling nodes, decided by N-0 (decomposition.yaml; A-376, D-1031, D-1038); refines FR-114, FR-121 of goal G-V4.KOKORO
- Parent: NFR-8
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract checks of test_if_407_agent_registration.py pass against the mock (stage 1) and the provider (stage 2)
- Verified by: TC-IF-407-01..04
- Status: Approved
- History: A-376 (2026-12-25); Approved in batch in Emacs on 2026-12-25

### IF-408 – Context graphs
- Level: high   Subject: KokoroCore
- Text: The core shall provide an agent with the context-graph interface IF-408 as specified in contracts/IF-408-context-graphs.md (build, confirm and read context graphs).
- Rationale: interface between sibling nodes, decided by N-0 (decomposition.yaml; A-376, D-1031, D-1038); refines FR-112 of goal G-V4.KOKORO
- Parent: NFR-8
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract checks of test_if_408_context_graphs.py pass against the mock (stage 1) and the provider (stage 2)
- Verified by: TC-IF-408-01..04
- Status: Approved
- History: A-376 (2026-12-25); Parent FR-37, FR-40 to NFR-8 (finding F-3, 2026-12-25); Approved in batch in Emacs on 2026-12-25

### IF-409 – Model access
- Level: high   Subject: KokoroCore
- Text: The core shall provide an agent with the model-access interface IF-409 as specified in contracts/IF-409-model-access.md (profiles as a value and one turn queue).
- Rationale: interface between sibling nodes, decided by N-0 (decomposition.yaml; A-376, D-1031, D-1038); refines FR-112, FR-115 of goal G-V4.KOKORO
- Parent: FR-8
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract checks of test_if_409_model_access.py pass against the mock (stage 1) and the provider (stage 2)
- Verified by: TC-IF-409-01..04
- Status: Approved
- History: A-376 (2026-12-25); Approved in batch in Emacs on 2026-12-25

### IF-411 – Database server (external)
- Level: high   Subject: KokoroCore
- Text: The core shall use the shared database server only through the interface IF-411 as specified in contracts/IF-411-database-server.md (shared records, notices and one version per write).
- Rationale: interface between sibling nodes, decided by N-0 (decomposition.yaml; A-376, D-1031, D-1038); refines FR-121 of goal G-V4.KOKORO
- Parent: CON-7, NFR-8
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract checks of test_if_102_storage.py against the server pass against the mock (stage 1) and the provider (stage 2)
- Verified by: TC-IF-411-01..03
- Status: Approved
- History: A-376 (2026-12-25); Approved in batch in Emacs on 2026-12-25

# Low level: what the core does (from goal G-V4.KOKORO)

## Terms
| Term | Meaning |
|---|---|
| core | the Python package `mia_kokoro`: what MIA and any other agent use, without MIA's persona, chat, voice, character or web page |
| agent | a program that uses the core in its own process: MIA, the hello agent |
| AgentParts | the one value an agent hands to the set-up: its name, record tables, functions and evaluation targets (IF-407) |
| name space | the agent's name as the prefix of its own records on a shared store; the empty name space keeps the plain table names (MIA, FR-118) |
| own record, core record | a record of a table an agent registered, kept apart per agent; a record of a table of the core (graphs, versions, edit records, trust marks, context graphs), shared |
| set-up | the one call that builds the core's services from settings and parts (IF-406) |
| graph web part | the optional part of the core that serves the graph pages and routes behind the agent's access check (IF-410) |
| model turn | the one place in the queue of calls to the model server; a chat call is served before background calls (IF-409) |

## Groups
| Order | Group | What it covers | Review | Requirements |
|---|---|---|---|---|
| 1 | SU | Set-up: One call builds the services from the settings and the agent's parts; wrong settings open nothing; builds share nothing; the store setting (HR-002, HR-003; IF-406) | accept – internal wiring, shown by contract checks | REQ-KOK-001, REQ-KOK-002, REQ-KOK-003, REQ-KOK-004, REQ-KOK-005 |
| 2 | RG | Registration and name spaces: An agent's parts as one value; refused clashes; own records apart per agent, core records shared; MIA keeps her names; notices (HR-003, HR-008, HR-009; IF-407, IF-411) | discuss – MIA's stored data and several agents on one store (users of the store feel it) | REQ-KOK-006, REQ-KOK-007, REQ-KOK-008, REQ-KOK-009, REQ-KOK-010, REQ-KOK-011, REQ-KOK-012, REQ-KOK-013, REQ-KOK-014, REQ-KOK-015 |
| 3 | CX | Context graphs: Build, confirm, read with budget and order; refused builds; plain failures (HR-006; IF-408) | accept – shown by contract checks | REQ-KOK-016, REQ-KOK-017, REQ-KOK-018, REQ-KOK-019 |
| 4 | MA | Model access: Chat and usage, an unreachable server, chat before background, profiles as one value (HR-002; IF-409) | accept – shown by contract checks | REQ-KOK-020, REQ-KOK-021, REQ-KOK-022, REQ-KOK-023, REQ-KOK-024, REQ-KOK-025 |
| 5 | AC | Access check of the graph web part: The owner writes, others read, no account, the agent decides who is owner, no accounts in the core (HR-010; IF-410) | discuss – what users of the graph pages observe | REQ-KOK-026, REQ-KOK-027, REQ-KOK-028, REQ-KOK-029, REQ-KOK-030 |
| 6 | ED | Edit semantics: One implementation, the same refusals for every caller, no web module in the library (HR-004, HR-006; IF-203 v5) | discuss – what a user of the graph pages and a second agent observe | REQ-KOK-031, REQ-KOK-032, REQ-KOK-033 |
| 7 | IM | Independence and defaults: One package in the same process, no import of an agent or web module, no Flask outside the graph web part, MIA's defaults replaceable, the core's tests run without MIA (HR-001, HR-004, HR-005, HR-018) | accept – internal structure, shown by the import scan | REQ-KOK-034, REQ-KOK-035, REQ-KOK-036, REQ-KOK-037, REQ-KOK-038, REQ-KOK-039 |
| 8 | DA | Stored data, replay and trust: Old records read unchanged, recorded runs replay, the trust rules for every agent, the trust property in the description (HR-007, HR-008, HR-014) | discuss – what the owner's stored data and security observe | REQ-KOK-040, REQ-KOK-041, REQ-KOK-042, REQ-KOK-043, REQ-KOK-044, REQ-KOK-045 |
| 9 | QV | Quality, description and version: The DEP-5 checks run clean, the configuration is protected, the developer description and its examples, one named version of the core (HR-011, HR-012, HR-013) | discuss – the owner's standard and the version rule | REQ-KOK-046, REQ-KOK-047, REQ-KOK-048, REQ-KOK-049, REQ-KOK-050, REQ-KOK-051 |

## Group SU – Set-up

### REQ-KOK-001 – Services from one set-up call
- Level: low   Subject: KokoroCore
- Group: SU
- Text: When an agent calls the set-up with its settings and its parts, the core shall return its services ready to use.
- Rationale: refines HR-002: no agent builds a service itself (finding 5); IF-406 golden 1.
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: on a scripted model and an agent with one table `notes`: the services run a skill (answer "hello") and put a record (version 1) (exact)
- Verified by: TC-IF-406-01
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-002); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-002 – A wrong store setting opens nothing
- Level: low   Subject: KokoroCore
- Group: SU
- Text: If the settings name a database store without an address, or a store that is neither files nor database, then the core shall refuse them with a ValueError before it opens anything.
- Rationale: refines HR-002; IF-406 golden 2: a half-built core is worse than none.
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: settings {store: database} and {store: tape}: a ValueError each; no file, connection or thread exists afterwards (exact)
- Verified by: TC-IF-406-02
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-002); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-003 – Two builds share nothing
- Level: low   Subject: KokoroCore
- Group: SU
- Text: When two services are built in one process, the core shall keep each build's functions, tables and state apart from the other's.
- Rationale: refines HR-003: no module-level variable holds an agent's parts (D-973); IF-406 golden 3.
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: two builds with agents "ping" and "pong": the first sees only "ping", the second only "pong" (exact)
- Verified by: TC-IF-406-03
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-003); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-004 – A table named like a core table is refused
- Level: low   Subject: KokoroCore
- Group: SU
- Text: If an agent's table set defines a table named like a table of the core, then the set-up shall refuse it with a ValueError that names the clash.
- Rationale: refines HR-003 and HR-009: the core's tables are shared, an agent cannot take one over; IF-406 golden 4.
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a set that defines `graphs`: ValueError whose text contains "tables of another set" (exact)
- Verified by: TC-IF-406-04
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-003); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-005 – The set-up changes no other module's state
- Level: low   Subject: KokoroCore
- Group: SU
- Text: While the set-up runs, the core shall not change a variable of any module other than the services it returns.
- Rationale: refines HR-003 (D-973): the prototype's set-up switched two by-name defaults off; the defaults are gone, so nothing is switched.
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: after two builds in one process the module variables of `storage`, `agent_registry` and `common_operations` equal their values before the first build (equality of a snapshot)
- Binding: fixed
- Verified by: TC-KOK-001
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-003); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

## Group RG – Registration and name spaces

### REQ-KOK-006 – One value for what an agent brings
- Level: low   Subject: KokoroCore
- Group: RG
- Text: The core shall take an agent's name, record tables, functions and evaluation targets as one AgentParts value.
- Rationale: refines HR-003; IF-407; the prototype's `agent_registry.AgentParts`.
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: an agent with table `notes` (needs a field `text`) and function `echo`: a record with the field is version 1, one without is `invalid`, the registry lists `echo` (exact)
- Verified by: TC-IF-407-01
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-003); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-007 – A table of another set is refused
- Level: low   Subject: KokoroCore
- Group: RG
- Text: If two table sets of one set-up define a table of the same name, then the core shall refuse the second with a ValueError.
- Rationale: refines HR-003; IF-407 golden 2.
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: sets `a` and `b` both with `notes`: ValueError for `b` (exact)
- Verified by: TC-IF-407-02
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-003); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-008 – Two agents keep their own records apart
- Level: low   Subject: KokoroCore
- Group: RG
- Text: While two agents share one store, the core shall keep the records of a table of one name of each agent apart.
- Rationale: refines HR-009 (D-972): the same table name and record id for two agents are two records; IF-407 golden 3.
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: agents anna and ben, table `memory`, record `m1` written by both with different documents: each reads its own (exact)
- Verified by: TC-IF-407-03, TC-IF-411-03
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-009); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-009 – The core's records are shared
- Level: low   Subject: KokoroCore
- Group: RG
- Text: While two agents share one store, the core shall give both the same graphs, versions, edit records and trust marks.
- Rationale: refines HR-009: shared records are what lets agents work on one graph (FR-121).
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: a graph saved through anna's services is read as the same version through ben's services (exact)
- Verified by: TC-KOK-002
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-009); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-010 – A change notice goes to the owner of the table
- Level: low   Subject: KokoroCore
- Group: RG
- Text: When an agent's own record changes, the core shall deliver the change notice to that agent only.
- Rationale: refines HR-009; IF-407 golden 3 (ben is told of his own write only), IF-411 golden 1 (two instances hear each other).
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: anna writes `memory` `m1` and a graph: ben's listener hears the graph and not `m1` (exact)
- Verified by: TC-IF-407-03, TC-IF-411-01
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-009); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-011 – MIA keeps her record names
- Level: low   Subject: KokoroCore
- Group: RG
- Text: Where an agent sets the empty name space, the core shall keep that agent's records under the plain table names.
- Rationale: refines HR-008 and HR-009 (D-972, FR-118): MIA's stored data are read and written as before, nothing converted.
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: MIA's set with the empty name space stores `memory` `m1` under the name `memory`; another agent's `memory` is stored under a prefixed name (exact)
- Verified by: TC-IF-407-04
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-008); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-012 – The same agent twice is ignored
- Level: low   Subject: KokoroCore
- Group: RG
- Text: If an agent's parts are registered twice under one name, then the core shall keep the first and ignore the second.
- Rationale: refines HR-003; IF-407 golden 4.
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: two parts named "x" with functions `one` and `two`: the registry lists `one` only (exact)
- Verified by: TC-IF-407-04
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-003); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-013 – Two instances on one database hear each other
- Level: low   Subject: KokoroCore
- Group: RG
- Text: While two core instances use one database server, the core shall deliver a notice published by one to the listener of the other.
- Rationale: refines HR-009 (D-971: the server sits outside every agent); IF-411 golden 1.
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: a notice published through one backend reaches the listener of the other within 3 seconds (3 s)
- Verified by: TC-IF-411-01
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-009); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-014 – A change notice of a core record goes to every agent
- Level: low   Subject: KokoroCore
- Group: RG
- Text: When a core record changes, the core shall deliver the change notice to every agent.
- Rationale: refines HR-009; IF-411 golden 1 and IF-102 v10: the core's records are shared, so are their notices.
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: anna saves a graph: ben's listener hears it (exact)
- Binding: fixed
- Verified by: TC-IF-407-03
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-009); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-015 – The second writer of one version is refused
- Level: low   Subject: KokoroCore
- Group: RG
- Text: If two writers append the same version of one record to a database store, then the core shall refuse the second with a conflict and keep exactly one version.
- Rationale: refines HR-009 and FR-118 (one store for several agents and instances, the stored versions never change); IF-411 golden 2.
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: two appends of version 1 of record `r`: the second is a `conflict` and the record has exactly one version (exact)
- Verified by: TC-IF-411-02
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-009); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

## Group CX – Context graphs

### REQ-KOK-016 – A build proposes and confirms nothing by itself
- Level: low   Subject: KokoroCore
- Group: CX
- Text: When a builder run finishes, the core shall keep every item of the run out of the context read until that item is confirmed.
- Rationale: refines HR-006 and FR-112; IF-408 golden 1.
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: a 3-line document: 3 proposals, 0 items read; after confirming one, exactly that one is read (exact)
- Verified by: TC-IF-408-01
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-006); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-017 – A refused build starts no run
- Level: low   Subject: KokoroCore
- Group: CX
- Text: If a build names a document type, a graph or a model that the builder refuses, then the core shall refuse it and start no run.
- Rationale: refines FR-112; IF-408 golden 2.
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: a document type the builder refuses, an unknown graph, a graph that is not a context graph, a model other than light or full: status 422, 404, 404, 422 and no run exists (exact)
- Verified by: TC-IF-408-02
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-006); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-018 – The context read keeps its budget and order
- Level: low   Subject: KokoroCore
- Group: CX
- Text: When a context graph is read with a question and a token budget, the core shall return the confirmed items by word overlap with the question, within the smaller of the two budgets.
- Rationale: refines FR-112; IF-408 golden 3.
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: items of 3, 1 and 3 tokens and the question "red apple": order apple, red, pear with 7 tokens; budget 2 gives no item and 0 tokens (exact)
- Verified by: TC-IF-408-03
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-006); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-019 – A read or build that cannot run fails plainly
- Level: low   Subject: KokoroCore
- Group: CX
- Text: If a context graph does not exist or no builder is set, then the core shall fail the call with a plain error and leave the graph as it was.
- Rationale: refines FR-112; IF-408 golden 4.
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: a read of `nowhere`: ValueError; a build with no builder: the run is `failed` with `no_builder`, and the graph keeps version 1 (exact)
- Verified by: TC-IF-408-04
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-006); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

## Group MA – Model access

### REQ-KOK-020 – Chat and usage
- Level: low   Subject: KokoroCore
- Group: MA
- Text: When an agent calls the model access, the core shall return the text of the reply, and with the usage call also the counts of tokens in and out.
- Rationale: refines FR-115 and HR-002; IF-409 golden 1.
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: reply "hello": chat gives "hello"; chat_with_usage adds `tokens_in` and `tokens_out`; a named model is the model of the call (exact)
- Verified by: TC-IF-409-01
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-002); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-021 – An unreachable model server is named
- Level: low   Subject: KokoroCore
- Group: MA
- Text: If the model server does not answer, then the core shall raise ModelServerUnreachable with the plain sentence for the user.
- Rationale: refines FR-115; IF-409 golden 2: a failed call must not block the next one.
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: after the failure a turn is acquired and released at once; nobody is waiting (exact)
- Verified by: TC-IF-409-02
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-002); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-022 – A chat call is served before background calls
- Level: low   Subject: KokoroCore
- Group: MA
- Text: While one call holds the model turn and a background call and a chat call wait, the core shall serve the chat call first.
- Rationale: refines FR-115 (FR-112 chat comes before background work); IF-409 golden 3.
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: holder; background b1 waits, then chat c1 waits: on release the order is c1, b1 (exact; waits on queue state, not on time)
- Verified by: TC-IF-409-03
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-002); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-023 – Model profiles are one value
- Level: low   Subject: KokoroCore
- Group: MA
- Text: The core shall offer the model profiles as one value with lookup, current and switch.
- Rationale: refines HR-002 and D-975 (seam 3): one source for the profiles, no copy in the chat part; IF-409 golden 4.
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: lookup of `nope` gives None; switch("nope") raises ValueError and current is unchanged; switch("full") makes current the full profile (exact)
- Verified by: TC-IF-409-04
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-002); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-024 – A failed call frees the model turn
- Level: low   Subject: KokoroCore
- Group: MA
- Text: When a model call ends in failure, the core shall free the model turn.
- Rationale: refines FR-115; IF-409 golden 2: a failed call must not block the next one.
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: after the failure a turn is acquired and released at once; nobody is waiting (exact)
- Verified by: TC-IF-409-02
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-002); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-025 – A switch to an unknown profile changes nothing
- Level: low   Subject: KokoroCore
- Group: MA
- Text: If a switch names an unknown profile, then the core shall refuse it and keep the current profile.
- Rationale: refines HR-002; IF-409 golden 4.
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: switch("nope") raises ValueError and current is unchanged; switch("full") makes current the full profile (exact)
- Verified by: TC-IF-409-04
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-002); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

## Group AC – Access check of the graph web part

### REQ-KOK-026 – An owner writes and another account reads
- Level: low   Subject: KokoroGraphWebPart
- Group: AC
- Text: Where the graph web part is on, the graph web part shall refuse a change of a graph by an account that is not an owner of the agent.
- Rationale: refines HR-010 and FR-120; IF-410 golden 1.
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: anna (owner) write 200; ben read 200; ben write 403 `not_owner` (exact)
- Verified by: TC-IF-410-01
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-010); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-027 – No account is not logged in
- Level: low   Subject: KokoroGraphWebPart
- Group: AC
- Text: If a request has no account, then the graph web part shall answer 401 `not_logged_in`.
- Rationale: refines HR-010; IF-410 golden 2.
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: {"account": None} and {}: 401 `not_logged_in` for a read and for a write (exact)
- Verified by: TC-IF-410-02
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-010); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-028 – A change of owner takes effect at once
- Level: low   Subject: KokoroGraphWebPart
- Group: AC
- Text: When the agent makes an account an owner, the graph web part shall allow that account's next write.
- Rationale: refines HR-010; IF-410 golden 3: the agent decides who is owner, the core asks each time.
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: ben write 403, then ben added to the owners, ben write 200 (exact)
- Verified by: TC-IF-410-03
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-010); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-029 – The core keeps no accounts
- Level: low   Subject: KokoroGraphWebPart
- Group: AC
- Text: The graph web part shall ask the agent's access check for every request.
- Rationale: refines HR-010 (D-963): the one arrow from the core to the agent is the access check.
- Parent: HR-010
- Priority: Must
- Verification method: Inspection and test
- Acceptance criterion: the part's code imports no accounts module and stores no account, password or session; a request with a check that always denies is denied for every account (exact)
- Verified by: TC-KOK-003
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-010); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-030 – A failing access check changes nothing
- Level: low   Subject: KokoroGraphWebPart
- Group: AC
- Text: If the agent's access check fails, then the graph web part shall answer 500 `check_failed` and change nothing.
- Rationale: refines HR-010; IF-410 golden 2.
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: a check that raises: 500 and the stored graph keeps its version (exact)
- Verified by: TC-IF-410-02
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-010); Verified by from the contract suite A-321; Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

## Group ED – Edit semantics

### REQ-KOK-031 – One implementation of the edit semantics
- Level: low   Subject: KokoroCore
- Group: ED
- Text: The core shall hold one implementation of the check, derive, apply, playback and restore of a graph change, which the routes of the graph web part call.
- Rationale: refines HR-006 (finding 2); IF-203 v5.
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: the same change sent as a route request and as a core call gives the same version, the same refusal and the same record of changes (exact, `same_change_both_ways.py` of the prototype)
- Verified by: TC-KOK-004
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-006); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-032 – A refusal is the same whoever asks
- Level: low   Subject: KokoroCore
- Group: ED
- Text: If a graph change is refused, then the core shall give the refusal of IF-104 v3 with the same code and fields to a route and to a direct call.
- Rationale: refines HR-006 and FR-116; IF-203 v5: `conflict` with `current`, `unknown_kind`, `not_editable`, `invalid`, `rules_broken`.
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: a stale `expected_version` gives `conflict` with `current` through both; a graph with an edge between two data steps gives `rules_broken` with the same rule through both (exact)
- Verified by: TC-KOK-004
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-006); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-033 – The library restores a graph without the web module
- Level: low   Subject: KokoroCore
- Group: ED
- Text: When a stored graph is restored from a snapshot, the core shall restore it without importing a module of the web part.
- Rationale: refines HR-004 and HR-006 (finding 2: `workflow_library.py` imported `graph_api_v2`).
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: restore of a snapshot on the core alone, with the web module blocked from import: the graph is restored as a new version (exact)
- Verified by: TC-KOK-005
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-004); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

## Group IM – Independence and defaults

### REQ-KOK-034 – The core is one package used in the same process
- Level: low   Subject: KokoroCore
- Group: IM
- Text: The core shall be the Python package `mia_kokoro` that an agent imports and calls without a service of its own between them.
- Rationale: refines HR-001 (D-962, D-966).
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: `import mia_kokoro` in a fresh interpreter gives the set-up; a call runs a workflow in that process, no socket is opened (exact)
- Verified by: TC-KOK-007
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-001); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-035 – No import of an agent or web module
- Level: low   Subject: KokoroCore
- Group: IM
- Text: The code of `mia_kokoro` shall not import a module of MIA's agent or web part, directly or inside a function body.
- Rationale: refines HR-004 and NFR-027; today's holes are `chat_log`, `behaviour`, `persona`, `skill_digest`, `digest_score`, `record_tables` and `graph_api_v2` (finding 3, 6, 2).
- Parent: HR-004
- Priority: Must
- Verification method: Analysis
- Acceptance criterion: the import scan (static and in function bodies, also names loaded by string) over the package finds 0 such modules (exact)
- Verified by: TC-KOK-006
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-004); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-036 – No web framework outside the graph web part
- Level: low   Subject: KokoroCore
- Group: IM
- Text: The code of `mia_kokoro` outside the graph web part shall not import Flask.
- Rationale: refines HR-004 and D-963: the graph web part is optional, so a core without it needs no web framework.
- Parent: HR-004
- Priority: Must
- Verification method: Analysis and test
- Acceptance criterion: the import scan finds 0 modules importing Flask outside the graph web part; the hello agent runs with Flask not installed (exact)
- Verified by: TC-KOK-006
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-004); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-037 – A default that names MIA is replaceable
- Level: low   Subject: KokoroCore
- Group: IM
- Text: Where the core has a default that names MIA, it shall take the value from the agent's settings.
- Rationale: refines HR-005 and D-974 (FR-114 relaxed): a name, an author or a fallback text may stay as a default when every agent can replace it.
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: each default in the list of finding 6 is changed by a setting, and the changed value is the one used (exact)
- Verified by: TC-KOK-008
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-005); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-038 – Another agent sees none of MIA's defaults
- Level: low   Subject: KokoroCore
- Group: IM
- Text: While an agent other than MIA runs on the core, no text, name or table of MIA shall appear in its results, records or logs.
- Rationale: refines HR-005 and FR-114: the hello agent is the witness.
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: the hello agent's run (store, workflow, graph change, context, evaluation): 0 occurrences of MIA's words from the finding 6 list in its output and records (exact)
- Verified by: TC-KOK-008
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-005); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-039 – The core's own tests run without MIA
- Level: low   Subject: KokoroCore
- Group: IM
- Text: When the tests of `mia_kokoro` run, they shall run without any module of MIA's agent or web part on the import path.
- Rationale: refines HR-018 (OC-4): a change or removal of MIA's persona, chat, voice or page needs no change in the core.
- Parent: HR-018
- Priority: Must
- Verification method: Test
- Acceptance criterion: the core's test suite passes with MIA's modules removed from the path (exact: same number of tests run and passed)
- Verified by: TC-KOK-009
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-018); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

## Group DA – Stored data, replay and trust

### REQ-KOK-040 – Records written before the separation are read unchanged
- Level: low   Subject: KokoroCore
- Group: DA
- Text: When the core reads a record written before the separation, the core shall read it under its old table name and in its old form.
- Rationale: refines HR-008 and FR-118 (STAB-005): the table names and the store layout do not change in KOKORO (D-964).
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a copy of MIA's living store read through the core: every record compares equal to the same record read before the separation, and the store files are byte-equal after the read (exact, record by record)
- Verified by: TC-KOK-010
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-008); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-041 – A recorded run replays to its recorded result
- Level: low   Subject: KokoroCore
- Group: DA
- Text: When a run recorded before the separation is replayed, the core shall give the recorded result.
- Rationale: refines HR-014 and NFR-028: only runs with stored texts replay (research §9).
- Parent: HR-014
- Priority: Must
- Verification method: Test
- Acceptance criterion: every replayable recorded run of the corpus gives its recorded result (exact)
- Verified by: TC-KOK-011
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-014); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-042 – The trust rules apply to every agent
- Level: low   Subject: KokoroCore
- Group: DA
- Text: The core shall apply the trust rules (trusted, untrusted, internet, budgets) to the runs of every agent.
- Rationale: refines HR-007 and FR-117 (NFR-030).
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: an untrusted transform of the hello agent has no internet and stays within its budgets (exact)
- Verified by: TC-KOK-012
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-007); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-043 – The description names the trusted-code property
- Level: low   Subject: KokoroCore
- Group: DA
- Text: The core's developer description shall state that a transform the owner marks trusted runs with the agent's own rights.
- Rationale: refines HR-007 and HR-013 (finding 8: `exec` in the process; SC-09, CON-6).
- Parent: HR-007
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: the description contains that statement in the chapter on trust (inspection, exact words listed in the test requirement)
- Verified by: TC-KOK-013
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-007); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-044 – A run that was not replayable is named
- Level: low   Subject: KokoroCore
- Group: DA
- Text: If a recorded run was not replayable before the separation, then the core shall name it as not replayable.
- Rationale: refines HR-014 and NFR-028: only runs with stored texts replay (research §9).
- Parent: HR-014
- Priority: Must
- Verification method: Test
- Acceptance criterion: a run recorded without stored texts is named not replayable (exact)
- Verified by: TC-KOK-011
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-014); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-045 – Trusted code can be switched off
- Level: low   Subject: KokoroCore
- Group: DA
- Text: Where an agent switches trusted code off, the core shall refuse every trusted transform of that agent.
- Rationale: refines HR-007: an agent decides whether trusted code runs at all.
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: with trusted code switched off a trusted transform is refused (exact)
- Verified by: TC-KOK-012
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-007); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

## Group QV – Quality, description and version

### REQ-KOK-046 – The quality checks run clean on the package
- Level: low   Subject: KokoroCore
- Group: QV
- Text: The code of `mia_kokoro` shall pass every automatic check of the standard in every task and in Verify, with no finding, no raised limit and no exception other than the per-file exceptions of amendment A-368 and the run of a trusted transform's code as a function object in `mia_kokoro/toolbox.py` (amendment A-370).
- Rationale: refines HR-012 and NFR-034 (D-977, OC-3): the tools are those of DEP-5.
- Parent: HR-012
- Priority: Must
- Verification method: Test
- Acceptance criterion: the one check command over `mia_kokoro` gives 0 findings with the configuration files as installed; their only exceptions are the per-file ones of A-368, and no file lists a per-line exception; apart from the sandbox runner of A-368, the package runs code from a text at one place only, the trusted transform in `toolbox.py` (exact)
- Verified by: TC-KOK-015
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-012); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14; A-368 2026-12-22, text and acceptance criterion: the per-file exceptions of A-368 (S311, S603, S108 and B108, S102 and B102, one named file each) are allowed, because these findings are the purpose of the code (drafted by the agent; in force when the owner installs A-368); A-370 2026-12-22, text and acceptance criterion: the run of a trusted transform's code is a listed exception. The checks do not report it, because the code is run as a function object and not by `exec`; it runs in the MIA process (SC-09 accepted), only for trusted transforms (owner 2026-12-22; drafted by the agent; in force when the owner installs A-370)

### REQ-KOK-047 – The quality configuration is protected
- Level: low   Subject: KokoroCore
- Group: QV
- Text: The core's quality checks shall use only configuration files that an owner's amendment installed.
- Rationale: refines HR-012 (the implementation skill's deny rules): an agent cannot lift the limit it is measured against (P9).
- Parent: HR-012
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: the files are in the protected set of the project's settings, no agent edit of them exists, and a diff against the installed amendment shows 0 changes at Verify (exact)
- Verified by: TC-KOK-015
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-012); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-048 – A description that is enough to build an agent
- Level: low   Subject: KokoroCore
- Group: QV
- Text: The core shall come with a developer description of its set-up, its registration, its ports and its trust property.
- Rationale: refines HR-013 and NFR-029.
- Parent: HR-013
- Priority: Must
- Verification method: Demonstration
- Acceptance criterion: a developer who has read only the description builds the hello agent (OC-2); the description names IF-406 to IF-411 (inspection and the hello agent's run)
- Verified by: TC-KOK-014
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-013); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-049 – The examples of the description run as written
- Level: low   Subject: KokoroCore
- Group: QV
- Text: When an example of the developer description is run as written, the core shall give the result the description states.
- Rationale: refines HR-013: an example that does not run is worse than none.
- Parent: HR-013
- Priority: Must
- Verification method: Test
- Acceptance criterion: each example of the description is run by a script and its output equals the stated one (exact)
- Verified by: TC-KOK-013
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-013); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-050 – MIA names one version of the core
- Level: low   Subject: KokoroCore
- Group: QV
- Text: Where the core is used from the repository MIA-Kokoro, MIA shall name exactly one version of it by a tag or commit.
- Rationale: refines HR-011 and FR-119 (stage 2: https://github.com/maldun/MIA-Kokoro.git).
- Parent: HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: MIA's dependency file names one tag or commit; the core reports the same version at run time (equality)
- Verified by: TC-KOK-016
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-011); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-051 – MIA moves to another version only on purpose
- Level: low   Subject: KokoroCore
- Group: QV
- Text: When MIA moves to another version of the core, the move shall be an owner's decision recorded in the repository.
- Rationale: refines HR-011 (STAB-005): no silent update.
- Parent: HR-011
- Priority: Must
- Verification method: Inspection and test
- Acceptance criterion: a change of the named version without a decision record is reported by the stage check (exact)
- Verified by: TC-KOK-016
- Status: Approved
- History: G-V4.KOKORO Plan step 1b, 2026-12-13, new (basis: HR-011); Verified by filled in step 3b (2026-12-13); Approved by Mal'Dun Finsterschreck, executed by Claude at their request on 2026-12-14

### REQ-KOK-052 – The core brings the files its parts use
- Level: low   Subject: KokoroCore
- Group: QV
- Text: The core shall contain the skills, pipelines, nodes and data that its context builder, extraction and verification use.
- Rationale: refines HR-002 and HLS Q-7 (default: files the core's parts use go with the core); defect found in the parent's Verify (F-3).
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: an agent built from the installed core and no file of MIA builds, confirms and reads a context graph, extracts with `extract.rules` and verifies with `verify.single` on a scripted model (exact); no file listed in `core-default-files.md` remains in MIA
- Binding: fixed
- Verified by: TC-KOK-020
- Status: Approved
- History: G-V4.KOKORO; 2026-12-25, new (parent Verify F-3; A-379); Approved confirmed in Emacs on 2026-12-25

### REQ-KOK-053 – An agent's own entries beside the core's
- Level: low   Subject: KokoroCore
- Group: QV
- Text: When an agent names its own skill and library directories, the core shall offer the entries of those directories together with its default entries.
- Rationale: refines HR-002: MIA keeps her entries and takes the core's from the core.
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: an agent with one skill and one pipeline of its own gets both and every default entry (exact)
- Binding: fixed
- Verified by: TC-KOK-020
- Status: Approved
- History: G-V4.KOKORO; 2026-12-25, new (parent Verify F-3; A-379); Approved confirmed in Emacs on 2026-12-25
