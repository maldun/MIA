# Test specification: Record tables (N-3.3)

**Requirements:** specs/mia/nodes/N-3-database/nodes/N-3.3-memories-history-feedback/requirements.md   **Status:** Draft (Plan for node N-3.3, 2026-10-25)

Tests of this part alone against the mocks of its neighbours: unit tests with plain data, no database. The interface IF-302 is tested by its contract suite against the mock and the real part. Stages (M27): 1 = commit gate, under 2 minutes; 2 = up to 10 minutes; 3 = up to 30 minutes.

## Test cases

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
| --- | --- | --- | --- | --- | --- | --- |
| TC-RTB-001 | REQ-RTB-001 | Unit | 1 | definitions() of the Record tables | the 15 tables history, memory, votes, tasks, memos, accounts, presets, gestures, runs, source_trust, cases, behaviours, workflow_meta, reports and skill_runs (D-161, A-141); all versioned; deletable exactly history, memory, tasks, memos, skill_runs | exact |
| TC-RTB-002 | REQ-RTB-002 | Unit | 1 | validate(runs, doc) for a complete run result and for four documents each lacking one of workflow, workflow_version, model_pin, benchmark_version | None for the complete one; rule schema with the missing field named for each of the four | exact |
| TC-RTB-003 | REQ-RTB-003 | Unit | 1 | validate(votes, doc) for the four categories with value 1 and -1, for category mood, for the values 5, 0, 1.0, -1.0 and True, and for a document lacking each required field in turn | None for the eight valid combinations; rule category for mood; rule schema, detail value, for each wrong value; rule schema with the missing field named for each document lacking one (D-161) | exact |
| TC-RTB-004 | REQ-RTB-004 | Unit | 1 | validate(memory, doc) with and without source; definitions() | without source: rule schema, detail source; memory is deletable | exact |
| TC-RTB-005 | REQ-RTB-005 | Unit | 1 | validate(tasks, doc) and validate(memos, doc) for text with newlines, tabs, quotes, non-ASCII characters and 20,000 characters; the document compared before and after | None; the document is equal before and after (validation changes nothing); a document without text gives rule schema | exact |
| TC-RTB-006 | REQ-RTB-006 | Unit | 1 | definitions() entry source_trust | versioned, not deletable | exact |
| TC-RTB-007 | REQ-RTB-007 | Unit | 1 | definitions() entry skill_runs and validate(skill_runs, doc) for a complete run record and for six documents each lacking one required field | versioned and deletable; the complete one accepted; each incomplete one is rule schema with the missing field as detail | exact |
| TC-RTB-008 | REQ-RTB-008 | Unit | 1 | definitions() entry transform_meta and validate(transform_meta, doc) for a complete record, for two documents each lacking one required field and for documents with an unknown trust or lifecycle value | versioned and not deletable; the complete one accepted; each bad one is rule schema with the field as detail | exact |
| TC-RTB-009 | REQ-RTB-009 | Unit | 1 | definitions() entry transforms and validate(transforms, doc) for a complete record, for records with an empty, a null and a missing code, for two documents each lacking one required field and for documents with an id that is empty or not text and a version of 0, -1, true, 1.0, 1.5, "1" or null | versioned and not deletable; the complete one and the three code variants accepted; each bad one is rule schema with the field as detail | exact |

Contract test cases of IF-302: TC-IF-302-01 to the last of the suite (listed in the root `test-spec.md`).

## Assumptions (checked in validation)

- ASM-N3-005: the required fields of the record tables are the ones of `contracts/IF-302-record-tables.md`; other fields are kept as given.

## Scenarios (G-V3.PANEL, TC-RTB-007; the older checks of this file have none yet)

### TC-RTB-007 – Skill runs stored
- Verifies: REQ-RTB-007
- Given: the Record tables with the table skill_runs of IF-302 v8 (proposed) and a run record with run, skill, skill_version, account, started and state
- When: definitions() is read; the record is validated; then six copies, each lacking one of the six fields, are validated
- Then: skill_runs is versioned and deletable; the complete record is accepted; each incomplete copy is refused as rule schema naming its missing field

### TC-RTB-008 – Transform meta stored
- Verifies: REQ-RTB-008
- Given: the Record tables with the table transform_meta of IF-302 (A-110, proposed) and a record with trust `trusted` and lifecycle `tested`
- When: definitions() is read; the record is validated; then two copies, each lacking one of the two fields, and two copies with trust `maybe` and lifecycle `fine` are validated
- Then: transform_meta is versioned and not deletable; the complete record is accepted; each bad copy is refused as rule schema naming its field; the accepted values `untrusted` and `draft` are accepted as twins

