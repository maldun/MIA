# Goal G-V4.KOKORO – MIA-kokoro: the agent core as a part of its own

Proposed 2026-12-01 by the owner (D-756), during BUILDER's Implement. Explore done 2026-12-11 (TLS approved, prototype round 01 validated). Plan step 0 draft written 2026-12-13 for the owner's agreement (scope, split, supervision, exit criterion); OC-1 and OC-2 are the owner's words, OC-3 is D-977, OC-4 and OC-5 were the agent's proposals to cover FR-114, NFR-027 and FR-119, confirmed by the owner (D-978).

- Kind: subgoal
- Parent: G-V4
- Statement: The core of MIA – the runner, the graph tools, the context graph and its builder (the harness), with its access to the database and the model – lives apart from the web interface as MIA-kokoro, so that other agents can be built on it; its code meets one written quality standard; MIA behaves exactly as before.
- Exit criterion: (kept as drafted, owner 2026-12-13, D-978) OC-1 and OC-3 hold after stage 1 and again after stage 2, and OC-2, OC-4 and OC-5 hold after stage 2; each is decided by its measure in the high-level spec (HLS step 1a: the request comparison and the replay of recorded runs for OC-1, the second agent for OC-2, the quality gate with its baseline for OC-3, the import scan for OC-4, the pinned version for OC-5); VAL items are named there
- Subgoals: G-V4.KOKORO.SEAMS, G-V4.KOKORO.FOLDER, G-V4.KOKORO.REPO (records written 2026-12-20 after the Agreement)
- Supervision: supervised
- Accepted by: [X] Stefan Reiterer (owner), at the merge into `goal/v4`
- Line of work: goal/v4.kokoro
- Worktree: `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro` (branch cut from `goal/v4` at `7b04de5d` on 2026-12-13, `explore/kokoro` merged in; D-976)
- Depends on: every other G-V4 subgoal merged into `goal/v4` (D-756 (2): done in one go after them), **except G-V4.CHATPIPE and its subgoals EMOTION, RECORD, LEARN, which come after KOKORO's two stages** (owner 2026-12-05, D-TBD; changes D-756 (2) for these four); **G-V4.CTXQUALITY, G-V4.GRAPHAPI.CODE and G-V4.GRAPHAPI.SWITCH also come after KOKORO** (owner 2026-12-20, D-TBD: all three in early phases, none implemented; CTXQUALITY uses the separated core as its benchmark)
- Note: written by the agent 2026-12-01 from the owner's words; the read-only first look below is not Explore. Plan step 0 (2026-12-13): proposed supervision is supervised (behaviour identity and the cuts of the seams are judged by people). The owner wants the quality slices to run unsupervised from the start (D-978): they are tasks inside FOLDER that the agent works through without a gate between them, against the agreed requirements, OC-3 and the characterization checks, accepted at FOLDER's gate; any amendment stops them. A formally unsupervised goal (`Accepted by`, GL rules) would need a subgoal of its own, for example G-V4.KOKORO.FOLDER.QUALITY; Plan proposes that only if the owner wants the formal status; proposed subgoals G-V4.KOKORO.SEAMS, .FOLDER and .REPO, whose goal records are written when the owner decides the split (see Split check); the `Subgoals` field stays `–` until they exist
- Status: Closed
- History: Agreed confirmed in Emacs on 2026-12-20; Verified confirmed in Emacs on 2026-12-26; Validated confirmed in Emacs on 2026-12-26

## Stages (owner, D-756 (3))
1. MIA-kokoro is a folder of the MIA repository.
2. MIA-kokoro moves to a repository of its own; MIA uses it from there.

