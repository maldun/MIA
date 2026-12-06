# Test requirements: G-V4.REPLAY

**Test spec:** `test-spec.md`   **Status:** Approved (2026-11-29, Plan step 3, written by the agent for the owner's review by group)

At the merge TR-REPLAY-001 to 014 go unchanged into the protected `specs/mia/test-requirements.md` (new section at the end, groups as rows of its `## Groups` table), through an owner's script as for VIEW and EDIT.

**Catalog:** the repository has no test-requirement catalog (`test-requirements-catalog.md`, checked 2026-11-29), so no item is adopted. Where REPLAY's checks use the setup of VIEW's browser checks, the test requirement names the TR-VIEW item it holds to (in force in `specs/mia/test-requirements.md`) instead of repeating it.

<!-- Requirements on the checks, apart from the product requirements: under which conditions a measurement counts. Setup kind: the verdict depends on the setup; written out and reviewed in detail. Unit kind: exact expected values; grouped and signed off as a group. -->

## Groups
| Order | Group | What it covers | Test requirements |
|---|---|---|---|
| 1 | EX | Exact values: the words, lines and states the checks expect, signed off as a group | TR-REPLAY-001 |
| 2 | DA | Data: the sequences on the mock, the faults, the golden store, the seeded generator, the browser stores | TR-REPLAY-002, TR-REPLAY-003, TR-REPLAY-004, TR-REPLAY-005, TR-REPLAY-006 |
| 3 | EP | Entry points and stand-ins: the page on the IF-104 v3 mock, the fault wrapper, the two sides of the contract check, Firefox, the move to PostgreSQL, the smoke check | TR-REPLAY-007, TR-REPLAY-008, TR-REPLAY-009, TR-REPLAY-010, TR-REPLAY-011, TR-REPLAY-012 |
| 4 | CR | Ability to fail, protected material and EDIT's merge | TR-REPLAY-013, TR-REPLAY-014 |

### TR-REPLAY-001 – Exact values
- Applies to: TC-GA-076, TC-GA-077, TC-GA-078, TC-GA-079, TC-GA-080, TC-GA-081, TC-GA-082, TC-GA-083, TC-GA-084, TC-GA-085, TC-GA-086, TC-GA-087, TC-GA-088, TC-GA-089, TC-GA-090, TC-GA-091, TC-GA-092, TC-GA-093, TC-GA-094, TC-GA-096, TC-GA-097, TC-GA-098, TC-GA-099, TC-GA-100, TC-GA-101, TC-GA-102, TC-GA-103, TC-GA-104, TC-GA-105, TC-GA-106, TC-GA-107, TC-GA-108, TC-GA-109, TC-GA-110, TC-GA-111, TC-GA-112
- Requirement: REQ-GA-093
- Group: EX
- Kind: unit
- Text: The expected values of these checks shall be exact: entry lists in the order of `n`; the words the requirements quote, compared as whole texts (`no reason given`; `the entries were worked out from the difference of the two versions`; `restores version r`; `kept before the record of changes existed`; `Version a and version b do not differ.`; `Nothing selected`; an entry as `changed step <id>: <field>: <before> → <after>`, `removed connection <id>: <from> → <to>`, `changed the description: <before> → <after>`, values written as JSON); for the lines the requirements give only as an example (the playback line of REQ-GA-097, the version line of REQ-GA-105, the jump lines of REQ-GA-106, the mismatch line of REQ-GA-109, the differing line of REQ-GA-111) the named parts, each a whole word of the line: the version numbers, the step count, `identical` or `not identical`, the entry number, its `op` and target, the kind of the jump; graph states compared by `content` of `graph_api_v2.py` (the JS twin `canonical` of the v3 mock on the page level); marks as the set of marked step and connection IDs with their word; enabled and disabled controls by their `disabled` attribute; no tolerance, and no check by "contains" except for a reason of a failure (REQ-GA-112), which only has to be named.
- Rationale: every outcome is a list, a word, a number or an equality; a line given only as an example is held by its named parts, so the check fails when a part is missing but not on punctuation (Q-17 of the step-3 questionnaire).
- Credibility aspect: reference accuracy
- Verified by: known answer (the expected states of TR-REPLAY-002 computed by hand and once by `apply_change`)
- Sign-off: skimmed as a group
- Status: Approved
- History: Approved with the test requirements (2026-11-29); changed by amendment A-254 (Re-Verify N-2, 2026-12-06): TC-GA-112 (REQ-GA-135, A-253) added to Applies to; Status unchanged

### TR-REPLAY-002 – The sequences on the mock
- Applies to: TC-GA-076, TC-GA-077, TC-GA-078, TC-GA-079, TC-GA-080, TC-GA-081, TC-GA-082, TC-GA-083, TC-GA-084, TC-GA-085, TC-GA-086, TC-GA-087, TC-GA-088, TC-GA-089, TC-GA-090, TC-GA-091, TC-GA-092, TC-GA-093, TC-GA-094, TC-GA-096, TC-GA-099, TC-GA-102, TC-GA-103
- Requirement: REQ-GA-091
- Group: DA
- Kind: setup
- Text: The page checks shall start from `cp2.multi` of TR-VIEW-002 (versions 1 to 4, all kept before the record; version 4: `var.in` `{"type": "data", "value": "x"}`, `step.write` `{"type": "transform", "toolbox_id": "t4"}`, `var.out` `{"type": "data"}`, `e1` `var.in` → `step.write`, `e2` `step.write` → `var.out`, both with data `{}`, description `a small workflow`) seeded into the v3 JS mock, and shall add versions only through the mock's routes as the mock's owner account `owner`: **A** version 5 from 4, editor list: (1) `change_step` `step.write` toolbox `t4` → `t5`, reason `fix the tool`; (2) `remove_connection` `e2`, no reason; (3) `change_header` `description` `a small workflow` → `a checked workflow`, reason `"   "` (kept as none). **B** versions 5, 6, 7 from 4: 5 = (1) `change_step` `step.write` `t4` → `t5`, reason `fix the tool`, (2) `add_step` `var.note` `{"type": "data", "value": "n"}`; 6 = (1) `change_header` `description` → `a checked workflow`; 7 = (1) `change_step` `var.in` value `x` → `y`, (2) `add_connection` `e3` `step.write` → `var.note` data `{}`, (3) `remove_connection` `e2`. **C** A's version 5, then version 6 a restore of version 1 with reason `back to the start`. **D** version 5 an editor list adding `var.tmp` `{"type": "data"}`; version 6 a save without `changes` (derived) of version 4's content with `var.note` `{"type": "data", "value": "n"}` added, `e2` removed, `step.write` toolbox `t5` and description `a compared workflow`; **D'** the same without the description change. **E** version 5 from 4: (1) `add_step` `var.note` `{"type": "data", "value": "n"}`, (2) `change_connection` `e1` data `{}` → `{"role": "order"}`, (3) `remove_step` `var.note`, (4) `change_step` `step.write` `t4` → `t5`. **K** version 5 a save without `changes` of version 4 with `step.write` toolbox `t5`, version 6 a restore of version 1, version 7 an editor list (1) `change_step` `step.write` `t1` → `t5`. The expected state after each entry shall be written in the check as the graph content, computed by hand and checked once against `apply_change` when the check is written.
- Rationale: one small graph the owner knows from VIEW, extended by the shortest sequences that reach every case of the requirements (each kind of record, a header change, a removed step drawn for one step, a net difference that hides a step added and removed); built through the mock's routes, so the records are those the backend's rules would write.
- Credibility aspect: validity domain
- Verified by: inspection (the check's setup against this text; the hand-computed states equal `apply_change`'s, recorded in the implementation log)
- Status: Approved

### TR-REPLAY-003 – The faults
- Applies to: TC-GA-076, TC-GA-090, TC-GA-091, TC-GA-092, TC-GA-105
- Requirement: REQ-GA-109
- Group: DA
- Kind: setup
- Text: The faults shall be made only by the fault wrapper of TR-REPLAY-008 around the mock's (or, in TC-GA-105, the store's) answers, never by changing a kept record: **F1** route 7's item of version 6 of sequence B answered with a second entry `{"n": 2, "op": "change_step", "target": "var.in", "before": {"type": "data", "value": "stale"}, "after": {"type": "data", "value": "z"}, "reason": null}`; **F2** route 7's item of version 6 of sequence B answered with `entries: []`; **F3** route 7 answered `500` with `{"error": "internal"}`; **F4** route 4 with `?version=6` rejected by the fetch (no answer); **F5** route 7's item of version 5 of sequence A answered with its entries in the order 3, 1, 2 (their `n` unchanged).
- Rationale: route 7 is write-once and the backend refuses a record that does not play back (REQ-API-038, A-213), so a faulty record can only reach the page through a stand-in; each fault is the smallest that triggers one rule (a stale `before`, a boundary that differs, a failing route, an order other than `n`).
- Credibility aspect: stand-in fidelity
- Verified by: TR-REPLAY-008's call counter in each check
- Status: Approved

