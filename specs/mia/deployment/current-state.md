# Current-state deployment: MIA (the living MVP)

**Kind:** current-state, never a release (D-750)   **Running:** dev+7752f431   **Commit:** 7752f431cf5e5806232ff4a77adf3aa1aeba35af
**How to reach it:** http://127.0.0.1:8686 and https://localhost:8687 (loopback only; the https front has its own local CA, the browser asks once; log in there, as in the release); the label is in the About box of the menu, and `podman exec <mia container> python -m MIA --version`
**Last refresh:** 2026-11-29 21:21:29 CET, 7752f431cf5e5806232ff4a77adf3aa1aeba35af -> dev+7752f431: running
**Data:** a copy of the release's whole data folder (volume `mia_mia-data`, read only; D-754) made at 2026-11-29 21:21:44 CET into the volume `mia-live-data-7752f431-20261129-212129`: the store (files, folder `db`) by the whole-store move (6 records), memories, chat log, calibration, library index and the other files as they are; the living MVP never writes the release's data (D-751)
**Environment:** podman-compose project `mia-live` (deploy/compose.yaml with deploy/compose.live.yaml): mia, its https front, the graph container and searxng; no database, no Ollama of its own (the model server of OLLAMA_URL); the login settings of the release (D-753)
**Deploy command:** `deploy/deploy-current.sh [<commit>]` (default: the head of goal/v4); refreshed after each local merge of a goal/v4.* branch by `tools/hooks/post-merge-living-mvp` once the owner installed it (it also commits this record, D-752), or by the merging session
**What it can show:** `specs/mia/goals/G-V4/prototype/status.md`
**Rollback:** `deploy/deploy-current.sh <earlier commit>`; stop it: `podman-compose -p mia-live down` (in the checkout under `/home/maldun/.local/state/mia-live/mia-live/checkouts`). No credentials in this record.
