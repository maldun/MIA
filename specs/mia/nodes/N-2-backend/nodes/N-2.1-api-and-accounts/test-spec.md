# Test specification: API and accounts (N-2.1)

**Requirements:** specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/requirements.md   **Status:** Draft (Plan for node N-2.1, 2026-10-26)

Tests of this part alone against the mocks of its neighbours. Interfaces: IF-101 and IF-104 (provider), IF-201 and IF-203 (consumer), each tested by its contract suite against the mock and the real part. Behaviour that depends on the model is decided by eval suites on the pinned model (`eval-spec.md`); here the fake model server stands in for it. Existing tests (`tests/test_*.py`) are extended, not rewritten. Stages (M27): 1 = commit gate, under 2 minutes; 2 = up to 10 minutes; 3 = up to 30 minutes; 4 = eval runs and measurements.

## Test cases

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
| --- | --- | --- | --- | --- | --- | --- |
| TC-API-001 | REQ-API-001 | Component | 1 | unit test with the fake model server and the mocks of the interfaces | AC-1: with the fake model each scripted answer arrives as ordered sentences | as stated |
| TC-API-002 | REQ-API-002 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-15: a change by one user is visible on a second connection within 5 s with its author | as stated |
| TC-API-003 | REQ-API-003 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-14: correct credentials open a session; wrong ones do not | exact |
| TC-API-004 | REQ-API-004 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-14: the sixth failed attempt within a minute is refused even with the right password | exact |
| TC-API-005 | REQ-API-005 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-14: a search of the database and all logs after 10 logins finds no password | exact |
| TC-API-006 | REQ-API-006 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-14: a non-owner's create request is refused | exact |
| TC-API-007 | REQ-API-007 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-14: a request without a session is refused; a foreign origin is refused; the rate limit value is set in Plan | as stated |
| TC-API-008 | REQ-API-008 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-14: plain HTTP from a LAN address is refused | exact |
| TC-API-009 | REQ-API-009 | Component | 1 | unit test with the fake model server and the mocks of the interfaces | AC-15: 100 % of changes in a scripted session carry the account | as stated |
| TC-API-010 | REQ-API-010 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-20: a second user sees and changes a first user's workflow, preset and persona | as stated |
| TC-API-011 | REQ-API-011 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-20: the unit tests pass on 3.12 | exact |
| TC-API-012 | REQ-API-012 | Inspection | 1 | the code and the log files of the repository | AC-15: no database driver is imported outside the storage client | as stated |
| TC-API-013 | REQ-API-013 | System | 3 | the mia image as it is (never pulled) started alone in a pod published only on 127.0.0.1; its model server is the HTTP stand-in of IF-103 (`tests/helpers/mocks/if_103_model_server_http.py`, A-52, D-147), MIA waits at most 20 s for it; skipped, never passed, without podman, the image or the installed stand-in; the pod is removed afterwards | AC-29: the container starts alone against the mocks and serves the chat page: `/` answers within 180 s with the chat page (title MIA, the message list, the composer), and the stand-in saw the model list and the calibration chat | as stated |
| TC-API-014 | REQ-API-014 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-16: with the fake storage each of the six operations works; an invalid graph is refused with the rule named | exact |
| TC-API-015 | REQ-API-015 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-1, AC-14: the contract suite test_if_101_chat_api.py passes against the API and accounts (stage 2) | as stated |
| TC-API-016 | REQ-API-016 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-16: the contract suite test_if_104_graph_api.py passes against the API and accounts (stage 2) | as stated |
| TC-API-017 | REQ-API-017 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-14: after the logout the same session is refused with 401 | exact |

## Assumptions (checked in validation)

- ASM-N2-001: the model server is replaced by the fake model server of `pipeline.py` in all stage 1 to 3 tests; no test needs a GPU before stage 4.
- ASM-N2-002: the storage is the mock of IF-102 until N-3 is integrated (step 1 of N-0).

## Test cases of G-V4.VIEW (moved at the merge 2026-11-25)
Unchanged from `specs/mia/goals/G-V4.VIEW/test-spec.md`; their test requirements TR-VIEW-001 to 021 are in `specs/mia/test-requirements.md`. All checks are exact. VAL-VIEW-01 stays in the goal record.

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-API-018 | REQ-API-019 | component | 1 | a configuration without a store setting; graphs written to the data folder through CORE's GraphModel | the v2 list and read routes give those graphs; the store route says `files` | exact |
| TC-API-019 | REQ-API-020 | component | 1 | the store settings `postgress`, `""`, `5` | the start is refused, the message names `store` and the value | exact |
| TC-API-020 | REQ-API-030 | component | 1 | MIA's web application (`web_app`) with accounts on, a files store with cp2.multi | after a login through `/api/login` the routes `/api/v2/me` and `/api/v2/graphs` answer under the same session; the v1 route `/api/graphs` answers as before | exact |
| TC-API-021 | REQ-API-036 | component | 2 | cp2.multi at version 4 on files and on PostgreSQL; a save and a restore whose graph fails the store's record check (step.write with the extra field `colour`, every graph rule kept) | 422 `refused`, rule `schema_break`, detail `colour`; still 4 versions, no record of changes | exact |
| TC-API-022 | REQ-API-039 | component | 1 | cp2.multi at 4; a save to version 5; then a second write of the record `cp2.multi/5` attempted through the graph API's writer | the second write is not made (no new record version); the first record is unchanged | exact |
| TC-API-023 | REQ-API-040, REQ-API-042 | component | 1 | cp2.multi at 4; the table `graph_changes` made to fail on write | the save gives version 5 with `logged` false; the version is stored; the changes route lists version 5 as `before_the_record` | exact |
| TC-API-024 | REQ-API-047 | component | 1 | the real provider on files with allowed origin `http://localhost`; the owner's check, save, restore and arrangement save, each with `Origin: https://evil.example`; one save with that origin and no session | each is 403 `bad_origin`; still 4 versions, no arrangement, no record | exact |
| TC-API-025 | REQ-API-031, REQ-API-035, HR-008 | component | 2 | (after RULES is merged) a working copy of cp2.multi with two identical connections and a cycle; the check route, the save and the restore of a version that breaks a rule | check route, save refusal and restore refusal give the same items, in the same order, equal to IF-301 v4 `rule_report` of the same graph | 0 differences |