### TR-REPLAY-004 – The golden store of the contract check
- Applies to: TC-GA-105, TC-GA-106
- Requirement: REQ-GA-128
- Group: DA
- Kind: setup
- Text: The contract check shall build the golden store as the IF-104 v3 contract suite's fixture builds it (v2's store with `cp2.multi`, `sample.code`, `sample.broken`, plus `ctx.one`, `plan.b` and `odd.plan`) on the real backend with a files store in a new temporary folder, and shall then write on `cp2.multi`, as `owner` through routes 9 and 10 in this order: golden 4's save (one changed step, no `changes`: version 5, `derived`), golden 6's restore of version 1 (version 6, `restore`), golden 15's save with only a new `description` (version 7, `derived` with its `change_header`) and an editor list with one `change_header` of `description` from the stored text (version 8, `editor`); every record of every graph of that store and every ordered pair of its versions count; `ctx.one`'s header fields count only after G-V4.CONTEXT's merge.
- Rationale: the golden store alone holds mostly versions kept before the record; these four writes are the golden examples that make a record of every other kind on the real backend, so the check sees `derived`, `restore`, `editor` and `change_header` entries before the seeded graphs add volume (Q-18).
- Credibility aspect: validity domain
- Verified by: inspection (the check prints the number of records per kind; each of the four kinds at least once)
- Status: Approved

