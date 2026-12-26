# A-321 – Interfaces of the core's boundary (G-V4.KOKORO, Plan step 4)

**Status:** Proposed (draft for review; nothing installed)
**Proposed by:** agent, 2026-12-13   **Decided by:** owner (D-978; numbering and order: questionnaire 2026-12-13)
**Kind:** none (new interfaces and two widened versions; no fixed requirement changes yet)

## What it contains (first batch: contracts accepted 2026-12-13; mocks and suites drafted the same day)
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
- **IF-102 Storage, v10 (accepted 2026-12-13):** no new operation. The layer is built with the agent's table sets (`Storage(backend, tables=[…])`, IF-407) instead of MIA's record tables; `categories()` is read from the registered sets; own records per agent name space (IF-407, FR-121); the layer owns its clock and imports nothing of MIA (finding 3). Consumers: every agent.
- **IF-203 Workflow library, v5 (accepted 2026-12-13; v4 is CONTEXT's draft):** the edit semantics of a graph change (rule problems, derive, apply, playback, restore) and the graph read and write services (`GraphReader`, `GraphWriter`) are services of the core without HTTP; the IF-104 routes translate to them and add no rule (FR-116, HR-006); `restore_graph` no longer imports the web module (finding 2). Results, refusals and records are those of today's routes.

The files of these two versions are staged as changed copies: `contracts/IF-102-storage-interface.md` (new section and version row) and `contracts/IF-203-workflow-library.md` (new section and version row).

## Second batch: mocks and suites (staged, not installed)
| File (staged under `specs/mia/amendments/A-321/`, installs to the same path) | What |
|---|---|
| `tests/helpers/mocks/if_406_core_setup.py` to `if_410_access_check.py` | five mocks, complexity 1 to 3; IF-411 has none (an external server) |
| `tests/acceptance/contract/test_if_406_…` to `test_if_411_…` | six suites, 22 checks `TC-IF-406-01` to `TC-IF-411-03`, IDs from the register; each runs on the mock (stage 1, green) and on the real provider (stage 2, skipped with a stated reason until SEAMS builds it) |
| `tests/helpers/contract.py` | a changed copy of the protected helper: the mock branches and the "not ready" reasons of IF-406 to IF-410 (22 changed lines) |

Checked in a scratch tree outside the repository: every suite passes on its mock (stage 1) and skips on the real side with its reason; `test_doc_check.py` reports 0 errors; the IF-411 suite ran on a throw-away postgres:16 (two checks ok, the name-space check skipped by design until IF-407 is built in the Storage layer). TC-IF-411-03 and the real sides are red-by-skip, as the existing contract suites are before their node is integrated.

## Install and what is left out
`bash tools/apply_amendment_a321.sh` shows the diff of the 20 files; `--do` installs them, runs the six suites on their mocks, the readable-tests check and the IF-10x suites (the helper changed), and the owner commits as the script says.

**Left out on purpose: the entries of IF-406 to IF-411 in `decomposition.yaml`.** A draft was checked with `decomp_check.py`: it adds 20 errors, because each interface needs a child node in a `boundary` line, an interface requirement in the owner node's `requirements.md` and a port def in the model (M3). Which child of the old tree holds which interface is a guess that REPO makes void (the tree is cut anew there, D-978 (10)). The contracts, mocks and suites do not depend on the entries (the suites run as scripts and by `discover`). The entries, the interface requirements and the ports come with the low-level requirements (step 1b) or at REPO, whichever the owner prefers; the per-module code paths have no field in the decomposition schema, so they wait for REPO too.

## Still to come
The D-973 amendment for the protected tests that use MIA's module-level defaults (step 5, separate).
