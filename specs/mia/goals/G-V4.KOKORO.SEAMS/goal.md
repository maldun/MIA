# Goal G-V4.KOKORO.SEAMS – the seams: the core takes what an agent brings

Sign with: M-x requirement-agree-goal (agree the goal, point on its heading), M-x requirement-sign (`Accepted by`, at the merge)

- Kind: subgoal
- Parent: G-V4.KOKORO
- Statement: The core of MIA takes every agent's tables, functions, model access and evaluation targets handed in by the agent, holds none of them itself and imports nothing of MIA, while MIA behaves exactly as at the cut.
- Exit criterion: OC-1 to OC-3 below, each decided by the checks named for it (`../G-V4.KOKORO/test-spec.md`, task cut in `../G-V4.KOKORO/plan.md`, T-00 to T-06)
- Supervision: supervised
- Accepted by: Mal'Dun Finsterschreck, 2026-12-20
- Line of work: goal/v4.kokoro.seams
- Subgoals: –
- Status: Agreed
- History: Agreed confirmed in Emacs on 2026-12-20

Written by the agent 2026-12-20 from the parent's split (D-978, Agreement ticked by the owner 2026-12-20) and the approved `plan.md` (tag `plan-baseline-kokoro`). Stage 1, first part: no file moves (that is FOLDER).

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given the same inputs, scripted model replies and stored records as at the cut, when MIA runs after the seams, then her model requests, results, record readings and replays equal the references of the cut (TC-KOK-010, 011, 017) | parent OC-1; FR-113, FR-116, FR-118, NFR-028 |
| OC-2 | Given the core's modules, when they are scanned, then none imports a module of MIA's agent, accounts or process or the graph web part (TC-KOK-006), and each set-up gets its own parts and changes no other module's state (TC-KOK-001, TC-IF-406-03) | parent OC-4; FR-114, FR-115, NFR-027 |
| OC-3 | Given a second agent built through the set-up, when it registers its parts, uses the store, the context graphs and the model, then the real sides of the contract suites IF-406 to IF-409 and IF-411 hold, and the hello agent runs beside MIA on one store (TC-KOK-002, 004, 005, 012 first test, 018) | parent OC-2; FR-112, FR-116, FR-117, FR-121 |

## Dependencies and bounds
| Item (DEP-n / HR-nnn) | Real or stand-in | Note |
|---|---|---|
| The prototype's seams (`prototype/g-v4.kokoro` at `47fc9b3b`) | real, as `working` | adopted by T-00, made real task by task (reuse map) |
| The fake model server of the test suite | stand-in | every check on a scripted model; no real model run decides an outcome |
| PostgreSQL 16 in a throw-away container | real | TC-IF-411 (`tools/contract_postgres.sh`) |
| The OC-1 references and the living store's copy (`~/mia-kokoro-ref/live-store.tar`) | real | A-351, recorded at the cut |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| No further split | keep together | 7 tasks (T-00 to T-06), each one session; the seams share IF-406, IF-407 | 2026-12-20 |

## Scope
| Item | In/Out | Reason |
|---|---|---|
| REQ-KOK-001 to REQ-KOK-025 | in | set-up, registration, name spaces, context graphs, model access (T-01 to T-04) |
| REQ-KOK-031 to REQ-KOK-033 | in | edit semantics and library restore (T-03) |
| REQ-KOK-035 | in | no import of an agent or web module (T-04) |
| REQ-KOK-040, REQ-KOK-041, REQ-KOK-044 | in | OC-1 at the SEAMS gate (T-06) |
| REQ-KOK-042, REQ-KOK-045 | partly | trusted code and the switch (T-02); the sandbox part is FOLDER's (T-16) |
| REQ-KOK-026 to REQ-KOK-030, 034, 036 to 039, 043, 046 to 051 | out | FOLDER and REPO |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| K-core seams (`storage`, `core_tables`, `agent_registry`, `kokoro_setup`, `graph_edit`, `graph_service`, `workflow_library`, `pipeline_model`, `core`, `harness`, `common_operations`) | real | still at the repository root (flat layout) |
| K-mia (`mia_registrations`, her tables, her AccessCheck, `web_app` wiring) | real | changed only where a seam needs it |
| K-hello | real | made real at T-06 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | the parent's Explore (2026-12-11) |
| Plan | done | the parent's plan package, `plan.md` approved 2026-12-20, tag `plan-baseline-kokoro` |
| Implement | done | T-00 to T-06, 2026-12-20; `../G-V4.KOKORO/implementation-log.md` |
| Verify | open | no verification report: the owner accepted on the gate summary 2026-12-20 (D-1027); left to the parent's Verify |
| Commit | done | merged into `goal/v4.kokoro`, `69c8abc5` (2026-12-20) |
| Deploy | open | the substitute of the parent's plan (MIA and the hello agent on a throw-away store) |
| Validate | done | empty (owner, 2026-12-26): nothing users can judge on its own; validated with G-V4.KOKORO |
