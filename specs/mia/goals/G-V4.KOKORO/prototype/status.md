# Prototype status: G-V4.KOKORO (living prototype)

Single source for what the KOKORO prototype can show (`dev-workflow/references/prototyping.md`). Started 2026-12-11, before round 01; every part is `not yet` until the run authorized in `rounds/01/run.md` has been done.

Demonstrator deployed at: none (the minimal agent is a script run in the prototype worktree; MIA's living MVP stays as in `specs/mia/deployment/current-state.md`) · Last updated: 61c814a1, 2026-12-11

| Part / feature | Requirement IDs | State (mock / working / real / not yet / retired) | Made real by task | Commit | Date | Notes |
|---|---|---|---|---|---|---|
| Seams in the flat layout (edit semantics and builder runs out of the web module, core tables and registration, model profiles as a value, clock helper) | FR-114, NFR-027 | not yet | – | – | – | round 01 (findings 2, 3, 4, 6, 14) |
| One set-up function (settings in, services out) | FR-115 | not yet | – | – | – | round 01 (finding 5) |
| Minimal second agent (stored workflow, graph change, context build and read, evaluation, store) | FR-112, FR-116 | not yet | – | – | – | round 01, scripted model only |
| Developer description, one page | NFR-029 | not yet | – | – | – | round 01 |
| Graph pages for another agent, walk-through | FR-120 | not yet | – | – | – | round 01 at mock-up level |
| MIA unchanged on the seamed code (indication only) | FR-113 | not yet | – | – | – | round 01: root unit tests; proof belongs to Plan and Verify |
| Trust rules for every agent, data read unchanged, named core version | FR-117, FR-118, FR-119 | not yet | – | – | – | not in round 01 |

## Refreshes from goal/v4
| Date | Merge | Line at | Goals now in the prototype | Prototype adapted | Prototype checks after the merge |
|---|---|---|---|---|---|
