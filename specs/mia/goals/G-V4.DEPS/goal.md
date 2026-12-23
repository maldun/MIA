# Goal G-V4.DEPS – dependencies without known flaws

Sign with: M-x requirement-agree-goal (agree the goal, point on its heading), M-x requirement-sign (`Accepted by`, at the merge)

Opened 2026-12-23 by the owner ("open the dependency goal"). Scope and place from the owner's questionnaire of the same day: all alerts of TD-80, the three pins of KOKORO's audit first; a subgoal of G-V4, started now. Written by the agent; nothing is explored or planned yet.

- Kind: subgoal
- Parent: G-V4
- Statement: Every known flaw in a package MIA or her core installs is fixed by a version change, accepted with a reason or dismissed as not reachable, and MIA keeps her accepted results.
- Exit criterion: OC-1 to OC-3 below (TD-80's target; VAL items are named in Plan)
- Supervision: supervised
- Accepted by: –
- Line of work: goal/v4.deps
- Branch point: `goal/v4.kokoro` at `9d7c9240`; merges back before KOKORO.REPO
- Subgoals: –
- Status: Agreed
- History: Agreed confirmed in Emacs on 2026-12-23

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given the packages the core installs, when the quality gate audits them, then it reports no known flaw, with no exception granted | NFR-034; D-1025 |
| OC-2 | Given the list of open flaw reports on the repository, when the goal ends, then every one is fixed, accepted with a reason by the owner, or dismissed as not reachable with the evidence | NFR-034; TD-80 |
| OC-3 | Given the accepted results from before a version change, when MIA runs after it, then they are unchanged, and every difference is listed and accepted by the owner | STAB-005 |

## Dependencies and bounds
| Item (DEP-n / HR-nnn) | Real or stand-in | Note |
|---|---|---|
| The alert list (GitHub Dependabot, maldun/MIA) | real | the owner provides it: the agent has no access; 25 alerts on 2026-11-12, the current number is unknown |
| Flask 3.1.0, lxml 5.3.0, requests 2.32.3 | real | the first task; pins in `requirements.txt`, `requirements-core.txt`, `requirements-dev.txt` (requests) |
| Every new version | real | each one needs the owner's approval before it is installed |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| Pins of the audit apart from the other alerts | keep together (owner) | one goal closes TD-80; the order of the tasks does the split: pins first | 2026-12-23 |

## Scope
<!-- No requirement covers dependency upkeep (TD-80); Explore writes the top-level items, and Derived from and this table are then completed. -->
| Item | In/Out | Reason |
|---|---|---|
| REQ-KOK-046 | partly | the `audit` step of the quality gate only; TD-80 (the open alerts) is the goal's purpose; a version change only, no new feature and no refactoring beyond what it forces |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| The requirement files and what installs from them (container images, venv) | real | which images are rebuilt is found in Explore |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | open | first the alert list, matched to the pins |
| Plan | open | |
| Implement | open | |
| Verify | open | |
| Commit | open | merge into `goal/v4.kokoro` (or `goal/v4`, if KOKORO is merged by then) |
| Deploy | open | |
| Validate | open | |
