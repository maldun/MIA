# A-352 – TC-IF-411-03 gets its body (REQ-KOK-008)

G-V4.KOKORO.SEAMS, after T-01 (name space in the Storage layer, commit `909fe24c`). The check was a skipped, empty stub in `tests/acceptance/contract/test_if_411_database_server.py` ("the name space of IF-407 is not in the Storage layer yet"). A-352 is in the owner's block A-350..359 (registered 2026-12-20). Draft staged outside the repository (the deny rules also match a drafts folder under `specs/mia/amendments/A-352/tests/acceptance/**`); the owner copies it, the script installs it.

## What changes (1 file, 1 test)
`test_two_agents_with_a_table_of_the_same_name_keep_separate_records` (TC-IF-411-03, REQ-KOK-008): the `skip` decorator and the empty body go; the body builds the real `Storage` layer (file-path loaded as in TC-IF-102) for agents anna and ben on one throw-away server, each with a `TableSet` holding `memory`, each through its own connection; both write record `m1` with different documents; each reads its own document at version 1, each `memory` lists one record, and a second Storage of anna on a fresh connection reads anna's. It does not fix how the backend spells the name space (IF-407 leaves that to the low-level spec). The other two tests of the file are unchanged.

## Validity (export of the branch head with the draft laid over, throw-away postgres:16, 2026-12-20)
- Real layer: 3 run, OK, none skipped.
- Planted (TableSet.key without the name space): TC-IF-411-03 fails (`({'owner': 'ben'}, 2) != ({'owner': 'anna'}, 1)`); TC-IF-411-01 and 02 stay green. So the check passes and can fail.

## For the owner
1. Copy the staged draft: `mkdir -p specs/mia/amendments/A-352/tests/acceptance/contract && cp <staged path>/tests/acceptance/contract/test_if_411_database_server.py specs/mia/amendments/A-352/tests/acceptance/contract/` (the session hands over the one-line script with the real path).
2. `bash tools/apply_amendment_a352.sh` to look, then `--do` (needs the postgres:16 image local; it never pulls).
3. Commit as "test: TC-IF-411-03 body (A-352)".