### TR-REPLAY-005 – The seeded generator
- Applies to: TC-GA-105, TC-GA-106, TC-GA-107, TC-GA-108
- Requirement: REQ-GA-130
- Group: DA
- Kind: setup
- Text: The generator shall draw from `random.Random(seed)` for the seeds 1 to 20, one graph `seq.<seed>` per seed: version 1 a workflow graph of 3 to 6 steps (a chain of data and processing steps, processing steps with tool `tool.a`) written through the Storage layer without a record (as VIEW's fixtures with `seed: model`), so its record is `before_the_record`; then 1 to 9 further versions (2 to 10 in all), each one of: an editor save through route 9 with 1 to 8 entries (drawn from `add_step`, `remove_step`, `change_step`, `add_connection`, `remove_connection`, `change_connection` and `change_header` of `description`, a reason on each entry with probability one half), a save of the same kind of change without `changes` (derived), or a restore through route 10 of an earlier version whose content differs from the current one. A draw the backend refuses is drawn again from the same stream, at most 20 times per version, otherwise the check fails naming the seed. Over the 20 graphs the check shall count at least 5 restores, 5 derived saves, 10 `change_header` entries, 10 entries with a reason and 10 without, and shall fail on a shortfall; a shortfall is answered by an amendment of the generator, never by other seeds or another number of graphs (D-699). Seed 1 shall be generated twice in each run and give byte-identical records.
- Rationale: HR-010's method and size are the owner's (D-699: 20 graphs, seeds 1 to 20, 2 to 10 versions of 1 to 8 changes, with restores, description changes, derived saves and a first version from before the record); the counted minimum makes sure the seeds reach every kind the measure is about (Q-21), and the double run shows the measure is deterministic, so one run decides.
- Credibility aspect: repetitions and seeds
- Verified by: the counts and the double run, printed by the check
- Status: Approved

### TR-REPLAY-006 – The browser stores and inputs
- Applies to: TC-GA-079, TC-GA-095, TC-GA-097, TC-GA-098, TC-GA-100, TC-GA-101, TC-GA-109, TC-GA-110, TC-GA-111
- Requirement: REQ-GA-132
- Group: DA
- Kind: setup
- Text: The browser checks shall seed `cp2.multi` of TR-VIEW-002 into a throw-away files store (TR-REPLAY-010) and shall keep the sequences of TR-REPLAY-002 they name through routes 9 and 10 of the real v3 backend as the owner; TC-GA-079 keeps one editor entry `change_step` of `var.in` whose new `value` and whose reason are both `<img src=x onerror=alert(1)> "quoted" & more`; TC-GA-109 makes its three changes in EDIT's editor, each with a reason: `var.in` value `x` → `y` (`new input`), a data step added (`a note step`), `e1` role `order` (`order only`); TC-GA-100's saved arrangement is `var.in` (0, 0), `step.write` (200, 0), `var.out` (400, 0). A save the real backend refuses (a broken workflow rule) fails the check's setup with the rule named.
- Rationale: the browser checks see the real backend's rules and records; the same sequences as on the mock keep their expected values comparable; the hostile text is the one REQ-GA-096 names.
- Credibility aspect: validity domain
- Verified by: inspection (the setup against this text)
- Status: Approved

### TR-REPLAY-007 – The page on the IF-104 v3 mock
- Applies to: TC-GA-076, TC-GA-077, TC-GA-078, TC-GA-080, TC-GA-081, TC-GA-082, TC-GA-083, TC-GA-084, TC-GA-085, TC-GA-086, TC-GA-087, TC-GA-088, TC-GA-089, TC-GA-090, TC-GA-091, TC-GA-092, TC-GA-093, TC-GA-094, TC-GA-096, TC-GA-099, TC-GA-102, TC-GA-103, TC-GA-104
- Requirement: REQ-GA-108
- Group: EP
- Kind: setup
- Text: These checks shall run the real page modules of `graph_app/` under `node --test` on the fake DOM (`tests/js/fake-dom.mjs`) against the protected JS mock of IF-104 v3 (`tests/helpers/mocks/if_104_v3_graph_api.mjs`, unchanged), only through its routes and its test setup (`seed`, `unreachable`), and shall count only while the v3 JS contract suite passes on that mock; since the mock applies a step or connection entry without comparing its `before` (its fidelity limit; A-213 holds it only for `change_header`), no check shall rely on the mock to refuse an entry: a refusal is the page's own (TC-GA-089, F1 through the wrapper); assertions are on text, attributes, elements and what the page hands to the drawing library, never on pixels, colours or focus (TR-VIEW-005).
- Rationale: the page checks prove the page's rule over answers the contract fixes; the mock's missing `before` check would let a page that skips the fit check pass only if the mock refused for it, so the fit check is always driven by the page.
- Credibility aspect: stand-in fidelity
- Verified by: the IF-104 v3 contract suite in the same run; inspection of the checks against the mock's fidelity list
- Status: Approved
- History: Approved with the test requirements (2026-11-29); changed by amendment A-254 (Re-Verify N-2, 2026-12-06): TC-GA-112 (REQ-GA-135, A-253) added to Applies to; Status unchanged; TC-GA-112 removed again (owner, 2026-12-06: runs on a stand-in api, not the IF-104 v3 mock

### TR-REPLAY-008 – The fault wrapper fires
- Applies to: TC-GA-076, TC-GA-090, TC-GA-091, TC-GA-092, TC-GA-105
- Requirement: REQ-GA-112
- Group: EP
- Kind: setup
- Text: The faults of TR-REPLAY-003 shall come from one test helper of REPLAY's own (written in step 4 beside the mocks, not inside them) that wraps a `fetch` (page level) or the store's record read (contract level) and changes only the named answer; each check shall assert that its fault was given at least once (a call counter of the wrapper) before its verdict counts.
- Rationale: as TR-VIEW-006: a wrapper that never fires makes a mismatch check pass for the wrong reason; keeping the faults outside the protected v3 mocks needs no amendment of them (Q-22).
- Credibility aspect: stand-in fidelity
- Verified by: the call counter assertion in each check
- Status: Approved

### TR-REPLAY-009 – The two sides of the contract check
- Applies to: TC-GA-105, TC-GA-106, TC-GA-107, TC-GA-108
- Requirement: REQ-GA-128
- Group: EP
- Kind: setup
- Text: The Python side shall use `apply_change`, `derive` and `content` of the product's `graph_api_v2.py`, imported unchanged, and the records and versions as routes 4, 5 and 7 of the real backend answer them; the JavaScript side shall run the product's playback and difference modules of `graph_app/` (the same files the page loads, no copy) under the Node of DEP-4 without a DOM, fed the same route answers as JSON; the two shall be compared in the Python check: a state by `content` applied to both graphs, a refusal by both sides refusing, a difference list as JSON with sorted keys; the check shall print the number of records, entries and pairs compared and fail on zero.
- Rationale: D-691 puts the playback rule in Python and in JavaScript; this check only means something when both sides are the product's own code and are compared the way the backend compares (REQ-API-033), and when it compared more than nothing.
- Credibility aspect: reference accuracy
- Verified by: inspection (imports and module paths); the planted defects of TR-REPLAY-013
- Status: Approved

### TR-REPLAY-010 – The real page in Firefox
- Applies to: TC-GA-079, TC-GA-095, TC-GA-097, TC-GA-098, TC-GA-100, TC-GA-101, TC-GA-109, TC-GA-110, TC-GA-111
- Requirement: REQ-GA-118
- Group: EP
- Kind: setup
- Text: These checks shall run the product's page (`graph_app/`) in headless Firefox through Playwright at the version of `requirements-browser.txt`, as TR-VIEW-008 and TR-VIEW-009 say (viewport 1280 × 800, device scale 1, locale `en-US`, a new context per check, one origin with the real v3 backend on a new files store, the owner made first and logged in through `/api/login`); places as TR-VIEW-010, requests as TR-VIEW-011, keyboard as TR-VIEW-012 with EDIT's headless Tab rule (A-212), colours as TR-VIEW-013; they wait on page state, never on a fixed sleep; a check that cannot start Firefox is skipped with its reason and does not count as passed.
- Rationale: REQ-GA-118 names 1280 × 800, the size of VIEW's frame check TC-GA-033, which REPLAY's controls must not break; outside edit mode EDIT's side panel is not shown, so EDIT's 1500 px width is not needed (Q-19).
- Credibility aspect: measurement conditions
- Verified by: inspection (the check opens `/` of the backend under test; browser name and version printed once per run)
- Status: Approved

### TR-REPLAY-011 – The move to PostgreSQL
- Applies to: TC-GA-108
- Requirement: REQ-GA-131
- Group: EP
- Kind: setup
- Text: The check shall move the 20 seeded graphs with TRANSFER's code as merged in `goal/v4` (`graph_store_transfer.py`, `storage_copy.py`, unchanged) from the files store to a throw-away PostgreSQL 16 database started by the test (image `postgres:16` local, never pulled, data on tmpfs, as `tests/test_storage_postgres.py`) and back to a new files store, run with the venv `mia312`; where podman, the image or psycopg 3 is missing it is skipped with that reason, never passed.
- Rationale: FR-81 is about the record after a real move; the throw-away database keeps the owner's live store out of the check (CLAUDE.md), and a hidden skip would read as success (TR-VIEW-001).
- Credibility aspect: measurement conditions
- Verified by: inspection of the test report (run or skipped with reason)
- Status: Approved

### TR-REPLAY-012 – The smoke check reads only
- Applies to: SMOKE-REPLAY-001
- Requirement: REQ-GA-126
- Group: EP
- Kind: setup
- Text: SMOKE-REPLAY-001 shall run on the owner's host after the release is started, in Firefox with a session the operator made by logging in through the browser (given as its `mia_session` cookie in `MIA_SMOKE_OWNER_COOKIE`, as D-674), sending only GET requests and aborting any other; it shall measure five runs and write median and spread to the deployment record, and without the cookie or without a graph of at least two versions report that it cannot run.
- Rationale: a smoke check must not change the owner's data; the number is a measure for ASM-REPLAY-3, not a bound (HLS section 3; Q-20).
- Credibility aspect: measurement conditions
- Verified by: inspection (the script sends GET only; its run recorded in the deployment record)
- Status: Approved

### TR-REPLAY-013 – Each check can fail
- Applies to: TC-GA-079, TC-GA-082, TC-GA-089, TC-GA-090, TC-GA-091, TC-GA-093, TC-GA-102, TC-GA-103, TC-GA-104, TC-GA-105, TC-GA-106, TC-GA-111
- Requirement: REQ-GA-128
- Group: CR
- Kind: setup
- Text: Each of these checks shall be run once against a build with one defect planted (`tools/plant_defects.py` with a defects file written by the task that builds the behaviour, once its code exists, and run for the `.mjs` checks through a small Node runner added to the tools in T-01 or T-06) and shall fail: a reason set as HTML (TC-GA-079); a removed step dropped at once (TC-GA-082); the fit check taken out of the page's playback (TC-GA-089, TC-GA-090, TC-GA-105); the boundary check always saying identical (TC-GA-091, TC-GA-105); the comparison listing the records in between instead of the net difference (TC-GA-093, TC-GA-106); a delete control on an entry (TC-GA-102, TC-GA-111); a save sent on End (TC-GA-103); Start enabled while editing (TC-GA-104).
- Rationale: a check that stays green without the behaviour it guards proves nothing; these are the defects the owner would not notice until a record explains a version wrongly.
- Credibility aspect: power and false-alarm rate
- Verified by: the `plant_defects.py` run, every defect `CAUGHT`, recorded in the implementation log of the task that builds the behaviour
- Status: Approved
- History: Approved with the test requirements (2026-11-29); changed by amendment A-250 after D-718 (owner, 2026-11-29): the defect "the boundary check always saying identical" paired with TC-GA-091 and TC-GA-105 instead of TC-GA-107 (that check plays only correct records and cannot catch it), TC-GA-107 left out of Applies to, and the defects file written per task with a Node runner for the `.mjs` checks (Q-5); back to Draft for the owner; approved again by the owner on 2026-11-29 (`ebe9d204`)

### TR-REPLAY-014 – Protected material and EDIT's merge
- Applies to: TC-GA-076, TC-GA-077, TC-GA-078, TC-GA-079, TC-GA-080, TC-GA-081, TC-GA-082, TC-GA-083, TC-GA-084, TC-GA-085, TC-GA-086, TC-GA-087, TC-GA-088, TC-GA-089, TC-GA-090, TC-GA-091, TC-GA-092, TC-GA-093, TC-GA-094, TC-GA-095, TC-GA-096, TC-GA-097, TC-GA-098, TC-GA-099, TC-GA-100, TC-GA-101, TC-GA-102, TC-GA-103, TC-GA-104, TC-GA-105, TC-GA-106, TC-GA-107, TC-GA-108, TC-GA-109, TC-GA-110, TC-GA-111, TC-GA-033 (unchanged), SMOKE-REPLAY-001
- Requirement: REQ-GA-123
- Group: CR
- Kind: setup
- Text: The protected checks, mocks and contract suites of IF-104 (v1, v2, v3), VIEW and EDIT shall stay byte-identical to `goal/v4` at the merge that brings EDIT into this branch, TC-GA-033 included (D-695); REPLAY's own checks shall count only when byte-identical to REPLAY's red commit (`plan-baseline-replay`), written in step 4 outside the implementing session; the page checks shall count only on a branch that holds EDIT's merge (the v3 JS mock, EDIT's page and editor, D-693).
- Rationale: REPLAY changes no interface and no check of another goal (D-691, D-695); the implementing session must not adjust a check to its code; before EDIT's merge the page checks would run against a page without the editor and a mock without `change_header`.
- Credibility aspect: reviewer independence
- Verified by: the diff of the protected folders against `goal/v4` and `plan-baseline-replay` at Verify
- Status: Approved
