# Runbook: MIA (compose stack)

REQ-OPR-006. For the owner who runs MIA on the workstation (Fedora, podman, one GPU). Reviewed at every release and after every incident; the walkthrough of TC-OPR-006 is run once on a clean machine and every deviation is fixed here. Details of each command: `deploy/README.md`.

## Start and stop
- Where: `deploy/compose.yaml` with the services `mia` (backend and page), `graph` (the graph page), `https` (Caddy, the only port that may face the network), `searxng` (web search), `db` (PostgreSQL, with `db`), and `ollama` only when `deploy/.env` names no `OLLAMA_URL`.
- Configuration: one file of this machine, `deploy/.env` (not in git; `OLLAMA_URL`, ports, `MIA_BIND`, `MIA_PROJECT`); the tracked `deploy/setup_cfg.compose.json` and its local overlay `deploy/setup_cfg.local.json` (the login). Data: the volume `mia_mia-data` (histories, accounts in `data/db`, presets, logs) and, with `db`, the volume `mia_pgdata` of PostgreSQL (the prefix is `MIA_PROJECT`).
- Start: `deploy/up.sh db` (AMD: `deploy/up.sh rocm db`). The first start adds the SearXNG secret and the database password to `deploy/.env` and offers the owner account once (`deploy/up.sh owner NAME` later).
- Login: off by default (`accounts_enabled: false`), and then every route is open to everyone who reaches the page: no session, no origin check (accepted, trusted users, D-131, D-149). Turn it on with `deploy/up.sh owner NAME` (makes the owner account and switches the login on) or `deploy/up.sh login on` when an account exists; then `deploy/up.sh db restart mia` (`deploy/README.md`, "The login").
- Stop: `deploy/up.sh db down` (volumes stay). Restart MIA alone: `deploy/up.sh db restart mia`.
- Health check: `curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8585/` gives 200; `podman ps --filter label=io.podman.compose.project=mia` lists every service as up.
- Fresh-install check (TC-OPR-001, SMOKE-MIA-001): `python tests/smoke/smoke_fresh_install.py` after the commit to be checked. It uses the Ollama that runs already (`OLLAMA_URL`, default `http://host.containers.internal:11434`) and never pulls the models or images: when a model of `setup_cfg.compose.json` or an image of the stack is missing it stops with exit 2. Pull what is missing yourself first, never inside a test.

