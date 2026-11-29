# Deployment record: G-V4.TINY → reference host (maldun's workstation)

**Kind:** subgoal (no version, no tag), Deploy on the living MVP by the owner's decision D-816 (an exception to D-750 for this subgoal only)   **Commit:** `goal/v4` @ 0e60833f (TINY merged at 7752f431; the commits after it change only docs)   **Date:** 2026-11-29
**Goal:** G-V4.TINY   **Deployed by:** Claude session; the owner ran the browser steps and chose each step (D-816)
**Target:** the living MVP `mia-live` (http://127.0.0.1:8686, https://localhost:8687), image `localhost/mia:dev-7752f431` = `localhost/mia:dev`, id `b8c8eac1857f289e641a79eafef5a7b7fbfb598041b0013b0b95cf0c9afe92ac`, built by `deploy/deploy-current.sh` from 7752f431; its data is a copy of the release's data folder (volume `mia-live-data-7752f431-20261129-212129`, D-754), so the smoke's chat and memory turns never reached the release's data. Fedora (kernel 6.18.13), podman 5.7.1, host Ollama 0.40.5 (container `ollama`, ROCm, RX 7800 XT).
**Frozen artifact:** `localhost/mia:g-v4-tiny`, id `06683d350701521650b0dc9648ff392990e3a680d7d66ae1393ea8f173aa2bc5`, built 2026-11-29 from a clean `git archive` export of 0e60833f with the build line of `deploy/build.sh` (`podman build --pull=never --network=host`, `MIA_VERSION="g-v4-tiny (goal/v4 @ 0e60833f)"`); same code as the MVP image. Not started; kept as the artifact of this Deploy and a rollback point (D-816 (2)).
**Configuration:** `deploy/setup_cfg.compose.json` of 7752f431 (`version_tiny: "llama3.2"`, `llm_options_tiny: {num_ctx: 8192}`, `structured_memory: false`, `default_profile: "light"`); the live checkout's `deploy/setup_cfg.local.json` (the login only) was changed for the smoke and restored byte for byte (below).

## Preflight
| Check | Result |
|---|---|
| `deploy/preflight.sh` (from `goal-v4`) | **Preflight OK**. Warnings as before: no Kokoro files and no voice lines in the worktree's `voice/` (the MVP mounts the main checkout's), `sandbox_backend: none` (the `script` check is off: known limitation), port 8586 in use (F-1) |
| `deploy/preflight_agent.py --pins specs/mia/eval-spec.md` | P1 Ollama 0.40.5 PASS; P3 MP-full gemma4:26b `001e5dafc3c7` = pin, MP-light gemma4:12b-it-qat `38044be4f923` = pin, MP-tiny llama3.2:latest `a80c4f17acd5` = pin, all PASS; P4 gemma4:12b-it-qat loaded, 8.0 GB VRAM, context 8192 |
| Strict preflight (N-4) | The preflight checks every pin of `eval-spec.md`, so every host needs `llama3.2:latest` at the MP-tiny digest, also where `version_tiny` is null: the owner's decision D-813 (2). Written into `deploy/README.md` ("An Ollama that exists already") |
| Other sessions | `ListAgents` before the model steps; goal-v4-b1, goal-v4-5a held model runs and merges; the MIGRATION session started its `/review` only after the model steps |

