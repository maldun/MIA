# Current-state deployment: MIA (the living MVP)

**Kind:** current-state, never a release (D-750)   **Running:** dev+458462c7   **Commit:** 458462c787c9bd07430a1e3db9c82c3e6fa0320a
**How to reach it:** http://127.0.0.1:8686 (loopback only; the label is in the About box of the menu, and `podman exec <mia container> python -m MIA --version`)
**Last refresh:** 2026-11-29 18:01:13 CET, goal/v4.live -> dev+458462c7: running
**Store:** a copy of the live store (files, volume `mia_mia-data`, folder `db`, read only) made by the whole-store move at 2026-11-29 18:01:27 CET into the volume `mia-live-data-458462c7-20261129-180113` (6 records copied); the living MVP never writes the live store (D-751)
**Environment:** podman-compose project `mia-live` (deploy/compose.yaml with deploy/compose.live.yaml): mia and searxng only, no https front, no graph container; login off (the release's login needs its https front); the model server of OLLAMA_URL
**Deploy command:** `deploy/deploy-current.sh [<commit>]` (default: the head of goal/v4); refreshed after each local merge of a goal/v4.* branch by `tools/hooks/post-merge-living-mvp` once the owner installed it, or by the merging session
**What it can show:** `specs/mia/goals/G-V4/prototype/status.md`
**Rollback:** `deploy/deploy-current.sh <earlier commit>`; stop it: `podman-compose -p mia-live down` (in the checkout under `/home/maldun/.local/state/mia-live/mia-live/checkouts`). No credentials in this record.
