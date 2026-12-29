# Goal G-V4.DEPS – dependencies without known flaws

Sign with: M-x requirement-agree-goal (agree the goal, point on its heading), M-x requirement-sign (`Accepted by`, at the merge)

Opened 2026-12-23 by the owner ("open the dependency goal"). Scope and place from the owner's questionnaire of the same day: all alerts of TD-80, the three pins of KOKORO's audit first; a subgoal of G-V4, started now. Written by the agent; nothing is explored or planned yet.

- Kind: subgoal
- Parent: G-V4
- Statement: Every known flaw in a package MIA or her core installs is fixed by a version change, accepted with a reason or dismissed as not reachable, and MIA keeps her accepted results.
- Exit criterion: OC-1 to OC-3 below (TD-80's target; VAL items are named in Plan)
- Supervision: supervised
- Accepted by: Mal'Dun Finsterschreck, 2026-12-24
- Line of work: goal/v4.deps
- Branch point: `goal/v4.kokoro` at `9d7c9240`; merges back before KOKORO.REPO
- Subgoals: –
- Status: Agreed
- History: Agreed confirmed in Emacs on 2026-12-23; back to Proposed on 2026-12-23 after Explore: scope widened by the owner (D-1040), OC-4 and OC-5 added, OC-2 made precise (D-1041), top-level items written; agreed again by the owner on 2026-12-23

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given the packages the core installs, when the quality gate audits them, then it reports no known flaw, with no exception granted | NFR-041; D-1025 |
| OC-2 | Given the list of open flaw reports on the repository on the day Verify starts, when the goal is merged into its parent's line, then every one is fixed on this line, accepted with a reason by the owner, or dismissed as not reachable with the evidence | NFR-041; TD-80 |
| OC-3 | Given the accepted results from before a version change, when MIA runs after it, then they are unchanged, and every difference is listed and accepted by the owner | STAB-010 |
| OC-4 | Given everything MIA delivers, in the server and in the web page, when the maintainer asks for known flaws, then every third-party part is covered and each flaw left has the owner's recorded decision | FR-142, NFR-041; D-1040 |
| OC-5 | Given one state of MIA, when it is set up for the tests and for delivery, then both hold the same third-party parts in the same versions | NFR-042; D-1040 |

## Dependencies and bounds
| Item (DEP-n / HR-nnn) | Real or stand-in | Note |
|---|---|---|
| The alert list (GitHub Dependabot, maldun/MIA) | real | `vulnerabilities.md`, from the owner on 2026-12-23: 6 alerts in 4 packages (25 on 2026-11-12) |
| REQ-KOK-046, the `audit` step of the quality gate | real | OC-1 makes it pass; the requirement itself stays KOKORO's |
| The JavaScript libraries inside MIA | real | DOMPurify 3.1.6, socket.io-client 4.7.5; in scope since D-1040 |
| Flask 3.1.0, lxml 5.3.0, requests 2.32.3 | real | the first task, together with Flask-SocketIO 5.5.1 (Flask 3.1.3 breaks it, `research.md`); pins in `requirements.txt`, `requirements-core.txt`, `requirements-dev.txt` (requests) |
| Every new version | real | each one needs the owner's approval before it is installed |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| Pins of the audit apart from the other alerts | keep together (owner) | one goal closes TD-80; the order of the tasks does the split: pins first | 2026-12-23 |

## Scope
| Item | In/Out | Reason |
|---|---|---|
| FR-142 | in | one check over everything delivered |
| NFR-041 | in | the goal's purpose (TD-80); a version change only, no new feature and no refactoring beyond what it forces |
| NFR-042 | in | one lock for image and test environment (D-1040) |
| STAB-010 | in | every version change |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| The requirement files and what installs from them (container images, venv) | real | which images are rebuilt is found in Explore |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | `research.md`, `top-level-spec.md` (Approved 2026-12-23) |
| Plan | done | `plan.md` (Approved 2026-12-24), `requirements.md`, `test-spec.md`, `test-requirements.md`; baseline `plan-baseline-deps` |
| Implement | done | T-00 to T-04, 2026-12-24; `implementation-log.md`; A-381, A-383, A-384 installed by the owner |
| Verify | done | `verification-report.md`, verified with accepted deviations (owner, 2026-12-24) |
| Commit | done | merged into `goal/v4.kokoro` by the owner, 2026-12-24, `e9b97a24` (`merge-request.md`); no version (subgoal) |
| Deploy | done | empty (owner, 2026-12-24): nothing to deploy from this subgoal alone; the new versions reach users with the next image built from the parent line; the smoke tests of `test-spec.md` were not run on a deployed image |
| Validate | open | |
