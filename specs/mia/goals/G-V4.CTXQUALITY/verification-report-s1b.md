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
