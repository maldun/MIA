# A-293: the red tests of G-V4.BUILDER, part 2, backend (Plan step 4, 2026-11-29)

Status: **drafted (D-877); for the owner's install.**

- `tests/acceptance/test_builder_workflow.py`: TC-CGB-001 to 004. The skill `context_build` (pipeline `context.build`), converted as RUN's checks convert every skill, stored in a throw-away store and run by Core from it on F-1's scripted model; inputs `{"name", "text", "sha256"}`; the answer is the IF-107 record.
- `tests/acceptance/test_builder_route.py`: TC-API-090 to 095 on `graph_api_v2.create_app(..., build=...)` (the seam: `build(name, data, graph_items, model) -> IF-107 record`), over the Flask test client with owner and guest; the saved form (TC-API-092, 093) follows IF-106 v0 and IF-301 v6, so it runs once CONTEXT is merged (DEP-6).
- Red run on a scratch copy (2026-11-29): every check fails by assertion ("not built yet", 404 for the missing route); TC-API-094 (no manual route) is green from the start, as a guard; `test_doc_check.py` 0 errors; `test_edit_backend.py` unchanged OK with the stub `create_app(..., build=None)`.
- Part 3 (A-294) after CONTEXT's merge into `goal/v4` and of `goal/v4` into `goal/v4.builder`: the editor TC-GA-200 to 208 (hooks in `goals/G-V4.BUILDER/page-interface-note.md`) and TC-CGB-050.
- Install: `bash tools/apply_amendment_a293.sh` (diff), then `--do`; commit as "test: G-V4.BUILDER acceptance tests part 2 (red)".
