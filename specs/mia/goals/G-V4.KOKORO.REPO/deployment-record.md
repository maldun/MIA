# Current-state deployment: G-V4.KOKORO.REPO (side stack `mia-kokoro-repo`)

Written by `deploy/deploy-current.sh`, completed by the agent 2026-12-25. The living MVP `mia-live` (`specs/mia/deployment/current-state.md`) is not touched.

**Checked:** image built from the commit; `--version`; SMOKE-RULES-001 in the image; the copy of the store; http and https show the label; the running container imports the core `f818738` from site-packages; no traceback in its log.
**Tried by the owner (2026-12-25):** opened the link on this stack; "it seems to work fine".
**Not checked:** no other smoke test of `test-spec.md`; the agent sent no model turn.

**Kind:** current-state, never a release (D-750)   **Running:** dev+5fa73a49   **Commit:** 5fa73a49222eb792d22aac3c81d101700a6aa152
**How to reach it:** http://127.0.0.1:8786 and https://localhost:8787 (loopback only; the https front has its own local CA, the browser asks once; log in there, as in the release); the label is in the About box of the menu, and `podman exec <mia container> python -m MIA --version`
**Last refresh:** 2026-12-25 20:32:16 CET, 5fa73a49 -> dev+5fa73a49: running
**Data:** a copy of the release's whole data folder (volume `mia_mia-data`, read only; D-754) made at 2026-12-25 20:32:31 CET into the volume `mia-kokoro-repo-data-5fa73a49-20261225-203216`: the store (files, folder `db`) by the whole-store move (6 records), memories, chat log, calibration, library index and the other files as they are; the living MVP never writes the release's data (D-751)
**Environment:** podman-compose project `mia-kokoro-repo` (deploy/compose.yaml with deploy/compose.live.yaml): mia, its https front, the graph container and searxng; no database, no Ollama of its own (the model server of OLLAMA_URL); the login settings of the release (D-753)
**Deploy command:** `deploy/deploy-current.sh [<commit>]` run with `MIA_LIVE_PROJECT=mia-kokoro-repo`, ports 8786 and 8787, image `localhost/mia-kokoro-repo`; refreshed by hand
**What it can show:** `specs/mia/goals/G-V4/prototype/status.md`
**Rollback:** `deploy/deploy-current.sh <earlier commit>`; stop it: `podman-compose -p mia-kokoro-repo down` (in the checkout under `/home/maldun/.local/state/mia-live/mia-kokoro-repo/checkouts`). No credentials in this record.
