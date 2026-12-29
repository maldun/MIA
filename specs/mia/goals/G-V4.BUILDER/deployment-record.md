# Deployment record: G-V4.BUILDER → the owner's host (living MVP `mia-live`)

**Kind:** subgoal (no version, no tag)   **Commit:** `goal/v4` @ `bd086898` (code of the running image; BUILDER merged at `e195f436`, KOKORO's move of the builder into the core at `caa959c8`); smoke run from the checkout `0f4c1207` (no change to `tests/smoke/`, `tools/build_context.py` or `graph_model.py` since `bd086898`)   **Date:** 2026-12-29
**Goal:** G-V4.BUILDER   **Deployed by:** Claude session (Opus) with the owner's yes; the owner ran SMOKE-BUILDER-001 in a terminal of their own (the login never reached the agent)
**Artifact:** image `localhost/mia:dev-bd086898` (= `localhost/mia:dev`), id `442eb2a38d2451ba761c5ef107cc0411d37471ecd3820b58ff77746b734bad00`, digest `sha256:77203d58ace56f160406d73c7b6e32b795b63b090de2942d247b7740ca736ee6`, built 2026-12-28 15:34 CET by `deploy/deploy-current.sh`; core `mia-kokoro` at `7cf20eb` (as `requirements.txt` and `requirements.lock`)
**Target:** Fedora 45 (kernel 7.3.8), podman 6.2.1, loopback only: `mia-live` at http://127.0.0.1:8686 and https://localhost:8687 (Caddy v2.11.7, local CA). Data: the MVP's copy volume `mia-live-data-bd086898-20261228-153434`; the release volume `mia_mia-data` was not touched.
**Configuration:** `deploy/compose.live.yaml`, unchanged. The MVP's `setup_cfg.local.json` sets `default_profile: tiny` (chat only; the builder skill names its profile).

## Before the deploy: the stack had died
At 09:09 `podman ps` showed `ollama`, `mia-live_mia_1` and `mia-live_https_1` as Up, but their processes were gone (conmon killed; ports refused). No GPU reset or OOM in the kernel log. `podman restart` failed once ("conmon exited prematurely") and left the containers `exited`; `podman start` brought them back (Ollama and mia about 09:20, the https front about 09:50). The stack `mia-kokoro-repo` shows the same state; not touched.

## Preflight (agent, `preflight_agent.py --pins specs/mia/eval-spec.md`)
| Check | Result |
|---|---|
| P1 Ollama server | 0.40.5 at http://127.0.0.1:11434, PASS |
| P3 MP-light `gemma4:12b-it-qat` | digest `38044be4f923` = pin, PASS |
| P3 MP-full `gemma4:26b` | digest `001e5dafc3c7` = pin, PASS |
| P3 MP-tiny `llama3.2:latest` | digest `a80c4f17acd5` = pin, PASS |
| Ollama options | `OLLAMA_MAX_LOADED_MODELS=1`, `OLLAMA_NUM_PARALLEL=1`, as `eval-spec.md` |
| V-6: the model the builder uses | the core's `skills/context_build.md` v1: `model: {profile: light, options: {num_ctx: 8192, temperature: 0, think: false}}`, `pipeline: context.build@1`, `tools: []`; `light` = `version_light` `gemma4:12b-it-qat` in the image's `setup_cfg.json`, not overridden locally; the run record says `MP-light`. `think` no longer rests on `OllamaModel`'s default (D-946): the skill sets it |
| Core version | installed `mia-kokoro` archive `7cf20eb60fd5…` = the pin |
| D-882 items check of REQ-CGB-029 | not run: Ollama was restarted, not re-created and its image not updated (the condition of `plan.md`, "Deploy preflight") |

## Smoke tests (reference host, real stack, real model)
| Test | Result |
|---|---|
| SMOKE-BUILDER-001 `tests/smoke/smoke_builder.py` (HR-001, HR-010; TR-BUILDER-010), 2026-12-29 about 09:55, run by the owner with `smoke_builder_live.sh` (below) | **green**: `run done: 6 proposals, 0 refused; 4 steps, 2 connections saved; unmeasured ['definitions and facts']`; every step and connection `proposed`; run on MP-light; no other graph changed |

The runner (session scratchpad, not in git): a throw-away container of the MVP's image as uid 1000 on the host network, the checkout exported read-only, the MVP's copy volume as the files store (`--files /data/db`), `PYTHONPATH=/work/tests/helpers`, Caddy's root certificate as `SSL_CERT_FILE`, `--url https://localhost:8687`, the login asked in the terminal and passed only in the environment.

Throw-away graphs left in the copy volume (the store refuses deletes): `smoke.builder-73d28fa8`, `smoke.builder-427d5a44` (the two red runs below, no version after the empty one) and `smoke.builder-324aaba3` (green). They go with the next refresh of the volume.

## Findings (the protected smoke; an amendment proposal, installed by the owner)
| # | Finding | Goes to |
|---|---|---|
| 1 | `from mia_agent import Storage` fails (`ModuleNotFoundError`): A-322 (2026-12-13) moved `mia_agent` to `tests/helpers/`; `smoke_builder.py` and `smoke_context.py` do not put that folder on `sys.path` (`smoke_editplus.py` does) | amendment: add `tests/helpers` to the path of both smokes |
| 2 | The documented run `smoke_in_stack.sh … --url http://mia:8585` is refused with `bad_origin`: `build_context.Session` sends the URL's own origin, and `http://mia:8585` is not an allowed origin (product as specified) | amendment: the smoke's run line names the published address |
| 3 | Over `http://127.0.0.1:8686` the login is refused with `insecure_channel`: through the published port the request comes from podman's gateway, not this machine (REQ-API-008, product as specified); only HTTPS works, with the local CA trusted | amendment: run over the https front with its CA, as `smoke_edit.py` (A-275); `smoke_in_stack.sh` passes neither the login, the files volume nor a CA |
| 4 | The stack died with podman showing it Up (conmon killed) | environment; noted for the deploy preflight (probe the ports, not `podman ps`) |

## Rollback
Nothing of the owner's data was written; the copy volume is disposable. Previous state: `deploy/deploy-current.sh <earlier commit>`; stop: `podman-compose -p mia-live down`. Models: no pull, no remove.

## Feedback slices and TC-CGB-051 (2026-12-29)
- Feedback slices 1 and 2 with the owner: `specs/mia/deployment/feedback/builder-slices-2026-12-29.md`; findings FB-024 to FB-031, all to G-V4.CTXQUALITY (owner).
- Findings 1 to 3 above: amendment A-318, installed by the owner (`fb7faf14`).
- TC-CGB-051 on the real stack: **green**, 2 tests in 18 s (13:55). Image `localhost/mia:dev-bd086898` (the deployed one, not a fresh `:g-v4-builder`: the checkout differs from bd086898 only in A-318's smoke files), network `mia-live_default`, `ollama` mapped to the host's Ollama with the D-944 wrapper (`PODMAN=`, `--add-host ollama:host-gateway`); loaded afterwards: `gemma4:12b-it-qat` sha256:38044be4f923 (MP-light pin), 7.97 GB in VRAM. Run: `MIA_BUILDER_NETCHECK=1 MIA_IMAGE=localhost/mia:dev-bd086898 MIA_PROJECT=mia-live PODMAN=<wrapper> <venv python> tests/acceptance/test_builder_host_only.py -v`. The other sessions were told before the run.

## Known issues
The accepted deviations of `verification-report.md` (V-5, V-6, V-9, V-10, V-11, V-24, V-25, the skipped contract real sides); V-6 is settled on this target (see Preflight).
