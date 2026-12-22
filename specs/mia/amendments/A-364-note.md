# A-364 – TC-IF-410-01..03 get their real side

G-V4.KOKORO.FOLDER T-17. One protected file: `tests/helpers/contract.py`. The suite and its mock are unchanged.

## What changes
`real_subject("IF-410")` returns an adapter around MIA's `accounts_api.AccessCheck` (her accounts, `api_sessions.SessionService`, `accounts.owner_check`, files store in a fresh folder; anna owner, ben not). The reason in `REAL_NOT_READY` follows the convention "unused: real_subject gives ...".
The adapter translates the suite's request `{"account": name}` into a request with that account's session cookie. MIA has one owner, so the suite's `check.owners.add("ben")` moves ownership to ben (golden 3 then asks only ben's write).

## Limit
The suite's `guard` is the mock's: the real side tests MIA's check object, not the web part's judging. That is covered by TC-KOK-003 and `tests/test_graph_web_access.py` (not protected).

## Validity (scratch copy of 188cdcbd, 2026-12-22)
- IF-410: 6 tests OK, nothing skipped (before: 3 skipped). All other contract suites as before.
- Planted `account_of` that answers "anna" for every request: the 3 real tests fail.
