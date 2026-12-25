# Requirements: MIA-kokoro core (N-7, high level)

**Parent:** `specs/mia/requirements.md` (top level N-0)   **Decomposition:** `specs/mia/decomposition.yaml`   **Status:** Draft (A-376, 2026-12-25)

The core installed in MIA as one commit of MIA-Kokoro (D-1032, D-1037). This file holds only its interfaces towards MIA and the database server; what the core
does is required in `specs/mia/goals/G-V4.KOKORO/requirements.md`.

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
