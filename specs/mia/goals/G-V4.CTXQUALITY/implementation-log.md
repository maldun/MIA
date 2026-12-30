# Implementation log of G-V4.CTXQUALITY

## Slice S1a

| Date | Task | Commit | Note |
|---|---|---|---|
| 2026-12-20 | T-S1a-01 OpenAlex access | 9b83eb2c | key from the keyring or a 0600 secret file, header only; budget 429 not retried |
| 2026-12-20 | T-S1a-02 search step | a3ed8180 | queries with the core term, two OpenAlex searches per query |
| 2026-12-20 | T-S1a-05 core term | 1182fd32 | review_keywords 4; TC-RCX-012 and TC-RCX-013 red → A-343 (installed, fbe382c6) |
| 2026-12-20 | T-S1a-03 snowball, order, collect | 5f5bb2c6 | at most 200 citing works per seed, as in the experiments |
| 2026-12-20 | T-S1a-04 reader | b3886dd4 | TC-CTQ-024 green on the owner's host (docling-serve-cpu 1.43.0, sha256:9d7a8094…51ad53) |
| 2026-12-20 | T-S1a-06 library and wiring | 3c4af6d5 | owner: steps at top level (review_steps_core.py), the review calls them directly |
| 2026-12-21 | T-S1a-07 deploy | 1459263c | docling in the stack; OpenAlex key as podman secret overlay `deploy/compose.openalex.yaml` (mode "0400" quoted: unquoted YAML gave 0256) |
| 2026-12-21 | T-S1a-07 TC-CTQ-027 | affb0e03 | see the eval runs below |

**Known red, not this goal's:** `tests/acceptance/test_decide_guard.py` and `test_judge_calibration.py` crash on import (`module 'behaviour' has no attribute 'FUNCTIONS'`), the same on the goal's base commit 6f70e86d.

## Merge of goal/v4 after KOKORO (2026-12-26)

- **Merge `97651698`:** `core.py` and `common_operations.py` are `goal/v4`'s stand-ins. `review_search`, `review_snowball`, `review_order` and `read_paper` reach the core through `mia_registrations.parts()`; MIA-Kokoro and its pin are unchanged. Model block regenerated (1150 node requirements), both SysML checks OK.
- **Conversion record `f67be74d`:** `review_core_term` has the form `old` with a reason of its own (new in this goal, revisited in another goal); `test_skill_conversion.py` 13 OK.
- **Results (venv mia312, feedback):** 143 acceptance scripts, red only TC-KOK-017 (below). 2822 unit tests, no red caused by the merge; for this the isolation fix below was applied in throw-away checkouts only. TC-RCX-013 is green again. Trace and agent check: no error that a parent did not have.
- **Open, needs an amendment (owner): TC-KOK-017** (`tests/acceptance/kokoro/test_kokoro_references.py`): `skill/old/review_keywords` and `skill/converted/review_keywords` differ from the reference of the cut (A-351), because REQ-CTQ-054 changed the prompt of `review_keywords` (version 5). The other 35 scenarios are as recorded. Drafted 2026-12-27 as A-345 (`7d8c7089`), not installed.
- **Open, from KOKORO T-24, also on `goal/v4`:** `tests/test_core_characterization.py:50` sets the core's default folders to an empty one at import and never sets them back. In one `unittest discover` process 134 failures and errors were seen, 4 of them the browser modules of the next point. Tried: set the three values in `setUpModule`, restore them with `addModuleCleanup` (not `mock.patch`: scenarios call its `stopall`), call `setUpModule` in `--print` too; digests unchanged, the other modules green. Committed on `goal/v4` as `cc6cdc28` (2026-12-27); merged here with `12a25dfe`.
- **Image:** `localhost/mia:latest` holds an older core (KOKORO F-14), so the browser modules that start it fail. The six affected ones are green with `localhost/mia:dev` (core `7cf20eb`).
- `test_skill_path_doc.py` needs the venv's `bin` first in `PATH` (its examples call plain `python`).

## Slice S1b, page tasks (2026-12-30)

