# Test requirements: G-V4.EDIT

**Test spec:** `test-spec.md`   **Status:** Approved (2026-11-28, written by the agent, for the owner's review by group)

At the merge TR-EDIT-001 to 010 go unchanged into the protected `specs/mia/test-requirements.md` (new section at the end, groups as rows of its `## Groups` table), through an owner's script as for VIEW, RULES and CONTEXT.

<!-- Requirements on the checks, apart from the product requirements: under which conditions a measurement counts. Setup kind: the verdict depends on the setup; written out and reviewed in detail. Unit kind: exact expected values; grouped and signed off as a group. -->

## Groups
| Order | Group | What it covers | Test requirements |
|---|---|---|---|
| 1 | EX | Exact values: status codes, versions, entries, offered choices, the workflow profile, signed off as a group | TR-EDIT-001 |
| 2 | DA | Data: the golden store, VIEW's fixture graphs, the made-up kind | TR-EDIT-002, TR-EDIT-009 |
| 3 | EP | Entry points and stand-ins: the throw-away stores, the page on the IF-104 v3 mock, the real page in Firefox, the target read only | TR-EDIT-003, TR-EDIT-004, TR-EDIT-005, TR-EDIT-010 |
| 4 | CR | Ability to fail, protected material, the injected text | TR-EDIT-006, TR-EDIT-007, TR-EDIT-008 |

### TR-EDIT-001 – Exact values
- Applies to: TC-IF-104-28 to TC-IF-104-32, TC-API-071 to TC-API-080, TC-WFM-192, TC-GA-052, TC-GA-053, TC-GA-055 to TC-GA-057, TC-GA-059, TC-GA-061 to TC-GA-065, TC-GA-074, TC-GA-075, SMOKE-EDIT-001
- Requirement: REQ-API-070
- Group: EX
- Kind: unit
- Text: The expected values of these checks shall be written as exact values: status code and error code with its named fields, version numbers, entry lists with `n`, `op`, `target`, `before`, `after`, `reason`, the IDs offered in a choice in order, enabled or disabled controls, and the texts the page shows, with no tolerance and no check by "contains" except for the free sentence of a message. The workflow profile of golden 9 is: `data` ("data step", start `{"type": "data"}`, fields `value` json, `parameters` json object); `transform` ("processing step", start `{"type": "transform", "toolbox_id": ""}`, field `toolbox_id` choice from `toolbox` with `filter: {"controller": false}`, required, `keep_unknown`, message "A processing step needs a tool."); `master` ("loop-controlling step", start `{"type": "master", "toolbox_id": "", "stop": {"max_repetitions": 1}}`, fields `toolbox_id` as for `transform` with `filter: {"controller": true}` and message "A loop-controlling step needs a tool.", `stop.max_repetitions` number above 0 whole, `stop.max_seconds` number above 0, `task` json object; `need_one_of` the two stop limits with "A loop-controlling step needs a limit: repetitions or seconds."); each `closed: true`; connection fields `role` choice `""`, `settings`, `order`, `code` and `as` text. Labels as in round 05's `graph_profiles_proto.py` at `prototype/g-v4` commit `4e9b9777`.
- Rationale: every outcome is a code, a number, an order or an equality; the profile is the one the owner validated in CP21 and CP25 (finding 1: round 02's forms unchanged), with the `master` tool message corrected (the prototype said "processing step").
- Credibility aspect: reference accuracy
- Verified by: known answer
- Sign-off: skimmed as a group
- Status: Approved
- History: was Approved; 2026-11-29 TC-GA-074 and TC-GA-075 added to Applies to by amendment A-213 (D-681, D-682), back to Draft for the owner to approve again; approved again by the owner in 6cab4776 (A-213).

### TR-EDIT-002 – The golden store and VIEW's fixture graphs
- Applies to: TC-IF-104-28 to TC-IF-104-32, TC-API-071 to TC-API-080, TC-WFM-192, TC-GA-052 to TC-GA-063, TC-GA-065 to TC-GA-073
- Requirement: REQ-WFM-172
- Group: DA
- Kind: setup
- Text: The contract cases shall use the golden store of IF-104 v3 on v2's store as the v2 contract suite builds it (its `cp2.multi` with versions 1 to 4, `sample.code`, `sample.broken`), the other backend checks and the page and browser checks VIEW's fixture folder `tests/fixtures/graph_view/` (TR-VIEW-002); both plus `ctx.one` (a context graph with two versions; its two categories and one relation only after G-V4.CONTEXT's merge, the store cannot keep them before, D-671), `plan.b` (a second workflow graph) and `odd.plan` (kind `plan`, two versions), the last written around the Storage layer as `put_unknown` of `proto_checks/cp22_check_fixtures.py` at `prototype/g-v4` commit `5106fd08` does it, copied into a test helper with that commit named; TC-API-080 takes one graph per workflow rule from `tests/helpers/rules_graphs.py` unchanged. The page checks use the same graphs through the JS mock.
- Rationale: the golden examples and the owner's CP22 run used exactly these graphs; `odd.plan` can only exist written around the Storage layer (cp19's finding), as a newer program would leave it.
- Credibility aspect: validity domain
- Verified by: inspection (the helper's text equals the fixture at that commit; the fixture folder unchanged against `goal/v4`)
- Status: Approved

### TR-EDIT-003 – The throw-away stores
- Applies to: TC-IF-104-28 to TC-IF-104-32, TC-API-071 to TC-API-080, TC-WFM-192, TC-GA-054, TC-GA-058, TC-GA-060, TC-GA-066 to TC-GA-073, TC-GA-039 (changed)
- Requirement: REQ-WFM-172
- Group: EP
- Kind: setup
- Text: These checks shall run on a files store in a new temporary folder and an accounts store made by the check (the owner made first, a second account second, as TR-VIEW-003), through the real Storage layer, Workflow management and v3 backend; TC-WFM-192 and golden 14 also on a throw-away PostgreSQL 16 database started by the test (image `postgres:16` local, never pulled, as TR-VIEW-001); a variant that cannot run is reported as skipped with its reason, never as passed.
- Rationale: an unknown kind's read path differs per backend only in how members are fetched; the rest is plain data that IF-102's contract suite keeps equal on both backends. A shared store would let one check see another's versions.
- Credibility aspect: stand-in fidelity
- Verified by: inspection (no check opens a path outside its temporary folder; the PostgreSQL variant shows in the run as run or skipped with reason)
- Status: Approved

### TR-EDIT-004 – The page on the IF-104 v3 mock
- Applies to: TC-GA-052, TC-GA-053, TC-GA-055 to TC-GA-057, TC-GA-059, TC-GA-061 to TC-GA-065, TC-GA-074, TC-GA-075
- Requirement: REQ-GA-061
- Group: EP
- Kind: setup
- Text: These checks shall run the real page modules of `graph_app/` under `node --test` on the fake DOM (`tests/js/fake-dom.mjs`) against the protected JS mock of IF-104 v3, only through its routes, and shall count only while the v3 JS contract suite passes on that mock; the mock's `check` and the refusals of save and restore implement the rules `step_identity`, `connection_endpoints` and `cycle` (as the v2 mock), the page checks use no other rule, and the contract suite shows the mock's report equal to the real one for its golden graphs (D-669); assertions are on text, attributes, elements and what the page hands to the drawing library, never on pixels, colours or focus (as TR-VIEW-004, 005).
- Rationale: the mock is only as good as its contract suite (decomposition rule); a JS mock cannot run the Python rule set, so the page checks stay inside the three rules the contract suite compares (D-669).
- Credibility aspect: stand-in fidelity
- Verified by: the IF-104 v3 contract suite on both sides
- Status: Approved
- History: was Approved; 2026-11-29 TC-GA-074 and TC-GA-075 added to Applies to by amendment A-213 (D-681, D-682), back to Draft for the owner to approve again; approved again by the owner in 6cab4776 (A-213).

### TR-EDIT-005 – The real page in Firefox
- Applies to: TC-GA-054, TC-GA-058, TC-GA-060, TC-GA-066 to TC-GA-073, TC-GA-039 (changed)
- Requirement: REQ-GA-088
- Group: EP
- Kind: setup
- Text: These checks shall run the product's page (`graph_app/`, never a prototype page) in headless Firefox through Playwright 1.64.1, at a viewport of 1500 × 900 px with device scale 1 and locale en-US, against the real v3 backend on the store of TR-EDIT-003, logged in through `/api/login`; they wait on page state (an element, a request, the library's stabilised event), never on a fixed sleep except the 2 s hold of TC-GA-058; places are read as TR-VIEW-010 says, colours as TR-VIEW-013, requests as TR-VIEW-011, keyboard steps as TR-VIEW-012; a check that cannot start Firefox is skipped with a message and does not count as passed.
- Rationale: VIEW's browser checks work so; 1500 px is the width at which the owner judged layout B (CP24, finding 16); a fixed sleep makes a check slow and still flaky.
- Credibility aspect: measurement conditions
- Verified by: inspection (the check opens `/` of the backend under test and reads the page's own title; no `wait_for_timeout` other than the one named)
- Status: Approved

### TR-EDIT-006 – Each guard and block can fail
- Applies to: TC-API-075, TC-API-078, TC-API-080, TC-GA-055, TC-GA-057, TC-GA-059, TC-GA-060, TC-GA-064, TC-GA-070, TC-GA-072
- Requirement: REQ-API-074
- Group: CR
- Kind: setup
- Text: Each of these checks shall be run once against a build with its guard taken out, and shall fail: the kind guard of save and restore removed (TC-API-075); header entries not compared (TC-API-078); route 9 checking the rules of a kind other than the stored one (TC-API-080); Keep never disabled (TC-GA-055); a save sent on every change (TC-GA-057, TC-GA-072); the working copy cleared on a refusal (TC-GA-059); Discard and leaving without confirmation (TC-GA-060); one workflow word in the panel's code path (TC-GA-064); Edit shown to every account (TC-GA-070).
- Rationale: a guard check that stays green without its guard proves nothing; these are the behaviours the owner would not see until data is lost.
- Credibility aspect: power and false-alarm rate
- Verified by: the runs, recorded in the implementation log of the task that builds each guard
- Status: Approved

### TR-EDIT-007 – Protected material
- Applies to: TC-GA-039 (changed), TC-GA-058, TC-GA-067 (changed), TC-GA-069 (changed), TC-IF-104-28 to TC-IF-104-31, TC-IF-104-32 (changed), TC-GA-074, TC-GA-075
- Requirement: REQ-GA-064
- Group: CR
- Kind: setup
- Text: The protected checks of IF-104 v1 and v2 and of VIEW shall stay byte-identical to `goal/v4` except TC-GA-039 in `tests/acceptance/test_graph_view_browser.py`, which changes only by amendment A-211 (D-670; TC-GA-026 stays, REQ-GA-064 is met inside `drawing.js`), written outside the implementing session; the v3 suite files count only when byte-identical to those of EDIT's red commit (`plan-baseline-edit`), except `tests/acceptance/test_graph_edit_browser.py`, whose TC-GA-067 (Tab part) and TC-GA-069 change only by amendment A-212 (D-679: a Tab that leaves the focus on the same element, not cancelled by the page, counts as reaching the address bar and puts the focus on the body; this is the checks' only step that is not a key press, TR-VIEW-012), written outside the implementing session; and except, by amendment A-213 (D-681, D-682), written outside the implementing session: `tests/acceptance/graph_edit_page.test.mjs` (TC-GA-074 and TC-GA-075 added, nothing else of the file changed), the v3 suites `tests/acceptance/contract/test_if_104_v3_graph_api.py` and `test_if_104_v3_graph_api.test.mjs` (only TC-IF-104-32 extended by the cases of IF-104 v3's interpretation of `change_header` and of the first header field named) and the v3 mocks `tests/helpers/mocks/if_104_v3_graph_api.py` and `if_104_v3_graph_api.mjs` (only the play-back of an editor's `change_header` entry).
- Rationale: REQ-GA-043 and REQ-GA-064 change VIEW's behaviour; nothing else of v1, v2 or VIEW may change, and the implementing session must not adjust a check to its code.
- Credibility aspect: reviewer independence
- Verified by: the diff of the protected folders against `goal/v4` and `plan-baseline-edit` at Verify
- Status: Approved
- History: was Approved; 2026-11-29 TC-GA-067 and 069 added to the exceptions by amendment A-212 (D-679, T-06's stop condition), back to Draft for the owner to approve again; 2026-11-29 TC-GA-074, TC-GA-075 and TC-IF-104-32 with the two v3 suite files and the two v3 mocks added to the exceptions by amendment A-213 (D-681, D-682), back to Draft for the owner to approve again; approved again by the owner in 6cab4776 (A-213); earlier re-approved in 8f5c9bcd (A-212).

### TR-EDIT-008 – The injected text
- Applies to: TC-GA-071
- Requirement: REQ-GA-087
- Group: CR
- Kind: setup
- Text: The payloads shall be VIEW's hostile step name `<img src=x onerror=alert(1)> step "quoted" & more`, `<script>alert(1)</script>`, `"><b>x</b>`, `&lt;i&gt;` and a text of 300 characters with a new line; the check counts `img`, `script` and `b` elements in the page before and after each step and listens for any dialog.
- Rationale: as TR-CONTEXT-009: element injection, script, attribute break-out, entity decoding and long text; counting elements and dialogs catches injection in whichever part of the editor it happens.
- Credibility aspect: validity domain
- Verified by: inspection (the check fails on a page that sets `innerHTML` from one field, tried once at Implement)
- Status: Approved

### TR-EDIT-009 – The made-up kind
- Applies to: TC-GA-064, TC-API-073
- Requirement: REQ-GA-077
- Group: DA
- Kind: setup
- Text: The kind `demo` shall be the profile `DEMO` of `proto_checks/cp21.test.mjs` at `prototype/g-v4` commit `808e486c` (type `note` with a required text `title` and its message, `weight.count` number above 0 whole, `colour` choice; connection field `relation` choice `""`, `cites`, `contradicts`), copied into a test helper with that commit named; the words that must not appear in its panel are `processing`, `loop-controlling`, `data step`, `tool`, `toolbox`, `transform`, `master`.
- Rationale: round 05 finding 2 showed the editor's generality with exactly this kind; a list of forbidden words makes "names no kind" checkable.
- Credibility aspect: validity domain
- Verified by: inspection (the helper's text equals the fixture at that commit)
- Status: Approved

### TR-EDIT-010 – The smoke check reads only
- Applies to: SMOKE-EDIT-001
- Requirement: REQ-API-069
- Group: EP
- Kind: setup
- Text: SMOKE-EDIT-001 shall run on the target host after the release is started, with two sessions the operator made by logging in through the browser (the owner and the second account, given as their `mia_session` cookies in `MIA_SMOKE_OWNER_COOKIE` and `MIA_SMOKE_GUEST_COOKIE`), sending only GET requests; it logs in nowhere, writes nothing and changes no version; without the two cookies it reports that it cannot run (D-674).
- Rationale: a smoke check must not change what it checks; the live store is the owner's data.
- Credibility aspect: measurement conditions
- Verified by: inspection (the smoke script sends GET only, the page's other requests aborted and listed; its run is recorded in the deployment record)
- Status: Approved
