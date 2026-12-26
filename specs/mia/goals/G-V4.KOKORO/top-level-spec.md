# Top-Level Specification: MIA-kokoro, the agent core as a part of its own (G-V4.KOKORO)

**Status:** Approved
**Owner:** Stefan Reiterer   **Date:** 2026-12-11
**Project / deliverable:** MIA, subgoal KOKORO of G-V4 (D-756). Scope widened by the owner on 2026-12-11 to the whole system. IDs FR-112 to FR-121, NFR-027 to NFR-030, NFR-034, STAB-005 and STAB-006 are taken from the register. Facts: `research.md`. The agent's conclusions and the proposed cut: `findings.md`. The owner's Explore decisions of 2026-12-11 (D-960 to D-967, D-971, D-972) are in §6, "Decisions of this Explore". **Changed after the approval:** FR-121 (D-972) and the relaxed FR-114 outcome (D-974) were confirmed by the owner on 2026-12-13 (D-976). NFR-034 (code quality) was added on 2026-12-13 by D-977 at the owner's request; the owner confirms it (it is written for his confirmation, not yet part of the approved fingerprint).

## 1. Context and goal
MIA's core is the part that runs workflows, keeps and checks graphs, builds and reads context graphs, evaluates workflows, and reaches the store and the model. The owner wants it as a part of its own, so that other agents can be built on it; MIA keeps behaving as before. Today the core and MIA's character, chat and web page are woven together: the core imports a page module, the store carries MIA's records, and the wiring is done by the web page. The goal is a core that knows nothing of MIA, and a MIA that uses the core like any other agent would. Stages (D-756 (3), a given constraint): first a part inside MIA's repository, then a repository of its own.

## 2. Scope
### In scope
FR-112 to FR-121, NFR-027 to NFR-030, NFR-034, STAB-005, STAB-006. Covers the whole system: store, model access, graphs and their rules and edits, runs, the toolbox and the generic tools (D-965), context graphs and their builder, the evaluation of workflows, run records and their replay, the graph pages as an optional part of the core (D-963), and the line between core, MIA and her web interface.
### Out of scope (non-goals)
- New behaviour for MIA's users: new skills, a new chat, the router (G-V4.CHATPIPE).
- Retiring the old way of running the UI skills (G-V4.GRAPHAPI.SWITCH).
- A second agent as a product. A minimal one is only the proof of FR-112.
- Publishing the core beyond the owner (§3.5).
- A review process for exchanged transforms (FR-38, a later goal).
- Fixes that change MIA's behaviour (D-964): the store split (finding 1), retiring the old runner (finding 7) and the file stores beside the store (finding 9) become goals of their own. Finding 1 gets its red test there.
- A service with its own interface for other agents (D-962: they use the core in the same program).
### Known shortcuts (prototype)
None yet.
### Candidate goals (increments) and proposed first split
| Candidate goal | What users get (outcome) | Likely in scope | Why this cut (what it lets us check early) |
|---|---|---|---|
| KOKORO.SEAMS (first slice of stage 1) | nothing visible: MIA as before, but the core no longer reaches into MIA or the page | FR-113, FR-114, FR-115, FR-116, NFR-027, NFR-028 | the riskiest part is checked before any file moves |
| KOKORO.FOLDER (stage 1) | another agent can be built on the core inside MIA's repository | FR-112, FR-117, FR-118, FR-120, FR-121, NFR-029, NFR-030, STAB-005 | OC-2 shown with a minimal second agent |
| KOKORO.REPO (stage 2) | the core lives in its own repository and MIA names the version she uses | FR-119, STAB-005, STAB-006 | OC-1 shown again on the pinned version |
Split proposal and the reasons: `findings.md` §3. The owner and Plan decide.

## 3. Top-level requirements
"The core" is MIA-kokoro. "An agent" is any program built on the core, MIA included.

### 3.1 Functional requirements
- FR-112: The system shall offer the core so that an agent other than MIA can use it without MIA's web interface and without MIA's character.
  - Outcome: Given the core alone, when a developer builds a minimal agent on it, then that agent runs a stored workflow graph, reads, changes and versions graphs with their rules checked, builds a context graph from a document whose items wait for confirmation, reads only confirmed items, evaluates a workflow on a set of cases, and reaches the store and the model. Neither MIA's page, persona, voice nor character is present or needed. (OC-2)
- FR-113: The system shall keep MIA's behaviour identical when she runs on the separated core, after each stage (D-961).
  - Outcome: Given the same inputs, settings, stored graphs and records, when MIA runs on the separated core, then she does exactly what she did before: the same steps in the same order, the same requests to the model with the same words, schemas and settings, the same records written, the same messages, events and refusals, and every recorded run replays with the same result. No intended difference is allowed. Model answers are compared through the requests sent and through replay, not by asking the model again, because the model itself does not repeat exactly (`research.md` §9). This holds after stage 1 and again after stage 2. (OC-1)
