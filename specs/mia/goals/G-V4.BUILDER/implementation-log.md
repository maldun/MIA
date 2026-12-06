# Implementation log: G-V4.BUILDER

Goal: G-V4.BUILDER   Line of work: goal/v4.builder   Supervision: supervised

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 | done | e12db789 | REQ-CGB-029 run (D-882) | items and relations 13 of 13; definitions and facts not reproduced (D-882, D-884) |
| T-02 | done | 7203e68a | TC-CGB-005 to 011, 013 to 016, 052; `tests/test_context_builder.py` | TC-CGB-012 needs `build` (T-03); planted defects below; A-297 installed (a6376982) |
| T-03 | done | 67a818d0 | TC-CGB-012, 017 to 019, 021 to 023 (not the README sample), 025, 026 (not with the warm-up), 046 to 048; `tests/test_context_builder.py`, `tests/test_web_tools.py` | `build`, `flag`, `saved_version`, limits with the time gate, MEASURED/DEFAULTS; `warm_up` (REQ-CGB-044) is in; TC-CGB-017 (edge) and TC-CGB-026 count it as a call and stay red until the owner installs A-298 (drafted); the harness accepts `expect: equal` (finding below); planted defects `defects/t03-record.json`: 9 of 9 caught on a scratch copy with A-298 installed |
| T-04 | done (A-300 installed cc5d4550) | db22117c, 0de96c0a | TC-CGB-001 to 004, TC-CGB-020; `tests/test_context_builder.py` | `skills/context_build.md` (v1, budget steps 4000, seconds 900, no tools), `library/pipelines/context.build/1.json`, 7 `code.*` and 2 `view.*` library nodes calling `context_builder` (`FUNCTIONS`, registered in `core.py` and `common_operations.py`); `build` split into `step_kinds`, `merge_steps`, `record_of`, `_step` into `judge`/`fold`, shared with the workflow. TC-RUN-040, TC-GTB-052 and TC-WFM-186 (the skill set of goal/v4: 15 skills) are red because of the 16th skill until A-300 is installed. No real-model run. |
| T-05 | done (TC-CGB-050 waits for A-301) | 2f524b6f, 423e0900 | TC-CGB-027 to 030; `tests/test_context_builder.py` (ReadStage, 5); TC-CGB-050 green on a scratch copy with A-301 | `read_context` gives `{event, text, items}`; `StoredContexts`, `build_read_context`; `read_context` is an APP_BUILT name of `common_operations`, Core binds it for both runners; library node `code.read_context` v1 (D-941) |
| T-06 | done | 38c526d4, a948bc86 | `test_builder_route.py` 6 of 6, `test_web_app_wiring.py`, `test_web_app_live_store.py` | `graph_api_v2.create_builder_blueprint`; wired in `web_app.py` on the live store with `context_builder.build` over `pipeline_model.chat` (owner, 2026-12-01) |
| T-07 | done | 1663841c | TC-CGB-039 to 043; `tests/test_build_context.py` | `tools/build_context.py` (was a stub): stdlib only, default address `http://127.0.0.1:$MIA_PORT` (8585), result polled every second, login only to the login call; the password is never printed. Feedback slice 1 (owner builds from own files) comes after review. |
| T-08 | done | 418d5744 | TC-GA-200 to 207 (8 of 8); all JS tests 345 of 345; `tests/js/graph-edit-proposed-marked.test.mjs` (4) | `graph_app/` adapter, api, drawing, edit-model, editor, viewer, graph.css; no new page file (`graph-app-files.test.mjs` pins the list); mark shape and build part settled by D-942, A-303 drafted |
| T-09 | done (SMOKE-BUILDER-001 after the merge, D-944; feedback slices open) | 4bc1a53d, 653336d0, ad55d795, 9ce88f74, 598d1799, e599d34a | TC-CGB-049 (Firefox, scripted replies) OK; TC-GA-209 2 of 2; TC-CGB-051 **on the real model** OK (2026-12-01 19:18, image `localhost/mia:g-v4-builder` at e599d34a, MP-light `gemma4:12b-it-qat` on the shared Ollama, `ollama` mapped to the host, D-944; 2 tests, 13 s; log in the session's scratchpad); JS 348 of 348; builder unit and acceptance suites OK | A-304 (the three checks, REQ-GA-209, TC-GA-209) drafted after D-943 and installed; three bugs the drafts found fixed test first; REQ-GA-209 built in `confirmProposed` and approved by the owner (598d1799) |

## Findings
| Finding | Task | Covered by test |
|---|---|---|
| The planted defect "the name check against the chunk instead of the document" (TR-BUILDER-009) is caught by no check: every scripted quote lies in its own chunk | T-02 | TC-CGB-052 edge, A-297 (installed) |
| A reply whose proposal lacks a required field would crash option 1's checks (KeyError); the builder refuses the chunk as bad_reply | T-02 | `tests/test_context_builder.py` |
| `harness.validate` rejected the shipped suite `builder_equiv` (`expect: equal` is no verifier status): `test_every_shipped_suite_is_valid` was red since A-295 | T-03 | `tests/test_harness.py` (existing test), fix: `harness.EXPECTATIONS` |
| Two sample documents were flagged: `system prompt` (narrowed, D-886) and a README quoting an example (A-299) | T-03 | `test_a_text_about_system_prompts_is_not_a_signal`, TC-CGB-023 |
| `_merge` had a branch for equal item names that can never run (`_step` drops them by the stricter `norm`); removed | T-03 | planted defect found it NOT CAUGHT |
| The stored workflow differs from `build` in three ways no requirement covers: it alternates the two steps per chunk (build: all chunks for items, then all for definitions); its time window opens before the warm-up (build: after it) and once per chunk; the step budget 4000 (default 50 would end a long document early) | T-04 | the equivalence run on MP-light (owner's word) and VAL-014 will show if the order matters (D-884) |
| The new skill makes three protected tests on goal/v4's skill set red (15 skills, oracle lists) | T-04 | A-300 |
| No requirement says what the command prints when a file fails without an IF-106 code (server unreachable, an HTTP status without JSON): it prints `refused unreachable (<reason>)` or `refused http_<status>`, exit 1 | T-07 | `tests/test_build_context.py` covers the refused line; a requirement is for the owner to decide |
| The command talks plain http to the web app's loopback port; for a remote or https address pass `--url` | T-07 | none (documented in the module docstring) |
| `test_config.test_every_option_the_code_reads_is_in_the_example` went red with T-04: it took `settings.get("measured")` of `context_builder` for an option of `setup_cfg.json` (found by the full run at 9e4ab6b2) | T-04 | `tests/test_config.py` (NOT_OPTIONS lists `measured`: the settings dict of `build`, a test seam) |
| The run log keeps 200 characters of a step's output (`pipeline._brief`): with `{items, event}` the read stage's event (REQ-CGB-037) is cut off in a real run | T-05 | `ReadStage.test_the_whole_event_is_in_the_run_log`; fix: the event first (D-941) |
| HR-007 says "the latest confirmed version", REQ-CGB-034 "the newest version"; the HLS and plan name the slot `{{context}}` | T-05 | A-302 (wording only) |
| The proposed mark differs: glossary and editor helper `{run, document, hash, passage, original}`, `saved_version` writes `{run, document, sha256, passages, original}` | T-08 | A-303 (the code's shape holds, D-942); the page reads both until A-303 is installed |

| `tools/build_context.py` sent no `Origin`; the real route refused every write (403 `bad_origin`) | T-09 | `tests/test_build_context.py` Origin; TC-CGB-049 |
| A second build of a document added its connections again; the save was refused (`duplicate_connection`) | T-09 | `tests/test_context_builder.py` Saved; TC-CGB-049 |
| The build seam in `web_app.py` (a948bc86) passed the method `pipeline_model.chat` where `build` calls `chat.chat()`, and would have sent the pin `MP-light` as a model name; no test covered the app's wiring | T-06, found in T-09 | `tests/test_context_builder.py` AppWiring, `tests/test_web_app_wiring.py`; TC-CGB-051 builds through it |
| After confirming every item, the connections of a build stayed marked proposed; nothing in the editor could confirm them | T-09 | REQ-GA-209 (D-943), TC-GA-209 |
| The owner's stack reaches the model through `host.containers.internal`; the name `ollama` of TC-CGB-051 does not resolve on the stack network | T-09 | D-944 (podman wrapper), no test change |
Planted defects of T-02 (`tools/plant_defects.py specs/mia/goals/G-V4.BUILDER/defects/t02-checks.json`, 2026-12-01): names compared by case
and spaces only -> TC-CGB-013; quote without normalisation -> TC-CGB-014; item quote without its name -> TC-CGB-015; one relation end only ->
TC-CGB-016; check against the chunk -> NOT CAUGHT before A-297, caught by the A-297 test on a scratch copy.

## Decisions after T-02
- D-884 cache experiment (2026-12-01): the first request after a model load gives a different output than every later one (cold 3 of 3 repeatable, warm 6 of 6); only the restated wording of 4 of 12 proposals differs, quotes and terms are equal.
- D-885 (owner, 2026-12-01, questionnaire, as recommended): (1) a fixed warm-up request before a run's first chunk, proved first on the definitions part of T-01 (scratchpad warmup_proof.py, running); amendment A-298 (REQ-CGB-010/012, call-counting tests).
- D-885 (2): marks of definitions and facts per proposal keyed by (kind, term, quote): amendment A-299 (REQ-CGB-028/029, HR-012, eval-spec, TR-BUILDER-004, TC-CGB-024 and its test).
- Both amendments are drafted after the proof result; until installed, definitions and facts stay unmeasured (D-882).
- T-03 is being built by a subagent without the warm-up call; it is added with A-298.

## Plan amendments
### A-297: TC-CGB-052 checks a quote from another chunk (REQ-CGB-028, REQ-CGB-014, TR-BUILDER-009)
- Found in: T-02
- Problem: TR-BUILDER-009's defect "the name check against the chunk" made no check fail.
- Decision: an edge case of TC-CGB-052 (chunk 2's reply quotes chunk 1); the oracle accepts it.
- Kind: amendment
- Change of the fixed set (M52): tighten
- Evidence: the plant report above; green on T-02's code, red with the defect (scratch copy)
- Status: installed (a6376982, owner, 2026-12-01)
- Patch: `specs/mia/amendments/A-297/`, note `specs/mia/amendments/A-297-note.md`, install `bash tools/apply_amendment_a297.sh --do`

## LLS change log (open requirements, M52)
| Date | Task | Requirement | Change (added, changed, dropped) | Why | Fixed item it still serves |
|---|---|---|---|---|---|

## Stop conditions hit
| Date | Task | Condition | Escalated to | Outcome |
|---|---|---|---|---|
| 2026-12-01 | T-02 | a finding needs a changed protected test | owner | A-297 drafted |
| 2026-12-01 | T-05 | a new interface (the read stage's node and its store) | owner | discussion, D-941; A-301, A-302 |
| 2026-12-01 | T-05 | number blocks used up | owner | D-940 (D-940 to 959, A-300 to 309) |
| 2026-12-01 | T-08 | the mark's shape and the build part differ from the glossary and the note | owner | D-942, A-303 |
| 2026-12-01 | T-09 | checks need new protected tests; a new requirement (connections) | owner | D-943, A-304, REQ-GA-209 |
| 2026-12-01 | T-09 | the stack's model host differs from the check's | owner | D-944 |

## Unspecified behavior (decisions no requirement covers)
| Decision | Where in code | Proposed requirement or amendment |
|---|---|---|
| The ending of a document's name is compared without case (`NOTES.MD` is Markdown) | `context_builder.read_document` | open question for Verify; REQ-CGB-007 names the endings in lower case |
| A reply that does not fit the schema (a missing required field, a wrong type) refuses its chunk as bad_reply, where option 1 ignored a missing list and crashed on a missing field | `context_builder._ask`, `_fits` | covered by REQ-CGB-018 and TC-CGB-017 (edge) |
| The model's reply is read as JSON when the model layer gives text | `context_builder._ask` | none needed (IF-103 mock gives a dict, the real layer text) |
| The build route has its own guard, owner only, also on GET (REQ-API-095); refusal order document, graph, model; runs are daemon threads with state in memory (lost on restart); the record's sha256 is the uploaded bytes' hash; a failed build or refused save gives `failed`, no version; the save goes to the live store, not through the graph copy | `graph_api_v2.create_builder_blueprint`, `web_app.py` | log only (T-06) |
| The read stage's text is one line `[n] <text of the item>` per item, numbered from 1, `""` for none | `context_builder.read_context` | D-941; A-301 documents it in `builder_common.py` |
| The build part sits in the editor's actions row, shown for the current version of a context graph, also without an open session | `graph_app/editor.js` | D-942; A-303 changes the note |
| A proposed item's label also says "proposed", so the state does not rest on the dashed outline alone | `graph_app/adapter.js` | D-942 (kept) |
| The warning comes before the summary; an unflagged run shows the summary and reloads at once; the page polls every 500 ms; a `failed` run or a refused start is shown with its reason in `[data-build-message]` | `graph_app/editor.js` | log only |
| The summary reads `limit: <which> (<n> parts not read)` or `none`, `reasons: <reason> <n>, ...`, unmeasured kinds comma-separated or `none` | `graph_app/editor.js` | log only |
| A field counts as changed against the original only when the item has it and the value differs; `type`, `source`, `proposed`, `passages` are never compared | `graph_app/viewer.js` | log only |
| "Proposed items" in the side panel is hidden while no item is marked; `#confirm-selected` only with a marked item selected, `#confirm-all-proposed` only with any marked item | `graph_app/editor.js` | log only |
| "Confirmed by" is looked up once per opened graph from the record of changes (newest `change_step` whose before has the mark and after lacks it); nothing is shown when the route fails; several selected steps show "N steps" and their ids | `graph_app/viewer.js` | log only |

| TC-CGB-051's real run maps the name `ollama` to the host's Ollama with a podman wrapper (`--add-host ollama:host-gateway`) | the run's command (session scratchpad `podman-ollama.sh`) | D-944; a stack with its own `ollama` service needs no wrapper |
| A graph saved before REQ-GA-209 whose items are all confirmed but whose connections are still marked: `confirmProposed` clears them, but `#confirm-all-proposed` is enabled only while an item is marked | `graph_app/editor.js` | open for Verify (small; the page cannot clear such leftovers) |
| The stored workflow is `context.build@1` in the checks' store, while the run record names `context.build` | A-304 note | open for Verify |

## Feedback slices
- Slice 1 (after T-07) was not held: its protocol `deployment/feedback/builder-slice-1-protocol.md` was never written. Slices 1 and 2 are now one protocol, `specs/mia/deployment/feedback/builder-slices-protocol.md` (2026-12-01), for the owner after Verify or after the merge.

## Decisions
- Option 1's code is copied into `context_builder.py` (not imported from the oracle): the oracle is test material (P11); kind names stay `entity` before the merge so the list equals the oracle's (TC-CGB-052).

## Round 2 (A-306 to A-308, D-945 to D-947)
- REQ-WFM-060 (A-307): `skill_converter.REASON_OF` (nine interface skills keep `UI_REASON`; `context_build`, `context_build_full` are `converted` with "new in G-V4.BUILDER, no earlier form to be equivalent to"; a skill in no table gets form `old` and no reason). Red before: protected `test_a_skill_with_neither_a_record_nor_a_reason_is_named`; now `tests/acceptance/test_skill_conversion.py` 13 OK.
- REQ-CGB-036 (TC-CGB-055): `read_context` rounds the cost up (`-(-n // 4)`; an empty text costs 0). Test `ReadStage.test_the_cost_of_an_item_is_rounded_up` in `tests/test_context_builder.py`, red first.
- REQ-CGB-007 (TC-CGB-056): `Reading.test_endings_of_any_case_and_a_refusal_for_another`, green at once (code lowercases; `read_document` and `node_read_document`).
- REQ-GA-207 (TC-GA-210): `tests/js/graph-edit-proposed-marked.test.mjs`, green at once (editor.js of V-4/V-8). JS level only; the Firefox form is not written.

## T-10 (the fixes after Verify round two: A-312 to A-315, D-949, D-950; 2026-12-05)
- V-15 / REQ-CGB-050 (TC-CGB-059, 060): `pipeline_model._unreachable` also names `RemoteProtocolError` and `ReadError` (shared fix, no retry, D-949). `tests/test_builder_connection_error.py` (red first for the two new names and the route). The run log's status for such a run is `error` (the route's state is `failed`); the test asserts `error` with the sentence of REQ-RUN-003 as its error, where TC-CGB-059 says "the run record is `failed`" (wording only).
- REQ-CGB-048 (TC-CGB-057, IF-107 v1): `context_builder.passage_match(passage, text)`; `judge` rows carry the match, `fold` keeps it parallel to `also`, `_merge` gives each proposal `passage_match` parallel to `passages`. The document side is found by a words regex over the document (whole words first, then inside words, because `check` has no word boundary) and extended over the punctuation stuck to its ends, which gives the `.` of the criterion. `tests/test_builder_quote_check.py`.
- REQ-CGB-049 (TC-CGB-058): `common_operations` wraps the `builder_collect` node (`quote_check_event` in `context_builder`) so a converted run's events hold one `quote_check` event. A run on the old runner (no stored graph) has no `common_operations` events, as for `context_read`; the test runs the stored workflow (`ThrowAwayStore`).
- IF-106 mark: `saved_version.mark` holds `passage_match` (deep copy). REQ-GA-210, 211 (TC-GA-211, 212): `edit-model.sourceOf` returns `passageMatch` (`[]` when absent; the existing REQ-GA-205 test in `tests/js/graph-edit-proposed.test.mjs` got `passageMatch: []`), `viewer.sourceParts` adds `[data-passage-changed]`, `selectConnection` shows `sourceParts(edge)`. `tests/js/graph-edit-passage-changed.test.mjs`. V-17: `tests/test_builder_saved_mark.py` (REQ-CGB-048; item and connection, parallel to `passages`, in `original`, a copy); red when `passage_match` is dropped from `mark`.
- V-20 (A-316 draft, D-951): `_unreachable` also names `ReadTimeout` (TC-CGB-059, red first with a `ReadTimeout` class); the app's client has the read timeout `None` (`communicator.MODEL_TIMEOUT`), so a slow answer never raises it. `passage_match`: the fallback for empty `changes` is removed, unreachable (`raw` is a document slice, so `raw == given` means verbatim); `test_a_changed_passage_always_names_a_change`.
- Versions: the stored workflow's graph, prompts, schemas, tools and budgets did not change (the match and the event are inside existing code nodes), so `WORKFLOW_VERSION` and the skill versions stay.
