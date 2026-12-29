# Deployment record: G-V4.EDITPLUS → the owner's host (living MVP `mia-live`)

**Kind:** subgoal (no version, no tag)   **Commit:** `goal/v4` @ `7387efc4` (EDITPLUS merged, code of the running image); smokes and amendments A-274 to A-276 committed up to `eac0b92a` (tests and docs only, no code)   **Date:** 2026-12-13
**Goal:** G-V4.EDITPLUS   **Deployed by:** Claude session (Sonnet) with the owner's yes for each step; the owner ran the amendment installs, commits and SMOKE-002 (his session cookie never reached the agent)
**Artifact:** image `localhost/mia:dev-7387efc4` (same image as `localhost/mia:dev`), id `ef46b1372392776980d1bd26aa574ef39d2d75eb5e34173839de17ed6bb392c1`, digest `sha256:afcb9d923cf08c7a7fdea8140831a3b05bda90034d55e4f4d0d65e18acc25ec0`, built 2026-12-13 12:35 UTC by the post-merge hook (`/home/maldun/.local/state/mia-live/post-merge.log`); not rebuilt in this phase.
**Target:** Fedora 45 (kernel 7.3), podman 6.2.1, loopback only: `mia-live` at http://127.0.0.1:8686 (mia alone) and https://localhost:8687 (the https front, which serves the editor page `/graph/`). Data volume of the MVP's copy: `mia-live-data-7387efc4-20261213-133540`. PostgreSQL: the owner's `mia_db_1` (postgres:16), started for SMOKE-001 and stopped again.
**Configuration:** `deploy/compose.live.yaml`, refresh by `deploy/deploy-current.sh` (not changed). The owner's data and the release volume `mia_mia-data` were never written.

## Preflight
| Check | Result |
|---|---|
| Image `localhost/mia:dev-7387efc4` present, same digest as the running `mia-live_mia_1` | ok |
| `podman ps`: `mia-live_{mia,graph,https,searxng}_1` up and healthy; the owner's `mia_db_1` was stopped | ok; started with the owner's yes |
| `GET /api/v2/store` | `shown: live`, asked as the owner by SMOKE-002 (PASS) |
| `ListAgents`: other sessions | one (code quality), no model tests; the smokes use no model |

## Deploy step D-908 (cp2.multi into the MVP's own copy volume)
VIEW's fixture graph `cp2.multi` (versions 1 to 4, TR-VIEW-002) saved with `graph_view_data.seed(..., ids={"cp2.multi"})` (CORE's `GraphModel`) into `data/db` of the MVP's copy volume, run in a throw-away container of the same image; before: 0 versions, after: 4. `deploy/deploy-current.sh` unchanged; the next refresh replaces the copy.
Reset before the successful SMOKE-002 run: the first run had stored `"smoke-editplus"` in `var.in` (version 5), so a second run found nothing to change (Keep disabled). With the owner's yes, the 8 `cp2.multi` files of the copy volume were removed and versions 1 to 4 seeded again; backup of the volume's `db` folder: `/home/maldun/.local/state/mia-live/cp2-reset-backup-20261213-151953.tar`. SMOKE-002 changes the fixture once, so every rerun needs a refresh or this reset.

## Smoke tests (reference host, real stack)
| Test | Result |
|---|---|
| SMOKE-EDITPLUS-001 `smoke_editplus.py` (TR-EDITPLUS-008, REQ-API-102, 104), `bash tools/smoke_in_stack.sh --image localhost/mia:dev-7387efc4 tests/smoke/smoke_editplus.py`, 2026-12-13 14:51, after A-274 | **green**: 25 PASS (4 writes x 5 answered 200 with `copy: "moved"`, in `mia_smoke` and in the copy; 4 x 503 `store_unreachable` with the database away; the copy unchanged); `mia_smoke` dropped, `mia` untouched. First run was red (exit 1, see Findings) |
| SMOKE-001 times for ASM-EDITPLUS-1 (median, min to max of 5, ms; no bound, D-792) | save 57.4 (31.0 to 60.7); restore 12.0 (11.1 to 68.7); arrangement 32.8 (15.9 to 33.2); copy 50.3 (46.5 to 60.6) |
| SMOKE-EDITPLUS-002 `smoke_editplus_mvp.py` (TR-EDITPLUS-009, REQ-OPR-013), run by the owner in a terminal against https://localhost:8687 with the image above and the volume above, after A-275, A-276 and the reset | **green**: store answer `live`; exactly three requests answered (route 9 Keep, the places saved after it by REQ-GA-143, the button's route 11); release folder checksum unchanged; one more version of `cp2.multi` in the MVP's volume (5) |

## Rollback
Nothing of the owner's data was written. The MVP's copy volume is disposable: the previous state comes back with the next refresh by `deploy/deploy-current.sh`, which builds a new image and copies a fresh volume from the release data (the previous image `localhost/mia:dev` stays on the host until replaced). Rollback tested: not needed (no release deployed; the post-merge hook has replaced the MVP at every merge since D-750).

## Findings (all three in protected smokes; each a plan amendment, installed by the owner)
| ID | Finding | Goes to |
|---|---|---|
| A-274 | SMOKE-001: `live=lambda: PostgresBackend(...)` opened a connection per write and never closed it; `DROP DATABASE mia_smoke` failed (20 sessions) and hid the results. Product not affected (`web_app._LiveStore` keeps one connection). | one live backend, drop `WITH (FORCE)`; `specs/mia/amendments/A-274-note.md` |
| A-275 | SMOKE-002 looked for the editor page on port 8686 (404); it is served only by the https front, whose local-CA certificate the smoke did not accept. | default `https://localhost:8687`, local hosts' certificate accepted as `smoke_edit.py`; `A-275-note.md` |
| A-276 | SMOKE-002 expected two requests; REQ-GA-143 makes the page save the places right after a Keep (three). Product as specified. | expected list of three; `A-276-note.md` |
| – | SMOKE-002 is one-shot per fresh copy (the Keep needs a changed value) | recorded above; TR-EDITPLUS-009's "right after a refresh" holds; no change proposed |

## Known issues
- Same as the verification report's open items; nothing new from the target. The trace check still shows the 631 errors that go away when the owner installs TR-EDITPLUS-001 to 013.

## Feedback items in this version
- None.

## Open deferrals and shortcuts
- TD-91 to TD-94: closing is the owner's (list in `handover-2026-12-13-deploy.md`, "Still open for the owner"); no new TD or shortcut from Deploy.

## Validation hand-over
Ready for validation: the goal's Validate row is the first test run, G-V5 (parked, D-386); this record is its input. The MVP is the current-state deployment, not a frozen version.
