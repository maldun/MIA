# Prototype status: G-V4.KOKORO (living prototype)

Single source for what the KOKORO prototype can show (`dev-workflow/references/prototyping.md`). Started 2026-12-11, before round 01; round 01 has been run (see `rounds/01/prototype-report.md`); parts the run built are `working` or `mock`, none is `real`.

Demonstrator deployed at: none (the minimal agent is a script run in the prototype worktree; MIA's living MVP stays as in `specs/mia/deployment/current-state.md`) · Last updated: round 01, 2026-12-11

| Part / feature | Requirement IDs | State (mock / working / real / not yet / retired) | Made real by task | Commit | Date | Notes |
|---|---|---|---|---|---|---|
| Seams in the flat layout (edit semantics and builder runs out of the web module, core tables and registration, model profiles as a value, clock helper) | FR-114, NFR-027 | working | – | 8e2500ac, 55a2397a, 243bf847, eeed4a70 | 2026-12-11 | findings 2, 3, 4, 6, 14 cut; the default registrations of MIA are still loaded by name (see report) |
| One set-up function (settings in, services out) | FR-115 | working | – | eeed4a70 | 2026-12-11 | `kokoro_setup.build`; web_app.py does not call it yet |
| Minimal second agent (stored workflow, graph change, context build and read, evaluation, store) | FR-112, FR-116 | working | – | eeed4a70 | 2026-12-11 | `prototype/hello_agent.py`, scripted model; FR-116 for one change made through the route and through the core: `prototype/same_change_both_ways.py`, identical |
| Developer description, one page | NFR-029 | working | – | see the docs commit of the run | 2026-12-11 | draft: `rounds/01/developer-description.md` |
| Graph pages for another agent, walk-through | FR-120 | mock | – | see the docs commit of the run | 2026-12-11 | text only: `rounds/01/graph-pages-walkthrough.md` |
| MIA unchanged on the seamed code (indication only) | FR-113 | working | – | eeed4a70 | 2026-12-11 | root unit tests: base 2832 run, 2 failures, 1 error (podman/deploy); after 2835 run, 1 failure (fixed afterwards, test_config scan); protected tests not changed |
| Edit semantics, builder runs, library restore as services of the core (SEAMS T-03) | REQ-KOK-016 to 019, 031 to 033 | working | T-03 | df023197 | 2026-12-20 | `graph_service`, `graph_edit`; IF-408 real side with A-354 (346b726d); re-exports of `graph_api_v2` out except four kept for protected files |
| Model access, core and harness without MIA's modules (SEAMS T-04) | REQ-KOK-020 to 025, 035 | working | T-04 | uncommitted at the report | 2026-12-20 | one `ModelProfiles` for MIA's Communicator and the runner (D-975); IF-409 real side drafted as A-355, not installed; two MIA words remain in the harness (finding, hook missing in IF-407); the T-02 bridge for `behaviour.FUNCTIONS` stays (`test_skill_binding.py`) |
| MIA's process calls the set-up (SEAMS T-05) | REQ-KOK-011 (MIA's side), FR-113 | real | T-05 | uncommitted at the report | 2026-12-20 | the tools hand the Core `mia_registrations.registry()` (`tests/test_tools_registry.py`); `web_app.py` builds Core, library, toolbox and graph services through `kokoro_setup.make_services` with her own objects (lazy live store, votes store, Core extras, pins); `build` unchanged; IF-406 v3 (A-356) names the public parts, owner installs |
| K-mia as one AgentParts, her AccessCheck, the hello agent (SEAMS T-06) | REQ-KOK-040, 041, 044; HR-015, HR-016 | real | T-06 | uncommitted at the report | 2026-12-20 | `accounts_api.AccessCheck` (session of her guard, her owner rule) handed to `make_services`; `prototype/hello_agent.py` runs on the core alone with its own parts (`tests/test_hello_agent.py`, TC-KOK-018); `graph_api_v2` re-exports of the editing functions gone; the T-02 bridge stays (`test_skill_binding.py`); MIA's web_app does not use the Toolbox and Harness of `make_services` (never had either) |
| Trust rules for every agent, data read unchanged, named core version | FR-117, FR-118, FR-119 | not yet | – | – | – | not in round 01 |

## Refreshes from goal/v4
None yet. The prototype branch is cut from the commit of `rounds/01/run.md`; refreshes from `goal/v4` are recorded here as they happen.
