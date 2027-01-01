# Verification report: G-V4.CTXQUALITY, slice S1b (app and API)

**Goal:** G-V4.CTXQUALITY (subgoal of G-V4), supervised
**Branch:** goal/v4.ctxquality @ `df735cc3` (includes the merge of master `50278285`)   **Diff base:** `ad595248` (last commit before the S1b work; no plan-baseline tag for this goal)
**Commit range:** `2e8de961` to `df735cc3`, first parent
**Core:** MIA-Kokoro `b753f19` as installed in the venv `mia312`; core diff `7cf20eb..b753f19` read for `graph_service.py` and `graph_edit.py`
**Date:** 2026-12-31   **Reviewers:** Claude Sonnet 5.6 (AI, independent verifier; signs this report as the verifier)
**Status:** Draft (date 2026-12-31)

## Verdict

**Verified with accepted deviations (proposal).** No blocker and no major finding. All named S1b checks are green and each protected check caught a planted defect. The deviations F-01 to F-08 need the owner's decision; F-03 is the one place where a requirement is not met as written.

Proposed by: Claude Sonnet 5.6, 2026-12-31.

Accepted by: –

## Automated checks

Runs in a `git clone` of the worktree (scratch folder), Python `/home/maldun/prog/Python/venvs/mia312/bin/python`, Firefox of Playwright 1.64.1. Local runs only; there is no CI and no stage log, `merge_gate.py` was not run.

| Check | Count | Passed | Failed | Skipped |
|---|---|---|---|---|
| `test_create_backend.py` (TC-API-104, 105) | 5 | 5 | 0 | 0 |
| `test_read_step.py` (TC-CTQ-026; also TC-CTQ-024, 025) | 6 | 5 | 0 | 1 (TC-CTQ-024, private sample or Docling; S1a) |
| IF-104 v4 contract, Python (mock, files, PostgreSQL 16) | 9 | 9 | 0 | 0 |
| IF-104 v4 contract, JavaScript | 7 | 4 | 0 | 3 (real side is the Python suite, by design) |
| IF-104 v2 contract, Python / `test_view_backend.py` (A-409) | 33 / 9 | 33 / 9 | 0 | 0 |
| All IF-104 JavaScript contract suites (includes v4) | 59 | 30 | 0 | 29 (real side elsewhere, TD-23 and others) |
| `node --test "tests/js/*.test.mjs"` | 443 | 443 | 0 | 0 |
| `node --test "tests/acceptance/*.test.mjs"` (TC-GA-213, 214, 048) | 94 | 93 | 0 | 1 (TC-GA-145) |
| Firefox suites: ctxquality 5, view 8, edit 11, replay 9, editplus 5, context 2, builder end to end 1 | 41 | 41 | 0 | 0 |
| Six container browser modules on `localhost/mia:ctxq-e761dd82`, one at a time (12, 2, 2, 2, 16, 1) | 35 | 35 | 0 | 0 |
| Python regression, 392 modules, 6 in parallel, `OLLAMA_HOST` pointed at a closed port | 3963 | 3909 | 11 (see below) | 43 |

The 11 failures of the regression came from how I ran it; each module passed when rerun correctly: `test_rules_rule_set.py` 8 (the clone had no local branch `goal/v4`; rerun 9 OK), `test_skill_path_doc.py` 1 (venv not on `PATH`; 4 OK), `test_make_voice_lines.py` 1 (needs a checkout not named `MIA`; 4 OK), `test_ollama_remote.py` 1 (my environment variable; 9 OK). The regression overlaps the named rows. It includes `test_deploy_current.py` (3 of 3) and `test_mock_server_isolation.py` (3 of 3), repeated by me. The 43 skips are not passes: 33 in seven contract suites, 2 live or real-model checks (`test_review_core_term_and_measure.py`), and 8 single skips in other modules.

**Run by the main session, not by me** (on `9927890f`, only docs changed since): `test_delivery_on_stack.py` 6 of 6 OK, 0 skipped (it loads a model into Ollama).