- FR-114: The system shall keep everything of MIA's character, chat and page out of the core; an agent hands in what is its own.
  - Outcome: Given the core, when anyone looks through it, then it holds no persona, no emotion words, no voice or character, no chat page and no records of MIA's kind (votes, memories, chat history). A default value may still name MIA (a user name, an author, a fallback text) when every agent can replace it through its own settings; a second agent that replaces them sees none of them (relaxed after the approval, D-974). MIA's own records, functions, ways of scoring and texts are handed in by MIA, and the core works when they are absent.
- FR-115: The system shall let an agent set the core up in one step from its own settings.
  - Outcome: Given an agent's settings (where its data lives, which store, which models), when the agent starts, then one step gives it the store, the model access, the runs, the graphs, the context graphs and the evaluation, without copying MIA's start-up. MIA starts through the same step.
- FR-116: The system shall give the same result for a change of a graph, its check, its playback and its restore, whoever asks for it.
  - Outcome: Given a stored graph, when the same change is made once through MIA's page and once by another agent through the core, then both give the same new version, the same refusal with the same rule named for a broken rule, and the same playback and restore.
- FR-117: The system shall apply its trust rules to every agent built on the core, not only to MIA.
  - Outcome: Given any agent on the core, then:
    - a transform nobody trusted does not run;
    - an unconfirmed context item is never read;
    - a task that reaches the internet runs only when a person started it;
    - every run ends at its budget;
    - text from outside stays data.
    Each holds as it does for MIA today.
- FR-118: The system shall read everything stored before the separation unchanged after it.
  - Outcome: Given the graphs, versions, edit records, snapshots and records stored by MIA before stage 1, when MIA runs after stage 1 and after stage 2, then every item reads back as before and nothing needs converting by hand.
- FR-119: The system shall let MIA name the version of the core she uses, and change it only on purpose (stage 2).
  - Outcome: Given the core in its own repository, when MIA is installed, then the version of the core she uses is named, an install from scratch gets exactly that version, and a newer core is taken only when the owner changes the named version.

- FR-120: The system shall offer its graph pages to any agent built on the core, as an optional part (D-963).
  - Outcome: Given an agent on the core that switches the graph pages on and names who may change graphs, when its owner opens them, then they see, change, check, play back, restore and build graphs exactly as MIA's owner does today, and a person the agent does not name as owner can only read. MIA uses the same pages. An agent that leaves them off runs without them.
- FR-121: The system shall let several agents keep their records in one shared store, each apart from the others, while the core's records are shared (D-971, D-972; added after the approval).
  - Outcome: Given MIA and a second agent on the same store, when both keep records of the same kind and name (for example a memory), then each sees only its own; both see the same workflow graphs, context graphs, versions, edit records and trust marks, and a change one makes is noticed by the other; a change notice of one agent's own records does not reach the other. MIA's records from before stay hers without being converted (FR-118).
### 3.2 Non-functional requirements
- NFR-027 (Maintainability, modularity): The core depends on nothing of MIA and nothing of the web interface.
  - Outcome: Given a change in MIA's persona, chat, voice, character or web page, when it is made, then nothing in the core needs to change. With MIA's parts and the web interface removed, the core's own checks still run.
- NFR-028 (Reproducibility): Runs recorded before the separation replay after it.
  - Outcome: Given runs recorded before stage 1 with their texts stored, when they are replayed after stage 1 and after stage 2, then each gives the same result as before, and a run that was not replayable before is named as such.
- NFR-029 (Usability for developers, learnability): A developer can build an agent from the core's description alone.
  - Outcome: Given only the core and its description, when a developer who has not read MIA builds a minimal agent that runs one workflow and reads one confirmed context item, then they succeed without asking anyone and without reading MIA's code.
- NFR-030 (Security): What a trusted transform may do is stated for every agent.
  - Outcome: Given the core's description, when an agent's owner reads it, then it says plainly that a transform they mark trusted runs with the agent's own rights. An agent that wants it otherwise can switch trusted code off.
- NFR-034 (Maintainability, analysability and modifiability): The code of the core meets one written quality standard, and what the code does stays as it was.
  - Outcome: Given the code that makes up the core after the separation, when the standard's automatic checks (layout, linting, types, size and complexity limits, constants kept apart from the code that uses them, no duplicated logic, documentation of every public part, secure coding) are run on it, then they report nothing, no limit was raised and no exception was granted to get there; and given the same inputs, models and stored graphs, then MIA behaves as in OC-1. A defect found on the way is written down as a finding for a goal of its own, not changed inside KOKORO (D-964).