## Files a fresh checkout lacks
Four items are git-ignored or made on the machine and do not come with a checkout; MIA runs without them (the chat answers; no character, no voice), so a fresh install works before they are there (D-139):
- `ui/godot/build/web`, the character page the stack mounts into `mia`: `deploy/up.sh character path/to/mia-character-web-N.zip` (the zip from the owner's Drive, checked against `ui/character/manifest.json`; `deploy/README.md`, "The 3D character"). No Godot is needed.
- `ui/godot/assets/mia.vrm`, the character model: only to build that page yourself (`ui/tools/export_character.sh` from the VRoid source, or copied from an existing install); the stack never reads it.
- `voice/models/kokoro/kokoro-v1.0.onnx` and `voices-v1.0.bin`, the Kokoro voice: `deploy/up.sh voice` (or `bash tools/fetch_kokoro.sh [folder]`) downloads them from https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 and checks the SHA-256 (README.md, "Kokoro TTS"); for the stack, `MIA_KOKORO_DIR` in `deploy/.env` may name another folder.
- `voice/expressions/*.wav`, the 12 voice lines of MIA's moods (`library/voice_line_texts.json`, among them `shocked_default.wav` of the shocked reaction after a minus vote, REQ-CHV-006): a fresh checkout or worktree has the folder empty. Render them once where MIA runs with `python tools/make_voice_lines.py` (all lines; `--only shocked` when only that one is missing; needs the Kokoro voice). For the stack, render them in the checkout and then start the stack again with a rebuild (`deploy/up.sh`, which runs `up -d --build`): the image copies the folder when it is built. Without them the faces show and MIA stays silent (D-167, D-171).

## Update of the model pins
The pins are `MP-light` and `MP-full` in `specs/mia/eval-spec.md` (name, digest, quantization, options); `version` and `version_light` of `deploy/setup_cfg.compose.json` name the same models. A new model or a new digest of the same name is a plan amendment and needs a new eval baseline.
1. Read the digests the server holds and compare them with `eval-spec.md`. A host Ollama (`OLLAMA_URL` in `deploy/.env`, e.g. the podman container `ollama` on this machine): `curl -s http://127.0.0.1:11434/api/tags` or `podman exec ollama ollama list`. The stack's own Ollama (no `OLLAMA_URL`; the service `ollama` publishes no port): `deploy/up.sh exec ollama ollama list`.
2. To change a pin: write the amendment (new pin line), then pull the model by hand (host: `podman exec ollama ollama pull NAME`; stack: `deploy/up.sh exec ollama ollama pull NAME`), record its digest, and run the baselines of the affected suites (`python tools/eval.py run <suite> --pin <pin> --repeats 3`, see `ui/README.md`).
3. Change `version` / `version_light` only together with the amendment; restart MIA (`deploy/up.sh db restart mia`).
4. Images: every image from a registry is pinned by digest (D-127, D-139): in the compose files `ollama:latest`, `ollama:rocm`, `searxng:latest`, `caddy:2`, `postgres:16`, `docling-serve-cpu` (the PDF reader of the review), and in `deploy/Containerfile` the base `python:3.12-slim` of the mia image. To update one: pull the tag by hand, read the digest with `podman image inspect --format '{{.Digest}}' IMAGE`, replace the digest in the compose file or the Containerfile, run `tests/test_runbook.py` and the stack smoke tests.

## Backup and restore
- What: everything in the data volume and, with the `db` service, the database, in one archive (REQ-OPR-005).
- Backup: `deploy/up.sh backup [file.tar.gz]` (MIA is stopped while it copies). With the database running (`deploy/up.sh db`) the archive holds `db.dump` and `data.tar` (made by `tools/backup.sh`); without it, the volume alone.
- Restore: `deploy/up.sh restore file.tar.gz`. It first saves the current state (`mia-before-restore-...`: next to the archive for one with a database, else in the current folder). An archive with a database needs the `db` service running; an old archive of the volume alone still restores.
- Restore test: once per quarter restore the newest archive into a second stack (`MIA_PROJECT=mia-restore` in a copy of the checkout) and open the page. Last restore test: <date>.

## Rollback to the previous image
Before an update keep the running image under its own tag (`podman tag localhost/mia:latest localhost/mia:pre-vX`) and run `deploy/up.sh backup`. Back (tested for v0.1.0 on 2026-11-02): `podman tag localhost/mia:pre-vX localhost/mia:latest`, `podman rm -f mia_mia_1 mia_graph_1`, `deploy/up.sh db up -d --no-build`; the containers hold no data (the volume `mia-data` and the database stay). Check `podman inspect mia_mia_1 --format '{{.Image}}'` and `bash deploy/preflight.sh` (the model digests are the pins). `MIA_IMAGE` alone does not recreate a running container under podman-compose, and `deploy/up.sh` without `--no-build` rebuilds from the Containerfile. If the old code cannot read newer data: `deploy/up.sh restore ARCHIVE`.

## Move of the old graph documents (once, G-V4.GRAPHSTORE.MIGRATION)
The old graphs (`workflows`, `context_graphs`) become stored graphs; the old rows stay until step 6. The live store is the one `"store"` of `setup_cfg` names: `--data data/db` for files. With `"store": "database"` the library (the old rows, the snapshots) stays in `data/db` and the stored graphs are in the database: give both, `--data data/db --database-url URL`, to steps 3, 5 and 6; the trial then copies both into one throw-away store. Run from the folder that holds the package, MIA stopped. **Order (D-553, A-244):** run the real move (step 3) and `retire` (step 6) on the files store **before** `files-to-db`; after `files-to-db` both stores hold the old rows, and the two-store trial counts them twice (a known limit, D-578).
1. Backup: `deploy/up.sh backup`.
2. Trial on a copy: `cp -a data/db /tmp/mia-copy`, then `python MIA/tests/smoke/smoke_migration.py --copy /tmp/mia-copy` (SMOKE-MIGRATION-001; it runs `python -m MIA.migrate move-documents --trial --data /tmp/mia-copy`). Green when the copy is unchanged and `review` says `differences none`. A refused graph is named with its rule: nothing moves until it is settled.
3. Real move: `python -m MIA.migrate move-documents --real --data data/db`. It prints the report and writes `<time>-real.json` and `.txt` into `data/db/reports/migration`; exit 1 means nothing moved (the reason is in the report).
4. Compare: read the real report beside the trial report: one row per old graph, the same numbers, `differences none`; the derived documents are listed with their skill's graph or `not imported yet`.
5. Import the six skills: `python -m MIA.migrate import research plan_question verify_claim verify_computable extract_claims extract_claims_rules --data data/db` (a changed import shows its differences and saves only with `--yes`).
6. Retire the old rows: `python -m MIA.migrate retire --report data/db/reports/migration/<time>-real.json --data data/db`. It writes `<time>-archive.json` (every old row) beside the report first, then removes the old rows. Refused when the report is a trial or the old rows changed since: run step 3 again. Interrupted: run the same command again.

## Kinds of maintenance
| Kind | What | Schedule | Owner |
|---|---|---|---|
| Corrective | fix defects found in operation (each becomes a failing test first) | as found | owner |
| Adaptive | follow Fedora, podman, Python and image updates; re-pin the image digests | monthly | owner |
| Perfective | improvements users asked for (feedback items) | per iteration | owner |
| Preventive | dependency upgrades (`tools/check_free.py` after each), removal of dead code | each quarter | owner |

### The lock
`requirements.lock` holds every package of `requirements.txt` and `requirements-db.txt`, direct or not, with one version and its hashes; the release image and the test environment install from it (G-V4.DEPS). After a change of one of the two files, on Python 3.12 from the MIA folder, with pip-tools of `requirements-dev.txt`:
`CUSTOM_COMPILE_COMMAND="see deploy/RUNBOOK.md, 'The lock'" /home/maldun/prog/Python/venvs/mia312/bin/pip-compile --generate-hashes --allow-unsafe --strip-extras --output-file requirements.lock requirements.txt requirements-db.txt`
pip-compile keeps the versions already in the lock; `--upgrade-package NAME==VERSION` moves one. pip of the image and setuptools (the build backend of the core) are pinned with their hashes in `deploy/Containerfile`.

A move to another commit of the core (MIA-Kokoro) is the owner's decision: change the commit in `requirements.txt`, compile the lock, add the row to `specs/mia/core-version.md` with the decision number (`python3 -I tools/check_core_version.py`), and copy a changed schema file of the core to `deploy/db/` (`tests/test_core_package.py`).

An existing venv (for example the test venv) does not move with `pip install -r requirements.lock`: both commits of the core have version `0`, so pip keeps the old one. Move it, from the MIA folder, with that venv's Python (G-V4.KOKORO, Verify F-14):
`grep -A1 '^mia-kokoro @' requirements.lock > /tmp/core.txt; <venv>/bin/pip install --force-reinstall --no-deps --require-hashes -r /tmp/core.txt`

After a change of `requirements.lock` build the image once with network, from the MIA folder: `podman build --pull=never -f deploy/Containerfile -t localhost/mia:pip-cache .`; the stack test (`tests/test_delivery_on_stack.py`) builds without network and fails until the pip layer is in the cache (D-148, D-150).

## Incidents
| Date | What happened | Cause | Fix (test first) | Finding routed to |
|---|---|---|---|---|

## Retirement plan
- Trigger: no use for six months, a model or runtime that can no longer be run, or a replacement.
- Steps: tell the users; export their data (`deploy/up.sh backup`); write the freeze record: the commit, the image digests of every service (`podman image inspect --format '{{.Digest}}'`), the model digests of `MP-light` and `MP-full` (`/api/tags`) and the configuration; save the images (`podman save`) and the models next to the archive; freeze the stack with these digests (the compose files keep the pins) and test a cold start from the saved images on a clean machine; then `deploy/up.sh db down` and keep the archive.