| Other check | Result |
|---|---|
| Trace check, `specs/mia` | 620 errors, the same number as on `ad595248`: none new from S1b. S1b adds 22 warnings "in architecture.sysml but not in requirements.md" (the pattern of every goal) |
| Trace check, goal folder | 22 S1b requirements "not in architecture.sysml" (the model lives in `specs/mia`, as for S1a); REQ-GA-215 "TC-GA-048 in no test-spec table" (the case is CONTEXT's) |
| `python3 -I tools/check_sysml_model.py .` | OK; rerun with the venv Python OK |
| `bash tools/check_sysml.sh` | 5 files, 0 errors, 0 warnings |
| `agent_check.py` | 41 errors, identical to `ad595248` |
| `goal_check.py` | 599 errors, identical to `ad595248` |

**Image and HEAD:** the image is not HEAD. Between `e761dd82` and `df735cc3` changed: `deploy/` (compose files, `up.sh`, README), `setup_cfg.example.json`, `README.md`, `CLAUDE.md`, `.claude/agents/`, two test files and docs (the master merge and logs). No application Python or page code. The six modules mount the checkout over the image's code, so the image supplies dependencies only, at the same core pin.

## Protected material and frozen requirements

- Every change to `tests/acceptance`, `tests/helpers` and `contracts` after the red-test stage is in an amendment commit: A-400, A-401, A-402, A-403, A-406, A-407, A-408, A-409, A-348 (A-410 changes `tests/js/fake-dom.mjs`). For each of these ten commits, applying its patch to the parent gives the committed files exactly.
- A-404 and A-405 (`b31633cb`): the installed top-level specs equal the staged files.
- `test-spec.md` and `test-requirements.md`: changes before the owner's approval (`da05f1d4`) are plan drafting; afterwards only A-408 and A-348.
- `tests/smoke`, `benchmarks`, `eval/suites`, `eval/baselines`, `eval/labels`, `library/`, `skills/`: unchanged in the range. `requirements.lock` changes the core pin only (D-1085, D-1088).
- The merge `50278285` changed no protected file.
- **Not traceable to an approved amendment: none.** The approvals are recorded as "approved by maldun" in notes and commit messages; A-410 was executed by the agent at the owner's request.
- Requirement texts changed after approval, through amendments: REQ-API-107 (A-408), REQ-GA-215 (A-348). See F-07.

## Verification matrix

| Requirement | Evidence | Result |
|---|---|---|
| REQ-API-105 | TC-API-104, TC-IF-104-36 (mock, files, PostgreSQL); Firefox on the real backend | met |
| REQ-API-106 | TC-API-104 (409, two parallel posts), TC-IF-104-36; planted overwrite caught | met for one server process (two processes: open deferral) |
| REQ-API-107 | TC-API-104, TC-IF-104-37; hand check 64 accepted, 65 refused | met at the default limit; see F-01 |
| REQ-API-108 | TC-API-104, TC-IF-104-37; code: origin before login before route | met |
| REQ-API-109 | TC-API-105; contract case 7 (JavaScript mock) | met; see F-02 |
| REQ-API-110 | TC-API-104, TC-IF-104-36; route 7 answers `from_version` null | met |
| REQ-API-111 | TC-API-105 (options through `setup_cfg.json` only) | met; no upper bound, F-01 |
| REQ-API-112 | TC-API-105, TC-IF-104-38 | met |
| REQ-GA-212 | TC-GA-213 (fake DOM); my Firefox probe: owner sees the button, guest does not | met; no kept Firefox check, F-04 |
| REQ-GA-213 | TC-GA-213; probe: kinds `context`, `workflow`; empty ID sends nothing | met |
| REQ-GA-214 | TC-GA-213; probe | met; see F-09 |
| REQ-GA-223 | TC-GA-213; probe: 409 and 422 said in words, input kept | met |
| REQ-GA-215 | TC-GA-214, TC-GA-048, unit tests; hand check 49 + 1 = 50 and 19 + 1 = 20 | met; see F-09 |
| REQ-GA-216 | TC-GA-214 | met |
| REQ-GA-217 | TC-GA-214; REPLAY suites | not met in a playback, F-03 |
| REQ-GA-218 | TC-GA-214 | met |
| REQ-GA-219 | TC-GA-215 | met |
| REQ-GA-220 | TC-GA-215, TC-GA-054 | met |
| REQ-GA-221 | TC-GA-215 (hint "Shift-drag step to step: the form opens.") | met |
| REQ-GA-222 | TC-GA-216, TC-GA-033, TC-GA-097 | met |
| REQ-CTQ-055 | TC-CTQ-026; code path `code.read_paper` reads the app's configuration file | met |
| REQ-CTQ-056 | TC-CTQ-026 | met |

No eval criterion belongs to S1b. No model step, prompt, skill, pipeline, tool or budget changed.

## Test requirements

| TR | Met | How |
|---|---|---|
| TR-CTQ-019 | yes | exact comparisons, ±2 px; three values recomputed by hand above |
| TR-CTQ-020 | partly | real backend on throwaway stores; TC-GA-215, 216 and the option part of TC-API-105 use accounts `anna`/`ben`, not `owner`/`guest` (F-06) |
| TR-CTQ-021 | yes | page modules on the v4 mock; its contract suite green, incl. `rules_broken` and `limits` |
| TR-CTQ-022 | yes | Firefox, scale 1, en-US, 1500 x 900 and 1280 x 800, Shift by key down and up, no `wait_for_timeout` |
| TR-CTQ-023 | yes | options only through a `setup_cfg.json` file |
| TR-CTQ-024 | met now, not as planned | A-406 says the negative controls were not run; I planted them (F-06) |
| TR-CTQ-025 | partly | amendments as required, all page suites green now; no list of a red run of all the browser suites found (F-06) |
| TR-CTQ-026 | yes | each case on mock, files and PostgreSQL 16, no skip; the "red before built" part rests on the A-406 note |

**Planted defects (scratch copies only), all caught:** create over an existing graph (TC-API-104); label shows the ID (TC-GA-214); state joined to the category (TC-GA-214); plain drag connects (TC-GA-215); EDIT line drawn (TC-GA-216); empty ID sends (TC-GA-213); refusal not said (TC-GA-213); no relation label (TC-GA-214); guest gets the button (TC-GA-213); label limit ignored (TC-GA-214); reader option ignored (TC-CTQ-026).

## Code against requirements and architecture

- **Requirements without code:** none found.
- **Architecture:** the parts `graphApp.newGraphForm` and the labels and gesture are in `specs/mia/architecture.sysml`. REQ-API-105 to 112 are placed under the subject `WebApplication`, and the model check notes that `webApp.graphApi` carries no requirement.
- **Behaviour no requirement states** (owner: add to the specification or accept): no relation labels in a playback (F-03); Escape closes the form; the button and Create are disabled while the live store is away; if the owner keeps unsaved changes, the new graph is created but not opened; a non-text description is silently stored as empty and extra body keys are ignored; "relation: none" and "role: none" in the panel; a Shift-drag from empty ground draws a selection box; the Shift state at the start of a drag decides; an ID used as a label is shortened too; the IDs `...` and `.hidden` are accepted (they work in both stores).

## Security look at the create route

- Order verified in code and tests: foreign `Origin` 403, then session 401 and owner 403, then ID, kind, ID in use, rules. A refusal writes nothing.
- ID rule: ASCII safe set with `fullmatch`; a trailing newline or space is refused; the files store quotes the ID, so no path escape.
- A form post without a JSON content type gives no body and is refused as `invalid`.
- Record of changes written once per new graph; the reason for a failed record is the existing behaviour (version kept).
- Page: every text goes in as text or as a canvas label (`multi: false`); no `innerHTML` in `graph_app/*.js`; a name with markup made no element and no dialog in Firefox.
- Gaps: F-01, F-02; no size limit on the description below the app's 100 MB request limit (a 5 MB one is stored); `threat-model.md` has no entry for the new write route.

## Findings

### Blocker, Major
None.

### Minor

- **F-01 A raised ID limit gives a 500 on the files store.** `config.py:79-86` and `config_constants.py:7` set only a lowest value for `graph_id_max_chars`; the core writes `quote(id) + ".json"` (`mia_kokoro/storage_files.py:148`), limited to 255 bytes. Reproduce: option at 100 or more, create the ID of 100 `:` characters as owner: 500, `OSError: [Errno 36] File name too long` (PostgreSQL answers 200). With letters only the break is above 250. The default 64 is safe (at most 197 bytes). Destination: plan amendment (upper bound) or accept.
- **F-02 A lone surrogate in the description gives a 500.** `mia_kokoro/graph_service.py:381-385` takes any text. Reproduce: `POST /api/v2/graphs` `{"id":"ds1","kind":"context","description":"\ud800"}` as owner: 500 `UnicodeEncodeError`, on files and PostgreSQL; no graph is listed afterwards. REQ-API-107's rationale names this case for the ID only. Destination: core fix with a test.
- **F-03 A playback shows no relation labels.** `graph_app/viewer.js:248` strips every edge label for both playback and comparison. REQ-GA-217 asks that each connection of a context graph is labelled and excepts only the compare view's changed connections. "Reset to layers" during a playback (`graph_app/viewer.js:514`) draws the relations again. Already listed by the implementer. Destination: amend the requirement or fix.
- **F-04 REQ-GA-212's criterion says "in Firefox", no kept check does that.** TC-GA-213 runs on the fake DOM (TR-CTQ-021); `tests/acceptance/test_graph_ctxquality_browser.py` has no case for the button. My one-off Firefox probe passed. Destination: accept, or add a browser case by amendment.
- **F-05 TC-GA-163 has a timing defect (test, not product).** `tests/acceptance/test_editplus_browser.py:113-115`: `open()` waits for `settled`, which is still true from the graph before. Reproduced: delaying the page's read of `sample.broken` by 800 ms fails at line 228, `border('var.gone')` is null, as in the implementer's two failures. It passed in my normal run. EDITPLUS's protected test; destination: amendment (wait for the opened graph's ID too).
- **F-06 Test requirements not met as written** (no product defect): TR-CTQ-024 negative controls not run in the red run (`specs/mia/amendments/A-406-note.md`, "Checks run"), now done above; TR-CTQ-020 accounts; TR-CTQ-025 red-run list.
- **F-07 Approved status after a text change.** REQ-API-107 (A-408) and REQ-GA-215 (A-348) still read `Approved`; A-408's note leaves this to the owner.

