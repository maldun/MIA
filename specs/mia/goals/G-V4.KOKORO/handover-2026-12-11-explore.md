# Handover: G-V4.KOKORO Explore done, Plan next (2026-12-11)

For the session that starts Plan (Sonnet, fresh context, `dev-workflow` + `agent-app` + `plan-phase` + `agent-app-plan` + `decomposition`). Read this, then the files it names; the chat that produced them is not needed.

## Where things are
| What | Where |
|---|---|
| Explore branch | `explore/kokoro`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/kokoro-explore`, branched from `goal/v4` at `7297ed1c`, head `16155576` (this handover comes after it) |
| Prototype branch | `prototype/g-v4.kokoro`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-kokoro`, head `47fc9b3b`; its spec folder is copied to `explore/kokoro` (`8261aac6`), its **code is not**: it reaches the goal's line only through Plan's reuse review |
| Skills changed in this Explore | `decomposition` rule 7 (nodes are closed systems; my-claude-skills `b2ccb52`); signable prototype sign-offs in `explore-phase` templates and `spec_check.py` PT3/PT9/PT10 (`574d655`, `6adc2e3`) |
| Pushed | nothing; only the owner pushes (commands at the end) |

## Inputs for Plan (all in `specs/mia/goals/G-V4.KOKORO/`)
- `top-level-spec.md`: **Approved**, FR-112 to FR-121, NFR-027 to NFR-030, STAB-005, STAB-006; fingerprint `710402449ef2`. Two changes after the approval wait for the owner's confirmation: FR-121 added (D-972) and the FR-114 outcome relaxed (D-974); the sentence "Changed after the approval" in the header says so.
- `research.md`: facts with file:line; `findings.md`: findings 1 to 17 and 10b, the proposed cut (§2), the split into KOKORO.SEAMS, KOKORO.FOLDER (stage 1) and KOKORO.REPO (stage 2) (§3), hidden interfaces across node borders (§4).
- `architecture-preview.sysml` + `.md`, `diagrams/` (D-970): today's node tree as the part tree with all 19 interfaces of `decomposition.yaml` connected (22 connections), and the cut (KokoroCore with services and optional graph web part, MiaAgent, MiaWeb; database server outside, D-971). Not installed; `architecture.sysml` is unchanged. Redraw with `tools/sysml_preview_dot.py` (commands in its header).
- `prototype/rounds/01/`: `run.md` (authorized, fingerprint rows signed), `prototype-report.md` (carry-over decided and signed, D-975), `validation.md` (signed; results below), `developer-description.md`, `graph-pages-walkthrough.md`, `decomposition.yaml` (K-core, K-mia, K-web, K-graphweb, K-hello), `import_scan.py`; `prototype/status.md` (parts `working` or `mock`, none `real`).
- `goal.md` (Explore section, decisions listed) and `specs/mia/review-log.md` (rows D-960 to D-975).

## Decisions of this Explore (owner, 2026-12-11)
| ID | Decision |
|---|---|
| D-960 to D-967 | scope widened to the whole system; OC-1 stays **identical**; agents use the core as an in-process library; the core ships the graph pages as an optional web part (D-963); seams only, fixes go to own goals (D-964); generic tools in the core (D-965); package name `mia_kokoro`; prototype accepted, MVP (D-967) |
| D-968, D-969 | the architecture model mirrors the node tree: nodes are closed systems that meet only through their interfaces; done in KOKORO's Plan |
| D-970 | architecture preview drafted in Explore; Plan reviews and adopts it |
| D-971 | the database server is outside every agent; the core holds the connector; each agent's own records carry its name, the core's records are shared, notices carry their owner |
| D-972 | several agents on one store inside KOKORO, MIA unchanged through a default name space; FR-121 |
| D-973 | one `AgentParts` per agent (name, tables, functions, evaluation targets), handed to each instance by the set-up; no module globals, no fallback to MIA by module name; the protected tests that build `Storage`/`Core` bare or read `common_operations.FUNCTIONS` are amended in Plan (the agent drafts, the owner approves) |
| D-974 | FR-114 relaxed: a default that names MIA may stay if every agent can replace it |
| D-975 | carry-over: seams 1 (graph edit, builder runs) and 3 (`ModelProfiles`) adopted; seams 2, 4, 5 (tables, registry, set-up) adapted to D-973; `hello_agent.py`, `same_change_both_ways.py`, `import_scan.py` adopted as the start of Plan's checks; the documents adapted as starting text |

ID blocks of G-V4.KOKORO: D-960..979 (used to D-975), A-320..329 (none used), TD-160..169 (none used). Every other ID through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve <KIND> --owner G-V4.KOKORO --what "..."`.

## Prototype validation (round 01, owner)
| Item | Result | Finding for Plan |
|---|---|---|
| FR-112 | met | – |
| FR-113 | partly | FB-018: compare the requests sent to the model and replay recorded runs on the seamed code |
| FR-114 | partly | FB-019: sort the remaining MIA words per D-974 |
| FR-115 | partly | FB-020: MIA starts through the set-up (`web_app.py`, `Communicator`, `ModelProfiles`) |
| FR-116 | partly | FB-021: also compare playback and restore |
| FR-120 | partly | FB-022: build the graph pages as the core's optional part |
| NFR-027 | partly | FB-023: no default by module name; the scan also catches names loaded as strings |
| NFR-029 | not tried | – |
Other items: outside the run's scope. Nothing noticed beyond the outcomes.

## What Plan does first
1. The owner confirms FR-121 and the relaxed FR-114 (then the "Changed after the approval" sentence can go).
2. Goal and scope (step 0): KOKORO.SEAMS as the first slice (TLS §2); subgoals and their supervision.
3. High-level spec, then adopt the architecture preview into `architecture.sysml` and `decomposition.yaml` (D-969, D-970), with port defs and connects per interface and the gaps it found: the chat agent N-2.2 calls the model server without a declared interface; IF-404 and IF-405 missing from the N-2 and N-2.4 boundaries; ResearchSuite and LearningLayer belong to no node; N-4.2 has no interface.
4. New interfaces of the core's boundary (Setup, Registration, Run, Graphs, Context, Evaluation, Store, ModelAccess, AccessCheck, DatabaseServer) get IF numbers from the register, with contract suites and mocks fixed before children start.
5. The protected-test amendment of D-973, drafted under `specs/mia/amendments/`, never installed by the agent.
6. Reuse map for the prototype code (`prototype/reuse-map.md`, keep / keep+tests / adapt / rewrite / drop per module), signed before Implement; open questions 1 to 7 of the prototype report.

## Cautions
- Do not touch other worktrees, in particular goal-v4-editplus and CHATPIPE's goal folders; FB-018 to FB-020 touch the chat path that CHATPIPE also changes.
- Never edit Status lines; gates are the owner's.
- Real model runs (FR-113 comparison) only from the main session, after `ListAgents`.

## Push commands (owner)
```
git -C /home/maldun/prog/Python/MIA/.claude/worktrees/kokoro-explore push -4 -u origin explore/kokoro
git -C /home/maldun/prog/Python/MIA/.claude/worktrees/prototype-kokoro push -4 -u origin prototype/g-v4.kokoro
git -C /home/maldun/prog/Skills/my-claude-skills push -4
```
