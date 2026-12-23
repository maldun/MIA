# Top-Level Specification: third-party parts without known flaws (G-V4.DEPS)

Sign with: M-x requirement-sign

**Status:** In review
**Owner:** Stefan Reiterer   **Date:** 2026-12-23
**Project / deliverable:** MIA, subgoal DEPS of G-V4. Facts with file and line: `research.md`. The alert list: `vulnerabilities.md`. Decisions of this Explore: D-1040, D-1041.

## 1. Context and goal
MIA is built on parts written by others. Some of the versions she uses have flaws that are publicly known. The owner wants them gone, or knowingly accepted, while MIA keeps behaving as before. The quality check of her core stays red until then, and the core cannot move to its own repository (KOKORO.REPO) before. Two gaps came up on the way: nobody checks the parts that run in the web page, and what is tested is not exactly what is delivered.

## 2. Scope
### In scope
FR-142, NFR-041, NFR-042, STAB-010. "Third-party part" means every program library written by others that MIA delivers or needs to run, in the server and in the web page.
### Out of scope (non-goals)
- New features, and refactoring beyond what a new version forces.
- The operating system parts of the container images, and the images of the model server, the database and the search engine.
- Updating a part that has no known flaw only because a newer version exists.
- Regular, automatic updates in the future.
### Known shortcuts (prototype)
None.
### Candidate goals (increments) and proposed first split
No split needed: 4 top-level items, one risk (a new version changes behaviour), one supervisor. The order of the work does the cutting:

| Step | What the owner gets | Items | Why in this order |
|---|---|---|---|
| 1 | the core's quality check is green | NFR-041, STAB-010 | unblocks KOKORO; three parts, one of them a major step |
| 2 | the remaining flaw of the alert list and those of the web page are gone | NFR-041, STAB-010 | the web page needs its own look in the browser |
| 3 | tests and delivery use the same versions | NFR-042 | fixes the versions reached in 1 and 2 |
| 4 | one check over everything delivered | FR-142 | shows that 1 to 3 hold, and keeps showing it |

## 3. Top-level requirements
### 3.1 Functional requirements
- FR-142: The system shall tell its maintainer which of the third-party parts it delivers have known flaws.
  - Outcome: Given a delivered version of MIA, when the maintainer asks for the known flaws, then every third-party part of the server and of the web page is covered, and each flaw is named with the part, its version and the version that removes it. A part that could not be checked is named as not checked.
### 3.2 Non-functional requirements
- NFR-041 (Security): No part that MIA delivers has a known flaw without the owner's recorded decision.
  - Outcome: Given the list of known flaws on the day the verification of the goal starts, when the owner goes through it, then each one is removed by a new version, accepted by the owner with a reason, or dismissed with the evidence that MIA cannot reach it. For the core's own parts only removal counts.
- NFR-042 (Reproducibility): What is tested is what is delivered.
  - Outcome: Given one state of MIA, when it is set up for the tests and for delivery, today or weeks later, then both hold the same third-party parts in the same versions.
### 3.3 Stability criteria
- STAB-010 (New versions of third-party parts): The product shall keep MIA's accepted results when a third-party part changes its version.
  - Outcome: Given MIA's accepted cases, when a part is replaced by a newer version, then the cases give the results the owner accepted, or each difference is listed and accepted by the owner before the change is merged.

### 3.4 Given constraints
| Constraint | Source | Why it cannot be changed |
|---|---|---|
| Every new version is approved by the owner before it is installed | CLAUDE.md, `goal.md` | the owner's rule |
| The quality check of the core gets no exception | D-1025 (3) | the owner's decision |
| Protected files change only by approved amendment | CLAUDE.md, P9 | the project's rule |
| The web page loads nothing from the internet | `ui/REQUIREMENTS_CHAT.md`, principle 7 | its parts stay copies inside MIA |

### 3.5 Target environment and lifetime
The owner's host, as for MIA. Lifetime: long and maintained. The current-state deployment (`specs/mia/deployment/current-state.md`) is refreshed after the merges, because its image must be rebuilt.

### 3.6 Quality, security and sharing (Explore decisions)
- **Quality model:** ISO/IEC 25010:2023, as in `../../quality.md`. This goal moves security (resistance) and maintainability (testability).
- **Security:** untrusted text enters through the web tools, the scholarly sources and the model's answers shown in the page. The parts that read it are the ones with flaws. No new credential. The flaw check asks a public service by part name and version only.
- **Sharing:** unchanged.
- **Maintained or frozen:** maintained.
- **Path to product:** no.
- **Scale and first split:** a change inside existing parts; no decomposition.

## 4. Context view and overall architecture (technology independent)
### 4.1 Overview
MIA is one black box. New to the picture are the suppliers of third-party parts and the public lists of known flaws. The maintainer asks MIA's checks, the checks ask the public lists.
### 4.2 SysML context model
`../../architecture.sysml` stays as it is: no part, flow or interface of MIA changes.
### 4.3 Overall architecture
One part, with the reason: the goal replaces versions inside existing parts and widens one existing check.

| Part | Responsibility | Gets / gives (information) | FR/NFR | Existing / changed / new |
|---|---|---|---|---|
| Maintenance checks | tell which delivered parts have known flaws | part names and versions / list of flaws | FR-142, NFR-041 | changed |
| MIA as a whole | keeps the accepted results | – | NFR-042, STAB-010 | existing |

Untrusted input enters at: the web tools, the scholarly sources, the chat page (unchanged).
Cuts left to the high-level spec: whether the wider check is part of the core's quality check or stands beside it.
Alternatives considered: none.

### 4.4 Integration with the existing system
`research.md`, "Where versions are decided". The core's quality check covers the core's parts only.

## 5. Acceptance scenarios (end to end)
- **AC-1:** The owner asks for the known flaws of the delivered MIA. The answer covers the server and the web page and names none, or only flaws with the owner's recorded decision. The owner then runs a lookup and a scholarly search and reads a formatted answer in the chat; all look as before.
- **AC-2:** Three weeks later the owner builds the same state of MIA again. It holds the same parts in the same versions, although newer ones exist.

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| One of the core's parts takes a major version step | the reading of web pages and scholarly answers may change | the trial's tests are green (`research.md`); recorded answers compared before and after, Plan fixes the method |
| Removing one flaw breaks the live connection of the page unless a second part moves too | the chat stops | found in the trial; both parts change in the same task |
| Open reports on the repository close only when the change reaches the default branch and the owner pushes it | OC-2 cannot be seen there when this goal merges into KOKORO's line | decided (D-1041): the list is decided on this line of work at the merge; the owner looks at the reports once after the push |
| New flaws become known while the goal runs | the list never ends | decided (D-1041): the list of the day Verify starts counts; later flaws are new work |
| The part that keeps the page connected has 2 flaws in a component bundled into it; that component's version is inferred | may need a version that does not exist yet | Plan reads the bundled version; otherwise a recorded decision |
| Fixed versions must be renewed by hand | flaws become known later without anyone looking | FR-142 makes them visible; who asks, and how often, is open / owner |

### Prototype decisions
| Item (goal, subgoal, component, FR/NFR) | Decision | Report or reason |
|---|---|---|
| G-V4.DEPS as a whole | not needed | nothing to look at or try out; the one doubt (do the new versions work?) was answered by the trial in `research.md` |

## 7. References
- `research.md`, `vulnerabilities.md`, `goal.md` (this folder); TD-80 in `../../deferred.md`; D-1025, D-1040 and D-1041 in `../../review-log.md`