### Note

- **F-08** No threat entry for route 15 (`threat-model.md`); REQ-API-105 to 112 sit on `WebApplication` rather than the graph API part in the model.
- **F-09** Seen at 1280 x 800 in Firefox: the new graph is selected but lies below the visible part of the list (entry at y 390, list ends at 228); long names make the picture hard to read; the Steps list still shows IDs, not names.

## Not checked

- Real-model tests: `test_delivery_on_stack.py` (run by the main session), `test_builder_equivalence.py`, `test_builder_host_only.py`. `tests/smoke/` not run. `test_checkout_untouched.py` not run.
- The text of `contracts/IF-104-graph-api.md`: my read command was blocked by a deny rule and I did not read it another way. The route was checked against requirements, scenarios and contract suites.
- `tools/contract_postgres.sh` (IF-102, IF-411; not touched by S1b). The core repository's own tests.
- No lint, type, SAST (bandit, semgrep), secrets (gitleaks), dependency audit or license run; the repository configures none. Mutation testing beyond the planted defects.
- Behaviour-model realization of the EARS "when/while/if" requirements of S1b (M48) not reviewed.
- Touch input (out of scope by the owner), a second browser engine, the dark theme by eye.

## Left over from my run (needs the owner)

Removing these was blocked by auto mode. All were made by my run; restart policy `no`:

