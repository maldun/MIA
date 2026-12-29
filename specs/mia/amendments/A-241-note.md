# A-241: IF-302 v16, the `migrate` record of changes (G-V4.GRAPHSTORE.MIGRATION Plan, 2026-11-28)

Status: **drafted (D-561 (2), D-565); for the owner's install and approval.** IF-302 is not in G-V4's Frozen table; its only consumer is N-3.1 (the storage layer validates through it).

- From: D-561 (2): the move records for each new graph version the old record and version it came from, so that a snapshot taken before the move still restores after the old records are removed (A-240), and the old author and time stay readable.
- Text: `A-241/IF-302-record-tables.md` (v16): the kind `migrate` beside `editor`, `derived`, `restore`; exactly one entry `{n, op, source_table, source_id, source_version, source_author, source_time}`; `from_version` 0 allowed for version 1; golden example 6; the version row. The records of v15 keep their answers.
- Requirement: REQ-RTB-040 (goal `requirements.md`, group IF); used by REQ-WFM-205, 207, 208, 225.
- Comes with step 4: the suite row TC-IF-302-15 in `tests/acceptance/contract/test_if_302_record_tables.py`, staged in `A-241/tests/`, installed by the owner's script with A-240.
