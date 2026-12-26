# Current-state deployment: G-V4.KOKORO (living MVP `mia-live`)

**Kind:** current-state, never a release (D-750)   **Running:** dev+caa959c8   **Commit:** caa959c8fddb1afb5940969de5608e080c0f5e01   **Date:** 2026-12-26
**Core:** `mia-kokoro` at `7cf20eb60fd5ec8cb02b7af4237b2aab68525441`, imported from `site-packages` of the image
**Artifact:** image `localhost/mia:dev` = `localhost/mia:dev-caa959c8`, id `9e79e5d10bc2`
**Environment, data, address:** `../../deployment/current-state.md`. The release stack (`mia_*`) is not touched.

## Checked
| Check | Result |
|---|---|
| Model pins (`preflight_agent.py`, Ollama 0.40.5) | MP-full, MP-light, MP-tiny digests = pins; PASS |
| Refresh by the post-merge hook | smoke rules passed (`../../deployment/current-state.md`) |
| Page on http://127.0.0.1:8686 | 200 |
| `podman logs` of the MIA container | no traceback |
| Version and core commit in the running container | `dev+caa959c8`, `7cf20eb` |
| `prototype/hello_agent.py` in a throw-away container of the image, no network, scripted model (OC-2) | six steps (a) to (f), exit 0; harness 3 of 3 cases `pass` |
| Runbook command for an existing venv (F-14), in a throw-away venv | a plain install kept the old core `aa38613`; `--force-reinstall` moved to `7cf20eb` |

## Not checked
- No smoke eval: KOKORO changes no model step, prompt or pin; OC-1 was compared in Verify on a scripted model.
- No real model turn was sent, and no other smoke test ran. N-7's test spec lists none.
- The owner has not looked at this deployment.

## Rollback
`deploy/deploy-current.sh 3f287b58` (the living MVP before this one). Not tested.

## Open
- The owner's pushes: MIA-Kokoro `main` is 2 commits ahead of GitHub (not part of the pin).
- F-8 (status headers, `Frozen:` marks): accepted by the owner as is (D-1065).
- REQ-KOK-048 (TC-KOK-014) needs a person, in Validate.
