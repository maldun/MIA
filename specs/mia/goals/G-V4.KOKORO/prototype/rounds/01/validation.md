# Prototype validation: G-V4.KOKORO, round 01

<!-- Drafted by the agent on 2026-12-11 for the owner: the steps come from each outcome's Given / When, the commands from prototype-report.md.
     The owner tries, observes and judges; the Observed and Result cells and the sign-off are the owner's. Checked by spec_check.py PT10 and PT11. -->

**Validated by:**
**Date:**

Prototype state: branch `prototype/g-v4.kokoro`, commit `47fc9b3b` · Where it runs: the worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-kokoro`, with `P=/home/maldun/prog/Python/venvs/mia312/bin/python`. No model server and no network are needed: the second agent runs on a scripted model and a temporary store.

## Outcomes
| Item | What the user tried (Given / When from the outcome) | What was observed | Result (met / partly / not met / not tried) | Finding |
|---|---|---|---|---|
| FR-112 | Given the core alone, a minimal second agent is built on it: run `$P prototype/hello_agent.py`. Check steps (a) to (f): a stored graph runs; a change is saved as a new version and a broken copy is refused with its rule named; a context graph is built from one document with proposals only; only confirmed items are read; three cases are evaluated; the store opens with the agent's own table and none of MIA's. Last check: the closing line names no MIA, web, voice or Flask module as loaded. | | | |
| FR-113 | Given the same code paths, MIA behaves as before: compare the unit-test runs base against after in `prototype-report.md` (Prototype tests). Optionally start MIA from the prototype worktree and chat a little. The report says this is an indication only: no comparison of the requests sent to the model, and no replay. | | | |
| FR-114 | Look through the core modules (`core_tables.py`, `graph_edit.py`, `graph_service.py`, `kokoro_setup.py`, `agent_registry.py`, `storage.py`, `core.py`, `harness.py`) for persona, emotion words, voice, character, chat page or MIA's records. Under the relaxed outcome (D-974), a default that names MIA may stay if an agent can replace it. The report lists what is left. | | | |
| FR-115 | Given an agent's settings, one step sets it up: read `kokoro_setup.build` and the top of `hello_agent.py`. MIA does not start through it yet: `web_app.py` still wires itself. | | | |
| FR-116 | Given a stored graph, the same change is made through MIA's route and through the core: run `$P prototype/same_change_both_ways.py`. Check that both give the same new version, the same refusal with the same rule, and the same record. Playback and restore were not compared. | | | |
| FR-120 | The graph pages offered to any agent: read `graph-pages-walkthrough.md`. This is a mock-up only; no pages were built for the second agent. | | | |
| NFR-027 | Given a change in MIA's parts, the core needs no change. The import scan (`prototype-report.md`, "Import scan") shows the core reaching no MIA, web or Flask module; rerun it with the command given there. Known hole: the two defaults that load MIA's parts by module name. D-973 removes them in Plan. | | | |
| NFR-029 | Given only the core and its description, read `developer-description.md` as if you had never seen MIA. Could you build the hello agent from it alone, without reading MIA's code? | | | |
| FR-117 | outside the scope of run 01 (not built in this run) | – | not tried | – |
| FR-118 | outside the scope of run 01 (old data was not touched) | – | not tried | – |
| FR-119 | outside the scope of run 01 (stage 2) | – | not tried | – |
| FR-121 | outside the scope of run 01 (added after the run, D-972) | – | not tried | – |
| NFR-028 | outside the scope of run 01 (not built in this run) | – | not tried | – |
| NFR-030 | outside the scope of run 01 (not built in this run) | – | not tried | – |
| STAB-005 | outside the scope of run 01 (not built in this run) | – | not tried | – |
| STAB-006 | outside the scope of run 01 (stage 2) | – | not tried | – |

Finding column: an `FB-xx` item, an `ASM-nn` assumption that turned out wrong, or `TLS` for a proposed change of the outcome itself (the owner decides).

## Beyond the outcomes
- Things the owner noticed that no outcome mentions (missing, surprising, annoying): <list, each as FB-xx or "no action">

## What this changes
| Finding | Goes to | Change |
|---|---|---|
| D-973 (already decided) | high-level spec, low-level requirements, a protected-test amendment | one AgentParts per agent, no globals, no default by name |

Hand-over to Plan: the prototype's drafts are taken over as starting text (D-975) and changed by the table above, then go through the normal Plan pipeline and the plan gate.
