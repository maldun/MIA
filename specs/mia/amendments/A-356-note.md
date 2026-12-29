# A-356 – IF-406 v3: the set-up's parts are public

G-V4.KOKORO.SEAMS T-05 (owner's decision "composable parts", 2026-12-20). One protected file changes: `contracts/IF-406-core-setup.md` goes from v2 to v3. Draft in `specs/mia/amendments/A-356/contracts/IF-406-core-setup.md`, installed by `bash tools/apply_amendment_a356.sh --do`.

## What changes
- New public operations in `kokoro_setup.py`, one row each: `open_backend(settings, root)`, `make_services(*, settings, backend, store, model, profiles, library, registry, access, runs_dir, skills_dir, graphs=None, core_options=None, workflow_options=None, toolbox_options=None)`, `NoAccess()`.
- `build` is unchanged (v2 signature and behaviour); it is now the default composition: open the backend from the settings, a `Storage` on it, profiles and model from the settings, a `Library` at the default paths, then `make_services`.
- MIA's `web_app.py` calls the same `make_services` with her own objects (her lazy live store as `backend`, her votes `Storage` as `store`, her library, `core_options` for the Core's extras, `workflow_options` for `pins` and `graphs`). One code path builds the services of both; nothing of MIA is in `kokoro_setup` (TC-KOK scan green).
- One error row (a backend that is not open is not used in the call), golden example 5, version row v3. The v2 text already says `access`; no stale `is_owner` mention remained.

## Mock and suite
- `tests/helpers/mocks/if_406_core_setup.py` and `tests/acceptance/contract/test_if_406_core_setup.py` need no change: both cover `build` only, and `build` is unchanged. The new operations are covered by unit tests (`tests/test_kokoro_setup.py`, class `MakeServices`: same fields as `build`, a backend that is not open is not touched, options reach their parts, two compositions share nothing).
- Owner item (optional): a contract test and a mock method for `make_services` would need a protected change; not proposed here because the unit tests cover it and the contract's consumers (hello agent) use `build`.

## Check after installing
`python tests/acceptance/contract/test_if_406_core_setup.py` stays OK (8 tests). Commit message proposal: `docs: IF-406 v3, the set-up's parts are public (A-356)`.
