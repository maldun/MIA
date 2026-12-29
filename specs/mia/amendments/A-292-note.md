# A-292: the red tests of G-V4.BUILDER, part 1, and the test requirements (Plan step 4, 2026-11-29)

Status: **drafted (D-871 to D-875); for the owner's review and install.**

- `specs/mia/goals/G-V4.BUILDER/test-requirements.md`: TR-BUILDER-001 to 010 (approved by group, D-871).
- Helpers: `builder_fixtures.py` (F-1 with its scripted model, the red-team documents and a compromised model, a small PDF writer for F-6 to F-8, a fake clock and store, G-5 with its hand count), `builder_http.py` (the IF-106 mock over HTTP for the command), `builder_oracle/` (spike C's `option1.py`, `option_df.py`, `checks.py` and the 13 sample documents, copied unchanged from `spike/builder-samples` at `3bebc69f`).
- Tests: `builder_common.py` names the interface of `context_builder` the tests fix; `test_builder_steps` (TC-CGB-005 to 012, 052), `_checks` (013 to 019), `_limits` (020 to 023, 025, 026), `_reading` (027 to 030), `_command` (039 to 043), `_red_team` (044 to 048).
- Red run on a scratch overlay (2026-11-29): 136 `NotImplementedError` and 7 assertion failures, no import error; `test_doc_check.py` 0 errors. The expected values of the checks were recomputed with the oracle (P11): all agree.
- Stubs committed on the line (not protected): `context_builder.py`, `tools/build_context.py`; `pypdf==7.2.0` in `requirements.txt` and the venv.
- Part 2 follows after CONTEXT's merge: TC-CGB-001 to 004 (the stored workflow), TC-API-090 to 095 (the route), TC-GA-200 to 207 (the editor), TC-CGB-024 (the equivalence on the real models), TC-CGB-049 to 051, SMOKE-BUILDER-001.
- Install: `bash tools/apply_amendment_a292.sh` (diff), then `--do`; commit as "test: G-V4.BUILDER acceptance tests part 1 (red)".
