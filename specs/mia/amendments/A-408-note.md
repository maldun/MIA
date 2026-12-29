# A-408: the ID rule of the create route is a safe character set (G-V4.CTXQUALITY, slice S1b, 2026-12-29)

Status: installed, approved by maldun. Patch: `specs/mia/amendments/A-408.patch` (8 files); installer: `tools/apply_amendment_a408.sh`.

- From: the owner's decision D-1084 (2) of 2026-12-29: the ID rule of REQ-API-107 (64 characters, no slash, not `.` or `..`) left gaps in the real stores. The files store makes a file name from the ID with `quote(id, safe="") + ".json"`, so a non-ASCII ID can exceed the 255-byte file-name limit (a 500 instead of a refusal); a NUL breaks PostgreSQL text; a lone surrogate breaks the encoder.
- New rule: an ID is a text of 1 to `graph_id_max_chars` (default 64) characters, each one of ASCII letters, digits, dot, dash, underscore, colon, and it is not "." or ".." ("a..b" stays an ID). Everything else, including non-ASCII, spaces, slash, NUL and lone surrogates, is 422 `invalid` with `detail: "id"`.
- Amends A-400 (IF-104 v4, a joint amendment at G-V4: IF-104 is frozen there, D-368). It changes the contract's rule paragraph, one error row and golden 19, so the owner's agreement on A-400's row covers it only if the owner says so.
- Approver: a named person; `tools/apply_amendment_a408.sh --do --approved-by "<name>"` refuses to run without one.

## It changes an approved requirement text
REQ-API-107 (`specs/mia/goals/G-V4.CTXQUALITY/requirements.md`, Status Approved) gets a new Text, Rationale and Acceptance criterion. Its Status line is not touched; the History line ends "revised by A-408; Status for the owner to set". The owner decides whether the Approved Status stands.

## What it changes
1. `contracts/IF-104-graph-api.md` (v4): the ID rule paragraph; the error row of route 15; the line "Not in v4" (the set is the whole rule, the store need not check more); golden 19 (refused: `"a b"`, `" "`, `"ä"`, a NUL inside, the lone surrogate U+D800 sent as the JSON escape `"\ud800"`; accepted: 64 times `a`, `"a..b"`, `"a_b"`, `"a:b"`; the slash and 65 characters stay refused); a version-history row.
2. Mocks `tests/helpers/mocks/if_104_v4_graph_api.py` and `.mjs`: the ID check is a full match of `[A-Za-z0-9._:-]+` (the Python mock uses `fullmatch`, so a trailing newline does not pass), then the length, then `.` and `..`.
3. Contract suites `tests/acceptance/contract/test_if_104_v4_graph_api.py` and `.test.mjs` (TC-IF-104-37): the new refused and accepted IDs.
4. `tests/acceptance/test_create_backend.py` (TC-API-104): the same IDs against the real backend, and a 64-times `ä` ID (about 390 characters once quoted: the file-name case).
5. `specs/mia/goals/G-V4.CTXQUALITY/requirements.md`: REQ-API-107. `test-spec.md`: TC-API-104 and TC-IF-104-37 (text), and the fixture row of the ID rule.

## Not changed
- `specs/mia/goals/G-V4.CTXQUALITY/test-requirements.md` and `specs/mia/test-requirements.md`: no test requirement names the old rule (searched for slash, `a/b`, `a..b`, 64 characters).
- TC-API-105 (the ID limit as an option): its IDs are letters only and stay valid.
- The core (MIA-Kokoro): the create route and this rule are written there (D-1084 (1)); the red tests here say what it must do.

## Checks run before this proposal (scratch copy of the tree, no model)
- `git apply --check` of the patch on the worktree: clean.
- `node --test tests/acceptance/contract/test_if_104_v4_graph_api.test.mjs`: 4 mock cases pass (including the new IDs), 3 real cases skipped as before.
- `test_if_104_v4_graph_api.py`: the 3 mock cases pass; the 6 real cases are red for the right reason (405, the route is not built yet), as before the patch.
- `test_create_backend.py`: red for the same reason (405).

## Open for the owner
- Whether the A-400 agreement row covers this change (it amends A-400's contract text).
- Status of REQ-API-107 after the revision (see above).
- Whether the length limit counts characters (as written) or UTF-8 bytes: with the ASCII-only set the two are equal.

## Install
Look: `bash tools/apply_amendment_a408.sh`. Install: `bash tools/apply_amendment_a408.sh --do --approved-by "<name>"`.