### Contract suite IF-104 v2 (`tests/acceptance/contract/test_if_104_v2_graph_api.py` mock, files, postgres; `.test.mjs` JS mock)
| Test ID | Golden | Verifies | Expected result |
|---|---|---|---|
| TC-IF-104-17 | 1 | REQ-API-018, REQ-API-023, REQ-API-024, REQ-API-025, REQ-API-030 | list sorted by ID with kind, version, author, time, description, counts; version 2 of cp2.multi with current 4; versions oldest first |
| TC-IF-104-18 | 2 | REQ-API-026 | one `missing_step` problem for e2 to var.gone at `to`; nothing dropped |
| TC-IF-104-19 | 3 | REQ-API-027, REQ-API-028, REQ-API-029 | the hostile step `transform`, `untrusted`, no lifecycle, code, not changed; data steps carry only their kind; texts as stored |
| TC-IF-104-20 | 4 | REQ-API-032, REQ-API-033, REQ-API-037, REQ-API-042 | version 5 by anna with a `derived` record of one `change_step`; the same graph again is no version |
| TC-IF-104-21 | – | REQ-API-038, REQ-API-051 | a matching `add_step` kept as `editor`, reason trimmed; a list that does not give the graph is 422 `changes_do_not_match` |
| TC-IF-104-22 | 5 | REQ-API-034, REQ-API-035, REQ-API-046, REQ-API-048, REQ-API-049 | `not_owner`, `conflict` with current 4, `rules_broken` ending in `cycle`, `invalid` naming `graph`, `not_found`; still 4 versions |
| TC-IF-104-23 | – | REQ-API-031, REQ-API-046 | `rules: []` for the current graph; `cycle` last for the cyclic copy; ben `not_owner`; nothing stored |
| TC-IF-104-24 | 6 | REQ-API-041, REQ-API-049 | version 5 naming t1, versions 1 to 5, a `restore` record from 4; version 99 `not_found` |
| TC-IF-104-25 | 7 | REQ-API-043, REQ-API-044, REQ-API-046, REQ-API-048 | `positions` null, then var.in at 10, -3 by anna; `invalid` naming var.in; ben `not_owner`; still 4 versions |
| TC-IF-104-26 | 8 | REQ-API-021, REQ-API-022, REQ-API-050 | store, reachable, `shown` live, `live_reachable`, `lag` 0 / null; 503 `store_unreachable` while `me` answers ben |
| TC-IF-104-27 | – | REQ-API-045 | all eleven routes with a made-up session 401 `unauthenticated`; nothing changed; `me` names anna as owner |

## Edge inputs of G-V4.VIEW
| Requirement | Edge | Test ID | Expected result |
|---|---|---|---|
| REQ-API-020 | an empty setting and a number | TC-API-019 | refused, naming `store` and the value |
| REQ-API-039 and REQ-API-033 | an unchanged save after a kept one | TC-IF-104-20, TC-API-022 | no version, no second record |
| REQ-API-040 and REQ-API-033 | the same graph saved again after a save with `logged` false | TC-API-023 | no new version; version 5 stays `before_the_record` |
| REQ-API-047 and REQ-API-045 | a foreign origin without a session | TC-API-024 | 403 `bad_origin` (the guard of `accounts_api.py` checks the origin before the session); nothing changed |

## Scenarios (G-V4.VIEW, approved by the owner 2026-11-22, D-441)

### TC-API-018 – Without a store setting the data folder is read
- Verifies: REQ-API-019
- Given: a configuration with no store setting; cp2.multi written with four versions through CORE's GraphModel into the data folder the backend uses today
- When: an account lists the graphs and reads cp2.multi through IF-104 v2
- Then: the list holds cp2.multi at version 4 and the read gives version 4
- And: the store route answers `store` `files`

### TC-API-019 – An unknown store setting stops the start
- Verifies: REQ-API-020
- Given: three configurations whose store setting is `postgress`, the empty text and the number 5
- When: the API and accounts is started with each
- Then: each start is refused before any route answers
- And: the message names the setting `store` and its value (`postgress`, the empty text, `5`)

### TC-API-020 – The v2 routes live in MIA's web application
- Verifies: REQ-API-030
- Given: MIA's web application with accounts on, `anna` the owner, a files store holding cp2.multi
- When: anna logs in through `/api/login` and calls `/api/v2/me`, `/api/v2/graphs` and the v1 route `/api/graphs` with that one session
- Then: `me` answers anna as owner and the list holds cp2.multi
- And: the v1 route answers as before (one login is enough, NFR-12)

