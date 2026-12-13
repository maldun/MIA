# A-324 – red behaviour checks of G-V4.KOKORO (first part)

Plan step 4. Draft in `specs/mia/amendments/A-324/`, installed by `bash tools/apply_amendment_a324.sh --do` (new files only; nothing installed changes).

## What it adds (4 files)
| File | Checks | Fails today because |
|---|---|---|
| `tests/helpers/kokoro_core.py` | helper: finds the core (flat in SEAMS, `mia_kokoro` after FOLDER), the scripted model, the hello agent's six steps, the import scan | – |
| `tests/acceptance/kokoro/test_kokoro_core_services.py` | TC-KOK-001, 002 (two tests: shared records, notice), 007, 018 | no `kokoro_setup` / `agent_registry` (SEAMS T-02) |
| `tests/acceptance/kokoro/test_kokoro_edit.py` | TC-KOK-004, 005 | no `graph_edit` (T-03), no set-up (T-02) |
| `tests/acceptance/kokoro/test_kokoro_scan.py` | TC-KOK-006 (the core imports nothing of MIA, no web module, no Flask outside the web part) and its plants (the scan fails on four planted imports) | 9 real violations: `core`, `common_operations`, `harness` (x4) import MIA modules, `storage` imports `chat_log` and `record_tables`, `workflow_library` imports `graph_api_v2`. The plants test is green now. |

A missing part is a failed check with the part and its task named (`need`), never an ImportError.

## Validity, run on the prototype export (`prototype/g-v4.kokoro` code with today's protected tests)
- TC-KOK-004, 005 green: the same change gives the same result as a route and a core call; the library restores without a web module. The checks can pass.
- TC-KOK-006 green on the prototype's seams (the package-less scan finds nothing there) and red on this branch: it can fail.
- TC-KOK-007, 018 green; TC-KOK-002 (shared records) green.
- **TC-KOK-001 red on the prototype, as it must be:** the prototype still sets module variables (`DEFAULT_AGENT`, listeners). That is D-973.
- **TC-KOK-002, the notice (REQ-KOK-014) red on the prototype:** two services on one files store do not hear each other's graph saves (each opens its own backend, the files store has no bus between them). Decided by the owner 2026-12-14, see below.

## Not in A-324: checks that cannot be written yet
| Check | Missing | Needs |
|---|---|---|
| TC-KOK-003 graph web part keeps no accounts | how the web part takes the agent's check (the signature of the new `create_app`, IF-410 only gives the two functions) | an interface decision (IF-104 v4 or IF-410 v2) |
| TC-KOK-008 MIA's defaults | the list of MIA's words in the core (finding 6 names couplings, not words) | the list, from a scan of the core's strings |
| TC-KOK-009 core tests run without MIA | which tests are the core's own | the list, when FOLDER moves them |
| TC-KOK-010, 011, 017 | recorded references from before the separation (store reading, replay corpus, OC-1 corpus) | a recording run on `goal/v4` at the cut (own amendment, after the corpus is counted, TR-KOKORO-008) |
| TC-KOK-012 trust rules, trusted code switched off | the name of the setting that switches trusted code off, and how a transform is run by an agent | an interface decision (IF-406 setting) |
| TC-KOK-013 description and its examples | the place and exact words of the description | FOLDER (the description is written then) |
| TC-KOK-015 quality gate | the configuration files of DEP-5 | the quality baseline amendment |
| TC-KOK-016 one version named | MIA's dependency file (exists at REPO) | REPO |
| TC-KOK-014, 019 | a person (once, in Verify) | – |

## Decisions of the owner, 2026-12-14 (questionnaire; the D block is used up, so no D number yet: record them under the next block)
1. **Notices on the files store:** services built on the same data folder in one process share one in-process notice bus; REQ-KOK-014 stays as approved, the test of TC-KOK-002 stays as written. SEAMS T-02 builds the bus.
2. **How the graph web part gets the agent's check:** `create_app` takes one `AccessCheck` object (`account_of`, `is_owner`) in place of `accounts_store` and the handed-in `owner_check`; MIA passes hers. Needs IF-410 v2 and IF-104 v4 (contracts) and so one more amendment (A-325) before TC-KOK-003 can be written.
3. **Trusted code off:** the setting `trusted_code` of `build()` (default `True`, MIA unchanged); `False` refuses every trusted transform of that agent. Needs IF-406 v2 (contract), same amendment A-325, before TC-KOK-012 can be written.

## Next
- A-325 (contracts and suites): IF-410 v2 and IF-104 v4 (the `AccessCheck` argument), IF-406 v2 (`trusted_code`), their mocks and suites, then TC-KOK-003 and TC-KOK-012 as red tests (A-326).
- The lists TC-KOK-008 and 009 need (MIA's words in the core, the core's own tests) come from a scan and from FOLDER.
