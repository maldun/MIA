# Architecture preview: G-V4.KOKORO (D-968, D-970)

**Status:** Draft
A proposal drafted in Explore on 2026-12-11, at the owner's request. It is not installed, and `specs/mia/architecture.sysml` is unchanged. Plan reviews it and adopts it (D-969). The model is in `architecture-preview.sysml`. It is standalone, and the pilot parser loads it with 0 errors and 0 warnings (`bash tools/check_sysml.sh specs/mia/goals/G-V4.KOKORO/architecture-preview.sysml`).

## 1. Today: the node tree is the part tree (package `KOKORO_Preview_Today`)
- `N0_MIA` holds N-1 to N-6, and each inner node holds its children as in `decomposition.yaml`. The part names are the node IDs (`n2_4_1` is N-2.4.1).
- **Every interface is one port def.** The provider holds the port and every consumer its conjugate. There is one `connect` per provider–consumer pair, in the closest common parent: 22 connections for the 16 interfaces between nodes.
- **Each boundary interface of an inner node is a port of that node**, bound to the child that `boundary:` names. The three external providers (IF-103 model server, IF-404 web, IF-405 scholarly sources) are boundary ports of N-0.
- **The 19 interfaces of the record are all present.** The functional subsystems of today's `architecture.sysml` (ConversationCore, TaskRuntime, ...) are left out of this preview; Plan places them inside the node that owns them.

### What modelling it turned up
| Kind | Where | What |
|---|---|---|
| HIDDEN | N-2.2 → model server | `Communicator` calls the model directly (`communicator.py:217-226`), but IF-103 is declared for N-2.4 only. Either an interface is missing, or the chat should go through N-2.4. |
| HIDDEN | N-2.3 → N-2.1 | `workflow_library.py:246` imports `graph_api_v2` (finding 2) |
| HIDDEN | N-2.4.1 → N-2.2 | `core.py:10` imports `behaviour` (finding 6) |
| HIDDEN | N-3.1 → N-2.2 | `storage.py:21` imports `chat_log` (finding 3) |
| HIDDEN | N-3.3 holds N-2.2's tables | MIA's history, memory, votes and so on beside the core tables (finding 3) |
| HIDDEN | N-4.1 → N-2.2 | `harness.py:22` imports `persona`, `skill_digest`, `digest_score` (finding 6) |
| HIDDEN | all of N-2 | `web_app.py` wires every part at import time (finding 5) |
| GAP in the record | N-2, N-2.4 | IF-404 and IF-405 are consumed by N-2.4.2 but missing from the `boundary:` lists of N-2 and N-2.4; the preview adds the boundary ports |
| GAP in the record | N-4.2 Operation | no interface of record: it acts on containers. Plan decides whether it needs one |
| GAP in the record | ResearchSuite, LearningLayer | subsystems of `architecture.sysml` that are the `subject:` of no node |

## 2. The cut (package `KOKORO_Preview_Cut`)
Three parts, with dependencies pointing web → agent → core only:
- **The database server is outside every agent** (D-971), like the model server: a boundary port of N-0 for the cut. The core holds the connector: the storage layer, the backends, the core tables with their schema files, table registration with one name space per agent, and notices that carry their owner. Several agents share the core's records (graphs, versions, edit records, trust, context graphs, runs) and keep their own apart (FR-121, D-972). Today's connector has no name space (plain table names), one notice channel `mia_changes`, and its schema files in MIA's `deploy/db/`.
- **`KokoroCore`:**
  - **`services`:** today N-3, N-2.3 with the edit semantics, N-2.4 with the generic tools, N-6 and N-4.1. Today's IF-102, IF-202, IF-203, IF-301, IF-302, IF-401, IF-402 and IF-107 stay inside it unchanged.
  - **The optional `graphWeb`** (D-963): the graph and build routes and the graph app. It takes the agent's access check and keeps no accounts.
- **`MiaAgent`:** today N-2.2, N-2.5 and MIA's skills and data. It reaches the core only through the core's ports.
- **`MiaWeb`:** today N-1, N-2.1 without the graph routes, and N-4.2. It talks to MIA through the chat API and mounts the core's graph web part behind her login.

The core's boundary has names only; the IF numbers come from the register in Plan:

| Port | Direction | Today | New? |
|---|---|---|---|
| Setup | agent → core | `web_app.py` wiring | new (FR-115) |
| Registration | agent → core | imports inside the core | new (FR-114) |
| Run | agent → core | IF-202 | lifted |
| Graphs | agent, graph web → core | IF-203 plus the edit semantics | lifted, wider (FR-116) |
| Context | agent, graph web → core | `read_context`, builder runs | new |
| Evaluation | agent → core | IF-105 | lifted |
| Store | agent → core | IF-102 | lifted, plus table registration; own records per agent, core records shared (FR-121) |
| DatabaseServer | core → outside | the PostgreSQL server | new as a boundary port (D-971); shared by every agent |
| ModelAccess | agent → core | `TurnClient`, profiles in `Communicator` | new |
| AccessCheck | core → agent (declared by the core, provided by the agent) | `owner_check` handed in | new (FR-120) |

The one arrow from the core to the agent is AccessCheck. The core declares the port and the agent fills it, so the core still knows nothing of MIA.

## 3. Open for Plan
1. The functional subsystems of today's model: inside which node each one sits (the HLS §5.5 table is the start).
2. HIDDEN N-2.2 → model server: a declared interface, or the chat through the runner (this also touches CHATPIPE).
3. The real interface contents: items and operations per port from the contracts; this preview uses generic Request and Answer.
4. A check that compares `decomposition.yaml` with the model (rule 7 of the `decomposition` skill); `tools/check_sysml_model.py` is the place, and the owner approves it.
5. New IF numbers for the core's boundary, the contract suites and the mocks: the parent decides them before the children start.