Repository of stage 2 (opened by the owner 2026-12-01): `https://github.com/maldun/MIA-Kokoro.git`, branch `main` (one commit at `d16365bf` on 2026-12-01). Nothing is pushed there before stage 2; only the owner pushes.

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given the same inputs, models and stored graphs, when MIA runs on the separated MIA-kokoro, then she behaves the same as before the separation (MIA and MIA-kokoro together are the same agent) – after stage 1 and again after stage 2 | FR-113, FR-116, FR-118, NFR-028, STAB-005, STAB-006 (D-756 (4)) |
| OC-2 | Given MIA-kokoro without the web interface, when another agent uses it, then it can run workflows, use the graph tools, the context graph and its builder, and reach the database and the model; several agents keep their records apart in one store | FR-112, FR-115, FR-117, FR-120, FR-121, NFR-029, NFR-030 (D-756 (1)) |
| OC-3 | Given the code that makes up MIA-kokoro, when the one written quality standard's automatic checks are run on it (layout, linting, types, size and complexity limits, constants apart from the code that uses them, no duplicated logic, documentation of every public part, secure coding), then they report nothing, no limit was raised and no exception was granted other than the per-file exceptions of amendment A-368 and the run of a trusted transform's code as a function object in `mia_kokoro/toolbox.py` (amendment A-370); and MIA behaves as in OC-1. A defect found on the way becomes a finding for a goal of its own | NFR-034, D-977 (proposed 2026-12-13; confirmed with the TLS) |
| OC-4 | Given the core, when MIA's persona, chat, voice, character or web page is changed or removed, then nothing of the core needs to change and the core's own checks still run; what an agent brings is handed in by that agent, and a default that names MIA can be replaced by every agent. (agent's proposal 2026-12-13, confirmed by the owner 2026-12-13, D-978) | FR-114, NFR-027 |
| OC-5 | Given MIA-kokoro in its own repository, when MIA names the version she uses, then she runs on exactly that version and moves to another only on purpose; a recorded run of the earlier version still replays. (agent's proposal 2026-12-13, stage 2, confirmed by the owner 2026-12-13, D-978) | FR-119, STAB-005 |

## Dependencies and bounds
<!-- Written for real in the high-level spec (step 1a); named here so the goal says what it needs. -->
| Item (DEP-n / HR-nnn) | Real or stand-in | Note |
|---|---|---|
| The quality tools of the revised implementation skill (formatter, linter, two type checkers, complexity limits, constants check, security scanners) and their configuration | real | DEP entries with pins and update policy in the HLS; the configuration files are protected (D-977); decides OC-3 |
| A model provider behind IF-103 (ModelAccess); the fake model server of the test suite for every check of the core | stand-in (a fake model server) | Ollama and the pinned models are MIA's dependency, not the core's (owner 2026-12-13); a real run only indirectly through MIA, from the main session after `ListAgents`, and never decides OC-1 |
| PostgreSQL 16 database server, outside every agent (D-971) | real in a throw-away container | contract suite IF-102 |
| The repository https://github.com/maldun/MIA-Kokoro (stage 2) | real from KOKORO.REPO on | nothing pushed before; only the owner pushes |
| Hard bounds | none known | the prototype found none; any would be an HR item |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| Three subgoals SEAMS, FOLDER, REPO (`findings.md` §3; the owner's two stages of D-756 (3) become SEAMS+FOLDER = stage 1, REPO = stage 2) | split (owner, 2026-12-13, D-978) | 15 top-level items (8 FR, 5 NFR, 2 STAB) against a limit of about 8; more than 160 protected files affected; SEAMS is the riskiest part and can be checked before any file moves (import scan, all tests green with no protected test changed); REPO needs the owner's push and a repository of its own | 2026-12-13 |
| The quality work (OC-3) as a fourth subgoal KOKORO.QUALITY | keep together (owner, 2026-12-13, D-978): a slice of its own per moved part inside FOLDER | the files must be touched anyway when they move; a part is then moved, tidied and checked for behaviour in one slice, so a quality refactoring never changes a file twice; SEAMS only meets the standard on the code it changes, REPO runs the same gate in its own repository | 2026-12-13 |
| FOLDER cut further by part (Store, Model, Graphs, Run, Context, Evaluation and generic tools, Graph web part, Set-up) | no further subgoal; one slice per part in `plan.md` (tasks, each reviewable in one sitting) | a part is not observable alone by users; the slices share the frozen interfaces of the core's boundary | 2026-12-13 |

## Scope
<!-- Every FR/NFR/STAB of top-level-spec.md. All in: KOKORO exists to deliver them (the non-goals are in the TLS §2). -->
| Item | In/Out | Reason |
|---|---|---|
| FR-112 | in | another agent on the core alone (OC-2); FOLDER |
| FR-113 | in | MIA behaves identically after each stage (OC-1); all three subgoals |
| FR-114 | in | nothing of MIA's character, chat or page in the core, relaxed by D-974 (OC-4); SEAMS |
| FR-115 | in | one set-up step from an agent's settings (OC-2); SEAMS |
| FR-116 | in | same result for change, check, playback, restore whoever asks (OC-1); SEAMS |
| FR-117 | in | trust rules apply to every agent (OC-2); FOLDER |
| FR-118 | in | everything stored before reads unchanged (OC-1); FOLDER |
| FR-119 | in | MIA names the core's version, stage 2 (OC-5); REPO |
| FR-120 | in | the graph pages as the core's optional part, D-963 (OC-2); FOLDER |
| FR-121 | in | several agents in one store, MIA unchanged, D-972 (OC-2); FOLDER |
| NFR-027 | in | the core depends on nothing of MIA or the web interface (OC-4); SEAMS |
| NFR-028 | in | runs recorded before replay after (OC-1); SEAMS, checked again in FOLDER and REPO |
| NFR-029 | in | a developer builds an agent from the core's description alone (OC-2); FOLDER |
| NFR-030 | in | what a trusted transform may do is stated for every agent (OC-2); FOLDER |
| NFR-034 | in | code quality of the moved code, D-977 (OC-3); FOLDER, held again in REPO and on the code SEAMS changes |
| STAB-005 | in | accepted results kept after each stage and update (OC-1, OC-5); FOLDER and REPO |
| STAB-006 | in | a core rebuilt from its specification keeps the accepted results (OC-1); checked at the end of REPO |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| K-core (library every agent builds on: store, model access, graphs, run, context, evaluation, generic tools, set-up) | real | moves into `mia_kokoro` in FOLDER; the code to be brought to the quality standard (OC-3) |
| K-mia (MIA as the first agent: persona, behaviour, her tables, scorers, `Communicator`, digest) | real | adapted to the core's boundary, D-973; touched only where a seam requires it |
| K-web (MIA's Flask interface, accounts, sockets, presets, character) | real | unchanged apart from the wiring; stays MIA's |
| K-graphweb (graph routes, build route, graph pages; optional part of the core, D-963) | real | moves with the core; takes the agent's access check |
| K-hello (a minimal second agent) | real | small; proves OC-2; starts from the prototype's `hello_agent.py` |
| The database server | real | outside the agents (D-971); contract suite IF-102 |
| Prototype code (`prototype/g-v4.kokoro`, head 47fc9b3b) | real | status `working` until its task makes it real; the reuse map decides what enters; only through Plan's reuse review |

## Frozen requirements
<!-- Proposed: requirements several subgoals rely on get `Frozen: G-V4.KOKORO` when the requirements are written (step 1b); the interfaces of the core's boundary (Setup, Registration, Run, Graphs, Context, Evaluation, Store, ModelAccess, AccessCheck, DatabaseServer) get their IF numbers from the register in step 4 and are frozen with their mocks and contract suites before any subgoal starts. -->
| Requirement | Shared by | Reason |
|---|---|---|
| FR-113 (identical behaviour, OC-1) | SEAMS, FOLDER, REPO | every subgoal is checked against it |
| FR-118 (stored data read unchanged) | SEAMS, FOLDER, REPO | the store layout must not change under any stage |
| NFR-034 (quality standard) | SEAMS, FOLDER, REPO | one standard, one baseline, the same configuration in each |
| STAB-005 (accepted results kept) | FOLDER, REPO | checked after each stage |
| The interfaces of the core's boundary (IF numbers reserved in step 4) | SEAMS, FOLDER, REPO | each stage builds against the same mocks and contract suites |

## Agreement
<!-- All subgoals agree to the split before any starts. The owner decided the split on 2026-12-13 (D-978); the box is his to tick, not pre-signed. -->
| Subgoal            | Agreed by                   | Date |
|--------------------|-----------------------------|------|
| G-V4.KOKORO.SEAMS  | [X] Stefan Reiterer (owner) | 2026-12-20     |
| G-V4.KOKORO.FOLDER | [X] Stefan Reiterer (owner) | 2026-12-20     |
| G-V4.KOKORO.REPO   | [X] Stefan Reiterer (owner) | 2026-12-20     |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | 2026-12-11, `explore/kokoro` merged here: TLS approved (FR-112 to FR-121, NFR-027 to NFR-030, STAB-005, 006), prototype round 01 validated, handover `handover-2026-12-11-explore.md` |
| Plan | done | `plan.md` approved 2026-12-20, tag `plan-baseline-kokoro`; started 2026-12-13 (D-976, D-977) |
| Implement | done | in the subgoals: SEAMS T-00 to T-06, FOLDER T-11 to T-19, REPO T-21 to T-23, all merged into `goal/v4.kokoro` |
| Verify | done | `verification-report.md` (`737f0c51`) and, after T-24, `verification-report-t24.md`: signed by the owner 2026-12-26, verified with accepted deviations; routes of the findings D-1063, D-1064 |
| Commit | done | merged into `goal/v4` (`caa959c8`) 2026-12-26 at the owner's request; subgoal, no version |
| Deploy | done | 2026-12-26, current-state deployment `dev+caa959c8` on the living MVP, no release and no version (subgoal); the hello agent's six steps pass in the deployed image; `deployment-record.md` |
| Validate | done | 2026-12-26: user tests suggested in `validation-tests.md`; the owner closed the goal. Delivered and ready to try, **not validated**; STAB-005 and STAB-006 undecided |

## Joint amendments
| ID | Requirement | Agreed by | Date |
|---|---|---|---|

## First look (2026-12-01, read only, for Explore)
- Of 119 modules at the root, 10 import Flask (`web_app.py` and nine `*_api.py`). The closure of the core modules (runner, graph run, core, toolbox, graph model and tables, rule set, context builder, storage, model layer, harness) holds 45 modules and no Flask module; storage (files, PostgreSQL) and the model layer (Ollama) are inside it.
- MIA-specific modules the core pulls in: `chat_log` (from `storage`), `persona` and `skill_digest` (from `harness`), `behaviour` (from `core`, `common_operations`, `harness`), `constants` (from `workflow_library`); each needs a cut, likely by handing it in from outside.
- What assumes the flat layout: the import fallback in every module; about 359 test files that set `sys.path`; protected acceptance tests that find the repository by `storage.py`; `__file__` paths (e.g. `skill_converter.py`); the data folders `library/`, `skills/`, `eval/`; `tools/`, `deploy/` and the living MVP's post-merge hook. Protected tests that change need amendments.
- RUN made the graph runner a module boundary without a package (A-190); this goal goes further.

## Explore (2026-12-11, scope widened by the owner to the whole system)
Read only. Artifacts: `research.md` (facts with file:line), `findings.md` (18 findings, the proposed core / MIA / web cut and a proposed split into SEAMS, FOLDER, REPO), `top-level-spec.md` (draft: FR-112 to FR-120, NFR-027 to NFR-030, STAB-005, STAB-006). Owner's decisions D-960 to D-967 (`../../review-log.md`): number blocks; OC-1 stays **identical** (D-961), compared through model requests and replay; other agents use the core in the same program (D-962); the graph pages become an optional web part of the core (D-963); seams only, behaviour fixes to goals of their own (D-964); the generic tools go into the core (D-965); the name `mia_kokoro` (D-966); a living prototype after the TLS is approved (D-967). Open for the owner: TLS approval, then the prototype run authorization. Later the same day: D-968 (the architecture model's part tree becomes the node tree; nodes are closed systems that interact only through their interfaces, each a port and a connection; a check keeps model and `decomposition.yaml` in step; the `decomposition` skill got rule 7) and D-969 (done in KOKORO's Plan, before the cut).
- D-970: the node-shaped architecture drafted as a preview in Explore (`architecture-preview.sysml`, `architecture-preview.md`); Plan reviews and adopts it.
- D-971, D-972: the database server stays outside; KOKORO holds the connector, own records per agent, core records shared; FR-121 added to the TLS after its approval (owner confirms).
- D-973 to D-975: one AgentParts per agent without globals (protected tests amended in Plan), FR-114 relaxed, carry-over of prototype run 01 decided.

## Plan (started 2026-12-13, line of work `goal/v4.kokoro`)
- D-976 (owner, 2026-12-13): FR-121 (D-972) and the relaxed FR-114 (D-974) confirmed. Take-over mode of the prototype: high-level spec reviewed as usual; low-level spec adopted by the agent "as you see fit" (the agent adopts the prototype's requirements, architecture, test spec and `decomposition.yaml` as Draft and reviews them by group where they touch what users or other agents observe; internal detail is taken over with a logged `accept`); reuse map reviewed as usual (small batches, D-975's carry-over as the start).
- D-977 (owner, 2026-12-13): KOKORO is the opportunity to improve the code quality with the revised implementation skill (`my-claude-skills`, `skills/implement-phase` and `dev-workflow` of 2026-12-13: formatter, linter, two type checkers, complexity limits, constants in their own files, docstrings, no duplication, secure coding, refactorings as own commits). Scope: **all code that moves into `mia_kokoro`**; MIA's own agent and web code only where a seam touches it. Checked by **OC-3** and NFR-034 (zero findings, no raised limit, no exception); Plan records today's finding counts of the code to be moved as the baseline. The rule of D-964 stays: **structure only**, behaviour identical (OC-1); a defect found on the way becomes a finding or a candidate goal, not a fix inside KOKORO; refactorings come in their own commits with characterization checks first.
- Open for Plan step 0 (goal and scope): the split into subgoals (proposed in `findings.md` §3: SEAMS, FOLDER, REPO) and where the quality work sits in it (proposal: a slice of its own per moved part, so each part is behaviour-checked and quality-checked together); supervision; the exit criterion. Needs the revised implementation skill installed (`relink.sh` after the session that revises it has finished) before Implement starts.
