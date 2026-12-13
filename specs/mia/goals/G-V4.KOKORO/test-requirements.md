# Test requirements: G-V4.KOKORO

**Test spec:** `test-spec.md`   **Status:** Draft (Plan step 4, A-321, 2026-12-13; written by the agent for the owner's review by group)

At the Plan gate TR-KOKORO-001 to 007 go into the protected `specs/mia/test-requirements.md` (new section at the end, groups as rows of its `## Groups` table), through an owner's script, as for the earlier goals.

**Catalog:** the repository has no test-requirement catalog (`test-requirements-catalog.md`), so no item is adopted.

<!-- Requirements on the checks, apart from the product requirements: under which conditions a measurement counts. -->

## Groups
| Order | Group | What it covers | Test requirements |
|---|---|---|---|
| 1 | EX | Exact values the contract checks expect, signed off as a group | TR-KOKORO-001 |
| 2 | DA | The mocks and the data the checks run on | TR-KOKORO-002, TR-KOKORO-007 |
| 3 | EP | Entry points: mock side and real side of each suite, the reference database server, the turn-order wait | TR-KOKORO-003, TR-KOKORO-004, TR-KOKORO-006 |
| 4 | CR | Ability to fail of the interface checks | TR-KOKORO-005 |

### TR-KOKORO-001 – Exact values
- Applies to: TC-IF-406-01, TC-IF-406-02, TC-IF-406-03, TC-IF-406-04, TC-IF-407-01, TC-IF-407-02, TC-IF-407-03, TC-IF-407-04, TC-IF-408-01, TC-IF-408-02, TC-IF-408-03, TC-IF-408-04, TC-IF-409-01, TC-IF-409-02, TC-IF-409-03, TC-IF-409-04, TC-IF-410-01, TC-IF-410-02, TC-IF-410-03, TC-IF-411-01, TC-IF-411-02, TC-IF-411-03
- Requirement: REQ-KOK-018
- Group: EX
- Kind: unit
- Text: The expected values of the contract checks shall be exact: version numbers, counts, status codes, error codes, the plain sentence of an unreachable model server, and the names of the records, compared as whole values; the only tolerance is the 3 s wait of TC-IF-411-01.
- Rationale: every outcome is a number, a code, a word or an equality; a check that accepts a range cannot show that two agents kept their records apart.
- Credibility aspect: reference accuracy
- Verified by: known answer (the golden examples of IF-406 to IF-411)
- Status: Draft

### TR-KOKORO-002 – Fidelity of the mocks
- Applies to: TC-IF-406-01, TC-IF-406-02, TC-IF-406-03, TC-IF-406-04, TC-IF-407-01, TC-IF-407-02, TC-IF-407-03, TC-IF-407-04, TC-IF-408-01, TC-IF-408-02, TC-IF-408-03, TC-IF-408-04, TC-IF-409-01, TC-IF-409-02, TC-IF-409-03, TC-IF-409-04, TC-IF-410-01, TC-IF-410-02, TC-IF-410-03
- Requirement: REQ-KOK-001
- Group: DA
- Kind: setup
- Text: Each mock of IF-406 to IF-410 shall do what its contract says and name in its header what it does not do (no real model, no files, no HTTP, no real validation rules); the replies of the scripted model come from a list, and the token counts are an estimate of characters divided by 4.
- Rationale: a mock that is looser than its contract proves nothing at stage 1; one that is stricter hides a defect of the real provider at stage 2. The same suite runs on both, so a difference shows at stage 2.
- Credibility aspect: stand-in fidelity
- Verified by: inspection (the mock against its contract) and the same suite on the real provider at stage 2
- Status: Draft

### TR-KOKORO-003 – Mock side and real side of each suite
- Applies to: TC-IF-406-01, TC-IF-406-02, TC-IF-406-03, TC-IF-406-04, TC-IF-407-01, TC-IF-407-02, TC-IF-407-03, TC-IF-407-04, TC-IF-408-01, TC-IF-408-02, TC-IF-408-03, TC-IF-408-04, TC-IF-409-01, TC-IF-409-02, TC-IF-409-03, TC-IF-409-04, TC-IF-410-01, TC-IF-410-02, TC-IF-410-03
- Requirement: REQ-KOK-001
- Group: EP
- Kind: setup
- Text: Every check of IF-406 to IF-410 shall run twice, on its mock (stage 1, must pass) and on the real provider (stage 2); a real side that stays skipped after the provider is integrated shall count as a failure, and every skip shall name its reason.
- Rationale: the contract suites are the guard of the seams: SEAMS is not finished while a real side is skipped (the real-side reasons are removed when SEAMS builds the provider).
- Credibility aspect: validity domain
- Verified by: inspection (REAL_NOT_READY in `tests/helpers/contract.py`; the stage report of the goal)
- Status: Draft

### TR-KOKORO-004 – The reference database server of IF-411
- Applies to: TC-IF-411-01, TC-IF-411-02, TC-IF-411-03
- Requirement: REQ-KOK-013
- Group: EP
- Kind: setup
- Text: The IF-411 checks shall run on a throw-away postgres:16 from the local image (data on tmpfs, a random local port, psycopg 3, the address in `MIA_TEST_DATABASE_URL`), shall never pull an image, and a skipped IF-411 check shall count as a failure at stage 3.
- Rationale: IF-411 is what the core relies on from the real server; a fake server would show nothing. The set-up is that of `tools/contract_postgres.sh`.
- Credibility aspect: reference accuracy
- Verified by: inspection (the set-up against this text) and the stage 3 run
- Status: Draft

### TR-KOKORO-005 – Ability to fail
- Applies to: TC-IF-406-01, TC-IF-406-02, TC-IF-406-03, TC-IF-406-04, TC-IF-407-01, TC-IF-407-02, TC-IF-407-03, TC-IF-407-04, TC-IF-408-01, TC-IF-408-02, TC-IF-408-03, TC-IF-408-04, TC-IF-409-01, TC-IF-409-02, TC-IF-409-03, TC-IF-409-04, TC-IF-410-01, TC-IF-410-02, TC-IF-410-03, TC-IF-411-01, TC-IF-411-02, TC-IF-411-03
- Requirement: REQ-KOK-008
- Group: CR
- Kind: setup
- Text: Each contract check shall fail on a planted defect of its mock (a mock that shares state between two builds, accepts a clashing table, lets a proposed item be read, serves a background call first, lets a non-owner write, or lets a second writer of one version through); the list of planted defects is kept with the checks and run with `tools/plant_defects.py` in Verify.
- Rationale: a check that cannot fail proves nothing (the same rule as for the earlier goals).
- Credibility aspect: validity domain
- Verified by: planted defect (the list, run in Verify)
- Status: Draft

### TR-KOKORO-006 – The turn-order check waits for queue state
- Applies to: TC-IF-409-03
- Requirement: REQ-KOK-022
- Group: EP
- Kind: setup
- Text: TC-IF-409-03 shall wait for the queue state (one background and one chat call waiting) and not for a fixed time, within at most 3 s, and shall pass 20 runs in a row.
- Rationale: a wait on time would make the check flaky; 20 runs is a guess to be settled by the first run (a statistical check of the stage ladder is not needed because the check is deterministic once the state is reached).
- Credibility aspect: repetitions and seeds
- Verified by: repetition (20 runs, Verify)
- Status: Draft

### TR-KOKORO-007 – No real model and no network in the interface checks
- Applies to: TC-IF-406-01, TC-IF-406-02, TC-IF-406-03, TC-IF-406-04, TC-IF-407-01, TC-IF-407-02, TC-IF-407-03, TC-IF-407-04, TC-IF-408-01, TC-IF-408-02, TC-IF-408-03, TC-IF-408-04, TC-IF-409-01, TC-IF-409-02, TC-IF-409-03, TC-IF-409-04, TC-IF-410-01, TC-IF-410-02, TC-IF-410-03, TC-IF-411-01, TC-IF-411-02, TC-IF-411-03
- Requirement: REQ-KOK-001
- Group: DA
- Kind: setup
- Text: The contract checks at stage 1 shall use no real model, no model server and no network; IF-411 shall use only the local throw-away server.
- Rationale: the checks must run anywhere, and a real model never decides a contract (D-882, D-884, D-885).
- Credibility aspect: measurement conditions
- Verified by: inspection (the imports and sockets of the checks)
- Status: Draft

