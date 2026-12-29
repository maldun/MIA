# A-318: SMOKE-BUILDER-001 and SMOKE-CONTEXT-001 find `mia_agent`, and the builder smoke names its run on the living MVP (G-V4.BUILDER, 2026-12-29)

Status: **Proposed** (Deploy; staged under `specs/mia/amendments/A-318/`; the first draft was laid in with `--do` on 2026-12-29, not committed; run `--do` again for the decided version). The owner approves it and installs it with `tools/apply_amendment_a318.sh --do`. Decision it rests on: the owner's yes of 2026-12-29 to draft it; the number is from BUILDER's A-block A-310 to A-319 (D-948).

- From: SMOKE-BUILDER-001 on the living MVP (`mia-live`, `goal/v4` @ `0f4c1207`), `specs/mia/goals/G-V4.BUILDER/deployment-record.md`, "Findings" 1 to 3 (commit `f6e71cf1`). The smoke went green only with a hand-made runner.
- Requirement: HR-001, HR-010 unchanged; TR-BUILDER-010 changed (Applies to); no product change.

## Why
| # | Error | Cause | Here |
|---|---|---|---|
| 1 | `ModuleNotFoundError: No module named 'mia_agent'` | A-322 (2026-12-13) moved `mia_agent` to `tests/helpers/`; the two smokes do not put that folder on `sys.path` | fixed in both smokes, as `smoke_editplus.py` does |
| 2 | `the build ended with: bad_origin` | the documented run goes to `http://mia:8585`; `tools/build_context.py` sends the URL's own origin, and the app allows localhost, 127.0.0.1, its address and its own IP, not the service name (`web_app.py`, `build_allowed_origins`). Product as specified | docstring |
| 3 | `the build ended with: insecure_channel` | over `http://127.0.0.1:8686` the request reaches the app from podman's gateway, not from this machine (REQ-API-008, `accounts_api.py`). Product as specified | docstring: the https front with its local CA, as A-275 |

## Changes (3 files)
| File | What |
|---|---|
| `tests/smoke/smoke_builder.py` | `tests/helpers` on `sys.path` (1 line). Docstring: step 1 and the run lines (files store of the living MVP, `https://localhost:8687`, Caddy's root certificate as `SSL_CERT_FILE`, login only through the environment) and why the two http addresses cannot work |
| `tests/smoke/smoke_context.py` | `tests/helpers` on `sys.path` (+2 -1 lines) |
| `specs/mia/goals/G-V4.BUILDER/test-requirements.md` | TR-BUILDER-010: SMOKE-BUILDER-001 left out of "Applies to" (its text speaks of TC-CGB-051 and `smoke_in_stack.sh` only), a `Changed:` line; its Status line is not touched (the owner re-approves in Emacs if requirement-mode asks) |

In `smoke_builder.py` the default of `--url` becomes `https://localhost:8687` (as A-275 did for `smoke_edit.py`), so the run line needs no `--url`; the smoke's first line no longer names TR-BUILDER-010. The check logic, the green conditions and `EXPECTED_UNMEASURED` are unchanged. The test specification names neither the run line nor `http://mia:8585`.

The run line in the docstring is the one that went green on 2026-12-29 without its `PYTHONPATH=/work/tests/helpers` and its `--url https://localhost:8687`, which this amendment makes needless. It has not been run in that form.

## Evidence (2026-12-29, on an export of `HEAD` in a scratch folder with the two drafts laid over it)
- The import check below prints `ok`; `smoke_context.py --files <empty dir>` is green, exit 0.
- `smoke_builder.py` with a made-up login, a files store in the scratch folder and a plain local http server in place of the app passes all imports and ends red with `http_501` at the login, as it should. No model run.
- From the draft folder, without a login: `cannot run: no login`, exit 2.

## How to check after the install
Without a login `smoke_builder.py` says `cannot run: no login` and exits 2, but it did so before this amendment too: it imports `mia_agent` only after the login and the reachability checks. So check the path itself:
```
/home/maldun/prog/Python/venvs/mia312/bin/python -c "import runpy; runpy.run_path('tests/smoke/smoke_builder.py', run_name='x'); import mia_agent; print('ok')"
/home/maldun/prog/Python/venvs/mia312/bin/python tests/smoke/smoke_context.py --files "$(mktemp -d)"
```
Expected: `ok`; then `store: files …, 0 graphs` and `SMOKE-CONTEXT-001 green: nothing found`, exit 0.

## Decided (owner, 2026-12-29, on the two open questions of the first draft)
1. The default `--url` of `smoke_builder.py` becomes `https://localhost:8687` (it was `http://mia:8585`, always refused with `bad_origin`).
2. TR-BUILDER-010 no longer lists SMOKE-BUILDER-001 under "Applies to": the smoke runs on the host network through the https front.

## Follow-up, not in A-318
A reusable runner script in `tools/` for the run line above (export, certificate, login prompt). Unprotected; the owner decides.

## Install (the owner, on `goal/v4`)
```
bash tools/apply_amendment_a318.sh          # look
bash tools/apply_amendment_a318.sh --do     # install
git add tests/smoke/smoke_builder.py tests/smoke/smoke_context.py specs/mia/goals/G-V4.BUILDER/test-requirements.md specs/mia/amendments/A-318-note.md specs/mia/amendments/A-318 tools/apply_amendment_a318.sh
git commit -m "plan: A-318 builder and context smokes find mia_agent, builder smoke defaults to the https front, TR-BUILDER-010 applies to TC-CGB-051 only"
```
(Each command on one line.)

## Approval
- [X] A-318 approved by the owner
  Accepted by: Mal'Dun Finsterschreck, 2026-12-29