### TC-RTB-009 – Transforms stored
- Verifies: REQ-RTB-009
- Given: the Record tables with the table transforms of IF-302 (A-112, proposed) and a record with id `t.one`, version 1, input and output schemas and a code text
- When: definitions() is read; the record is validated; then copies with an empty code, a null code and no code, two copies each lacking one of id and version, a copy with an empty id, and copies with version 0, -1, true, 1.0, 1.5, "1" and null are validated
- Then: transforms is versioned and not deletable; the complete record and the three code variants are accepted (a stub transform is valid); each bad copy is refused as rule schema naming its field; a version of 7 as the first record is accepted as a twin

## Test cases of G-V4.VIEW (moved at the merge 2026-11-25)
Unchanged from `specs/mia/goals/G-V4.VIEW/test-spec.md`; their test requirements TR-VIEW-001 to 021 are in `specs/mia/test-requirements.md`. All checks are exact. VAL-VIEW-01 stays in the goal record.

### Contract suite IF-302 v15 (`tests/acceptance/contract/test_if_302_record_tables.py`, real side and mock)
| Test ID | Verifies | Expected result |
|---|---|---|
| TC-IF-302-13 | REQ-RTB-010 | `arrangements` versioned, not deletable; a place 10.5 is rule `schema` detail `positions` |
| TC-IF-302-14 | REQ-RTB-011 | `graph_changes` versioned, not deletable; kind `before_the_record` is rule `schema` detail `kind` |

## Scenarios (G-V4.VIEW, approved by the owner 2026-11-22, D-441)

### TC-IF-302-13 – The table `arrangements`
- Verifies: REQ-RTB-010
- Given: the record tables of IF-302 v15 and its mock
- When: `arrangements` is defined and records with every field missing or wrong are validated
- Then: it is versioned and not deletable; a valid record passes, also with an empty mapping and an extra field
- And: a missing field or a bad value (an empty graph, a place 10.5, a boolean, a list) is rule `schema` naming the field

### TC-IF-302-14 – The table `graph_changes`
- Verifies: REQ-RTB-011
- Given: the record tables of IF-302 v15 and its mock
- When: `graph_changes` is defined and records of each kind and with each field missing or wrong are validated
- Then: it is versioned and not deletable; kinds editor, derived and restore pass
- And: a missing field or a bad value (version 0, 5.0, true, "5"; kind `before_the_record`) is rule `schema` naming the field

## Test cases of G-V4.GRAPHSTORE.MIGRATION (moved at the merge 2026-12-01)
Unchanged from `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/test-spec.md` (with A-240 to A-245); their test requirements TR-MIGRATION-001 to 012 go into `specs/mia/test-requirements.md` by the owner's script `tools/apply_merge_g_v4_migration.sh`. All checks are exact; no check needs a model.

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-RTB-040 | REQ-RTB-040 | unit | 0 | golden 6 of IF-302 v16 and its four broken variants (the one without `n` by A-244) | `None`; `{schema, source_version}`; `{schema, from_version}`; `{schema, entries}`; `{schema, n}` | exact |
| TC-IF-302-15 | REQ-RTB-040 | contract | 0 | golden 6 of IF-302 v16 and (A-244) its variant without `n`, real side and mock side | as golden 6; the variant `{schema, n}` | exact |

## Edge inputs of G-V4.GRAPHSTORE.MIGRATION
| Requirement | Edge | Test ID | Expected result |
|---|---|---|---|
| REQ-RTB-040 | `from_version` 0 on a version other than 1; an entry without `n` (A-244) | TC-RTB-040 | `schema`, `from_version`; `schema`, `n` |

## Scenarios (G-V4.GRAPHSTORE.MIGRATION)
### TC-RTB-040 – The `migrate` record of changes
- Verifies: REQ-RTB-040
- Given: golden 6 of IF-302 v16 and four variants: without `source_version`, with `from_version` 0 on version 2, with two entries, without `n` (A-244)
- When: each is validated
- Then: golden 6 gives `None`
- And: the variants give `schema` with `source_version`, `from_version`, `entries`, `n`

### TC-IF-302-15 – Contract suite IF-302 v16
- Verifies: REQ-RTB-040
- Given: golden 6 of IF-302 v16 and its variant without `n` (A-244), real side and mock side
- When: each is validated
- Then: both answer as golden 6, and the variant as `{schema, n}`
- And: TC-IF-302-01 to 14 stay green unchanged
