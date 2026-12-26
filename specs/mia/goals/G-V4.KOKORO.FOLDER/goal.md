# Goal G-V4.KOKORO.FOLDER – the core as the package mia_kokoro, to the quality standard

Sign with: M-x requirement-agree-goal (agree the goal, point on its heading), M-x requirement-sign (`Accepted by`, at the merge)

- Kind: subgoal
- Parent: G-V4.KOKORO
- Statement: The core of MIA lives in the folder `mia_kokoro` of the MIA repository as one package with its optional graph web part and a description for developers, its code meets the written quality standard, and MIA behaves exactly as at the cut.
- Exit criterion: OC-1 to OC-4 below, each decided by the checks named for it (`../G-V4.KOKORO/test-spec.md`, task cut in `../G-V4.KOKORO/plan.md`, T-11 to T-18)
- Supervision: supervised (the quality slices T-11 to T-16 run unsupervised from the start and are accepted at this goal's gate, D-978; any amendment stops them)
- Accepted by: Mal'Dun Finsterschreck, 2026-12-23
- Line of work: goal/v4.kokoro.folder
- Subgoals: –
- Status: Agreed
- History: Agreed confirmed in Emacs on 2026-12-20

Written by the agent 2026-12-20 from the parent's split (D-978, Agreement ticked by the owner 2026-12-20) and the approved `plan.md` (tag `plan-baseline-kokoro`). Stage 1, second part; starts after SEAMS is merged into `goal/v4.kokoro`.

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given the same inputs, scripted model replies and stored records as at the cut, when MIA runs on the package, then her model requests, results, record readings and replays equal the references of the cut (TC-KOK-010, 011, 017) | parent OC-1; FR-113, FR-118, STAB-005 |
| OC-2 | Given the package without MIA's modules, when the hello agent imports it, builds its services and runs a skill, then it gets its result with no socket opened, the core's own tests run the same with and without MIA, and it meets none of MIA's defaults (TC-KOK-007, 008, 009) | parent OC-2, OC-4; FR-112, FR-114, NFR-027 |
| OC-3 | Given the quality gate as installed by A-328, when it runs over the package, then every check but `audit` reports nothing, no limit was raised and no exception granted other than the per-file exceptions of amendment A-368 and the run of a trusted transform's code as a function object in `mia_kokoro/toolbox.py` (amendment A-370), and the configuration equals the amendment (TC-KOK-015; `audit` waits for the dependency goal, owner 2026-12-19) | parent OC-3; NFR-034 |
| OC-4 | Given the graph web part with an agent's access check, when accounts read and write, then the check decides and the core keeps no account (TC-IF-410, TC-KOK-003); given the description, when its examples run, then they give what it states, including what a trusted transform may do (TC-KOK-013), and code an agent did not write stays in the sandbox (TC-KOK-012 second test) | parent OC-2; FR-117, FR-120, NFR-029, NFR-030 |

## Dependencies and bounds
| Item (DEP-n / HR-nnn) | Real or stand-in | Note |
|---|---|---|
| DEP-5 quality tools at their pins (`requirements-dev.txt`, gitleaks image by digest) | real | `tools/quality_gate.sh` |
| DEP-6 the implementation skill at the plan gate | real | commit still to be named by the owner (`plan.md`) |
| The dependency goal (Flask, lxml, requests) | real, outside | until it runs, `audit` is the one open line of OC-3 |
| The fake model server; PostgreSQL 16 throw-away | stand-in; real | as in SEAMS |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| One subgoal per part | keep together | the parent decided one slice per part as tasks (D-978); 8 tasks, each one session | 2026-12-20 |

## Scope
| Item | In/Out | Reason |
|---|---|---|
| REQ-KOK-026 to REQ-KOK-030 | in | the graph web part on IF-410 (T-17) |
| REQ-KOK-034, REQ-KOK-036 to REQ-KOK-039 | in | one package, no web framework outside the web part, MIA's defaults, the core's own tests (T-15, T-17, T-18) |
| REQ-KOK-042 | partly | the sandbox part (T-16); trusted code was SEAMS's |
| REQ-KOK-043, REQ-KOK-046 to REQ-KOK-049 | in | description, quality gate and its configuration (T-11 to T-18) |
| REQ-KOK-040, REQ-KOK-041, REQ-KOK-044 | in | OC-1 again after stage 1 (T-18) |
| REQ-KOK-050, REQ-KOK-051 | out | REPO |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| K-core in `mia_kokoro/` | real | moved structure-only (D-964), refactored to zero findings in commits of their own |
| K-graphweb | real | where it lives inside the package: Open question 7, decided at T-17 |
| K-hello, the developer description | real | T-18 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | the parent's Explore (2026-12-11) |
| Plan | done | the parent's plan package, `plan.md` approved 2026-12-20, tag `plan-baseline-kokoro`; checks TC-KOK-008, 009, 013 by their own amendments before their tasks |
| Implement | done | T-11 to T-19 on `goal/v4.kokoro.folder`, 2026-12-22; `../G-V4.KOKORO/implementation-log.md` |
| Verify | done | `verification-report.md`: verified with accepted deviations, approved 2026-12-23 |
| Commit | done | merged into `goal/v4.kokoro`, `d09093fd` (2026-12-23) |
| Deploy | open | the substitute of the parent's plan |
| Validate | done | empty (owner, 2026-12-26): nothing users can judge on its own; validated with G-V4.KOKORO |
