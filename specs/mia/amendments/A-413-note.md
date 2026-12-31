# A-413: the findings of the re-verification of S1b in contract, requirements, checks and threat model (G-V4.CTXQUALITY, slice S1b, 2026-12-31)

Status: proposed (the owner installs it; nothing is installed).
Patch: `specs/mia/amendments/A-413.patch`; installer: `tools/apply_amendment_a413.sh`. Install it after MIA names the core commit with the fix for F-10 to F-12: TC-IF-102-014 is red on `10119aa`.

- From: `verification-report-s1b.md`, re-verification, F-10 to F-12, F-14, F-15, F-17; the owner's answers of 2026-12-31 (D-1092) decide the fixes of F-10 to F-14. This text, and F-15 and F-17, are the agent's proposal. The product changes are not in the patch.
- F-12, IF-102 v12, its mock and TC-IF-102-014: an ID whose percent-encoded form is longer than 250 characters is refused with `invalid`/`schema` on every backend. With `.json` that is the 255 bytes a file name may have. The files store answered with an operating system error, after a part of the graph was written. PostgreSQL could hold longer IDs; it refuses them too, so that the backends stay alike. Letters, digits, `.`, `-`, `_` and `~` count one, `:` and `/` three.
- F-10, IF-102 v12: `get`, `history` and `delete` of an ID no record can have are `not_found`, not an encoding error.
- F-11 needs no contract text (IF-104 already says that a refused request changes nothing); THR-023 now names the order: refused before any record is written.
- F-14, REQ-GA-214 and TC-GA-213: creating a graph empties the filter of the graph list, so its entry is in view. The Firefox case types a filter first; without the page fix it fails.
- F-15, TR-CTQ-027 (Draft): the test requirement of TC-IF-102-013 and 014.
- F-17, TC-GA-213: the guest half waits for the answers on who is logged in before it looks for the button. It fails when the page gives the button to every account.

The Status line of REQ-GA-214 is not touched; with the new text it is the owner's to confirm.
IF-102 is frozen at N-0: row A-413 of the Joint amendments table in `goals/G-V4/goal.md`.