- `mia-test-chat-on-stub` (exited; mounts my scratch clone; my run replaced an older exited container of the same name)
- `mia-core-test-187238`, `mia-core-test-187769` (running `postgres:16`, from my probe script)

Command: `podman rm -f mia-test-chat-on-stub mia-core-test-187238 mia-core-test-187769`

Two unused anonymous volumes created during my regression (11:51:09) may also be mine: `2852681ca802…`, `9ea68f55d0d5…`.

## Points for a person

- [ ] Verdict: accept the deviations, or send findings back.
- [ ] F-03: amend REQ-GA-217 for playback, or fix.
- [ ] F-07: the Status of REQ-API-107 and REQ-GA-215.
- [ ] F-01, F-02, F-04, F-05, F-06, F-08, F-09: fix now, defer or accept.
- [ ] The look at the page at 1280 x 800 (handover "Open for the owner").
- [ ] The other carried-over points of the handover (rows A-400 to A-409 in `goals/G-V4/goal.md` still say the agreement waits; FR-153; the deferral for two server processes; the `from_version` 0 note).

## Notes for Phase 7

- Whether names, relations and the Shift-drag are easy enough to use on the owner's large built graph is for the owner to judge.

Logs and probe scripts: `/tmp/claude-1000/s/637550305213/scratchpad/` (`logs/`, `regression.txt`, `probe.py`, `mutate.py`, `ff.py`, `race.py`; a reboot removes them).

## Re-verification after the fixes (2026-12-31)

**Candidate:** `9fa91605`. **Base:** `df735cc3` (state of the first verification). **Core:** MIA-Kokoro `10119aa` (before `b753f19`).
**Reviewer:** Claude Sonnet 5.6 (AI, independent verifier). Runs in a `git clone` in the scratch folder, venv `mia312`, `podman` and `docker` replaced by failing stubs on `PATH`, files store only.

### Verdict proposal

**Verified with accepted deviations.** No blocker, no major. The failures originally described in F-01 to F-05 no longer reproduce. F-07 is still open. New findings F-10 to F-18 are minor or notes. F-10 to F-12 show that the causes behind F-01 and F-02 are closed for the create route, not for every later write.

