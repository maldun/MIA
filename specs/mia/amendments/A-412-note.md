# A-412: the findings of Verify S1b in contract, requirements, checks and threat model (G-V4.CTXQUALITY, slice S1b, 2026-12-31)

Status: proposed (the owner installs it; nothing is installed).
Patch: `specs/mia/amendments/A-412.patch`; installer: `tools/apply_amendment_a412.sh`. Install it after MIA names the core commit with the surrogate check: TC-IF-102-013 is red on `b753f19`.

- From: `verification-report-s1b.md`, F-01 to F-05, F-08, F-09; the owner's answers of 2026-12-31 (D-1090). The product changes are not in the patch.
- F-01, REQ-API-111 and TC-API-105: `graph_id_max_chars` is at most 80; 81 stops the start. The question to the owner named 83. Measured since: at 83 the graph is stored but its record of changes is lost without an error, because its file name `quote("<ID>/<version>") + ".json"` is longer than 255 bytes. 80 leaves room for a version of 7 digits.
- F-02, IF-102 v11, its mock and TC-IF-102-013 (a new suite file: `test_if_102_storage.py` must stay identical to `goal/v4`, TC-GTB-045; `tools/contract_postgres.sh` runs both): a text with a lone surrogate is refused with `invalid`/`schema`, as a NUL is. The create route then answers 422 `refused`, which IF-104 v4 has already ("a record check refuses it"). It holds for every write, not only for the create route.
- F-03, REQ-GA-217: the text says that a playback keeps the relations, a changed connection with its change word behind it, and that a comparison shows change words only (as today).
- F-04, TC-GA-213 and TR-CTQ-022: one case in Firefox on the real backend. It fails without the scroll fix (entry 207 px below the visible part).
- F-05, TC-GA-163 (EDITPLUS) and the S1b browser module: the wait after opening a graph also asks that this graph is the open one. With the read delayed by 800 ms TC-GA-163 fails with the old wait and passes with the new one. The assertions are unchanged.
- F-08, THR-023: the entry for the create route (Draft).
- F-09, REQ-GA-214: the entry of a new graph is brought into the visible part of the list.

The Status lines of REQ-API-111, REQ-GA-214 and REQ-GA-217 are not touched; with the new texts they are the owner's to confirm, as those of REQ-API-107 (A-408) and REQ-GA-215 (A-348).
IF-102 is frozen at N-0 and TC-GA-163 belongs to EDITPLUS: row A-412 of the Joint amendments table in `goals/G-V4/goal.md`.