### 3.3 Stability criteria
- STAB-005 (Stages and updates): The product shall keep MIA's accepted results after each stage and after every update of the core.
  - Outcome: Given MIA's accepted cases, when stage 1 ends, stage 2 ends, or MIA takes a newer core, then the accepted cases give the results the owner accepted.
- STAB-006 (Rebuild): A core rebuilt from its specification shall keep MIA's accepted results.
  - Outcome: Given a core rebuilt from its specification alone, when MIA runs on it, then her accepted cases give the accepted results.

### 3.4 Given constraints
| Constraint | Source | Why it cannot be changed |
|---|---|---|
| Two stages: a part of MIA's repository first, then a repository of its own | D-756 (3) | the owner's decision |
| Stage 2 home: the owner's repository named in `goal.md`; only the owner pushes | owner 2026-12-01, CLAUDE.md | the owner's repository and rule |
| Done in one go after the other G-V4 subgoals, except CHATPIPE and its children, which come after both stages | D-756 (2), owner 2026-12-05 | the owner's order; avoids moving files under lines in flight |
| Free, local, licence GPL-3.0-or-later | CON-1 | the project's licence; the core's files are MPL-2.0 per file (D-1023, owner 2026-12-21), MIA's stay GPL-3.0-or-later |
| Protected tests, suites and baselines change only by approved amendment | CLAUDE.md, P9 | the project's rule |

### 3.5 Target environment and lifetime
The owner's host, as for MIA (HLS 3.4). Lifetime: long and maintained. The core becomes a second thing the owner maintains, and its versions matter from stage 2 on. Current-state deployment: the living MVP (`specs/mia/deployment/current-state.md`) keeps showing MIA. After stage 1 it is refreshed from the same command, and the hook and the image build must follow the new layout (research §8). A second, minimal agent has no deployment of its own; its check runs in the tests.

### 3.6 Quality, security and sharing (Explore decisions)
- **Quality model:** ISO/IEC 25010:2023. Maintainability (modularity, reusability) and compatibility (co-existence of two agents on one host) are the characteristics this goal moves. The rest is unchanged from `../../quality.md`.
- **Security:** the trust boundaries stay as in HLS §4 and travel with the core (FR-117). The one new reader of untrusted material is another agent, whose owner takes on the same boundaries. NFR-030 makes the transform rights explicit (finding 8). The core's graph pages (FR-120) take who may read and who may change from the agent; they keep no accounts of their own. No new credential, no new external effect.
- **Sharing:** the core stays in the owner's repository, licence MPL-2.0 per file (D-1023; MIA itself GPL-3.0-or-later). Publishing is not planned; if it changes, HLS 3.6 applies. AI use is disclosed.
- **Maintained or frozen:** maintained.
- **Path to product:** no.
- **Scale and first split:** the system is decomposed (`decomposition.yaml`). Today's tree has no core node (finding 10). Plan re-cuts N-2 into core, MIA and web, with interfaces fixed by the parent first. Proposed split of this goal: §2 above. The behaviour fixes are out (D-964).