Proposed by: Claude Sonnet 5.6, 2026-12-31.

Accepted by: –

### The findings of the first verification

| Finding | State | Evidence |
|---|---|---|
| F-01 ID limit | Resolved for the graph and its record of changes; see F-12 | 81 is refused at start (`test_config_local.py`, TC-API-105). With 80 configured, IDs of 80 `:`, 80 letters and `a:` x 40 are created, both kinds; route 7 lists the record of version 1 and a save answers `logged: true`; 81 characters are 422 |
| F-02 lone surrogate | Resolved for the create route; see F-10, F-11 | Create with `\ud800` in the description: 422 `refused`/`schema`, no file written. In ID: 422 `invalid`. In kind: 422 `unknown_kind`. Save with it in the description or a step field: 422, no 500. Core tests of the new cases fail on the `b753f19` storage and pass on `10119aa` |
| F-03 playback labels | Resolved | Firefox, real page and backend, `ctx.one`: playback steps 0 and 1 and "Reset to layers" keep `supports`; the comparison and its reset show no label on the unchanged connection. Changed, added and reset cases in `graph-labels.test.mjs` |
| F-04 Firefox case | Resolved | New case of TC-GA-213 passes; see F-17 |
| F-05 TC-GA-163 wait | Resolved for EDITPLUS and the S1b module | With the read delayed by 800 ms the old wait errors (`border('var.gone')` is null), the new one passes; with no `aria-current` in the page the new one times out. Assertions unchanged. The waits of VIEW, EDIT and CONTEXT are unchanged (named in the log) |
| F-06 test requirements | Accepted by the owner (D-1090) | D-1090 names the negative controls; the accounts and red-run parts are not named there |
| F-07 Approved after text change | **Open** | No decision in D-1090. REQ-API-107, REQ-GA-215 and now REQ-API-111, REQ-GA-214, REQ-GA-217 read `Approved` |
| F-08 threat entry | Resolved for the entry (THR-023, `Draft`); the second half is unchanged | REQ-API-105 to 112 still sit on `WebApplication`; no decision recorded |
| F-09 view | Scroll resolved (see F-14); long names deferred (FB-033, D-1090); Steps list showing IDs: not addressed, no record | Firefox case fails without the scroll line; only the graph list scrolls |

### Protected material, pin, consistency

- Protected files changed only in `be4c2e97`. Applying `A-412.patch` to its parent gives the committed files; the one difference is the `Status` line of the note, set by the installer. `eval/`, `benchmarks/`, `tests/smoke`, `tests/integration`: unchanged.
- Changed checks compared old and new: TC-API-105 has more cases, the two browser waits are stricter, one Firefox case and one contract suite are added, `contract_postgres.sh` runs one suite more, the IF-102 mock refuses more. None is weaker.
- Pin: `requirements.txt`, `requirements.lock`, `core-version.md` (D-1091) and the venv's `direct_url.json` name `10119aa`. I downloaded the archive: sha256 `31a411e8…e539` as locked, its content equals the commit, the 177 installed files equal it. `check_core_version.py`: ok.
- REQ-API-111, REQ-GA-214, REQ-GA-217: `requirements.md` and the model block have the same text; code matches, except F-14. THR-023 matches the code for the create route; "a NUL or a lone surrogate is refused, nothing is stored" is too wide (F-10, F-11).
- Model check OK; `check_sysml.sh`: 5 files, 0 errors, 0 warnings. Trace check of `specs/mia`: 621 errors against 620 on `df735cc3` (F-15).

### Checks run

| Check | Run | Passed | Failed | Skipped |
|---|---|---|---|---|
| Python test modules (42), of them 6 Firefox modules with 41 cases | 390 | 366 | 0 | 24 |
| `node --test "tests/js/*.test.mjs"` | 446 | 446 | 0 | 0 |
| `node --test` on all `tests/acceptance/**/*.test.mjs` | 175 | 139 | 0 | 36 |
| Core `tests/test_graph_create.py` on `10119aa` | 9 | 9 | 0 | 0 |

The skips are not passes; PostgreSQL sides are among them.

### Planted defects (scratch copies)

