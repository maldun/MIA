# A-274: SMOKE-EDITPLUS-001 uses one live backend while the database answers, and drops `mia_smoke` WITH (FORCE) (TR-EDITPLUS-008) (G-V4.EDITPLUS, 2026-12-13)

Status: **Proposed** (Deploy, written by the agent outside any implementing session; staged under `specs/mia/amendments/A-274/`, nothing installed). The owner approves it and installs it with `tools/apply_amendment_a274.sh --do`. EDITPLUS's own check, so no agreement table.

- From: first run of SMOKE-EDITPLUS-001 on the owner's host (2026-12-13, image `localhost/mia:dev-7387efc4`, `mia_db_1` started with the owner's go): exit 1, no result line printed.
- Requirement: REQ-API-102 and REQ-API-104 stand; only the smoke is changed.

## What and why
`tests/smoke/smoke_editplus.py` gives `create_app` `live=lambda: PostgresBackend(address["url"])`. The route code calls `live()` once per write and never closes what it returns, so each of the 20 writes left a connection to `mia_smoke` open. The final `DROP DATABASE IF EXISTS mia_smoke` then failed with `ObjectInUse` ("20 other sessions"), the exception left `main()` before the results were printed, and the throw-away database stayed on the owner's server (dropped by hand by the Deploy session). The product is not affected: `web_app._LiveStore` opens the live store once and keeps it (REQ-API-050, 063).

Change (three places, 8 lines): (1) `real_url` is kept next to `address`; (2) `live()` returns the one `database` backend while `address["url"]` is `real_url`, and a new `PostgresBackend` only for the "database away" address, where it cannot connect (as before); (3) the drop is `DROP DATABASE IF EXISTS mia_smoke WITH (FORCE)` (PostgreSQL 13 and up; the stack runs 16), so a session left open by any later defect cannot keep the throw-away database or hide the results. The target name check, the by-name drop, the 5 + 1 requests per write and every assertion are unchanged. MIA's own database is never named.

## Evidence (`bash tools/apply_amendment_a274.sh --checks`: scratch copy of `HEAD`, stack network, owner's `mia_db_1` started only for this run and stopped afterwards)
- File as installed: crash at the drop, 20 sessions (the finding).
- With the draft: 25 PASS (4 writes x 5, 4 x 503 `store_unreachable`, copy unchanged), 0 FAIL, `mia_smoke` gone, `mia` untouched. Times printed for ASM-EDITPLUS-1 (one run, not the record): save 105 ms, restore 12 ms, arrangement 32 ms, copy 50 ms (medians of five).
- No planted-defect run: the change touches the smoke's set-up and clean-up, not what it asserts.

## Install (the owner, on `goal/v4`)
```
bash tools/apply_amendment_a274.sh             # look
bash tools/apply_amendment_a274.sh --checks    # the smoke on a scratch copy (starts nothing: mia_db_1 must be up)
bash tools/apply_amendment_a274.sh --do        # install
git add tests/smoke/smoke_editplus.py specs/mia/amendments/A-274-note.md specs/mia/amendments/A-274 tools/apply_amendment_a274.sh
git commit -m "plan: A-274 SMOKE-EDITPLUS-001 one live backend, drop WITH (FORCE) (TR-EDITPLUS-008)"
```

## Approval
- [X] A-274 approved by the owner
