# Test requirements: G-V4.EDITPLUS

**Test spec:** `test-spec.md`   **Status:** Approved (2026-11-29, Plan step 3, written by the agent for the owner's review by group)

At the merge TR-EDITPLUS-001 to 013 go unchanged into the protected `specs/mia/test-requirements.md` (new section at the end, groups as rows of its `## Groups` table), through an owner's script as for VIEW, EDIT, TRANSFER and REPLAY.

**Catalog:** the repository has no test-requirement catalog (`test-requirements-catalog.md`, checked 2026-11-29), so no item is adopted. Where EDITPLUS's checks use the setup of VIEW's, EDIT's or TRANSFER's checks, the test requirement names the item it holds to (in force in `specs/mia/test-requirements.md`) instead of repeating it.

<!-- Requirements on the checks, apart from the product requirements: under which conditions a measurement counts. Setup kind: the verdict depends on the setup; written out and reviewed in detail. Unit kind: exact expected values; grouped and signed off as a group. -->

## Groups
| Order | Group | What it covers | Test requirements |
|---|---|---|---|
| 1 | EX | Exact values: the words, requests, places and answers the checks expect, signed off as a group | TR-EDITPLUS-001 |
| 2 | DA | Data: the graphs on the mock, the answers the mock cannot give, the golden store of the backend checks, the live store and its copy | TR-EDITPLUS-002, TR-EDITPLUS-003, TR-EDITPLUS-004, TR-EDITPLUS-005 |
| 3 | EP | Entry points: the page on the IF-104 v3 mock, the real page in Firefox, the two smoke checks, REPLAY's replay part | TR-EDITPLUS-006, TR-EDITPLUS-007, TR-EDITPLUS-008, TR-EDITPLUS-009, TR-EDITPLUS-010 |
| 4 | CR | Ability to fail (the `.mjs` runs wait for REPLAY's runner, D-808), protected material and the changed checks, independence from CONTEXT | TR-EDITPLUS-011, TR-EDITPLUS-012, TR-EDITPLUS-013 |

### TR-EDITPLUS-001 – Exact values
- Applies to: TC-GA-140, TC-GA-141, TC-GA-142, TC-GA-143, TC-GA-144, TC-GA-145, TC-GA-146, TC-GA-147, TC-GA-148, TC-GA-149, TC-GA-150, TC-GA-151, TC-GA-152, TC-GA-153, TC-GA-154, TC-GA-155, TC-GA-156, TC-GA-157, TC-GA-158, TC-GA-159, TC-GA-160, TC-GA-161, TC-GA-162, TC-GA-163, TC-GA-164, TC-GA-165, TC-GA-166, TC-GA-167, TC-IF-104-33, TC-IF-104-34, TC-API-096, TC-API-097, TC-API-098, TC-API-099, TC-API-100, TC-API-101, TC-API-102, TC-API-103, TC-API-066 (changed), TC-GA-057 (changed), TC-GA-072 (changed), TC-GA-075 (changed), SMOKE-EDITPLUS-002
- Requirement: REQ-GA-142
- Group: EX
- Kind: unit
- Text: The expected values of these checks shall be exact: the words the requirements quote, compared as whole texts (`Arrangement saved: 3 places.`; `Copied "step.write" into plan.b as "step.write": plan.b is now version 3.`; `Changing is not possible now: the live store does not answer. What you see is MIA's copy.`; `Tried again at 12:00:05: the live store still does not answer.`; `Kept in the live store as version 5; MIA's copy gets it at the next sync.`; the button names `Save arrangement` and `Try again`; the edit-state words `editing`, `editable`, `read-only`); for the lines a requirement gives only by its parts (a refusal of REQ-GA-151, a failure of REQ-GA-045) the named parts, each a whole word or quoted value of the line: the name, both kinds, the reason, `The graph could not be loaded` or `The arrangement could not be saved`, `not_found`, `500`, `MIA does not answer`; requests as method, path and JSON body compared with sorted keys; places as whole numbers, a place the page reads from the drawing within ±1 px (route 11 rounds to whole numbers, REQ-API-044); answers as status and JSON body; stores compared entry by entry as TR-TRANSFER-001 does; offered controls by their presence and `disabled` or `aria-disabled` attribute; colours as TR-VIEW-013; no "contains" except for the reason of a failure (REQ-GA-045, 155), which has to be named.
- Rationale: every outcome is a list, a word, a number or an equality; a line the requirement gives only by its parts is held by those parts, so the check fails when a part is missing but not on punctuation (as TR-REPLAY-001).
- Credibility aspect: reference accuracy
- Verified by: known answer (the request bodies and texts of the checks against the acceptance criteria of `requirements.md`)
- Sign-off: skimmed as a group
- Status: Approved

### TR-EDITPLUS-002 – The graphs on the mock
- Applies to: TC-GA-140, TC-GA-141, TC-GA-142, TC-GA-143, TC-GA-144, TC-GA-146, TC-GA-147, TC-GA-148, TC-GA-149, TC-GA-150, TC-GA-151, TC-GA-153, TC-GA-154, TC-GA-155, TC-GA-156, TC-GA-157, TC-GA-158, TC-GA-159, TC-GA-160, TC-GA-161, TC-GA-162, TC-GA-164, TC-GA-075 (changed)
- Requirement: REQ-GA-147
- Group: DA
- Kind: setup
- Text: The page checks shall seed the IF-104 v3 JS mock with VIEW's fixture graphs (`cp2.multi` versions 1 to 4, `sample.code`, `sample.broken`, TR-VIEW-002) and EDIT's golden additions `EDIT_VERSIONS` of `tests/helpers/graph_edit_page.mjs` (`ctx.one`, `plan.b` with the one step `var.b`, `odd.plan`), unchanged, and add only: `demo.one` (`DEMO_GRAPH` of `tests/helpers/edit_demo_kind.mjs`) with the kind `demo` put into the mock's registry (`rules: []`, `runs: false`) and **no** profile, so route 12 answers it `editable: false` with the reason "The editor has no description of this kind of graph."; for TC-GA-162 a loop-controlling step marked untrusted handed directly to the hexagon renderer; for TC-GA-164 the step `step.plain` `{"type": "transform", "toolbox_id": "tool.none"}` (no trust field, no toolbox entry) added to a copy of `sample.code` seeded as `sample.plain`, whose route 4 answer gives `step.plain` the `steps` entry `{"kind": "transform"}` without trust fields (through the helper of TR-EDITPLUS-003, D-904). The account `owner` of the requirements is the mock's first account, `guest` its second.
- Rationale: the owner knows these graphs from VIEW and EDIT; `demo.one` without a profile is the graph of a kind the editor cannot change that stays so after CONTEXT's A-230 (D-785), where `ctx.one` would not.
- Credibility aspect: validity domain
- Verified by: inspection (the checks' setup against this text)
- Status: Approved
- History: was Approved (2026-11-29, D-812/D-902); 2026-11-29 changed by D-904 (Plan step 4 evidence: TC-GA-164 could not fail on the mock's answer), staged in A-270; approved by the owner on 2026-11-29 (D-904, D-905; A-270 note signed).

### TR-EDITPLUS-003 – The answers the mock cannot give
- Applies to: TC-GA-142, TC-GA-145, TC-GA-150, TC-GA-151, TC-GA-153, TC-GA-154, TC-GA-155, TC-GA-156, TC-GA-157, TC-GA-158, TC-GA-160, TC-GA-161, TC-GA-075 (changed)
- Requirement: REQ-GA-153
- Group: DA
- Kind: setup
- Text: The answers the protected v3 mock never gives (route 2 with `shown: "copy"` and `live_reachable: false`; a write answered 503 `store_unreachable` while reads work; an answer with `copy: "behind"`; route 11 or 14 answered with the values the criteria name; 404, 500 and no answer on one route; route 4 held back 200 ms; route 4 of `sample.plain` with `steps["step.plain"] = {"kind": "transform"}`, the mock's answer otherwise unchanged, D-904) shall come from one test helper of EDITPLUS's own (written in step 4 beside the mocks, not inside them) that wraps the mock's `fetch` and changes only the named route's answer, once or until told otherwise; time shall come from a fake clock the helper installs (`Date` and timers), never from waiting; each check shall assert that its changed answer was given at least once (a call counter of the helper) before its verdict counts.
- Rationale: the v3 mock fixes `shown: live` and `live_reachable = reachable` (IF-104 v2 "Live and copy" before TRANSFER) and answers every route the same way at once; keeping the changes outside the protected mocks needs no amendment of them, and a wrapper that never fires makes a check pass for the wrong reason (TR-VIEW-006, TR-REPLAY-008).
- Credibility aspect: stand-in fidelity
- Verified by: the call counter assertion in each check
- Status: Approved
- History: was Approved (2026-11-29, D-812/D-902); 2026-11-29 changed by D-904 (Plan step 4 evidence: TC-GA-164 could not fail on the mock's answer), staged in A-270; approved by the owner on 2026-11-29 (D-904, D-905; A-270 note signed).

### TR-EDITPLUS-004 – The golden store of the contract and backend checks
- Applies to: TC-IF-104-33, TC-IF-104-34, TC-API-096, TC-API-097, TC-API-098, TC-API-099, TC-API-100, TC-GA-166
- Requirement: REQ-API-101
- Group: DA
- Kind: setup
- Text: The contract cases shall use the golden store of IF-104 v3 as the v3 contract suites' fixture builds it (TR-EDIT-002), with `plan.b` as A-270 changes it (one data step `var.b`, as `EDIT_VERSIONS` of the page helper, D-803), on both v3 mocks and on the real backend with a files store and a throw-away PostgreSQL 16 database (TR-EDIT-003); the backend checks add, written by the check: `demo.one` and `demo.two` (kind `demo`, each two notes `n1`, `n2` as `DEMO_GRAPH`) with the registry that adds the kind `demo` without a profile as TC-API-073 does; `odd.plan2` (kind `plan`) written around the Storage layer as `odd.plan` is (`put_unknown` at `5106fd08`); `bad.step`, a workflow graph `var.in` → `step.bad` with `step.bad` `{"type": "transform", "toolbox_id": 5}` written around the Storage layer the same way; TC-API-100's setup shall first show that route 9 refuses `plan.b` with `step.bad` added (422 `refused` with `rule: schema_break`, the record check, D-905) and fail, not skip, if it does not.
- Rationale: the golden examples are fixed on this store; two graphs of one kind are needed to reach `not_editable` and `unknown_kind` on route 14, because two kinds are refused first (REQ-API-098; interpretation decided D-807); a step the rules refuse can only exist in a stored graph written around the Storage layer, as a graph of an older program would be.
- Credibility aspect: validity domain
- Verified by: inspection (the setup against this text; the PostgreSQL variant shown as run or skipped with its reason)
- Status: Approved
- History: was Approved (2026-11-29, D-812/D-902); 2026-11-29 changed by D-905 (Plan step 4 evidence: route 9 answers the record check's 422 refused, not rules_broken), staged in A-270; approved by the owner on 2026-11-29 (D-904, D-905; A-270 note signed).

### TR-EDITPLUS-005 – The live store and its copy
- Applies to: TC-API-101, TC-API-102, TC-API-103, TC-API-066 (changed), TC-GA-167
- Requirement: REQ-API-102
- Group: DA
- Kind: setup
- Text: These checks shall start the real backend as TRANSFER's backend checks do (TR-TRANSFER-009: started and stopped for real, `copy` set, no AutoSync unless named) on AC-006 of `transfer_stores` (live store `cp2.multi` at version 6, copy at 4) in new temporary folders, the PostgreSQL live store a throw-away postgres:16 database started by the test (TR-TRANSFER-007, never pulled); "unreachable" shall be a database address on a port where nothing listens (as TC-API-067) or a files live store whose folder is renamed away; TC-API-066's stand-in for the move shall replace only `move_graph` of the backend's write path, record each call's graph ID and do nothing else; TC-API-102's held lock shall be the copy's operating-system lock held by a second process (TR-TRANSFER-006), released by ending that process.
- Rationale: the write path crosses the backend, the Storage layer and TRANSFER's move; only real processes and real stores show that the move runs before the answer and that a held lock makes the write stand without a move.
- Credibility aspect: stand-in fidelity
- Verified by: inspection (the setup against this text; TRANSFER's code unchanged against `goal/v4`)
- Status: Approved

### TR-EDITPLUS-006 – The page on the IF-104 v3 mock
- Applies to: TC-GA-140, TC-GA-141, TC-GA-142, TC-GA-143, TC-GA-144, TC-GA-145, TC-GA-146, TC-GA-147, TC-GA-148, TC-GA-149, TC-GA-150, TC-GA-151, TC-GA-153, TC-GA-154, TC-GA-155, TC-GA-156, TC-GA-157, TC-GA-158, TC-GA-159, TC-GA-160, TC-GA-161, TC-GA-162, TC-GA-164, TC-GA-057 (changed), TC-GA-075 (changed)
- Requirement: REQ-GA-141
- Group: EP
- Kind: setup
- Text: These checks shall run as TR-EDIT-004 says (the real page modules of `graph_app/` under `node --test` on the fake DOM against the protected JS mock of IF-104 v3, only through its routes and the helper of TR-EDITPLUS-003, counting only while the v3 JS contract suite passes on that mock), with VIEW's and EDIT's page helpers unchanged; a drag shall be made through the recording drawing's events as TC-GA-058's node part does, and a place read from what the page hands to the drawing; the read-only notice of REQ-GA-154 shall carry its own marker, so VIEW's TC-GA-020 (one `[data-notice=store_unreachable]`) runs unchanged; assertions are on text, attributes, elements, requests and what the page hands to the drawing library, never on pixels, colours or focus (TR-VIEW-005), except TC-GA-162, which reads the colour the drawing options name.
- Rationale: the mock is only as good as its contract suite; EDITPLUS's controls live in the same page as EDIT's editor, so the same harness applies.
- Credibility aspect: stand-in fidelity
- Verified by: the IF-104 v3 contract suite in the same run
- Status: Approved

### TR-EDITPLUS-007 – The real page in Firefox
- Applies to: TC-GA-152, TC-GA-163, TC-GA-165, TC-GA-166, TC-GA-167, TC-GA-072 (changed), SMOKE-EDITPLUS-002
- Requirement: REQ-GA-152
- Group: EP
- Kind: setup
- Text: These checks shall run as TR-EDIT-005 says (the product's page in headless Firefox through Playwright at the version of `requirements-browser.txt`, viewport 1500 × 900 px, device scale 1, locale `en-US`, a new context per check, one origin with the real v3 backend on a throw-away files store, the owner made first and logged in through `/api/login`; places as TR-VIEW-010, requests as TR-VIEW-011, colours as TR-VIEW-013; waiting on page state, never on a fixed sleep); TC-GA-152 counts elements and listens for dialogs as TR-EDIT-008 does with VIEW's hostile name; TC-GA-166 shall reach `same_graph`, `kinds_differ` and `not_editable` (D-809) by rewriting only the target (and for `not_editable` the source path) of the page's own copy request with Playwright's request routing, because the copy form never offers those targets (REQ-GA-147), and shall assert that each rewrite fired; a check that cannot start Firefox is skipped with its reason and does not count as passed.
- Rationale: EDITPLUS's controls sit in EDIT's editor page, whose layout B the owner judged at 1500 px (D-666; the viewport decided D-805); the rewrite brings the real backend's refusal to the real page without a second route into the page.
- Credibility aspect: measurement conditions
- Verified by: inspection (the check opens `/` of the backend under test; browser name and version printed once per run)
- Status: Approved

### TR-EDITPLUS-008 – The smoke check on a throw-away database
- Applies to: SMOKE-EDITPLUS-001
- Requirement: REQ-API-102
- Group: EP
- Kind: setup
- Text: SMOKE-EDITPLUS-001 shall run as SMOKE-TRANSFER-001 does (TR-TRANSFER-007: on the owner's host, the installed release image, the owner's PostgreSQL server only after his yes, a new database `mia_smoke` and new folders only, any other database name refused, both dropped by name afterwards; `bash tools/smoke_in_stack.sh` where the stack network is needed): `mia_smoke` filled from the sample store as the live store, a new folder synced from it as the copy, a backend of the image with `copy` set and no AutoSync; each of the four writes five times, the time from request to answer measured, median and spread written to the deployment record; then the database address changed to a port where nothing listens and each write sent once more.
- Rationale: FR-95's path "live store, then the copy" is reached only here before the owner's gate that moves the live store to the database (D-460 (1), D-781); the times are a number for ASM-EDITPLUS-1, not a bound (D-792).
- Credibility aspect: measurement conditions
- Verified by: inspection (the script's database name check; its run recorded in the deployment record)
- Status: Approved

### TR-EDITPLUS-009 – The smoke check on the living MVP
- Applies to: SMOKE-EDITPLUS-002
- Requirement: REQ-OPR-013
- Group: EP
- Kind: setup
- Text: SMOKE-EDITPLUS-002 shall run on the living MVP (`mia-live`, D-750 to D-755) right after a refresh by `deploy/deploy-current.sh`, in Firefox as the owner with a session given as its `mia_session` cookie (as D-674); it shall take the checksum of the release's data folder exactly as `deploy-current.sh` computes it (D-754) before and after, make one Keep of `cp2.multi` (one changed value) and one "Save arrangement" through the page and nothing else, and read the new version from the living MVP's volume; without the cookie it reports that it cannot run.
- Rationale: the living MVP's editor writes; the check shows those writes stay in its own volume and never reach the owner's data (D-781, HR-017's last case).
- Credibility aspect: measurement conditions
- Verified by: inspection (the script makes exactly the two writes named; its run recorded in the current-state record)
- Status: Approved

### TR-EDITPLUS-010 – REPLAY's replay part
- Applies to: TC-GA-145
- Requirement: REQ-GA-145
- Group: EP
- Kind: setup
- Text: TC-GA-145 shall run only on a branch that holds G-V4.REPLAY's replay part (its `replay.js` and controls), on sequence A of TR-REPLAY-002; until then it shall be skipped with the message "needs G-V4.REPLAY's replay part (D-693)", and a skip shall not count as passed at Verify; the check is written by whichever of EDITPLUS and REPLAY merges second into `goal/v4`, outside the implementing session.
- Rationale: REPLAY is not merged into `goal/v4` yet (D-693, D-696); a hidden skip would read as success.
- Credibility aspect: validity domain
- Verified by: inspection of the test report (run or skipped with the message)
- Status: Approved

### TR-EDITPLUS-011 – Each check can fail
- Applies to: TC-GA-141, TC-GA-143, TC-GA-144, TC-GA-147, TC-GA-152, TC-GA-153, TC-GA-155, TC-GA-156, TC-GA-159, TC-GA-160, TC-GA-161, TC-GA-162, TC-GA-164, TC-IF-104-34, TC-API-098, TC-API-101, TC-API-102, TC-API-103
- Requirement: REQ-API-102
- Group: CR
- Kind: setup
- Text: Each of these checks shall be run once against a build with one defect planted (`tools/plant_defects.py` with a defects file written by the task that builds the behaviour, once its code exists; the `.mjs` checks through the Node runner that REPLAY's T-01 adds to that tool; a task whose defects run against `.mjs` checks (TC-GA-141, 143, 144, 147, 153, 155, 156, 159, 160, 161, 162, 164) shall not be closed before REPLAY's merge into `goal/v4` has brought that runner and its baseline into this branch, and EDITPLUS adds no runner of its own (D-808); the Python checks run with the tool as it is) and shall fail: only the dragged steps sent (TC-GA-141); the arrangement sent before route 9 answers, or after a refused Keep (TC-GA-143); the button on an earlier version (TC-GA-144); targets not filtered by editability (TC-GA-147); a step ID set as HTML (TC-GA-152); the controls offered from `reachable` instead of `live_reachable` (TC-GA-153); the working copy cleared on 503 (TC-GA-155); route 2 asked by a timer (TC-GA-156); a write on Discard (TC-GA-159); a failure leaving the band empty (TC-GA-160); the last answer drawn instead of the last choice (TC-GA-161); the untrusted border dashed (TC-GA-162); the trust fields hidden without trust data (TC-GA-164); the name checked before the kinds (TC-IF-104-34, TC-API-098); the move skipped (TC-API-101); `copy: "moved"` without a move (TC-API-102); a write to the copy while the live store is away (TC-API-103).
- Rationale: a check that stays green without the behaviour it guards proves nothing; these are the defects that lose an arrangement or a change, or show something the owner would misread. One runner for the `.mjs` checks, REPLAY's, keeps the planted-defect runs comparable across goals (the owner's choice, D-808).
- Credibility aspect: power and false-alarm rate
- Verified by: the `plant_defects.py` run, every defect `CAUGHT`, recorded in the implementation log of the task that builds the behaviour
- Status: Approved

### TR-EDITPLUS-012 – Protected material and the changed checks
- Applies to: TC-GA-017, TC-GA-021, TC-GA-024, TC-GA-029, TC-GA-039, TC-GA-057 (changed), TC-GA-072 (changed), TC-GA-075 (changed), TC-API-066 (changed), TC-IF-104-33, TC-IF-104-34, TC-GA-140, TC-GA-141, TC-GA-142, TC-GA-143, TC-GA-144, TC-GA-145, TC-GA-146, TC-GA-147, TC-GA-148, TC-GA-149, TC-GA-150, TC-GA-151, TC-GA-152, TC-GA-153, TC-GA-154, TC-GA-155, TC-GA-156, TC-GA-157, TC-GA-158, TC-GA-159, TC-GA-160, TC-GA-161, TC-GA-162, TC-GA-163, TC-GA-164, TC-GA-165, TC-GA-166, TC-GA-167, TC-API-096, TC-API-097, TC-API-098, TC-API-099, TC-API-100, TC-API-101, TC-API-102, TC-API-103, SMOKE-EDITPLUS-001, SMOKE-EDITPLUS-002
- Requirement: REQ-API-101
- Group: CR
- Kind: setup
- Text: The protected checks, mocks and contract suites of IF-104 (v1, v2, v3), VIEW, EDIT and TRANSFER shall stay byte-identical to `goal/v4` except, by amendment A-270 written outside the implementing session: in `tests/acceptance/graph_edit_page.test.mjs` TC-GA-057 and TC-GA-075 as the test spec states; in `tests/acceptance/test_graph_edit_browser.py` the one assertion of TC-GA-072 on Keep's requests; in `tests/acceptance/test_transfer_backend.py` TC-API-066; the v3 suites `tests/acceptance/contract/test_if_104_v3_graph_api.py` and `.test.mjs` (TC-IF-104-33 and 34 added, the fixture `plan.b` with one step `var.b`); the v3 mocks `tests/helpers/mocks/if_104_v3_graph_api.py` and `.mjs` (only the order of route 14's refusals, D-804); EDITPLUS's own checks shall count only when byte-identical to its red commit (`plan-baseline-editplus`); VIEW's TC-GA-017, 021, 024, 029 and TC-GA-039 (as A-211 left it) shall pass unchanged with EDITPLUS's page.
- Rationale: REQ-GA-043, REQ-GA-017 and REQ-API-066 change behaviour other goals' checks hold; nothing else of them may change, and the implementing session must not adjust a check to its code.
- Credibility aspect: reviewer independence
- Verified by: the diff of the protected folders against `goal/v4` and `plan-baseline-editplus` at Verify
- Status: Approved

### TR-EDITPLUS-013 – Independent of CONTEXT's merge
- Applies to: TC-GA-140, TC-GA-147, TC-GA-151, TC-GA-166, TC-IF-104-34, TC-API-098, TC-API-099, TC-API-100, TC-GA-075 (changed)
- Requirement: REQ-GA-147
- Group: CR
- Kind: setup
- Text: No check shall rely on `ctx.one` or the kind `context` being not editable: a kind the editor cannot change is `demo` without a profile (TR-EDITPLUS-002, 004); `ctx.one` appears only as a graph of a kind other than `workflow` (`kinds_differ`, and not listed as a target of a workflow step); no check uses route 8's record check (CONTEXT's, D-656); each check shall pass with the same expected values before and after CONTEXT's A-230 is in the branch.
- Rationale: CONTEXT's A-230 makes context graphs editable (D-655, D-785); either goal may merge first.
- Credibility aspect: validity domain
- Verified by: inspection; after the second of the two merges, a run of these checks on `goal/v4`
- Status: Approved
