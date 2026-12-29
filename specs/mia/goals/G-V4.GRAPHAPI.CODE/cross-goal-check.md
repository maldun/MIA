# Cross-goal check of CODE (Plan step 2, 2026-12-29)

Searched the protected tests and contracts of every other goal on the line of work for what REQ-CODE-001 to 020 touch: `changed_since_trusted`, the reason text, `trust`, `step_trust`, `trusted_code`, REQ-RUN-017, REQ-API-027 and 028. Static read; no suite run (no code has changed yet, so a run would only show today's green).

| Hit | What it pins | Verdict | Goes into |
|---|---|---|---|
| `tests/acceptance/contract/test_if_104_v2_graph_api.py:293-307` (TC-IF-104-19), `.test.mjs:105-108` | the hostile step is untrusted, `code` true, `changed_since_trusted` false; a loop step false | compatible: REQ-CODE-014 marks only a trusted step whose fingerprint differs | – |
| `tests/helpers/mocks/if_104_v2_graph_api.py:223-224`, `.mjs:255` | `changed_since_trusted` always false; reason "it is in the toolbox" for every known toolbox entry | cannot show a changed step or a stored reason, but is the mock of v2: it stays unchanged beside new v4 mocks (the A-210 pattern; corrected 2026-12-29, D-737). TC-IF-104-19 asserts only that `reason` is a text and the mark false for an untrusted step, so it holds on the real side too | A-260: new v4 mock and suite (Python and JavaScript) with the cases for the mark, the trust route and the reason |
| `contracts/IF-104-graph-api.md:105` | "`changed_since_trusted` always `false` until G-V4.GRAPHAPI.CODE records the trusted content" | prepared for CODE; text changes with the version | A-260 (IF-104 next version) |
| `graph_view_page.test.mjs:268-284`, `graph_editplus_page.test.mjs:623-639`, `tests/js/graph-panel.test.mjs`, `graph-viewer-*.test.mjs` | the left column shows the fields of an untrusted hostile step ("it is not in the toolbox", changed "no", code "yes"); fixtures typed in the test | compatible: an unknown toolbox entry keeps its reason (REQ-CODE-020 speaks of an empty reason of an existing entry only) | – |
| `tests/acceptance/test_graph_run.py:52` (TC-RUN-017), `test_rules_run.py:118` | an untrusted plain transform refuses the run before any node, naming it and its status | compatible: REQ-CODE-006 and 007 apply to code steps (a connection of role `code`) and add a check, they do not change this one | – |
| `tests/acceptance/kokoro/test_kokoro_trust.py` (TC-KOK-012) | `trusted_code` False refuses a trusted transform (`trusted_code_off`) | compatible; CODE adds "no sandbox refuses" (REQ-CODE-009) beside it | – |
| `tests/test_kokoro_parent_behaviour.py:271,319,339`, `tests/test_core_characterization.py:384-386` | the signature and option keys of `Toolbox` (extra argument is a `TypeError`) | **risk for Implement**: step trust must not add an argument or option to `Toolbox`; it is a record and a check of its own | plan.md task note |
| `specs/mia/deferred.md` TD-95 | interim reason text; trigger "the Plan of CODE" has come | closes at CODE's merge (REQ-CODE-020) | A-260 (contract case), TD-95 stays open until then |

Protected tests of other goals that need an amendment: none changed in place; A-260 adds IF-104 v4 files (contract text, mocks, suites) beside the v2 and v3 ones. Nothing else.