| Defect | Caught by |
|---|---|
| No upper limit; upper limit 83 | `test_config_local.py`, TC-API-105 |
| Core storage without the surrogate check | TC-IF-102-013 (real), the pin check, the core's own tests. Not by TC-API-105/104 |
| IF-102 mock without the surrogate check | TC-IF-102-013 (mock) |
| Playback strips relations; comparison keeps them; reset draws `picture` | `graph-labels.test.mjs` |
| **`replay.js` no longer passes `playback: true`** | **nothing** (F-13) |
| No scroll into view | `graph-new-form.test.mjs`, Firefox case of TC-GA-213 |
| New graph button for a guest | TC-GA-213, page and Firefox (3 of 3 runs; see F-17) |
| Old wait in TC-GA-163 with a slow read | errors, the new wait passes |

### New findings

**Minor**

- **F-10 A lone surrogate in an ID still gives a 500 on save and copy-step (files store).** Reproduce as owner on `ctx.one`: `PUT` with one more step whose `id` is `x\ud800y` answers 500; so does `copy-step` with `target` `x\ud800y`. `storage.py` checks writes only, so `get` and `history` raise `UnicodeEncodeError` (the IF-102 mock answers `not_found`). If the same save also changes an earlier step, that step's record gets a new version although the save failed; the graph reads unchanged. Present on `b753f19` too. Destination: core fix with a test.
- **F-11 Refusals and reasons are not clean on other writes (files store).** (a) `POST …/restore` with `reason` `\ud800`, or a save whose `changes[].reason` holds it, answers 200, keeps the version and silently loses its record of changes (`logged: false` on save; route 7 says `before_the_record`). (b) A save that changes one step and has a surrogate or a NUL in a later one answers 422, but the earlier step's record already has a new version (not pinned by the header, so the graph reads unchanged). (b) is older behaviour of the pre-check for NUL. Destination: core fix (check the whole graph and the record first) or accept.
- **F-12 A graph ID with many `:` still breaks later writes with a 500.** Member records are files named `quote("<graph>/<step>") + ".json"`. With limit 80, a context graph of 80 `:` is created, a step ID of 7 characters saves, one of 8 answers 500 (`File name too long`); with the default 64 the break is at 56. Ordinary letters are far from the limit. Workflow graphs not tried with valid steps. Destination: accept, or a core refusal.
- **F-13 No check covers that a playback asks for the relations.** Removing `playback: true` in `graph_app/replay.js:176` passes all node tests and the replay and S1b Firefox modules. The playback part of REQ-GA-217 is checked only by calling `viewer.drawPlayed` directly (`tests/js`, unprotected); the TC-GA-214 scenario does not mention it. Destination: a test through `replay.js`.
- **F-14 With a filter typed, the new graph's entry is not shown.** Reproduce in Firefox: type `cp2` into the filter, create `zz.new`: it is the open graph, its entry stays hidden. REQ-GA-214 (new text) asks for the entry in the visible part of the list. Destination: fix (clear the filter) or narrow the requirement.
- **F-15 A-412 adds a trace error:** `TC-IF-102-013: no test requirement applies to this check (M41)`. Destination: add it to an `Applies to:` line.

**Note**

- **F-16** Records behind the state: row A-412 of the Joint amendments table in `goals/G-V4/goal.md` still reads "not installed" with an empty box, although the patch is installed; it changes IF-102 (frozen at N-0) and EDITPLUS's TC-GA-163, so the agreement is the owner's.
- **F-17** The guest half of the Firefox case does not wait for `/api/v2/me`: with a button that appears 1.5 s late for the guest it still passes. The page test covers the rule.
- **F-18** The range also holds `a29d1746` (`BIBLIOGRAPHY.md`, a README link), which belongs to no finding or requirement of S1b. Its content was not checked.

### Not checked

- Containers and stack tests (the main session runs them): no PostgreSQL side of any check, no `tools/contract_postgres.sh`, no container browser modules, no image with `10119aa`, no `test_deploy_current.py` / `test_delivery_on_stack.py`. F-10 to F-12 were not tried on PostgreSQL.
- The full Python regression; the core's other test files; real models; `tests/smoke`; holdout suites; eval (no eval criterion or model step in this range).
- Who ran the A-412 installer: the commit message and note say the owner approved; I cannot verify it from the repository.
- Lint, types, SAST, secrets and dependency audit; `goal_check.py` and `agent_check.py`; the text of `contracts/IF-104-graph-api.md`.

Probe scripts and logs: `/tmp/claude-1000/s/637550305213/scratchpad/reverify/` (`probes/`, `logs/`, `mutate.py`).

## Second re-verification (2027-01-01)