## 4. Context view (technology independent)
### 4.1 Overview
The core is one black box with two kinds of users: MIA (an agent) and another agent. Both hand in their own settings, records, functions and scorers, and receive runs, graphs, context items, evaluations and run records. Outside the core: the model server, the store, the web and scholarly sources (reached only through the core's tools, under its trust rules), and people who own an agent and confirm items, trust transforms and start tasks. MIA's web interface talks to MIA; the graph pages are the core's own optional part (D-963). Other agents call the core in the same program (D-962). The core never calls MIA or the web interface.
### 4.2 SysML context model
Not yet written into `architecture.sysml`: that model has no core part and connects almost none of its interfaces (findings 10, 10b). D-962 (in the same program) and D-963 (graph pages in the core) fix the flows. Draft for Plan:
```sysml
part def KokoroCore;               // the core as one part
part def Agent;                    // MIA or another agent
part def AgentOwner;               // the person who confirms, trusts and starts
part def ModelServer; part def Store; part def OutsideSources;
// flows (information only): Agent -> KokoroCore: settings, own records, functions, scorers, run requests
// KokoroCore -> Agent: run results, events, graphs and versions, confirmed context items, evaluations
// AgentOwner -> KokoroCore: confirmations, trust marks, starts of internet tasks
// KokoroCore -> ModelServer, Store, OutsideSources (untrusted text back: TB-web, TB-paper, TB-context)
```
### 4.3 Integration with the existing system
See `research.md` (facts with file:line) and `findings.md` (18 findings and the proposed cut). The core closure today has 50 modules over plain imports. Four MIA-specific modules and, through one import inside a function, the web layer are pulled in. 75 modules and about 400 test files assume the flat layout.

## 5. Acceptance scenarios (end to end)
- **AC-1:** The owner runs a lookup, a context build and a chat exchange on MIA before stage 1, records them, and replays them after stage 1 and after stage 2. Each replay gives the same result. A first-time developer builds a ten-minute agent on the core that runs the lookup workflow from the store and reads one confirmed item, with MIA's page switched off.
- **AC-2:** The owner changes a graph in MIA's page; the same change made by the minimal agent gives the same version. A broken rule is refused with the same rule named in both.

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| "Identical" (D-961) cannot be shown by asking the real model again; it does not repeat exactly | proof of FR-113 | compare the requests sent to the model (exact), replay recorded runs (exact), scripted-model tests unchanged; Plan fixes the method. A run whose texts were not stored (the chat by default) can only be compared through its requests |
| More than 160 protected test files find and import modules by the flat layout | amendments before stage 1 | one mechanical amendment with a checker, approved by the owner, from block A-320 to A-329 (finding 11) |
| The graph pages as a core part (D-963) need a login of their own or the agent's | security of FR-120 | the agent hands in who may read and who may change (as MIA's owner check is handed in today); the pages bring no account store; Plan |
| The architecture model connects almost none of its interfaces (finding 10b) | the cut cannot be stated or checked in the model | Plan: a port and a connection per interface first, then the core's boundary |
| The name "kokoro" is also the voice engine's | confusion in settings and logs | decided: the core's folder and import name is `mia_kokoro` (D-966), a note for the HLS |
| EDITPLUS and GRAPHAPI.CODE not merged | start date | D-756 (2); EDITPLUS's edit code moves with the edit semantics into the core (finding 16) |
| Two agents on one store | records mixed between agents | decided: FR-121 (D-971, D-972): own records per agent, the core's records shared; the store itself stays outside the core, the core holds the connector |
| Two agents on one model server at the same time | queue fairness | open; not required by OC-2; Plan asks whether it is wanted |

### Decisions of this Explore (owner, 2026-12-11)
| ID | Decision |
|---|---|
| D-960 | KOKORO's number blocks: D-960 to D-979, A-320 to A-329, TD-160 to TD-169 (A-310 to A-319, chosen first, is BUILDER's block of D-948) |
| D-961 | OC-1 and FR-113 read **identical**: no intended difference; model answers compared through requests and replay |
| D-962 | Other agents use the core **in the same program, as a library**; no service of its own |
| D-963 | The graph edit semantics, the builder runs, the graph routes and the graph app become an **optional web part of the core** (FR-120), used by MIA too |
| D-964 | **Seams only:** behaviour-changing fixes (findings 1, 7, 9) go to goals of their own |
| D-965 | The **generic tools** (code checks, extraction, verification, number gate, web and scholarly tools, evidence, sandbox) go **into the core** |
| D-966 | Folder and import name of the core: **`mia_kokoro`** (repository name MIA-Kokoro unchanged) |
| D-967 | Living prototype **accepted**: an MVP (a minimal second agent on the seamed core), started after the TLS is approved and a run is authorized |
| D-971 | **One shared store:** the store (the database server) is outside the core; the core holds the connector. Each agent's own records carry its name; the core's records (graphs, versions, edit records, trust, context graphs, runs) are shared; change notices carry their owner |
| D-972 | Several agents on one store **inside KOKORO**, MIA unchanged (her records keep their names through a default); FR-121 added after the approval |
| D-973 | **One AgentParts per agent**, handed to each instance through the set-up; no module globals, no fallback to MIA by name; the agent's name is the name space of its own records. The protected tests that build the store and the core without an agent are amended in Plan |
| D-974 | FR-114 **relaxed**: a default value naming MIA may stay in the core if every agent can replace it through its settings |
| D-975 | Prototype run 01 carry-over: the proof scripts become the start of Plan's checks, the documents its starting text, seams 1 and 3 adopted, seams 2, 4 and 5 adapted to D-973 |

### Prototype decisions
| Item | Decision | Report or reason |
|---|---|---|
| A minimal second agent on the seamed core (proves FR-112, FR-120 and NFR-029 early) | accepted | D-967; `prototype/rounds/01/prototype-report.md` once the run authorized in `prototype/rounds/01/run.md` is done (after the TLS is approved) |

## 7. References
- Research: `research.md`. Findings and proposed cut: `findings.md`.
- Goal record: `goal.md`; parent `../G-V4/goal.md`. Decision D-756 in `../../review-log.md`.
- System spec: `../../high-level-spec.md`, `../../architecture.sysml`, `../../decomposition.yaml`, `../../baseline-requirements.md`.
