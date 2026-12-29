# Test requirements: G-V4.CONTEXT

**Test spec:** `test-spec.md`   **Status:** Draft (2026-11-28, written by the agent, for the owner's review by group)

At the merge TR-CONTEXT-001 to 010 go unchanged into the protected `specs/mia/test-requirements.md` (new section at the end, groups as rows of its `## Groups` table), through an owner's script as for RULES and RUN.

<!-- Requirements on the checks, apart from the product requirements: under which conditions a measurement counts. Setup kind: the verdict depends on the setup; written out and reviewed in detail. Unit kind: exact expected values; grouped and signed off as a group. -->

## Groups
| Order | Group | What it covers | Test requirements |
|---|---|---|---|
| 1 | EX | Exact values: rule names, parts, versions, schema answers and what the page shows, signed off as a group | TR-CONTEXT-001 |
| 2 | DA | Data: the two context graphs of round 06 and the generated steps | TR-CONTEXT-002, TR-CONTEXT-003 |
| 3 | EP | Entry points and stand-ins: the throw-away store, the page on the IF-104 v3 mock, the real page in Firefox, the live store read only | TR-CONTEXT-004, TR-CONTEXT-005, TR-CONTEXT-006, TR-CONTEXT-010 |
| 4 | CR | Ability to fail, protected material and the injected text | TR-CONTEXT-007, TR-CONTEXT-008, TR-CONTEXT-009 |

### TR-CONTEXT-001 – Exact values
- Applies to: TC-IF-301-41 to TC-IF-301-46, TC-GTB-055 to TC-GTB-069, TC-WFM-174, TC-WFM-189 to TC-WFM-191, TC-API-069, TC-API-070, TC-GA-042 to TC-GA-049; since A-230 also TC-IF-104-30 (golden 16) and TC-IF-104-35 (golden 17)
- Requirement: REQ-GTB-061
- Group: EX
- Kind: unit
- Text: The expected values of these checks shall be written as exact values: rule names, lists of parts in order, version numbers, header values, schema answers (accepted, or refused with its detail) and the options and messages the page shows, with no tolerance and no check by "contains" except for the free sentence of a message. For TC-GTB-057 the steps per input kind are: text required (`"a"` accepted; `""`, `5`, missing refused), json object (`{}` accepted; `[]` refused), number whole above 0 (`3` accepted; `0`, `2.5`, `"3"` refused), choice with options `a`, `b` (`"a"` accepted; `"c"` refused), choice with `keep_unknown` (`"c"` accepted).
- Rationale: every outcome is a name, an order or an equality; a check that ignored the order of parts would hide a broken "one cause, one item" (D-641 (2)) or a rule in the wrong place (REQ-GTB-035).
- Credibility aspect: reference accuracy
- Verified by: known answer
- Sign-off: skimmed as a group
- Status: Draft (A-230 adds TC-IF-104-30 and TC-IF-104-35 to `Applies to`; the approved text of 2026-11-28 stays in force for the other checks until the owner approves)
- History: G-V4.CONTEXT Plan, 2026-11-28, new (approved); Plan step 4 part 2, 2026-11-29, `Applies to` widened by A-230 (D-655, D-656), Draft for the owner's re-approval

### TR-CONTEXT-002 – The two context graphs of round 06
- Applies to: TC-GTB-055, TC-GTB-056, TC-WFM-189 to TC-WFM-191, TC-API-069, TC-API-070, TC-GA-042 to TC-GA-051
- Requirement: REQ-GA-055
- Group: DA
- Kind: setup
- Text: The graphs `ctx.lookup` and `ctx.other` shall be those of `proto_checks/cp26_check_fixtures.py` at `prototype/g-v4` commit `079eb7e9` (the round the owner validated, D-645), copied into a test helper with that commit named; a change of either is a change of the test helper (protected) and is reviewed.
- Rationale: the owner judged the design on these graphs; checks on other data would not show that the built thing is what was validated.
- Credibility aspect: validity domain
- Verified by: inspection (the helper's text equals the fixture at that commit)
- Status: Approved

### TR-CONTEXT-003 – The generated steps
- Applies to: TC-GTB-062
- Requirement: REQ-GTB-067
- Group: DA
- Kind: setup
- Text: The generated steps shall be 500 per workflow type, made by a generator with the fixed seeds 1 to 500, each step drawn from: every field of the type present, absent, empty (`""`, `{}`), of the wrong JSON kind, or a boundary number (`0`, `1`, `-1`, `0.5`); plus one extra field in one step of ten. The generator is written and its 1,500 steps are counted by answer (accepted, refused per detail) before the schemas are changed, and the counts are recorded in the check.
- Rationale: the 20 samples of CP26 found the disagreement; a wider sample shows there is no other. Fixed seeds make the set the same on every run; the check is exact, not statistical.
- Credibility aspect: repetitions and seeds
- Verified by: inspection (the recorded counts show every detail of `schema_break` that `TYPE_SCHEMAS` can give, at least once)
- Status: Approved

### TR-CONTEXT-004 – The throw-away store
- Applies to: TC-WFM-174, TC-WFM-189 to TC-WFM-191, TC-API-069, TC-API-070, TC-GA-050, TC-GA-051
- Requirement: REQ-WFM-169
- Group: EP
- Kind: setup
- Text: These checks shall run on a files store in a new temporary folder, made by the check and deleted after it, through the real Storage layer and the real Workflow management; never on the live store or a shared one.
- Rationale: the header is plain data in the `graphs` table, which IF-102 keeps the same on both backends (its contract suite); the files store needs no service. A shared store would let one check see another's versions.
- Credibility aspect: stand-in fidelity
- Verified by: inspection (no check opens a path outside its temporary folder)
- Status: Approved

### TR-CONTEXT-005 – The page on the IF-104 v3 mock
- Applies to: TC-GA-042 to TC-GA-049
- Requirement: REQ-GA-046
- Group: EP
- Kind: setup
- Text: These checks shall run the real page modules of the Graph app under `node --test`, against the JavaScript mock of IF-104 v3 that G-V4.EDIT's contract suite checks against the real routes, with the `kinds` answer of TC-API-069.
- Rationale: the mock is only as good as its contract suite (decomposition rule); taking the answer of TC-API-069 keeps the profile the page reads equal to the backend's.
- Credibility aspect: stand-in fidelity
- Verified by: the IF-104 v3 contract suite on both sides
- Status: Approved

### TR-CONTEXT-006 – The real page in Firefox
- Applies to: TC-GA-050, TC-GA-051
- Requirement: REQ-GA-055
- Group: EP
- Kind: setup
- Text: These checks shall run the product's page (`graph_app/`, never the prototype page) in headless Firefox through Playwright 1.64.1, against the real backend on the throw-away store of TR-CONTEXT-004, logged in as the owner; a check that cannot start Firefox is skipped with a message and does not count as passed.
- Rationale: VIEW's browser checks work so (DEP-5, DEP-6); the prototype page differs from the product's (its own stylesheet, 2026-11-28), so only the product page counts.
- Credibility aspect: measurement conditions
- Verified by: inspection (the check opens `/` of the backend under test and reads the page's own title)
- Status: Approved

### TR-CONTEXT-007 – Each rule check can fail
- Applies to: TC-GTB-063 to TC-GTB-068, TC-IF-301-43 to TC-IF-301-45
- Requirement: REQ-GTB-035
- Group: CR
- Kind: setup
- Text: For each of the rules `header`, `category`, `budget`, `source_note` and `relation`, its checks shall be run once with that rule removed from the registry's context entry and once with the "one cause, one item" exception removed; every such run shall fail at least one of its checks.
- Rationale: a rule check that stays green without its rule proves nothing; the exceptions of D-641 (2) are the subtle part.
- Credibility aspect: power and false-alarm rate
- Verified by: the ten runs, recorded in the implementation log of the task that builds the rules
- Status: Approved

### TR-CONTEXT-008 – Protected material
- Applies to: TC-GTB-063, TC-WFM-174, TC-IF-301-41 to TC-IF-301-46; since A-230 also EDIT's checks it changes: TC-IF-104-28, TC-IF-104-30, TC-IF-104-35, TC-API-073, TC-API-075, TC-GA-065, TC-GA-075, SMOKE-EDIT-001 and VIEW's TC-GA-025; since A-227 also the checks that save or read the older context fixtures: TC-WFM-164 to TC-WFM-170, TC-WFM-173, TC-WFM-175, TC-WFM-177, TC-GTB-036, TC-WFM-184, the TRANSFER checks TC-SLY-009 to TC-SLY-040 and TC-API-060 to TC-API-067 (the sample store with `context.cp13`), the VIEW checks that seed `ctx.small`
- Requirement: REQ-GTB-035
- Group: CR
- Kind: setup
- Text (A-230, proposed): as the text of A-227 below, and also the files A-230 names: `tests/helpers/edit_fixtures.py` (`ctx.one` with a header and source notes), `tests/helpers/graph_edit_page.mjs` (the same for the JS seed), both v3 mocks `tests/helpers/mocks/if_104_v3_graph_api.py` and `.mjs` (the context entry, the context rules, route 8's `refused`), both v3 suites `tests/acceptance/contract/test_if_104_v3_graph_api.py` and `.test.mjs` (golden 9's context entry, golden 16 for golden 13, golden 17), `tests/acceptance/test_edit_backend.py` (TC-API-073 without the context entry, TC-API-075 on `demo.one`), `tests/acceptance/graph_edit_page.test.mjs` (TC-GA-065 and TC-GA-075 on `demo.one`), `tests/smoke/smoke_edit.py` (`context` editable), VIEW's `tests/acceptance/graph_view_page.test.mjs` (TC-GA-025 without `ctx.small`, A-230 Q-2), `contracts/IF-104-graph-api.md` and TD-120 in `specs/mia/deferred.md`. A-230 changes in EDIT's checks only what follows from context graphs being editable and from TD-120's target (D-655, D-656), and no other expected value.
- Text: The protected checks of v1 to v5 shall be unchanged except the files A-225's test amendment names (`tests/acceptance/test_rules_rule_set.py`, `tests/acceptance/contract/test_if_301_v4_rule_set.py`, `tests/helpers/mocks/if_301_graph_tables_v4.py`, `tests/helpers/rules_graphs.py`, the free `tests/test_graph_rule_set.py`, and TC-WFM-174's fixture) and the older context fixtures A-227 names (`tests/fixtures/graphs/context.cp13.json` with its generator `tools/make_core_fixtures.py`, the graph `ctx.small` of `tests/fixtures/graph_view/graphs.json`, and the context graphs written in `tests/acceptance/test_core_context_and_history.py`, `tests/acceptance/test_core_both_stores.py` and `tests/acceptance/test_rules_save.py`). A-227 adds to those context graphs only a header (categories, relations, budget), relations and source notes, and changes no expected value; all of them change only by these amendments, written outside the implementing session.
- Text in force until A-227 is approved (approved 2026-11-28): The protected checks of v1 to v5 shall be unchanged except the five files A-225's test amendment names (`tests/acceptance/test_rules_rule_set.py`, `tests/acceptance/contract/test_if_301_v4_rule_set.py`, `tests/helpers/mocks/if_301_graph_tables_v4.py`, `tests/helpers/rules_graphs.py`, and the free `tests/test_graph_rule_set.py`) and TC-WFM-174's fixture; those change only by that amendment, written outside the implementing session.
- Rationale: the context rule list changes from three to eight (REQ-GTB-035), so the context graphs the older checks save must keep the eight rules; giving them a header and source notes keeps what each check is about, while a check that tested only its own rule would otherwise also meet the new ones (D-649: 68 failures on a scratch copy without A-227). Nothing else of v1 to v5 may change (checked 2026-11-28: 422 and 1141 tests pass with the tightened tool).
- Credibility aspect: reviewer independence
- Verified by: the diff of the protected folders and of the two fixture files against `plan-baseline-context` at Verify
- Status: Approved (A-227 proposed; the approved text of 2026-11-28 stays in force until the owner approves); A-230 proposed, Draft
- History: G-V4.CONTEXT Plan, 2026-11-28, new (approved); Plan step 4, 2026-11-29, changed by A-227 (D-649: the older context fixtures, the widened file list), Draft for the owner's re-approval; Plan step 4 part 2, 2026-11-29, widened by A-230 (D-655, D-656: EDIT's files that follow from editable context graphs and TD-120), Draft for the owner's approval

### TR-CONTEXT-009 – The injected text
- Applies to: TC-GA-050
- Requirement: REQ-GA-054
- Group: CR
- Kind: setup
- Text: The payloads shall be `<img src=x onerror=alert(1)>`, `<script>alert(1)</script>`, `"><b>x</b>`, `&lt;i&gt;` and a label of 300 characters with a new line; the check counts `img`, `script` and `b` elements in the page and the picture's labels before and after, and listens for any dialog.
- Rationale: covers element injection, script, attribute break-out, entity decoding and long text; counting elements and dialogs catches injection whichever part of the page or the picture does it.
- Credibility aspect: validity domain
- Verified by: inspection (the check fails on a page that sets `innerHTML` from one field, tried once at Implement)
- Status: Approved

### TR-CONTEXT-010 – The smoke check reads the live store only
- Applies to: SMOKE-CONTEXT-001
- Requirement: REQ-GTB-067
- Group: EP
- Kind: setup
- Text: SMOKE-CONTEXT-001 shall run on the target host before the release is started, reading every stored graph of the live store (the store setting of the deployment) through the Storage layer, read only, and shall list each graph it finds with what it breaks; it writes nothing and changes no version.
- Rationale: D-639 F2 and F4 rest on "none exist in the live store"; only the live store can show it, and a smoke check must not change what it checks.
- Credibility aspect: measurement conditions
- Verified by: inspection (the smoke script opens the store read only; its run is recorded in the deployment record)
- Status: Approved
