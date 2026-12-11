# Prototype validation: G-V4.KOKORO, round 01

<!-- Drafted by the agent on 2026-12-11 for the owner: the steps come from each outcome's Given / When, the commands from prototype-report.md.
     The owner tries, observes and judges; the Observed and Result cells and the sign-off are the owner's. Checked by spec_check.py PT10 and PT11. -->

**Validated by:** Mal'Dun Finsterschreck
**Date:** 2026-12-11

Prototype state: branch `prototype/g-v4.kokoro`, commit `47fc9b3b` · Where it runs: the worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-kokoro`, with `P=/home/maldun/prog/Python/venvs/mia312/bin/python`. No model server and no network are needed: the second agent runs on a scripted model and a temporary store.

## Outcomes
| Item | What the user tried (Given / When from the outcome) | What was observed | Result (met / partly / not met / not tried) | Finding |
|---|---|---|---|---|
| FR-112 | Given the core alone, a minimal second agent is built on it: run `$P prototype/hello_agent.py`. Check steps (a) to (f): a stored graph runs; a change is saved as a new version and a broken copy is refused with its rule named; a context graph is built from one document with proposals only; only confirmed items are read; three cases are evaluated; the store opens with the agent's own table and none of MIA's. Last check, which `hello_agent.py` does not print itself: run it through the module check in "Commands" below, which lists the MIA, web and Flask modules loaded. | Owner's run 2026-12-11: (f) 20 tables, the agent's own `notes` present, MIA's `votes` absent; (a) run done from the stored graph `verify.single@1@1`, verdict supported; (b) version 2 saved, broken copy refused with `connection_endpoints`; (c) 1 proposed item; (d) 0 items before, 1 after confirming; (e) 3 of 3 cases pass. Module check (agent's run, same commit): none loaded. | met | – |
| FR-113 | Given the same code paths, MIA behaves as before: compare the unit-test runs base against after in `prototype-report.md` (Prototype tests). Optionally start MIA from the prototype worktree and chat a little. The report says this is an indication only: no comparison of the requests sent to the model, and no replay. | | partly | FB-018 |
| FR-114 | Look through the core modules (`core_tables.py`, `graph_edit.py`, `graph_service.py`, `kokoro_setup.py`, `agent_registry.py`, `storage.py`, `core.py`, `harness.py`) for persona, emotion words, voice, character, chat page or MIA's records. Under the relaxed outcome (D-974), a default that names MIA may stay if an agent can replace it. The report lists what is left. | | partly | FB-019 |
| FR-115 | Given an agent's settings, one step sets it up: read `kokoro_setup.build` and the top of `hello_agent.py`. MIA does not start through it yet: `web_app.py` still wires itself. | | partly | FB-020 |
| FR-116 | Given a stored graph, the same change is made through MIA's route and through the core: run `$P prototype/same_change_both_ways.py`. Check that both give the same new version, the same refusal with the same rule, and the same record. Playback and restore were not compared. | Owner's run 2026-12-11: save, core and route both version 2, changed, logged, 1 entry, same; refusal, both 422 `rules_broken` with `connection_endpoints`, same; graph, version and record of changes equal; RESULT identical. | partly | FB-021 |
| FR-120 | The graph pages offered to any agent: read `graph-pages-walkthrough.md`. This is a mock-up only; no pages were built for the second agent. | | partly | FB-022 |
| NFR-027 | Given a change in MIA's parts, the core needs no change. The import scan (`prototype-report.md`, "Import scan") shows the core reaching no MIA, web or Flask module; rerun it with the command given there. Known hole: the two defaults that load MIA's parts by module name. D-973 removes them in Plan. | | partly | FB-023 |
| NFR-029 | Given only the core and its description, read `developer-description.md` as if you had never seen MIA. Could you build the hello agent from it alone, without reading MIA's code? | | not tried | – |
| FR-117 | outside the scope of run 01 (not built in this run) | – | not tried | – |
| FR-118 | outside the scope of run 01 (old data was not touched) | – | not tried | – |
| FR-119 | outside the scope of run 01 (stage 2) | – | not tried | – |
| FR-121 | outside the scope of run 01 (added after the run, D-972) | – | not tried | – |
| NFR-028 | outside the scope of run 01 (not built in this run) | – | not tried | – |
| NFR-030 | outside the scope of run 01 (not built in this run) | – | not tried | – |
| STAB-005 | outside the scope of run 01 (not built in this run) | – | not tried | – |
| STAB-006 | outside the scope of run 01 (stage 2) | – | not tried | – |


## Commands
Run from `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-kokoro`:
```
/home/maldun/prog/Python/venvs/mia312/bin/python prototype/hello_agent.py
/home/maldun/prog/Python/venvs/mia312/bin/python prototype/same_change_both_ways.py
/home/maldun/prog/Python/venvs/mia312/bin/python -c "import runpy, sys; runpy.run_path('prototype/hello_agent.py', run_name='__main__'); bad = {'flask','web_app','communicator','persona','behaviour','chat_log','skill_digest','digest_score','record_tables','mia_registrations','accounts','graph_api_v2','voice_lines','tts'}; print('MIA/web modules loaded:', [m for m in sys.modules if m.split('.')[-1] in bad or m.split('.')[0] == 'flask'] or 'none')"
```
Finding column: an `FB-xx` item, an `ASM-nn` assumption that turned out wrong, or `TLS` for a proposed change of the outcome itself (the owner decides).

## Beyond the outcomes
- Things the owner noticed that no outcome mentions (missing, surprising, annoying): <list, each as FB-xx or "no action">

## What this changes
| Finding | Goes to | Change |
|---|---|---|
| D-973 (already decided) | high-level spec, low-level requirements, a protected-test amendment | one AgentParts per agent, no globals, no default by name |
| FB-018 | test scenario, HLS measure of FR-113 | compare the requests sent to the model and replay recorded runs on the seamed code |
| FB-019 | low-level requirements of the core | sort the remaining MIA words per D-974: replaceable defaults stay, the rest moves to MIA |
| FB-020 | task in KOKORO.SEAMS | MIA starts through the set-up step: `web_app.py` and `Communicator` switched to it and to `ModelProfiles` |
| FB-021 | test scenario of FR-116 | also compare playback and restore both ways |
| FB-022 | KOKORO.FOLDER | build the graph pages as the core's optional part (walk-through as starting text) |
| FB-023 | D-973, coupling check | no default by module name; the import scan also catches names loaded as strings |

Hand-over to Plan: the prototype's drafts are taken over as starting text (D-975) and changed by the table above, then go through the normal Plan pipeline and the plan gate.
