# A-275: SMOKE-EDITPLUS-002 runs against the https front of the living MVP and accepts its local-CA certificate (TR-EDITPLUS-009) (G-V4.EDITPLUS, 2026-12-13)

Status: **Proposed** (Deploy, written by the agent outside any implementing session; staged under `specs/mia/amendments/A-275/`, nothing installed). The owner approves it and installs it with `tools/apply_amendment_a275.sh --do`. EDITPLUS's own check, so no agreement table.

- From: first run of SMOKE-EDITPLUS-002 on the owner's host (2026-12-13, image `localhost/mia:dev-7387efc4`, living MVP `mia-live`): `GET /api/v2/store` answered `shown: live` (PASS), then the page never showed `cp2.multi` (`Page.click` timed out waiting for `[data-graph-id="cp2.multi"]`), exit 1. The mia log shows `GET /graph/ 404` on port 8686.
- Requirement: REQ-OPR-013 stands; only the smoke is changed.

## What and why
The editor page is served only by the https front (`deploy/Caddyfile`: `/graph/*` goes to the graph container, everything else to mia; published as `https://localhost:8687`). Port 8686 is mia alone and has no page. `tests/smoke/smoke_editplus_mvp.py` defaults to `http://127.0.0.1:8686` and opens `url + "/graph/"` there. If pointed at the front instead, it would fail at once: the front's certificate comes from Caddy's own local CA, and neither `urllib` (`CERTIFICATE_VERIFY_FAILED`, checked from the venv) nor Firefox (no `ignore_https_errors`) accepts it. `smoke_edit.py` and `smoke_replay.py` already handle this with a `local_host(url)` rule.

Change (6 places, +10 -4 lines): `import ssl`; `local_host(url)` as in the two sister smokes (`https://localhost` or `https://127.0.0.1` only); `store_answer` passes an unverified context for local hosts only; the Firefox context gets `ignore_https_errors=local_host(url)`; the default `--url` and the run line of the docstring become `https://localhost:8687`. Any other host keeps full certificate checking. The checksum, the version count, the two writes, the cookie rule and every assertion are unchanged.

## Evidence (`bash tools/apply_amendment_a275.sh --checks`, no cookie needed)
- The draft compiles; without the cookie it says "cannot run" (exit 2), as TR-EDITPLUS-009 demands.
- `https://localhost:8687/graph/` answers 200, `http://127.0.0.1:8686/graph/` answers 401 without a session (404 with the owner's, from the run log).
- The result of the amended smoke itself is the Deploy run after installation: it needs the owner's session from a login at `https://localhost:8687`, not 8686.

## Install (the owner, on `goal/v4`)
```
bash tools/apply_amendment_a275.sh             # look
bash tools/apply_amendment_a275.sh --checks    # compile and look at the MVP
bash tools/apply_amendment_a275.sh --do        # install
git add tests/smoke/smoke_editplus_mvp.py specs/mia/amendments/A-275-note.md specs/mia/amendments/A-275 tools/apply_amendment_a275.sh
git commit -m "plan: A-275 SMOKE-EDITPLUS-002 on the https front of the living MVP (TR-EDITPLUS-009)"
```
(Each command on one line.)

## Approval
- [X] A-275 approved by the owner
