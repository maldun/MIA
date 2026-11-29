# Prototype status: G-V4 (living prototype)

Single source for what the demonstrator can show (`dev-workflow/references/prototyping.md`). Updated with every checkpoint and at merges.

Demonstrator deployed at: the living MVP, http://127.0.0.1:8686 (compose project `mia-live`, `deploy/deploy-current.sh`, T-LIVE-01, D-750, D-751); what runs there and when it was refreshed: `specs/mia/deployment/current-state.md` · Last updated: 2026-11-29 (T-LIVE-01, from `git log --merges goal/v4` and the Phases tables of the subgoals)

What is on `goal/v4` today (2026-11-29, head `c8b4075d`):

| Subgoal | On goal/v4 | Merge commit | Date |
|---|---|---|---|
| G-V4.GRAPHSTORE.CORE | merged (no branch merge: built on the line of work, D-414) | Commit `eb5ffb75`, deploy record `61880727` | 2026-11-22 |
| G-V4.GRAPHAPI.RULES | merged | `ae34260a` (and `ceb7097a`) | 2026-11-22 |
| G-V4.VIEW | merged | `34fb0534`; theme fix `eebc315a` (A-176, A-177) | 2026-11-25, 2026-11-27 |
| G-V4.GRAPHSTORE.TRANSFER | merged | `f6ccde75` | 2026-11-27 |
| G-V4.GRAPHAPI.RUN | merged | `1392e5ff` (and `e3286ec4`) | 2026-11-28 |
| G-V4.GRAPHSTORE.MIGRATION | **not merged**: Verify drafted on `goal/v4.graphstore.migration` (fix round A-244, D-578, D-579), 36 commits ahead of `goal/v4` | – | – |
| G-V4.EDIT | **not merged**: only its Plan records (step 0, D-600 to D-606, no code) came in with `ff4b3b70`; the code follows with its merge (handover `b8b0ce7f`) | records only: `ff4b3b70` | 2026-11-28 |

| Part / feature | Requirement IDs | State (mock / working / real / not yet / retired) | Made real by task | Commit | Date | Notes |
|---|---|---|---|---|---|---|
| viewer page: list, drawing, left panel, settings menu, physics, rounded edges | FR-48, FR-49, FR-51, FR-52, FR-53 | real | G-V4.VIEW | `34fb0534` | 2026-11-25 | the round 01 prototype is superseded; in the living MVP the graph page is not reachable (no https front and no graph container in `mia-live`, see current-state.md) |
| graph routes for the stored form (round 01) | FR-48 | retired | G-V4.VIEW | `34fb0534` | 2026-11-25 | replaced by IF-104 v2 |
| scoped record IDs | FR-60 | real | G-V4.GRAPHSTORE.CORE | `eb5ffb75` | 2026-11-22 | |
| atomic save, versions, authors | FR-57, NFR-16 | real | G-V4.GRAPHSTORE.CORE | `eb5ffb75` | 2026-11-22 | |
| same behaviour in files and database | FR-58 | real | G-V4.GRAPHSTORE.TRANSFER | `f6ccde75` | 2026-11-27 | the live store is still files (D-460 (1) open) |
| whole-store move | FR-59 | real | G-V4.GRAPHSTORE.TRANSFER | `f6ccde75` | 2026-11-27 | used by `deploy/deploy-current.sh` for the living MVP's copy of the live store (T-LIVE-01) |
| sync live store to copy | FR-93, NFR-15 | real | G-V4.GRAPHSTORE.TRANSFER | `f6ccde75` | 2026-11-27 | off in the compose configuration (`copy` empty) |
| eight rules and the check route | FR-63, FR-64 | real | G-V4.GRAPHAPI.RULES | `ae34260a` | 2026-11-22 | SMOKE-RULES-001 runs in every living MVP refresh |
| runs from the stored graph | FR-65, NFR-17 | real | G-V4.GRAPHAPI.RUN | `1392e5ff` | 2026-11-28 | |
| graph backend with login, list, versions, history (IF-104 v2) | FR-48, FR-55, NFR-12 | real | G-V4.VIEW | `34fb0534` | 2026-11-25 | |
| kinds and trust marks, read-only fields, text-only display | FR-50, FR-51, FR-54 | real | G-V4.VIEW | `34fb0534` | 2026-11-25 | |
| shared arrangement (reading), history list with stepping | FR-52, FR-55 | real | G-V4.VIEW | `34fb0534` | 2026-11-25 | saving the arrangement is EDIT's FR-74 |
| edit log (backend side: the `changes` route) | FR-76, FR-77, FR-80, FR-81 | real | G-V4.VIEW | `34fb0534` | 2026-11-25 | D-430 (7) |
| conversion of older stores | FR-61, FR-62 | not yet | G-V4.GRAPHSTORE.MIGRATION | – | – | in Verify, not merged |
| editor: change, rule feedback, keep, restore, undo | FR-68, FR-69, FR-70, FR-71, FR-72, FR-73, FR-91, FR-92, FR-95, NFR-19 | not yet | G-V4.EDIT | – | – | not merged (records only) |
| arrangement saving, copy a step | FR-74, FR-94 | not yet | G-V4.EDIT | – | – | not merged |
| playback and comparison | FR-78, FR-79, NFR-20 | not yet | G-V4.REPLAY | – | – | |
| the living MVP: deploy the head of goal/v4 on a copy of the live store, label dev+<commit> | D-750, D-751 (M51) | working | T-LIVE-01 | this commit (goal/v4.live) | 2026-11-29 | not verified yet; `deploy/deploy-current.sh`, `tools/hooks/post-merge-living-mvp` (installed by the owner) |

States: `mock` = looks right or stands in, behavior faked; `working` = functional prototype code built by the agent, not verified; `real` = made or adopted by a normal task (tests first, verified); `not yet` = nothing to show; `retired` = removed or archived at the MVP.