## Smoke tests
| Test | Result |
|---|---|
| SMOKE-RUN-002 step 1 (`structured_memory` on through the live local file, mia restarted; gemma4:12b-it-qat loaded): `/tiny!`, confirmed, "I live in Graz." (sent twice) | **pass**. `ollama ps`: only `llama3.2:latest` (a80c4f17acd5, 3.1 GB, 100% GPU, context 8192), no gemma4. Header llama3.2, the answer came (the owner). memory_write ran after both turns (`r-20261129205751-d21a`, `r-20261129205815-907e`): `records: []`, nothing stored, within "at most lives in Graz" (FB-11, known). Run environment lists `llama3.2` with digest `a80c4f17…` = MP-tiny (REQ-RUN-057); the memory_write records name `model: light` (FB-12, known) |
| SMOKE-RUN-002 step 2: `/light!` | **pass**. `ollama ps`: only `gemma4:12b-it-qat` (100% GPU), no llama3.2; header gemma4:12b-it-qat (the owner) |
| SMOKE-RUN-002 CPU step (D-811 (2)): `llm_options_tiny: {num_ctx: 8192, num_gpu: 0}` added to the live local file, mia restarted; `/tiny!` and one message with `structured_memory` on | **pass**. `ollama ps`: only `llama3.2:latest` at **100% CPU**, context 8192, no gemma4. Chat `r-20261129210105-641b` done ("Graz, Austria, Master. …"), memory_write `r-20261129210135-6d5e` done, `records: []` |
| Local setting removed | the live `setup_cfg.local.json` restored from the copy taken before (`cmp` equal: `accounts_enabled` only), mia restarted, page 200 |
| SMOKE-RUN-001 `tests/smoke/smoke_run.py` (RUN's deferred Deploy, D-816 (3)), mia312 venv from `goal-v4` (same code as the MVP), MP-light | **green**, rc 0: `verify.single@1` v1 saved into `/tmp/run-store-fnwrtxli`, read from the store, run `done` in 2.0 s, the record names graph and version, store removed |
| SMOKE-EDIT-001 `tests/smoke/smoke_edit.py --url https://localhost:8687` (EDIT's open Deploy, D-816 (4)), GET only, mia312 venv, headless Firefox (Playwright) | **green**, rc 0: `GET /api/v2/kinds` as the owner (`master`) 200, `workflow` editable, `context` not; the graph page as the second account (`guest`, not the owner) shows none of the editor's controls; no request other than GET. First attempt red (rc 1, a timeout waiting for `[data-graph-id]`): the MVP's store held no graph (F-2), and both cookies were the same session. Then `verify.single@1` v1 was saved into the MVP's copy store through `GraphModel.save_graph` as `master` (D-816 (4)), the owner made a `guest` account in the copy and gave two new sessions; checked before the run: different sessions, `owner: true` / `owner: false`, the guest sees 1 graph. The cookies lived only in a mode-600 file of the job folder, never printed, deleted after the run |

REQ-RUN-051, REQ-RUN-058, REQ-RUN-059 have their Phase 6 evidence above (TR-TINY-004); REQ-RUN-042, REQ-RUN-044 (SMOKE-RUN-001) and REQ-API-069, REQ-API-072, REQ-GA-086 (SMOKE-EDIT-001, TR-EDIT-010) too.

**Left on the MVP:** the graph `verify.single@1` v1 and the account `guest` exist only in the MVP's copy volume `mia-live-data-7752f431-20261129-212129`; the next refresh of the MVP replaces that copy. The release's data was not written.

## Rollback
The MVP was only reconfigured and restarted; its local file is back as it was. Rollback of the code: `deploy/deploy-current.sh <earlier commit>` (the MVP's own rule). The release stack `mia` stayed stopped on `localhost/mia:g-v4-view`; its rollback stays as in `specs/mia/goals/G-V4.VIEW/deployment-record.md`. Model digests are unchanged (no pull, no removal); skill and pipeline versions unchanged (TINY changes none).

## Findings
- **F-1, port 8586 held by an orphaned socat.** `socat OPENSSL-LISTEN:8586,… cert=/tmp/mia-tests-lo3wr9nr/MIA/ui/certs/mia.crt … TCP:127.0.0.1:8585` (pid 861359, started 2026-11-29 17:24 under `systemd --user`), its temp folder already deleted, i.e. a test run that starts `ui/tools/https_proxy.sh` left it behind (D-753 had already seen 8586 taken by "another program, socat"). It blocks the release stack's https port. Killed with the owner's OK (D-816 (5)). Cause: MIA's helpers run in sessions of their own and only the orderly stop ends them, so a `python -m MIA` from a test copy that was killed hard left it; recorded as FB-14 for a later goal (D-818), not part of this Deploy.
- **F-2, SMOKE-EDIT-001 on an empty store.** With no graph in the list, `tests/smoke/smoke_edit.py` ends in a Playwright timeout traceback (rc 1, i.e. red) instead of `cannot run` (rc 2): an empty store is a target where the check cannot run, not a failing editor. The script is protected: amendment proposal for the owner (an empty graph list = `cannot run: no graph in the list`, exit 2), with a failing test first; not changed here (D-816 (6)).
- **FB-13, no model chip in tiny mode** (the owner, after the smoke): `modelLabel()` of the chat page knew only `light` and `full`. Fixed by the quick-fix route on `goal/v4.tiny-chip` (D-817, `specs/mia/feedback/FB-13.md`); merged at 7429c0cc and re-validated by the owner on the living MVP (dev+7429c0cc): the chip reads "tiny".
- `deploy/README.md` still said MIA pulls only `version` and `version_light`; since REQ-RUN-056 it also pulls `version_tiny`. Corrected together with the N-4 note (docs only).

## Known issues
- FB-11 (memory_write on MP-tiny is weak; here it stored nothing in three turns). Workaround while gaming: `structured_memory` off.
- FB-12 (N-1): the memory_write run record names the profile `light` in tiny mode; the run environment names llama3.2 with its digest.
- `sandbox_backend: none` in the compose config: the `script` check is off.
- Chat quality in tiny mode and REQ-RUN-007 (first text within 10 s) are not measured in tiny mode (D-810 (3)).

## Open deferrals and shortcuts
None of TINY (TD-140 to 149 unused). The living MVP as Deploy target is D-816's exception, not a shortcut for later goals.

## Validation hand-over
Validate with G-V4: the owner uses `/tiny!` in daily use (OC-1 to OC-4), on the living MVP (`structured_memory` off there by default) or on the release stack once it runs a G-V4 build; FB-11's workaround while gaming. The release stack stays stopped (D-816 (1)).

## Agent deployment
### Pins on the target
| Pin | Model | Digest on the target | Pin in `eval-spec.md` |
|---|---|---|---|
| MP-full | gemma4:26b | `001e5dafc3c7…` | equal |
| MP-light | gemma4:12b-it-qat | `38044be4f923…` | equal |
| MP-tiny | llama3.2:latest | `a80c4f17acd5…` | equal |

Options on the target: `llm_options_tiny` `{num_ctx: 8192}` as configured; `{num_gpu: 0}` only during the CPU step.

### Smoke eval
None: TINY decided no eval criterion (D-810 (3)) and touched no suite. SMOKE-RUN-001's verdict is printed, not judged.

### Rollback with models and skills
No model pulled or removed; skill and pipeline versions unchanged. The previous digests are the current ones.

### Timing and VRAM
gemma4:12b-it-qat 8.0 GB in VRAM; llama3.2 3.1 GB in VRAM on GPU, 0 in VRAM at `num_gpu: 0`. SMOKE-RUN-001 on MP-light 2.0 s.