### TC-API-021 – A refused record check writes nothing
- Verifies: REQ-API-036
- Given: cp2.multi at version 4, on the file store and on PostgreSQL; a working copy whose step.write carries the extra field `colour` (it keeps every graph rule, so only the store's record check can refuse it; D-444)
- When: the owner saves the copy; then a version 5 with the same content is written around the checks as raw records (as sample.broken is), a clean version 6 is kept on top, and the owner restores version 5
- Then: each answer is 422 `refused` with the rule `schema_break` and the detail `colour`
- And: cp2.multi still has 4 versions and no record of changes was written

### TC-API-022 – A record of changes is written once
- Verifies: REQ-API-039
- Given: cp2.multi at version 4; the owner saved version 5, so the record `cp2.multi/5` exists
- When: the graph API's writer of records is asked to write `cp2.multi/5` again with other entries
- Then: no write is made: the record keeps one version
- And: its entries are those of the first write

### TC-API-023 – A version without its record
- Verifies: REQ-API-040, REQ-API-042
- Given: cp2.multi at version 4; the table `graph_changes` made to fail on every write (a stand-in backend that raises for that table only)
- When: the owner saves a changed graph
- Then: the answer is version 5 with `changed` true and `logged` false, and version 5 is stored
- And: the changes route lists five items, the last one version 5 marked `before_the_record`

### TC-API-024 – A foreign origin changes nothing (real side)
- Verifies: REQ-API-047
- Given: the real provider on the file store with the allowed origin `http://localhost`; cp2.multi at version 4; anna logged in
- When: anna sends the check, a save, a restore of version 1 and an arrangement save, each once with `Origin: https://evil.example`; then one save with that origin and no session
- Then: each is 403 `bad_origin`, also the one without a session (the origin is checked first, as `accounts_api.py` does)
- And: cp2.multi still has 4 versions, no arrangement and no record of changes (the JS mock side is the installed case TC-IF-104-22)

### TC-API-025 – One rule report on the check route, the save and the restore
- Verifies: REQ-API-031, REQ-API-035, HR-008
- Given: RULES merged (IF-301 v4 in the code); cp2.multi at version 4; a working copy with a second identical connection e3 from var.in to step.write (`duplicate_connection`) and e9 var.out → step.write (`cycle`); a version 5 stored around the checks with the same faults and a clean version 6 kept on top
- When: the owner sends the copy to the check route, saves it, and restores version 5
- Then: the check route gives `duplicate_connection` and then `cycle` with their parts
- And: the save and the restore are 422 `rules_broken` with the same items in the same order, equal to `rule_report` of IF-301 v4 for the same graph (0 differences)
- And: nothing was written

### TC-IF-104-17 – List, one version, versions (golden 1)
- Verifies: REQ-API-018, REQ-API-023, REQ-API-024, REQ-API-025, REQ-API-030
- Given: cp2.multi with versions 1 to 4 by anna, ben, anna, ben; sample.code with one version; the mock, the real provider on files and on PostgreSQL
- When: ben lists the graphs, reads cp2.multi and its version 2, and asks for its versions
- Then: the list is cp2.multi, sample.code, with kind `workflow`, version 4 by ben, description, 3 / 2 and 7 / 6
- And: the current read is version 4 by ben with current 4 (t4); version 2 is by ben with current 4 (t2); no problems
- And: the versions are 1 to 4 by anna, ben, anna, ben; the three providers give the same answers

### TC-IF-104-18 – What cannot be drawn is named (golden 2)
- Verifies: REQ-API-026
- Given: sample.broken (e2 from step.a to the missing var.gone), stored around the checks
- When: it is read
- Then: problems is exactly one `missing_step` for connection e2, step var.gone, end `to`
- And: both steps and both connections are in the answer

### TC-IF-104-19 – Marks and text as stored (golden 3)
- Verifies: REQ-API-027, REQ-API-028, REQ-API-029
- Given: sample.code with the hostile step (toolbox ID import.demo, not in the toolbox, a code connection e2)
- When: it is read
- Then: the hostile step is `transform`, `untrusted`, lifecycle null, `code` true, `changed_since_trusted` false, with a reason text
- And: loop.review is `master`, no code, not changed; step.check carries trust, lifecycle and reason; var.in carries only `{"kind": "data"}`
- And: the hostile ID and var.in's value come back exactly as stored

### TC-IF-104-20 – A change is a new version with its record (golden 4)
- Verifies: REQ-API-032, REQ-API-033, REQ-API-037, REQ-API-042
- Given: cp2.multi at version 4
- When: anna saves it with step.write changed to t9 and expected version 4, then saves the same graph again
- Then: the first answer is version 5, changed, logged, 1 entry, by anna
- And: the changes route lists four `before_the_record` items and one `derived` from 4 with the entry `change_step` of step.write, t4 to t9
- And: the second answer is version 5, not changed, `logged` null, and there are still 5 versions

### TC-IF-104-21 – Editor entries kept only when they give the graph
- Verifies: REQ-API-038, REQ-API-051
- Given: cp2.multi at version 4
- When: anna saves it with a new data step var.note and the entry `add_step` var.note with reason " a note "; then a graph naming t8 with the entry `change_step` naming t7
- Then: the first is version 5, logged, with an `editor` record whose reason is "a note"
- And: the second is 422 `changes_do_not_match` and there are still 5 versions

### TC-IF-104-22 – Refusals change nothing (golden 5)
- Verifies: REQ-API-034, REQ-API-035, REQ-API-046, REQ-API-048, REQ-API-049
- Given: cp2.multi at version 4; anna the owner, ben another account
- When: ben saves; anna saves with expected version 3; anna saves a graph with e9 var.out → step.write; anna saves `{"nodes": "x"}`; anna saves `nope`; ben reads version 9
- Then: 403 `not_owner`; 409 `conflict` with current 4; 422 `rules_broken` whose last item is `cycle` naming step.write and var.out; 422 `invalid` detail `graph`; 404 `not_found`; 404 `not_found` detail `version`
- And: cp2.multi still has 4 versions
- And: (JS suite) a save with `Origin: https://evil.example` is 403 `bad_origin` on the JS mock

### TC-IF-104-23 – The check route reports and stores nothing
- Verifies: REQ-API-031, REQ-API-046
- Given: cp2.multi at version 4
- When: anna checks the current graph and the copy with e9 var.out → step.write; ben checks the copy
- Then: the current graph gives `rules: []`; the copy's last item is `cycle`, every item with a text
- And: ben is 403 `not_owner`; still 4 versions

### TC-IF-104-24 – Restore as a new version (golden 6)
- Verifies: REQ-API-041, REQ-API-049
- Given: cp2.multi at version 4
- When: anna restores version 1 with the reason "back to the start", and restores version 99
- Then: the answer is version 5, restored 1, changed; version 5 names t1; versions 1 to 5 are listed
- And: the last record is `restore` from 4 with the one entry restore 1 and its reason
- And: version 99 is 404 `not_found`

### TC-IF-104-25 – The arrangement (golden 7)
- Verifies: REQ-API-043, REQ-API-044, REQ-API-046, REQ-API-048
- Given: cp2.multi never arranged
- When: ben reads the arrangement; anna saves var.in at 10.4, -3 and `nope` at 0, 0; anna saves var.in at x "far"; ben saves a place; ben reads again
- Then: first `positions` null; `saved` 1; then var.in at 10, -3 by anna
- And: 422 `invalid` detail var.in; 403 `not_owner`; still 4 graph versions

### TC-IF-104-26 – The store route and an unreachable store (golden 8)
- Verifies: REQ-API-021, REQ-API-022, REQ-API-050
- Given: cp2.multi in a store that answers; ben logged in
- When: ben asks for the store, the store stops answering, ben asks for the store, lists and reads
- Then: first `store` files or database, reachable, `shown` live, `live_reachable` true, `lag` 0 graphs since null
- And: then reachable and live_reachable false; listing and reading 503 `store_unreachable`; `me` still answers ben, not owner

### TC-IF-104-27 – No session, no access
- Verifies: REQ-API-045
- Given: cp2.multi at version 4; the made-up session `made-up`
- When: each of the eleven v2 routes is called with it
- Then: each is 401 `unauthenticated`
- And: cp2.multi still has 4 versions; anna's real login works and `me` names her owner; a wrong password is 401

## Test cases of G-V4.GRAPHSTORE.TRANSFER (moved at the merge 2026-11-27)
Unchanged from `specs/mia/goals/G-V4.GRAPHSTORE.TRANSFER/test-spec.md` (TC-SLY-040 by A-196, the path search of TC-SLY-037 by A-197); their test requirements TR-TRANSFER-001 to 011 are in `specs/mia/test-requirements.md`. All checks are exact and run in stage 2 (`tests/acceptance/test_transfer_*.py`); the PostgreSQL half needs podman, the local `postgres:16` image and psycopg 3. The storage checks, the smoke row and the witnesses of the accepted cases are in `specs/mia/nodes/N-3-database/nodes/N-3.1-storage-layer/test-spec.md`.

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-API-060 | REQ-API-060 | component | 2 | the backend app with `store` files (live) and `copy` set to a folder holding a different version of `cp2.multi` | `GET` of `cp2.multi` through IF-104 v2 answers the copy's version | exact |
| TC-API-061 | REQ-API-061 | component | 2 | `copy` set, no `autosync`; the live store has a newer version; start and orderly stop of the backend | the copy is unchanged after start and after stop | exact |
| TC-API-062 | REQ-API-062 | component | 2 | `copy` set, `autosync` true; the live store has a newer version; a version written to the live store while running; orderly stop | the newer version is on the copy before the first answer; the version written while running is on the copy after the stop | exact |
| TC-API-063 | REQ-API-063 | component | 2 | `copy` set, `autosync` true, `store` database with an address on a closed port | the backend starts and answers graphs from the copy; the log holds one line naming the live store and `sync not run` | exact |
| TC-API-064 | REQ-API-064 | component | 2 | AC-006 with `copy` set; `GET /api/v2/store` before and after a sync | before: `shown` `copy`, `live_reachable` true, `lag` `{"graphs": 1, "since": <time of live version 5 of cp2.multi>}`; after: `lag` `{"graphs": 0, "since": null}` | exact |
| TC-API-065 | REQ-API-065 | component | 2 | the live store with cp2.multi at 4; `copy` set to a folder whose marker names format 2 | the read answers version 4; `shown` live, lag no graphs; one log line naming the copy and `format 2` | exact |
| TC-API-066 | REQ-API-066 | component | 2 | AC-006 with `copy` set, no `autosync`; the owner saves cp2.multi on version 6 | version 7 in the live store (7 versions); the copy's graph group unchanged **Changed by A-270 (EDITPLUS):** the save answers version 7 and the live store holds 7 versions, then 8 after the restore; the arrangement and the copied step are in the live store; the copy's graph group unchanged entry by entry; the stand-in called four times, once per write, each with the written graph | exact |
| TC-API-067 | REQ-API-064 | component | 2 | `copy` set, no `autosync`, `store` database with an address on a closed port; `GET /api/v2/store` | `shown` copy, `reachable` true, `live_reachable` false, `lag` `{"graphs": 0, "since": null}` | exact |

## Edge inputs of G-V4.GRAPHSTORE.TRANSFER (per operation: empty, missing, at and past the limit)
| Operation | Edge | Check |
|---|---|---|
| AutoSync | off; on with live reachable; on with live unreachable | TC-API-061 to 063 |

## Scenarios (G-V4.GRAPHSTORE.TRANSFER, approved 2026-11-22, D-468)

### TC-API-060 – MIA reads graphs from the copy
- Verifies: REQ-API-060
- Given: the backend with the live store on files and `copy` set to a folder holding a different version of `cp2.multi`
- When: `cp2.multi` is read through the graph interface
- Then: the answer is the copy's version

### TC-API-061 – Without AutoSync nothing is synced
- Verifies: REQ-API-061
- Given: `copy` set, no `autosync`; the live store has a newer version of `cp2.multi`
- When: the backend starts and stops in an orderly way
- Then: the copy is unchanged after the start and after the stop

### TC-API-062 – AutoSync at start and at an orderly stop
- Verifies: REQ-API-062
- Given: `copy` set, `autosync` true; the live store has a newer version of `cp2.multi`
- When: the backend starts, a new version is written to the live store while it runs, and the backend stops in an orderly way
- Then: the newer version is on the copy before the first answer
- And: the version written while running is on the copy after the stop

### TC-API-063 – An unreachable live store is reported, not fatal
- Verifies: REQ-API-063
- Given: `copy` set, `autosync` true, `store` database with an address on a port where nothing listens
- When: the backend starts
- Then: it starts and answers graphs from the copy
- And: its log holds one line naming the live store and "sync not run"

### TC-API-064 – The store answer tells how far the copy lags
- Verifies: REQ-API-064
- Given: the case of AC-006 with `copy` set
- When: `GET /api/v2/store` is asked before and after a sync
- Then: before: `shown` is `copy`, `live_reachable` true, `lag` `{"graphs": 1, "since": <time of live version 5 of cp2.multi>}`
- And: after: `lag` is `{"graphs": 0, "since": null}`

### TC-API-065 – A copy of a newer format is not read
- Verifies: REQ-API-065
- Given: the live store on files with the sample store (cp2.multi at version 4); `copy` set to a folder whose marker names format 2
- When: the backend starts, and cp2.multi and the store are read through the graph interface
- Then: the read answers version 4 (the live store's), the store answer has `shown` live and a lag of no graphs
- And: `mia.log` holds one line naming the copy folder and "format 2"

### TC-API-066 – Writes go to the live store
- Verifies: REQ-API-066 (changed)
- Given: AC-006 with a copy set and no AutoSync; the move into the copy replaced by a stand-in that records its calls
- When: the owner saves `cp2.multi` on version 6, restores version 2, saves an arrangement and copies `step.write` into `plan.b`
- Then: each write is in the live store (versions 7 and 8, the arrangement, the copied step)
- And: the copy is unchanged entry by entry, and the stand-in was called once per write with the written graph

### TC-API-067 – The store answer while the live store does not answer
- Verifies: REQ-API-064
- Given: `copy` set (the sample store), no `autosync`, `store` database with an address on a port where nothing listens
- When: `GET /api/v2/store` is asked
- Then: `shown` copy, `reachable` true, `live_reachable` false, `lag` `{"graphs": 0, "since": null}`

## Test cases of G-V4.EDIT (moved at the merge 2026-11-29)
Unchanged from `specs/mia/goals/G-V4.EDIT/test-spec.md` (with A-211 to A-213); their test requirements TR-EDIT-001 to 010 go into `specs/mia/test-requirements.md` by the owner's script `tools/apply_merge_g_v4_edit.sh`. All checks are exact; no statistical check, no benchmark (no hard bound, D-614 (5)). VAL-EDIT-01 stays in the goal record.

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-IF-104-28 | REQ-API-069, REQ-API-070, REQ-API-067 | contract | 1 | golden 9, real backend (files) and both mocks | as golden 9, the context entry of REQ-API-067 (A-230) | exact |
| TC-IF-104-29 | REQ-API-073 | contract | 1 | golden 10, real backend and both mocks | as golden 10 | exact |
| TC-IF-104-30 | REQ-API-068 | contract | 1 | golden 16 (in place of golden 13 since CONTEXT's merge, A-230), real backend and both mocks | as golden 16 | exact |
| TC-IF-104-31 | REQ-API-074, REQ-WFM-172 | contract | 1 | golden 14, real backend (files and PostgreSQL) and both mocks | as golden 14 | exact |
| TC-IF-104-32 | REQ-API-076, REQ-API-077 | contract | 1 | golden 15 (extended by A-213), real backend and both mocks | as golden 15: also `budget` and `relations` sent give `field: "relations"`; on version 5 a `change_header` with a `before` that is not the stored text, or of `categories`, is 422 `changes_do_not_match` with no version; with the stored text version 6 of kind `editor` | exact |
| TC-API-071 | REQ-API-069 | component | 1 | the v3 backend on a throw-away files store; sessions of `owner`, `guest`, none | `owner` and `guest` get the same answer: keys exactly `workflow`, `context`; `rules`, `runs` equal to IF-301 `kinds()`; `unknown_reason` not empty; no session 401 `unauthenticated` | exact |
| TC-API-072 | REQ-API-070 | component | 1 | as TC-API-071; IF-301's `rule_report` on a one-step graph per start content | the workflow profile as golden 9 (TR-EDIT-001's table); each start content gives no item of `step_kind` or `stop_limit` | exact |
| TC-API-073 | REQ-API-071 | component | 1 | as TC-API-071, with a registry that adds a kind `demo` (the context entry is TC-API-069's since A-230) | `demo`: `editable: false`, the reason of REQ-API-071, empty lists | exact |
| TC-API-074 | REQ-API-073 | component | 1 | the v3 backend on a store whose toolbox has five entries: `a.one`, `b.two` (retired), `control.loop`, `control.wait`, `z.last` | IDs `a.one`, `control.loop`, `control.wait`, `z.last` in this order; `controller` true for the two `control.` IDs only; each with trust and lifecycle as stored; no session 401 | exact |
| TC-API-075 | REQ-API-074, REQ-API-075 | component | 1 | the golden store with `odd.plan` and `demo.one` (kind `demo`, in the registry without a profile; A-230); `owner`; for each graph a save with a malformed body, a save with a wrong `expected_version`, a restore of version 1 | `odd.plan`: 422 `unknown_kind`, `kind: "plan"`, three times; `demo.one`: 422 `not_editable`, `kind: "demo"`, the reason of REQ-API-071, three times; reading, check and arrangement save of both answer 200; the version lists are unchanged | exact |
| TC-API-076 | REQ-API-076 | component | 1 | `cp2.multi`; `owner`; check and save each with `categories`, then with `relations`, then with `budget` | 400 `bad_request` with the field named each time; no version written | exact |
| TC-API-077 | REQ-API-077 | component | 1 | `cp2.multi` version 4; `owner`; a save with only a new description; a save with a changed step and a new description; no `changes` sent | first: one entry `change_header`, `target: "description"`, `before`/`after` the texts; second: `change_step` `n` 1, `change_header` `n` 2 | exact |
| TC-API-078 | REQ-API-078 | component | 1 | `cp2.multi` version 4; `owner`; a save with a new description and `changes` without `change_header`; the same with it | first 422 `changes_do_not_match`, no version; second version 5, `logged: true`, `entries: 1` | exact |
| TC-API-079 | HR-009 (REQ-API-032 to 034 in force) | component | 1 | the v3 backend; `guest`; routes 8, 9, 10, 11 on `cp2.multi` with valid bodies | each 403 `not_owner`; no version and no arrangement written | exact |
| TC-API-080 | HR-008 | component | 1 | the v3 backend; `owner`; one workflow graph per rule of IF-301's workflow list, each breaking only that rule (RULES' rule graphs, TR-EDIT-002); each graph stored, then checked, saved, and restored from a version that breaks the rule | route 8's `rules`, route 9's `rules_broken` and route 10's `rules_broken` are equal per graph; no version written by the refused calls | 0 differences |

## Edge inputs of G-V4.EDIT
| Input | Expected | Checked by |
|---|---|---|
| a registry of IF-301 with no kind at all | `kinds: {}` and the `unknown_reason`; no exception | TC-API-073 |
| the toolbox store not reachable | route 13 503 `store_unreachable`; route 12 still answers (rules only from IF-301) | TC-API-074 |
| a save of `odd.plan` from a session that is not the owner | 403 `not_owner` (owner before kind, A-210 order) | TC-API-075 |

## Scenarios (G-V4.EDIT)

### TC-API-071 – The kinds answer for every session
- Verifies: REQ-API-069
- Given: the v3 backend on a fresh files store; the owner, a second account, and no session
- When: each asks for the kinds
- Then: the owner and the second account get the same answer: the kinds `workflow` and `context`, each with the rules and the "runs" flag of the rule registry, and a sentence for an unknown kind
- And: without a session the answer is "not logged in"

### TC-API-072 – The profile of the workflow kind
- Verifies: REQ-API-070
- Given: the kinds answer of TC-API-071
- When: the `workflow` entry is read, and each type's start content is checked by the rule set as a one-step graph
- Then: it is editable with the three closed types and their fields as TR-EDIT-001's table lists them; the tool field of a processing step offers processing tools, of a loop-controlling step controllers; a loop-controlling step needs one of its two stop limits
- And: no start content breaks the rules of a step on its own

### TC-API-073 – Kinds the editor cannot change are described as such
- Verifies: REQ-API-071
- Given: the v3 backend with a registry that has a third kind `demo` without a description
- When: the kinds are asked
- Then: `demo` is not editable, with the sentence "The editor has no description of this kind of graph." and no types
- And: a registry with no kind at all gives no kinds and the sentence for an unknown kind
- History: 2026-11-29, changed by amendment A-230 (G-V4.CONTEXT, D-655: context graphs are editable after CONTEXT's merge); the context entry is checked by TC-API-069

### TC-API-074 – The toolbox answer
- Verifies: REQ-API-073
- Given: a store whose toolbox holds five entries, one of them retired, two of them loop controllers
- When: the toolbox is asked
- Then: the four entries that are not retired come back sorted by ID, each with its trust and lifecycle, the two controllers marked as such
- And: without a session the answer is "not logged in"

### TC-API-075 – Kinds the editor cannot change cannot be kept or restored
- Verifies: REQ-API-074, REQ-API-075
- Given: the golden store with `odd.plan` of the unknown kind `plan` and `demo.one` of the kind `demo`, which the registry knows without a description; the owner
- When: the owner sends for each a save with a broken body, a save with a wrong expected version, and a restore of version 1
- Then: every call on `odd.plan` is refused "unknown kind: plan", every call on `demo.one` "not editable: demo" with its reason, whatever else is wrong with the request
- And: reading, checking and saving the arrangement of both still work, and no version is written
- History: 2026-11-29, changed by amendment A-230 (G-V4.CONTEXT, D-655: context graphs are editable after CONTEXT's merge)

### TC-API-076 – Header fields of a workflow graph are refused
- Verifies: REQ-API-076
- Given: the workflow graph `cp2.multi`; the owner
- When: the owner sends a check and a save carrying categories, then relations, then a budget
- Then: each is refused as a bad request naming the field
- And: no version is written

### TC-API-077 – A changed description gets its entry
- Verifies: REQ-API-077
- Given: `cp2.multi` at version 4; the owner
- When: the owner saves it with only a new description, and later with a changed step and a new description, without sending entries
- Then: the first new version is explained by one header entry for the description, with the old and the new text
- And: in the second the step entry comes first and the header entry second

### TC-API-078 – The editor's entries must explain the description
- Verifies: REQ-API-078
- Given: `cp2.multi` at version 4; the owner
- When: the owner saves a new description with an entry list that lacks the header entry, then with the header entry
- Then: the first is refused because the entries do not match, and no version is written
- And: the second is kept as version 5 with its record written

### TC-API-079 – Another account changes nothing through the v3 backend
- Verifies: HR-009
- Given: the v3 backend; the second account
- When: it calls check, save, restore and arrangement save on `cp2.multi` with valid bodies
- Then: each is refused "not the owner"
- And: no version and no arrangement is written

### TC-API-080 – Check, keep and restore name the same rules
- Verifies: HR-008
- Given: one workflow graph per rule of the workflow kind, each breaking only that rule
- When: each is checked, saved, and restored from a stored version that breaks the rule
- Then: the three answers name the same rules in the same order for every graph
- And: none of the refused calls writes a version

### TC-IF-104-28 – Contract suite IF-104 v3: the kinds answer
- Verifies: REQ-API-069, REQ-API-070, REQ-API-072
- Given: the golden store of IF-104 v3 (v2's store plus `ctx.one`, `plan.b` and `odd.plan`); the real backend and the Python and JS mocks of v3
- When: golden 9 runs on each side
- Then: every side gives exactly the answer the golden example states

### TC-IF-104-29 – Contract suite IF-104 v3: the toolbox answer
- Verifies: REQ-API-073
- Given: the golden store of IF-104 v3 (v2's store plus `ctx.one`, `plan.b` and `odd.plan`); the real backend and the Python and JS mocks of v3
- When: golden 10 runs on each side
- Then: every side gives exactly the answer the golden example states

### TC-IF-104-30 – Contract suite IF-104 v3: a header change of a context graph
- Verifies: REQ-API-068
- Given: the golden store of IF-104 v3 (v2's store plus `ctx.one` with its header, `plan.b` and `odd.plan`); the real backend and the Python and JS mocks of v3
- When: golden 16 runs on each side
- Then: every side gives exactly the answer the golden example states
- History: 2026-11-29, changed by amendment A-230 (G-V4.CONTEXT, D-655: context graphs are editable after CONTEXT's merge); golden 13 ("before CONTEXT's merge") gives way to golden 16

### TC-IF-104-31 – Contract suite IF-104 v3: a stored graph of an unknown kind
- Verifies: REQ-API-074, REQ-WFM-172
- Given: the golden store of IF-104 v3 (v2's store plus `ctx.one`, `plan.b` and `odd.plan`); the real backend and the Python and JS mocks of v3
- When: golden 14 runs on each side
- Then: every side gives exactly the answer the golden example states
- And: golden 14 runs on the files and the PostgreSQL backend

### TC-IF-104-32 – Contract suite IF-104 v3: header fields and the header entries
- Verifies: REQ-API-076, REQ-API-077
- Given: the golden store of IF-104 v3 (v2's store plus `ctx.one`, `plan.b` and `odd.plan`); the real backend and the Python and JS mocks of v3
- When: golden 15 runs on each side
- Then: every side gives exactly the answer the golden example states
- And: golden 15 includes IF-104 v3's interpretation (A-213): `budget` and `relations` sent for `cp2.multi` name `relations`; on version 5 an editor's `change_header` of `description` with version 4's text as `before`, or one of `categories`, is refused `changes_do_not_match` with no version written, and with the stored text as `before` it is version 6 of kind `editor`
- History: 2026-11-29, golden 15's part extended by amendment A-213 (D-682, Verify V-9)

## Test cases of G-V4.CONTEXT (moved at the merge 2026-11-30)
Unchanged from `specs/mia/goals/G-V4.CONTEXT/test-spec.md` (with A-225, A-227 to A-231); their test requirements TR-CONTEXT-001 to 010 go into `specs/mia/test-requirements.md` by the owner's script `tools/apply_merge_g_v4_context.sh`. All checks are exact; no statistical check, no benchmark (no hard bound, D-646 (3)). The fixtures `ctx.lookup` and `ctx.other` are those of prototype round 06, in `tests/helpers/context_graphs.py` (TR-CONTEXT-002).

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-IF-104-35 | HR-008 (TD-120's target, D-656) | contract | 1 | IF-104 v3 golden 17 (A-230), the real backend (files and PostgreSQL) and both v3 mocks | `cp2.multi` with the tool of `step.write` `""`: check `{"rules": [], "refused": {"rule": "schema_break", "detail": "toolbox_id"}}`, save 422 `refused` with the same rule and detail; with a cycle as well only its rules; the stored graph `{"rules": []}`; no version written | exact |
| TC-API-069 | REQ-API-067 | component | 1 | the `kinds` route of IF-104 v3 on a throw-away files store | the entry `context` as in REQ-API-067's acceptance criterion | exact |
| TC-API-070 | REQ-API-068, HR-008 (TD-120) | component | 1 | `ctx.lookup` in a throw-away files store; the owner's session; `plan.b` (workflow) in the same store | check with `"budget": 0` reports `budget`; save with a new relation gives a version that holds it; save without the three keys keeps the stored ones; a topic step without `title` is named by `category` alone; `plan.b` with its tool `""`: check `{"rules": [], "refused": {"rule": "schema_break", "detail": "toolbox_id"}}`, save 422 `refused` with the same rule and detail (A-230, D-656) | exact |

## Scenarios (G-V4.CONTEXT)
### TC-IF-104-35 – Contract suite IF-104 v3: route 8 names the record check's refusal
- Verifies: HR-008 (TD-120's target, D-656)
- Given: the golden store of IF-104 v3 with `cp2.multi` at version 4; the real backend (files and PostgreSQL) and the Python and JS mocks of v3
- When: the owner checks `cp2.multi` with its processing step's tool `""`, saves it, checks it with a cycle added, and checks it as stored
- Then: the first check answers no rule and the refusal `schema_break` `toolbox_id`, the save is refused with that rule and detail
- And: the body with a cycle gets its rule report only, the stored graph an empty report and no refusal, and no version is written
- History: 2026-11-29, new by A-230 (Plan step 4 part 2, golden 17)

### TC-API-069 – The editor profile of the context kind
- Verifies: REQ-API-067
- Given: the backend on a throw-away files store
- When: the `kinds` route is asked
- Then: the entry `context` is editable, takes its step types from the header, has the required text field `source` for steps, and for connections the required choice `relation` from the header's relations and the required text `source`
- And: its rules are the eight of REQ-GTB-035

### TC-API-070 – The header in the graph body
- Verifies: REQ-API-068
- Given: `ctx.lookup` in a throw-away files store, the owner logged in
- When: the owner checks it with budget 0, saves it with a new relation, and saves it without the three header fields
- Then: the check reports `budget`; the first save makes a version that holds the new relation; the second keeps the stored categories, relations and budget
- And: a check with a topic step that has no `title` names it by the rule `category` only, with no refusal beside it (one cause, one item)
- And (TD-120's target, D-656): a check of the workflow graph `plan.b` with its processing step's tool `""` reports no rule and the record check's refusal `schema_break` `toolbox_id`, the same rule and detail the save is refused with
- History: 2026-11-29, Plan step 4 part 2: the last two And lines added by A-230 (D-656: TD-120 built in CONTEXT)

## Test cases of G-V4.EDITPLUS (moved at the merge 2026-12-13)
New checks of the subgoal G-V4.EDITPLUS (goal record `specs/mia/goals/G-V4.EDITPLUS/`); the changed checks are changed in place above. Their test requirements TR-EDITPLUS-001 to 013 go into `specs/mia/test-requirements.md` by the owner's script. All checks are exact.

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-IF-104-33 | REQ-API-096, REQ-API-097, REQ-API-101 | contract | 1 (PostgreSQL 2) | golden 11 as corrected by A-270, on both v3 mocks and the real backend (files and PostgreSQL), the golden store of TR-EDITPLUS-004 | `owner` copies `step.write` of `cp2.multi` into `plan.b`: answer exactly `{"graph": "plan.b", "step": "step.write", "version": 2, "changed": true}` (no `copy` key: no copy set); `plan.b` version 2 holds `step.write` with `cp2.multi`'s data (as `content` compares) and no connection at it; route 7 of `plan.b`: kind `editor`, one `add_step` entry with target `step.write`; `cp2.multi` keeps versions 1 to 4; a later save of `cp2.multi` changing `step.write`'s tool leaves `plan.b`'s step unchanged | exact |
| TC-IF-104-34 | REQ-API-098, REQ-API-099, REQ-API-101 | contract | 1 (PostgreSQL 2) | golden 12 as corrected by A-270, after TC-IF-104-33's copy, on both v3 mocks and the real backend | copying `step.write` into `plan.b` again: 409 `name_taken` with `name: "step.write"`; into `cp2.multi`: 422 `same_graph`; into `ctx.one`: 422 `kinds_differ` with `from_kind: "workflow"`, `to_kind: "context"`, also with `name: ""`; no store holds a new version | exact |
| TC-API-096 | REQ-API-096 | component | 1 (PostgreSQL 2) | the v3 backend on the golden store of TR-EDITPLUS-004, files and PostgreSQL; `owner` copies `step.write` of `cp2.multi` with `version: 2` and `name: "step.copy"` into `plan.b` | `plan.b`'s new version holds `step.copy` with version 2's data (`toolbox_id` `t2`), no connection, authored by `owner`; `cp2.multi` has no new version | exact |
| TC-API-097 | REQ-API-097 | component | 1 | after TC-IF-104-33's copy, route 7 of `plan.b` and of `cp2.multi` | the new record: `kind: "editor"`, `from_version: 1`, `entries` exactly `[{"n": 1, "op": "add_step", "target": "step.write", "before": null, "after": <the step's data>, "reason": null}]`; `cp2.multi`'s records unchanged | exact |
| TC-API-098 | REQ-API-098 | component | 1 | the golden store; `owner` copies `step.write` of `cp2.multi` into `ctx.one` with `name: ""`, with `name: "a/b"`, and step `nope` into `ctx.one` | each 422 `kinds_differ` with both kinds; no store holds a new version | exact |
| TC-API-099 | REQ-API-099 | component | 1 | the golden store with `demo.one`, `demo.two` (kind `demo` in the registry, no profile) and `odd.plan2` (kind `plan`, written as `odd.plan`; both added by the check, D-807); one call per row: `n1` of `demo.two` into `demo.one`; `n1` of `odd.plan2` into `odd.plan`; `name: "a/b"` into `plan.b`; step `nope`; step `5` (not a text); as `guest` | 422 `not_editable` (`kind: "demo"`, the reason); 422 `unknown_kind` (`kind: "plan"`); 422 `invalid` (`detail: "name"`); 404 `not_found` (`detail: "step"`); 422 `invalid` (`detail: "step and target"`); 403 `not_owner`; 0 versions written | exact |
| TC-API-100 | REQ-API-100 | component | 1 | the golden store plus `bad.step`, a workflow graph written around the Storage layer with the transform step `step.bad` whose data the workflow kind's rules refuse (TR-EDITPLUS-004); `owner` copies `step.bad` into `plan.b`; the same graph with that step sent to route 9 | route 14's status and body equal route 9's (`422 rules_broken` with the same `rules`); `plan.b` keeps its versions | exact |
| TC-API-101 | REQ-API-102, REQ-API-066 | component | 2 | `copy` set, no AutoSync; a files live store with a files copy, and a postgres:16 live store with a files copy (TR-EDITPLUS-005), both from AC-006; as `owner`: a save of `cp2.multi`, a restore of its version 2, an arrangement save, a copy of `step.write` into `plan.b` | after each write the answer has `copy: "moved"`; the answer's version is the copy's current version of that graph; its versions, record of changes and arrangement in the copy equal the live store's; every other graph of the copy unchanged; route 2 answers `lag: {"graphs": 0, "since": null}` | exact |
| TC-API-102 | REQ-API-103 | component | 2 | files live store and files copy as TC-API-101; the copy's lock held by a stand-in sync in a second process (TR-EDITPLUS-005); then released; then a backend without `copy` set | with the lock held: a save of `cp2.multi` answers 200 with its new version and `copy: "behind"`; the live store holds it, the copy not; route 2 counts the graph in `lag.graphs`; one log line names `cp2.multi` and the lock; after a sync the copy holds it; without the lock the same save answers `copy: "moved"`; without `copy` set the answer has no `copy` key | exact |
| TC-API-103 | REQ-API-104 | component | 2 | `copy` set to a files copy; the live store unreachable: a postgres address on a closed port, and a files live store whose folder is missing | routes 9, 10, 11 and 14 each answer 503 `store_unreachable`; the copy's graph group and arrangements unchanged entry by entry; routes 3 and 4 answer from the copy | exact |
| SMOKE-EDITPLUS-001 | REQ-API-102, REQ-API-104, HR-017 (measured, no bound) | smoke | 2 | the owner's host, the installed release, the owner's running PostgreSQL server (started only with his yes); a new database `mia_smoke` as the live store, filled from the sample store; a new files folder as the copy, synced; a backend of the release image with `copy` set (TR-EDITPLUS-008) | a save, a restore, an arrangement save and a copy each in `mia_smoke` and in the copy when the write answers (`copy: "moved"`); the time of each write, median of five, written to the deployment record; with the database address changed to a closed port every write route answers 503 and the copy is unchanged; `mia_smoke` and the folder dropped by name; MIA's own data untouched | none (measured) |

## Edge inputs of G-V4.EDITPLUS
| Requirement | Edge | Test ID | Expected result |
|---|---|---|---|
| REQ-API-098 | an empty name and a name with a slash with two kinds | TC-API-098, TC-IF-104-34 | `kinds_differ` first |
| REQ-API-099 | a step that is not a text | TC-API-099 | `invalid` `step and target` |
| REQ-API-100 | a step the target's rules refuse | TC-API-100 | as route 9, nothing written |
| REQ-API-103 | the copy's lock held by a sync | TC-API-102 | `copy: "behind"`, the write stands |
| REQ-API-103 | no copy set | TC-API-102, TC-IF-104-33 | no `copy` key |
| REQ-API-104 and REQ-API-050 | the live store missing (files) and closed (postgres) | TC-API-103 | 503 on every write route, reads from the copy |

## Scenarios (G-V4.EDITPLUS)
### TC-IF-104-33 – Golden 11: a step copied (corrected)
- Verifies: REQ-API-096, REQ-API-097, REQ-API-101
- Given: the golden store of IF-104 v3 on both mocks and on the files and PostgreSQL backends; no copy set
- When: the owner copies `step.write` of `cp2.multi` into `plan.b`, and later changes `step.write` in `cp2.multi`
- Then: `plan.b` has a new version with `step.write`, the same data and no connection, recorded as one `add_step` entry of an editor's record; the answer carries no `copy` key
- And: `cp2.multi` kept its versions, and its later change did not reach `plan.b`

### TC-IF-104-34 – Golden 12: copy refusals (corrected)
- Verifies: REQ-API-098, REQ-API-099, REQ-API-101
- Given: the store after TC-IF-104-33
- When: the owner copies `step.write` into `plan.b` again, into `cp2.multi`, and into `ctx.one` (also with an empty name)
- Then: name taken, same graph, and two kinds (`workflow`, `context`) are refused with their signals
- And: no version is written

### TC-API-096 – An earlier version copied under another name
- Verifies: REQ-API-096
- Given: the golden store on files and on PostgreSQL
- When: the owner copies `step.write` of `cp2.multi` version 2 into `plan.b` as `step.copy`
- Then: `plan.b`'s new version holds `step.copy` with version 2's data, no connection, authored by the owner
- And: `cp2.multi` has no new version

### TC-API-097 – One add_step entry in the target's record
- Verifies: REQ-API-097
- Given: the store after TC-IF-104-33
- When: the records of `plan.b` and `cp2.multi` are read
- Then: `plan.b`'s new record is an editor's record from version 1 with exactly one `add_step` entry: target `step.write`, before none, after the step's data, no reason
- And: `cp2.multi`'s records are unchanged

### TC-API-098 – Two kinds refused first
- Verifies: REQ-API-098
- Given: the golden store
- When: the owner copies into the context graph `ctx.one` with an empty name, with a name holding a slash, and an unknown step
- Then: each is refused as two kinds, naming both
- And: no version is written

### TC-API-099 – The other refusals of a copy
- Verifies: REQ-API-099
- Given: the golden store with two graphs of a kind without a profile and two of an unknown kind
- When: the owner copies between the two `demo` graphs, between the two `plan` graphs, with a name holding a slash, an unknown step and a step that is not a text; the second account copies once
- Then: each answer is the row's status and signal (not editable, unknown kind, invalid name, step not found, invalid step and target, not the owner)
- And: no version is written

### TC-API-100 – The rules as on route 9
- Verifies: REQ-API-100
- Given: a graph holding a transform step whose data the workflow rules refuse, written around the Storage layer
- When: the owner copies that step into `plan.b`, and the check sends `plan.b` with the step to route 9
- Then: both answers are the same refusal with the same rules
- And: `plan.b` keeps its versions

### TC-API-101 – The written graph moved into the copy
- Verifies: REQ-API-102, REQ-API-066 (changed)
- Given: a backend reading a copy, with a files live store and once with a PostgreSQL live store
- When: the owner saves, restores, saves an arrangement and copies a step
- Then: each answer says `copy: "moved"`, and its version is the copy's current version, with the record of changes and the arrangement as in the live store
- And: no other graph of the copy changed, and the copy lags by no graph

### TC-API-102 – A move that does not run is said
- Verifies: REQ-API-103
- Given: a backend reading a copy whose lock a sync in another process holds
- When: the owner saves `cp2.multi`; then the lock is released and a sync runs; then the same save without the lock, and on a backend with no copy
- Then: the save answers its version with `copy: "behind"`, the live store holds it and the copy not, the lag counts the graph and one log line says why
- And: after the sync the copy holds it; without the lock the answer says `moved`; without a copy there is no `copy` key

### TC-API-103 – No write while the live store does not answer
- Verifies: REQ-API-104
- Given: a backend reading a copy; the live store a closed database port, and once a missing folder
- When: the owner calls save, restore, arrangement save and copy
- Then: each answers that the store does not answer, and neither store changes
- And: the list and a graph are still read from the copy

### SMOKE-EDITPLUS-001 – Live store, then the copy, on a throw-away database
- Verifies: REQ-API-102, REQ-API-104, HR-017 (measured)
- Given: the owner's host, the installed release, the owner's PostgreSQL server with his yes; a new database `mia_smoke` as the live store and a new folder as the copy
- When: a save, a restore, an arrangement save and a copy are sent five times each; then the database address is changed to a closed port and each write sent once more
- Then: each write is in `mia_smoke` and in the copy when it answers; the median time of each write is written to the deployment record
- And: with the database away every write is refused and the copy is unchanged; `mia_smoke` and the folder are dropped by name; MIA's own data is untouched
