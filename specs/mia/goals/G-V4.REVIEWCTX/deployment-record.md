# Deployment record: G-V4.REVIEWCTX → the owner's host (living MVP `mia-live`)

**Kind:** subgoal (no version, no tag); current-state deployment   **Status: PARTIAL, blocked on slice 1 (the owner's graphs)**
**Commit:** `goal/v4` @ `cfa9e15b` (REVIEWCTX merged); the living MVP runs `dev+cfa9e15b` (refresh 2026-12-14 00:33, record `specs/mia/deployment/current-state.md`)
**Goal:** G-V4.REVIEWCTX (data only: skills, pipelines, nodes; no program code)   **Prepared by:** Claude session (Sonnet), 2026-12-14; the owner merged, pushed and refreshed the MVP
**Target:** Fedora 45, podman, loopback only: `mia-live` at http://127.0.0.1:8686 and https://localhost:8687; data volume `mia-live-data-cfa9e15b-20261214-003327` (a copy of the release data; the release volume `mia_mia-data` is never written)

## Preflight
| Check | Result |
|---|---|
| Ollama 0.40.5 reachable (`preflight_agent.py --pins specs/mia/eval-spec.md`) | PASS |
| MP-full `gemma4:26b` digest 001e5dafc3c7 = pin; MP-light `gemma4:12b-it-qat` 38044be4f923 = pin; MP-tiny `llama3.2:latest` a80c4f17acd5 = pin | PASS |
| `mia-live_{mia,graph,https,searxng}_1` up | ok (graph and searxng up 43 s at the check, after the refresh) |
| Pin and option changes in this goal | none (no model, no option, no sandbox change) |

## Smoke tests
| Test | Result |
|---|---|
| SMOKE-REVIEWCTX-001 `tests/smoke/smoke_reviewctx.py --files <copy of the MVP's `db`>` (copy by `podman unshare`, read only) | **red, as expected before slice 1**: 0 graphs in the store; ctx.review, ctx.optimisation, ctx.signals, ctx.numerical_analysis, ctx.algebra, ctx.fields, ctx.none all missing (7 findings). Not a defect of the build. |
| SMOKE-REVIEWCTX-002 `--host` (real model, REQ-RCX-019, 024) | **not run**: needs the graphs (-001 green) and `ListAgents` plus a message to running sessions first |
| Smoke eval | none: no eval suite is touched by this goal (data-only change of five skills) |

## Rollback
`deploy/deploy-current.sh <earlier commit>` (the previous skills and pipelines are in the earlier commit); stop: `podman-compose -p mia-live down`. No pins changed, so no model rollback. Nothing of the owner's data was written.

## Open before this record is complete (owner, then session)
1. Slice 1: name the documents, build the five graphs and `ctx.fields` (`other` first) in the MVP's store (test-protocol-1.md).
2. Re-run SMOKE-REVIEWCTX-001 (must be green), then -002 after `ListAgents`.
3. Fill the two rows above, then set Deploy to done in the Phases table (owner) and hand over to Validate (VAL-017 to 019, INFO-RCX-001).

## Known issues
F-2, F-3, F-4, F-5, F-6 of the verification report; F-4 and F-5 left for the next iteration (owner).
