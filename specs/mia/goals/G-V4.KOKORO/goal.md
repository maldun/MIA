# Goal G-V4.KOKORO – MIA-kokoro: the agent core as a part of its own

Proposed 2026-12-01 by the owner (D-756), during BUILDER's Implement. Explore has not started; the outcome criteria below are the owner's words, to be confirmed in Explore.

- Kind: subgoal
- Parent: G-V4
- Statement: The core of MIA – the runner, the graph tools, the context graph and its builder (the harness), with its access to the database and the model – lives apart from the web interface as MIA-kokoro, so that other agents can be built on it; MIA behaves exactly as before.
- Exit criterion: to be set in Plan; at least the equivalence of OC-1 on both stages
- Subgoals: – (two stages, see below; Plan decides whether they become subgoals)
- Supervision: to be decided in Plan
- Accepted by: [ ] Stefan Reiterer (owner), at the merge into `goal/v4`
- Line of work: `goal/v4.kokoro`, cut from `goal/v4` at `7b04de5d` on 2026-12-13 (Plan; `explore/kokoro` merged in; D-976)
- Worktree: `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro`
- Depends on: every other G-V4 subgoal merged into `goal/v4` (D-756 (2): done in one go after them), **except G-V4.CHATPIPE and its subgoals EMOTION, RECORD, LEARN, which come after KOKORO's two stages** (owner 2026-12-05, D-TBD; changes D-756 (2) for these four)
- Note: written by the agent 2026-12-01 from the owner's words; the read-only first look below is not Explore
- Status: Proposed

## Stages (owner, D-756 (3))
1. MIA-kokoro is a folder of the MIA repository.
2. MIA-kokoro moves to a repository of its own; MIA uses it from there.

Repository of stage 2 (opened by the owner 2026-12-01): `https://github.com/maldun/MIA-Kokoro.git`, branch `main` (one commit at `d16365bf` on 2026-12-01). Nothing is pushed there before stage 2; only the owner pushes.

## Outcome criteria (owner's words, to confirm in Explore)
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given the same inputs, models and stored graphs, when MIA runs on the separated MIA-kokoro, then she behaves the same as before the separation (MIA and MIA-kokoro together are the same agent) – after stage 1 and again after stage 2 | D-756 (4) |
| OC-2 | Given MIA-kokoro without the web interface, when another agent uses it, then it can run workflows, use the graph tools, the context graph and its builder, and reach the database and the model | D-756 (1) |
| OC-3 | Given the code that makes up MIA-kokoro, when the one written quality standard's automatic checks are run on it (layout, linting, types, size and complexity limits, constants apart from the code that uses them, no duplicated logic, documentation of every public part, secure coding), then they report nothing, no limit was raised and no exception was granted; and MIA behaves as in OC-1. A defect found on the way becomes a finding for a goal of its own | NFR-034, D-977 (proposed 2026-12-13; confirmed with the TLS) |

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
