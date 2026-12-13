# A-321 – Interfaces of the core's boundary (G-V4.KOKORO, Plan step 4)

**Status:** Proposed (draft for review; nothing installed)
**Proposed by:** agent, 2026-12-13   **Decided by:** owner (D-978; numbering and order: questionnaire 2026-12-13)
**Kind:** none (new interfaces and two widened versions; no fixed requirement changes yet)

## What it contains (first batch: contracts only)
Six new contracts in `contracts/` (protected; the owner installs them), numbers from the register (IF-406 to IF-411):

| IF | Port of the core (preview name) | Provider | Consumers | Source in the prototype |
|---|---|---|---|---|
| IF-406 | Setup | core | every agent | `kokoro_setup.build` |
| IF-407 | Registration | core | every agent | `agent_registry.AgentParts`, `storage.TableSet`; name space proposed (D-972) |
| IF-408 | Context | core | agents, graph web part | `graph_service.BuilderRuns`, `context_builder.core_build`, `read_context` |
| IF-409 | ModelAccess | core | agents (runner, `Communicator`) | `pipeline_model.ModelTurns`, `ModelProfiles`, `OllamaModel` |
| IF-410 | AccessCheck | agent | graph web part | `is_owner(account)` handed to the blueprints |
| IF-411 | DatabaseServer | server (outside) | core's storage layer | `storage_postgres.py` |

## Four lifted interfaces keep their numbers (owner's choice, 2026-12-13)
- **IF-202 Run** and **IF-105 Evaluation:** content unchanged; provider and consumers are named the core and the agents instead of N-2.4 and N-4.1. No new version.
- **IF-102 Storage, v10 (proposal):** no new operation. The layer is built with the agent's table sets (`Storage(backend, tables=[…])`, IF-407) instead of MIA's record tables; `categories()` is read from the registered sets; own records per agent name space (IF-407, FR-121); the layer owns its clock and imports nothing of MIA (finding 3). Consumers: every agent.
- **IF-203 Workflow library, v4 (proposal):** the edit semantics of a graph change (rule problems, derive, apply, playback, restore) and the graph read and write services (`GraphReader`, `GraphWriter`) are services of the core without HTTP; the IF-104 routes translate to them and add no rule (FR-116, HR-006); `restore_graph` no longer imports the web module (finding 2). Results, refusals and records are those of today's routes.

The files of these two versions are written when the owner has decided the shapes below; they are changes of existing protected files.

## Still to come, only for what the owner accepts
Mocks (`tests/helpers/mocks/if_4nn_*.py`) and contract suites (`tests/acceptance/contract/test_if_4nn_*.py`), the entries of the six interfaces and the per-module code paths in `decomposition.yaml`, the test requirements, scenarios and the `apply_amendment_a321.sh` script. The D-973 amendment for the protected tests that use MIA's module-level defaults is a separate one (step 5).

## Open points for the owner
1. IF-407 name space: spelling is left to the low-level spec; the default (MIA keeps her names) follows D-972.
2. IF-409: the profiles (`version`, `version_light`, `version_tiny`) are settings of the core, whatever model server is behind it.
3. IF-410: reading needs only a logged-in account; the agent may refine it.
4. IF-411: the server is external and the contract suite is the IF-102 suite on it (`tools/contract_postgres.sh`); no new mock.