- **T-S1b-04 done (REQ-GA-212, 213, 214, 223):** `graph_app/new-graph.js` (button, form, `createRefusal`), made by the editor for the owner only; `api.js` `createGraph`, `viewer.js` `reloadList` and `areas().graphList`; `ruleText` moved to `edit-panel.js` (no import cycle). TC-GA-213 green; 13 unit tests in `tests/js/graph-new-form.test.mjs` (red first only as a whole module, not one by one). Re-run by the main session: `tests/js` 417, 3 red (A-401, two of A-402); acceptance page tests 94, 2 red (TC-GA-048, TC-GA-214); `test_graph_view_browser.py` red only in TC-GA-033; `test_graph_ctxquality_browser.py` 5 red (TC-GA-215, 216). All of these reds belong to T-S1b-05 to 07. By the implementer: EDITPLUS and CONTEXT browser suites green, EDIT red only in TC-GA-054, REPLAY only in TC-GA-097 (the same on a clean HEAD).
- **Finding, fixed:** Enter does nothing in Firefox in a form with two text fields and no submit button, so Create is a submit button whose click does not submit again (unit test "the Create button does not also submit the form").
- **Behaviour no requirement names (for Verify):** Escape closes the form; the button toggles it and typed text stays; the first editable kind is preselected; the buttons are disabled while the live store is away (REQ-GA-153's rule applied to creating); a list that cannot be read after a create is said in the band.
- **Open:** a new graph can be below the visible part of the list (REQ-GA-214 asks no scrolling); after "stay" on unsaved changes the copy form does not offer the new graph until another graph is opened; `architecture.sysml` does not name the S1b page modules yet (with T-S1b-08).

## Eval runs (dev, real model)

| Date | Check | Versions | Pin | Result |
|---|---|---|---|---|
| 2026-12-21 | TC-CTQ-027, 4 DevOps questions × 3 runs, temperature 0 | review_keywords 4, review.keywords@4 | MP-light gemma4:12b-it-qat 38044be4… | FAIL: 0 of 12 "DevOps", 12 of 12 "DevOps capabilities"; the four outputs proposed as eval cases (`eval-drafts/core_term.jsonl`, to be labelled by the owner); the owner chose to sharpen prompt and requirement |
| 2026-12-21 | TC-CTQ-027, same | review_keywords 5, review.keywords@5 | MP-light gemma4:12b-it-qat 38044be4… | PASS: 12 of 12 "DevOps" |
| 2026-12-21 | TC-CTQ-027, same | review_keywords 5 + review_core_term 1 (second look and code check, 12ba93a5) | MP-light gemma4:12b-it-qat | PASS: 12 of 12 "DevOps", 175 s; the run does not say how often the code fallback acted, and the four questions cannot show a gain over @5 (owner's wider eval cases needed) |
| 2026-12-21 | screening spike on 34 gold + 132 negatives (tune half), review_abstract 2 + code age check (`_check_age`, D-1018) | review_abstract 2, review.abstract@2 unchanged | MP-light gemma4:12b-it-qat | recall 25 to 29 of 34 on q1 alone, 33 of 34 over Q1 to Q4; precision about 56% on the owner's labels (30 sampled false includes); sharper grade text and facet checklist tried, no gain, not landed; see `screening-step2-result.md` |
| 2026-12-21 | TC-CTQ-028, live OpenAlex, at least 45 of 102 gold studies within the first 800 (HR-030), run by hand at 20:06 (the scheduled 17:15 run did not happen) | shared search steps of S1a, commit e911be14 | none (no model) | PASS (OK, 465 s); the test does not print the count; OpenAlex spend of the day $0.1982 of $1; log `~/.local/state/mia-live/ctxquality/search/tc-ctq-028-2026-12-21.log` |
| 2026-12-21 | TC-CTQ-028 again with the venue tie-break in OrderStep (REQ-CTQ-040 change log, D-1018); offline choice first: search_experiment6, tuning half within 800 34 against 32 of 51 | shared search steps + VenueStep, uncommitted at the run | none (no model) | PASS (OK, 540 s); OpenAlex spend of the day $0.4508 of $1 in total; log `~/.local/state/mia-live/ctxquality/search/tc-ctq-028-venue-2026-12-21.log` |
| 2026-12-21 | TC-CTQ-028 with the count printed (`spikes/measure_search.py`, same inputs, steps run one by one, whole gold of 102, no split looked at); order with and without the venue tie-break on the same candidates | shared search steps + VenueStep | none (no model) | today's order **48 of 102** within the first 800, with the tie-break **54 of 102** (7 gained: refs 4, 52, 64, 72, 78, 84, 125; 1 lost: 116); 11858 candidates, venue values for 11276; paired sign test 7 to 1: p = 0.035 one-sided (the direction was pre-declared), 0.070 two-sided; day's OpenAlex spend $0.6728 of $1; log `~/.local/state/mia-live/ctxquality/search/measure-search-2026-12-21.log` |

## Verification findings (S1a)

- **F-01 fixed (2026-12-27):** works of other sources are marked `external` in `SearchStep`; neither the `openalex_id:` filter of `VenueStep` nor the `cites:` filter of `SnowballStep` asks OpenAlex for them. Test first: `tests/test_review_steps_snowball.py` `OtherSources` (red with two 400 answers, then green). Such a seed still gets no citing works: resolving its DOI to an OpenAlex id would be a new step. F-05 (same work from two sources) is unchanged.
- **F-03 fixed (2026-12-27):** the reader's fallback reason is kept per work (`reader_fallback` in the run's report, which is the kept record) and named in the full report's list of screened works; the chat's end message is unchanged. Test first: `tests/test_review_stages.py` `TestReaderFallback` (red with an empty record, then green). The `.tex` file does not show it.
- **F-04 fixed (2026-12-27):** `code.review_snowball@2` also returns the venue citedness (it already reads the web) and `code.review_order@2`, which reads none, counts it, as `collect()` does. Workflows `review.search@2` and `ctxquality.corpus@2`; their version 1 files are removed (never on goal/v4 or master), because TC-CTQ-023 wants one step version across all workflow files. Test first: `tests/test_review_order_venue.py` `LibraryPathOrder` (red: W1, W2 against W2, W1; then green).
- **F-02 hardened (2026-12-27):** the `docling` service is on an internal network `reader` shared with `mia` only (no route out), with no capabilities, `no-new-privileges`, 8 GB memory and 512 processes. Measured on the pinned image with these limits: 20 of 20 sample PDFs converted, slowest 56 s, memory peak 4.6 GB, 62 processes; a direct IP connection gives "network unreachable"; a client on both networks still reaches the internet. Test first: `tests/test_compose_stack.py` `test_the_pdf_reader_is_shut_in`. Open: the threat model has no entry for this boundary (owner, amendment); a Docling started by hand on localhost:5001 is not shut in.
- **N-06 fixed (2026-12-27, from the re-verification):** `tests/test_deploy_current.py` removes every network of its projects, not only `_default`, and fails when one is left (red with `mia-livetest-*_reader`, then green). `test_delivery_on_stack.py` does not leak (`podman-compose down` removes the networks). The two empty `_reader` networks of this session's runs were removed.
