# Goal G-V4.KOKORO.REPO – MIA-kokoro in a repository of its own

Sign with: M-x requirement-agree-goal (agree the goal, point on its heading), M-x requirement-sign (`Accepted by`, at the merge)

- Kind: subgoal
- Parent: G-V4.KOKORO
- Statement: MIA-kokoro lives in its own repository, MIA names exactly one version of it and moves to another only on purpose, and MIA behaves exactly as at the cut.
- Exit criterion: OC-1 to OC-3 below, each decided by the checks named for it (`../G-V4.KOKORO/test-spec.md`); the tasks T-21 to T-23 are written in detail when this goal starts (`../G-V4.KOKORO/plan.md`)
- Supervision: supervised
- Accepted by: Mal'Dun Finsterschreck, 2026-12-25
- Line of work: goal/v4.kokoro.repo
- Subgoals: –
- Status: Agreed
- History: Agreed confirmed in Emacs on 2026-12-20

Written by the agent 2026-12-20 from the parent's split (D-978, Agreement ticked by the owner 2026-12-20) and the approved `plan.md` (tag `plan-baseline-kokoro`). Stage 2; starts after FOLDER is merged into `goal/v4.kokoro`. Repository `https://github.com/maldun/MIA-Kokoro.git`, branch `main`: nothing pushed before this goal, only the owner pushes.

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given MIA-kokoro in its own repository, when MIA names the version she uses, then she runs on exactly that version, and a change of the named version without a decision record is reported (TC-KOK-016) | parent OC-5; FR-119 |
| OC-2 | Given the same inputs, scripted model replies and stored records as at the cut, when MIA runs on the core from its repository, then her model requests, results, record readings and replays equal the references of the cut (TC-KOK-010, 011, 017) | parent OC-1, OC-5; FR-113, STAB-005, NFR-028 |
| OC-3 | Given the core in its own repository, when the same quality gate runs there, then it reports what it reported at FOLDER's gate (TC-KOK-015); a core module rebuilt from its specification keeps the accepted results (TC-KOK-019, Verify) | parent OC-3; NFR-034, STAB-006 |

## Dependencies and bounds
| Item (DEP-n / HR-nnn) | Real or stand-in | Note |
|---|---|---|
| DEP-8 the repository MIA-Kokoro | real | the owner pushes |
| DEP-5, DEP-6 | real | the same gate as FOLDER |
| The OC-1 references and the living store's copy | real | A-351; the copy kept until this goal's Verify |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| No further split | keep together | 3 provisional tasks | 2026-12-20 |

## Scope
| Item | In/Out | Reason |
|---|---|---|
| REQ-KOK-050, REQ-KOK-051 | in | MIA names one version, moves only on purpose |
| REQ-KOK-046 | in | the gate in the new repository |
| REQ-KOK-040, REQ-KOK-041, REQ-KOK-044 | in | OC-1 after stage 2 |
| every other REQ-KOK | out | SEAMS and FOLDER |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| K-core in MIA-Kokoro | real | the package of FOLDER, with its own dependency file (`requirements-core.txt`) |
| MIA's dependency on it | real | one tag or commit |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | the parent's Explore (2026-12-11) |
| Plan | done | the parent's plan package, `plan.md` approved 2026-12-20; A-373 (TC-KOK-016 and its stage step) written when this goal started |
| Implement | done | T-21 to T-23, 2026-12-24/25; `../G-V4.KOKORO/implementation-log.md`; A-373 to A-376 installed by the owner |
| Verify | done | `verification-report.md`: verified with accepted deviations, approved 2026-12-25 |
| Commit | done | merged into `goal/v4.kokoro` by the owner, 2026-12-25, `2e8d37c6` (`merge-request.md`); the F-3 approval follows in a second merge; no version (subgoal) |
| Deploy | done | current-state deployment of `5fa73a49` (`deployment-record.md`), no release; the owner, 2026-12-25: deploying the new version is evidence enough |
| Validate | done | empty (owner, 2026-12-25): nothing users can judge on its own, what they see does not change; validated with G-V4.KOKORO (incl. STAB-006) |