**Candidate:** `b0fc48b8`. **Base:** `9fa91605`. **Core:** MIA-Kokoro `7203dba` (before `10119aa`).
**Reviewer:** Claude Sonnet (AI, independent verifier). Runs in `git clone`s in the scratch folder, venv `mia312`; `podman` and `docker` were failing stubs on `PATH` for the test modules; containers only for the two PostgreSQL steps named below.

### Verdict proposal

**Verified with accepted deviations.** No blocker, no major. The reproductions of F-10, F-11, F-12 and F-14 no longer reproduce, and F-13 and F-17 are caught now. **F-15 is not resolved** (the trace check has one error more, not one less). F-07 is open for the text A-413 gave REQ-GA-214. New findings F-19 to F-21 are notes.

Proposed by: Claude Sonnet, 2027-01-01.

Accepted by: Mal'Dun Finsterschreck, 2027-01-01

### The findings of the re-verification

Probes: real routes as the owner through the Flask test client, files store, installed core.

| Finding | State | Evidence |
|---|---|---|
| F-10 surrogate in an ID | Resolved | Save with step ID `x\ud800y`: 422 `refused`/`schema`, no file changed. Copy-step with such a target: 404; with such a step name (context and workflow): 422. Reading such a graph: 404. Kept: core `test_graph_create.py` (`LaterWrites`, `StoreIds`), TC-IF-102-014 for reads and delete |
| F-11 refused writes | Resolved for NUL and surrogate | Restore (with differing content) and save with such a `reason`: 422, no file changed. Changed first step with a bad later step: 422, no file changed. A restore that changes nothing still answers 200 and writes nothing. Kept: core tests only (F-20). See F-19 |
| F-12 ID too long | Resolved | Graphs of 80 `:` (context) and `w` + 79 `:` (workflow), limit 80: a step ID at the limit saves with its record, one character more is 422, no file changed; route 8 names it; restore and arrangement work. Too long a graph ID on any route: 404. All seeded graphs that pass their rules read and re-save unchanged (`sample.broken` is refused by its rules, as meant). Kept: TC-IF-102-014, core tests. See F-21 |
| F-13 playback relations | Resolved | `playback: true` removed: 1 test of `graph-replay-play.test.mjs` fails (an unprotected `tests/js` case; no acceptance or Firefox check fails) |
| F-14 filter | Resolved | Filter emptying removed: `graph-new-form.test.mjs` and the Firefox case of TC-GA-213 fail |
| F-15 trace error | **Open** | `trace_check.py --spec-dir specs/mia`: 621 errors on `9fa91605`, 622 on the candidate. TC-IF-102-013 still has "no test requirement applies", TC-IF-102-014 now too. TR-CTQ-027 is in the goal's `test-requirements.md`, the two checks are in `specs/mia/test-spec.md`; a run on the goal folder says TR-CTQ-027 applies to checks in no table. Proposed destination: amendment that names both checks in an `Applies to:` line of `specs/mia/test-requirements.md` |
| F-16 state of A-412, A-413 | Resolved | Both rows read "installed" with the commit; the agreement boxes are empty (the owner's) |
| F-17 guest wait | Resolved for a late answer | Answer to `/api/v2/me` delayed 1.5 s and a button for the guest: the Firefox case fails. A button made by a 1.5 s timer after the answer still passes (no requirement or code does that) |
| F-07 (first verification) | Decided for A-348, A-408, A-412 (D-1092) | A-413 changed REQ-GA-214 again; its Status reads `Approved`, the A-413 note says it is the owner's to confirm |
| F-18 `a29d1746` | Not decided here | Only `BIBLIOGRAPHY.md` (new) and three README lines; no code, test or spec. I found no e-mail address, home path or secret by pattern search. Harmless for S1b |

### Protected material, pin, consistency

- Protected files changed in the range only in `176d6848` (A-413). Applying `A-413.patch` to its parent gives the committed files; the one difference is the `Status` line of the note. `eval/`, `benchmarks/`, `tests/smoke`, `tests/integration`, `stages.yaml`, `deferred.md`, `decomposition.yaml`: unchanged. `tests/js` (not protected) changed in `0559123d`: the kept-filter case was turned round with D-1092.
- Changed checks compared old and new: TC-IF-102-014 is new; TC-GA-213 types a filter and asserts it empty, and its guest half waits longer; the mock refuses more. None is weaker.
- Pin: `requirements.txt`, `requirements.lock`, `core-version.md` (D-1093) and the venv's `direct_url.json` name `7203dba`. The downloaded archive has the locked sha256 `3bd38a0f…c322`. Of the 177 installed files 176 equal the core commit; `commit_constants.py` differs only because the archive writes the commit hash there. `check_core_version.py`: ok.
- REQ-GA-214: `requirements.md`, the model block and the code agree. THR-023 and IF-102 v12 match the code. I saw no new behaviour that no requirement or contract states.
- TR-CTQ-027 (`Draft`): TC-IF-102-014 fails on the files store with the core of `10119aa` (4 errors). TC-IF-102-013 on the earlier core was shown in the previous section and not rerun.
- Model check (`check_sysml_model.py`): OK. `check_sysml.sh`: run by the main session.

### Checks run

| Check | Run | Passed | Failed | Skipped |
|---|---|---|---|---|
| Python test modules without a browser (133: storage, graph, create, replay, config, review and neighbours, IF contracts), 4 at a time | 1220 | 1160 | 1 | 59 |
| `test_checkout_untouched.py` alone, rerun of that failure (first run: certificates and `mia.log` of a fresh clone) | 1 | 1 | 0 | 0 |
| Firefox and chat view modules (7), 2 at a time; S1b module 6 of 6 | 44 | 43 | 0 | 1 |
| `node --test "tests/js/*.test.mjs"` | 448 | 448 | 0 | 0 |
| `node --test` on all `tests/acceptance/**/*.test.mjs` | 175 | 139 | 0 | 36 |
| Core storage and graph test files at `7203dba` (20; `test_graph_create.py` 15 of 15) | 155 | 154 | 1 | 0 |
| `tools/contract_postgres.sh` (IF-102 real sides, IF-411) on a throwaway postgres:16 | 17 | 17 | 0 | 0 |

The skips are not passes. The one core failure is `test_storage_characterization.py` (`SCHEMA_DIR`, an absolute path): it fails the same way with `10119aa` in the same clone.

### Planted defects (scratch copies)

| Defect | Caught by |
|---|---|
| Pre-check of the graph's records before the first write removed | core `test_graph_create.py` only |
| Pre-check of the reasons before the version removed | core `test_graph_create.py` only |
| Length refusal removed | TC-IF-102-014, core tests |
| Surrogate check on reading an ID removed | TC-IF-102-014, core tests |
| `playback: true` removed | `tests/js` (1 case) |
| Emptying of the filter removed | `tests/js`, TC-GA-213 in Firefox |
| New graph button for a guest | TC-GA-213, page and Firefox |
| The same, made by a timer 1.5 s after the login answer | nothing in the Firefox case (see F-17) |

MIA modules tried against the core defects: the two IF-102 suites, `test_storage.py`, `test_graph_api_v2.py`, `test_graph_model_save.py`, `test_graph_record_checks.py`, TC-API create, edit, editplus and the IF-104 v4 suite.

### New findings

**Note**

- **F-19 A change that is too deep or too large for its record is kept without the record.** Reproduce as owner on a context graph: save a step with a field of 60 000 list items, or nested 196 levels deep. Answer 200, `logged: false`, no file in `graph_changes`. The new pre-check leaves depth and size out. REQ-API-040 allows a version without its record and the answer says so; only an extreme request by the owner gets there. Destination: accept, or a core check.
- **F-20 MIA has no check of its own for F-11.** With either pre-check removed from the core, the MIA modules listed above pass; only the core's tests fail. A later core move is therefore guarded for F-11 only if the core's tests run. Destination: accept, or a MIA case by amendment.
- **F-21 A record with a longer ID already in PostgreSQL can no longer be read.** Reproduce on a throwaway postgres:16: append an `arrangements` record with an ID of 300 letters through the backend: `ids` lists it, `get` and `history` say `not_found`. Before, it was readable. The files store never held such IDs, and A-413 decides the refusal; no check of existing data is recorded. Destination: accept, or look once in any database store that is in use.

### Not checked

- `check_sysml.sh` (the main session runs it); container and stack tests, no image with `7203dba`, no `test_deploy_current.py` or `test_delivery_on_stack.py`; PostgreSQL beyond the two steps above (the route probes ran on files only).
- The full Python regression; the core's other 29 test files; real models; `tests/smoke`; holdout suites; eval (no eval criterion or model step in this range).
- Who ran the A-413 installer and pushed the core: the commit messages and D-1093 name the owner; the repository cannot show it.
- Lint, types, SAST, secrets and dependency audit; `goal_check.py`, `agent_check.py`.

Probe scripts and logs: `/tmp/claude-1000/s/768984454790/scratchpad/reverify2/` (`probes/`, `logs/`, `plant.py`, `coreplant.sh`).
