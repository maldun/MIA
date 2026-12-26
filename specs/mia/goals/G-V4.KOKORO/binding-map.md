# Binding map: G-V4.KOKORO

<!-- The binding pass of Plan (dev-workflow/references/binding.md, M52): which low-level requirements are FIXED (must survive a rebuild: something
     observable notices when they change) and which stay OPEN (the agent's freedom).
     Step 1, pre-sort: `binding_check.py --spec-dir specs/mia/goals/G-V4.KOKORO --presort` (2026-12-19): 28 candidate fixed (trace to FR-112, 114, 115, 116, 120,
     validated met or partly in round 01), 23 open (trace to outcomes not tried in round 01: FR-117, 118, 119, 121, NFR-027 to 030, 034).
     Subject check and policy (owner, questionnaire 2026-12-19): an LLS requirement that only restates a fixed parent stays open and is fixed through it.
     The parents are the HR items (kind rule or constraint, fixed by default) and the interfaces IF-406 to IF-411 (fixed by default; their contract suites
     TC-IF-406-01 to TC-IF-411-03 check exactly that behaviour). A rebuild must still pass the parent's checks, so nothing observable is left free.
     Step 2, probes: only the two requirements that say more than their parent were probed. The evidence is round 01 and the A-324 validity runs: the
     prototype lacks both, FR-112 was still validated met, and only the goal's own checks notice (TC-KOK-001, TC-KOK-002).
     Step 3: the owner decided both fixed (questionnaire 2026-12-19). Witness "(not written yet)": the check is planned, reasons in A-324-note.md.
     Accepted cases: accepted-cases.md (AC-042, AC-043, from round 01; frozen when the owner ticks their box). -->

Reviewed by: [X] (the owner ticks)
Date: 2026-12-19
Iteration: 0 (plan gate)
Share fixed: 2 of 51 LLS requirements, 4 %; KokoroCore 2 of 46, KokoroGraphWebPart 0 of 5   (binding_check.py BD3)

| Requirement | Subject | Traces to (validated outcome) | Pre-sort | Probe (changed, result) | Witness | Binding | Decided by |
|---|---|---|---|---|---|---|---|
| REQ-KOK-001 | KokoroCore | FR-115 | candidate fixed | none: restates its fixed parent HR-002, checked by the contract suite of IF-406 | TC-IF-406-01, AC-042 | open | owner, policy of 2026-12-19 (open, fixed through IF-406) |
| REQ-KOK-002 | KokoroCore | FR-115 | candidate fixed | none: restates its fixed parent HR-002, checked by the contract suite of IF-406 | TC-IF-406-02 | open | owner, policy of 2026-12-19 (open, fixed through IF-406) |
| REQ-KOK-003 | KokoroCore | FR-114 | candidate fixed | none: restates its fixed parent HR-003, checked by the contract suite of IF-406 | TC-IF-406-03 | open | owner, policy of 2026-12-19 (open, fixed through IF-406) |
| REQ-KOK-004 | KokoroCore | FR-114 | candidate fixed | none: restates its fixed parent HR-003, checked by the contract suite of IF-406 | TC-IF-406-04 | open | owner, policy of 2026-12-19 (open, fixed through IF-406) |
| REQ-KOK-005 | KokoroCore | FR-114 | candidate fixed | prototype without it (module globals, D-973): FR-112 still met in round 01; TC-KOK-001 red on the prototype export (A-324) | TC-KOK-001 | fixed | owner, questionnaire 2026-12-19 (says more than HR-003; the owner's decision) |
| REQ-KOK-006 | KokoroCore | FR-114 | candidate fixed | none: restates its fixed parent HR-003, checked by the contract suite of IF-407 | TC-IF-407-01, AC-042 | open | owner, policy of 2026-12-19 (open, fixed through IF-407) |
| REQ-KOK-007 | KokoroCore | FR-114 | candidate fixed | none: restates its fixed parent HR-003, checked by the contract suite of IF-407 | TC-IF-407-02 | open | owner, policy of 2026-12-19 (open, fixed through IF-407) |
| REQ-KOK-008 | KokoroCore | FR-121 (not validated or via technology) | open | none: restates its fixed parent HR-009, checked by the contract suite of IF-407 | TC-IF-407-03, TC-IF-411-03, AC-042 | open | owner, policy of 2026-12-19 (open, fixed through IF-407) |
| REQ-KOK-009 | KokoroCore | FR-121 (not validated or via technology) | open | none: restates its fixed parent HR-009 | TC-KOK-002 | open | owner, policy of 2026-12-19 (open, fixed through HR-009) |
| REQ-KOK-010 | KokoroCore | FR-121 (not validated or via technology) | open | none: restates its fixed parent HR-009, checked by the contract suite of IF-407 | TC-IF-407-03, TC-IF-411-01 | open | owner, policy of 2026-12-19 (open, fixed through IF-407) |
| REQ-KOK-011 | KokoroCore | FR-118 (not validated or via technology) | open | none: restates its fixed parent HR-008, checked by the contract suite of IF-407 | TC-IF-407-04 | open | owner, policy of 2026-12-19 (open, fixed through IF-407) |
| REQ-KOK-012 | KokoroCore | FR-114 | candidate fixed | none: restates its fixed parent HR-003, checked by the contract suite of IF-407 | TC-IF-407-04 | open | owner, policy of 2026-12-19 (open, fixed through IF-407) |
| REQ-KOK-013 | KokoroCore | FR-121 (not validated or via technology) | open | none: restates its fixed parent HR-009, checked by the contract suite of IF-411 | TC-IF-411-01 | open | owner, policy of 2026-12-19 (open, fixed through IF-411) |
| REQ-KOK-014 | KokoroCore | FR-121 (not validated or via technology) | open | prototype without it (no notice bus on the files store): FR-112 still met in round 01; TC-KOK-002 (notice) red on the prototype export (A-324) | TC-IF-407-03, TC-KOK-002 | fixed | owner, questionnaire 2026-12-19 (says more than HR-009; the owner's decision) |
| REQ-KOK-015 | KokoroCore | FR-121 (not validated or via technology) | open | none: restates its fixed parent HR-009, checked by the contract suite of IF-411 | TC-IF-411-02 | open | owner, policy of 2026-12-19 (open, fixed through IF-411) |
| REQ-KOK-016 | KokoroCore | FR-116 | candidate fixed | none: restates its fixed parent HR-006, checked by the contract suite of IF-408 | TC-IF-408-01, AC-042 | open | owner, policy of 2026-12-19 (open, fixed through IF-408) |
| REQ-KOK-017 | KokoroCore | FR-116 | candidate fixed | none: restates its fixed parent HR-006, checked by the contract suite of IF-408 | TC-IF-408-02 | open | owner, policy of 2026-12-19 (open, fixed through IF-408) |
| REQ-KOK-018 | KokoroCore | FR-116 | candidate fixed | none: restates its fixed parent HR-006, checked by the contract suite of IF-408 | TC-IF-408-03 | open | owner, policy of 2026-12-19 (open, fixed through IF-408) |
| REQ-KOK-019 | KokoroCore | FR-116 | candidate fixed | none: restates its fixed parent HR-006, checked by the contract suite of IF-408 | TC-IF-408-04 | open | owner, policy of 2026-12-19 (open, fixed through IF-408) |
| REQ-KOK-020 | KokoroCore | FR-115 | candidate fixed | none: restates its fixed parent HR-002, checked by the contract suite of IF-409 | TC-IF-409-01 | open | owner, policy of 2026-12-19 (open, fixed through IF-409) |
| REQ-KOK-021 | KokoroCore | FR-115 | candidate fixed | none: restates its fixed parent HR-002, checked by the contract suite of IF-409 | TC-IF-409-02 | open | owner, policy of 2026-12-19 (open, fixed through IF-409) |
| REQ-KOK-022 | KokoroCore | FR-115 | candidate fixed | none: restates its fixed parent HR-002, checked by the contract suite of IF-409 | TC-IF-409-03 | open | owner, policy of 2026-12-19 (open, fixed through IF-409) |
| REQ-KOK-023 | KokoroCore | FR-115 | candidate fixed | none: restates its fixed parent HR-002, checked by the contract suite of IF-409 | TC-IF-409-04 | open | owner, policy of 2026-12-19 (open, fixed through IF-409) |
| REQ-KOK-024 | KokoroCore | FR-115 | candidate fixed | none: restates its fixed parent HR-002, checked by the contract suite of IF-409 | TC-IF-409-02 | open | owner, policy of 2026-12-19 (open, fixed through IF-409) |
| REQ-KOK-025 | KokoroCore | FR-115 | candidate fixed | none: restates its fixed parent HR-002, checked by the contract suite of IF-409 | TC-IF-409-04 | open | owner, policy of 2026-12-19 (open, fixed through IF-409) |
| REQ-KOK-026 | KokoroGraphWebPart | FR-120 | candidate fixed | none: restates its fixed parent HR-010, checked by the contract suite of IF-410 | TC-IF-410-01 | open | owner, policy of 2026-12-19 (open, fixed through IF-410) |
| REQ-KOK-027 | KokoroGraphWebPart | FR-120 | candidate fixed | none: restates its fixed parent HR-010, checked by the contract suite of IF-410 | TC-IF-410-02 | open | owner, policy of 2026-12-19 (open, fixed through IF-410) |
| REQ-KOK-028 | KokoroGraphWebPart | FR-120 | candidate fixed | none: restates its fixed parent HR-010, checked by the contract suite of IF-410 | TC-IF-410-03 | open | owner, policy of 2026-12-19 (open, fixed through IF-410) |
| REQ-KOK-029 | KokoroGraphWebPart | FR-120 | candidate fixed | none: restates its fixed parent HR-010 | TC-KOK-003 | open | owner, policy of 2026-12-19 (open, fixed through HR-010) |
| REQ-KOK-030 | KokoroGraphWebPart | FR-120 | candidate fixed | none: restates its fixed parent HR-010, checked by the contract suite of IF-410 | TC-IF-410-02 | open | owner, policy of 2026-12-19 (open, fixed through IF-410) |
| REQ-KOK-031 | KokoroCore | FR-116 | candidate fixed | none: restates its fixed parent HR-006 | TC-KOK-004, AC-042, AC-043 | open | owner, policy of 2026-12-19 (open, fixed through HR-006) |
| REQ-KOK-032 | KokoroCore | FR-116 | candidate fixed | none: restates its fixed parent HR-006 | TC-KOK-004, AC-043 | open | owner, policy of 2026-12-19 (open, fixed through HR-006) |
| REQ-KOK-033 | KokoroCore | NFR-027 (not validated or via technology) | open | none: restates its fixed parent HR-004 | TC-KOK-005 | open | owner, policy of 2026-12-19 (open, fixed through HR-004) |
| REQ-KOK-034 | KokoroCore | FR-112, FR-119 (not validated or via technology) | open | none: restates its fixed parent HR-001 | TC-KOK-007 | open | owner, policy of 2026-12-19 (open, fixed through HR-001) |
| REQ-KOK-035 | KokoroCore | NFR-027 (not validated or via technology) | open | none: restates its fixed parent HR-004 | TC-KOK-006, AC-042 | open | owner, policy of 2026-12-19 (open, fixed through HR-004) |
| REQ-KOK-036 | KokoroCore | NFR-027 (not validated or via technology) | open | none: restates its fixed parent HR-004 | TC-KOK-006, AC-042 | open | owner, policy of 2026-12-19 (open, fixed through HR-004) |
| REQ-KOK-037 | KokoroCore | FR-114 | candidate fixed | none: restates its fixed parent HR-005 | TC-KOK-008 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-005) |
| REQ-KOK-038 | KokoroCore | FR-114 | candidate fixed | none: restates its fixed parent HR-005 | TC-KOK-008 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-005) |
| REQ-KOK-039 | KokoroCore | FR-114, NFR-027 | candidate fixed | none: restates its fixed parent HR-018 | TC-KOK-009 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-018) |
| REQ-KOK-040 | KokoroCore | FR-118 (not validated or via technology) | open | none: restates its fixed parent HR-008 | TC-KOK-010 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-008) |
| REQ-KOK-041 | KokoroCore | NFR-028 (not validated or via technology) | open | none: restates its fixed parent HR-014 | TC-KOK-011 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-014) |
| REQ-KOK-042 | KokoroCore | FR-117, NFR-030 (not validated or via technology) | open | none: restates its fixed parent HR-007 | TC-KOK-012 | open | owner, policy of 2026-12-19 (open, fixed through HR-007) |
| REQ-KOK-043 | KokoroCore | FR-117, NFR-030 (not validated or via technology) | open | none: restates its fixed parent HR-007 | TC-KOK-013 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-007) |
| REQ-KOK-044 | KokoroCore | NFR-028 (not validated or via technology) | open | none: restates its fixed parent HR-014 | TC-KOK-011 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-014) |
| REQ-KOK-045 | KokoroCore | FR-117, NFR-030 (not validated or via technology) | open | none: restates its fixed parent HR-007 | TC-KOK-012 | open | owner, policy of 2026-12-19 (open, fixed through HR-007) |
| REQ-KOK-046 | KokoroCore | NFR-034 (not validated or via technology) | open | none: restates its fixed parent HR-012 | TC-KOK-015 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-012) |
| REQ-KOK-047 | KokoroCore | NFR-034 (not validated or via technology) | open | none: restates its fixed parent HR-012 | TC-KOK-015 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-012) |
| REQ-KOK-048 | KokoroCore | NFR-029 (not validated or via technology) | open | none: restates its fixed parent HR-013 | TC-KOK-014 | open | owner, policy of 2026-12-19 (open, fixed through HR-013) |
| REQ-KOK-049 | KokoroCore | NFR-029 (not validated or via technology) | open | none: restates its fixed parent HR-013 | TC-KOK-013 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-013) |
| REQ-KOK-050 | KokoroCore | FR-119 (not validated or via technology) | open | none: restates its fixed parent HR-011 | TC-KOK-016 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-011) |
| REQ-KOK-051 | KokoroCore | FR-119 (not validated or via technology) | open | none: restates its fixed parent HR-011 | TC-KOK-016 (not written yet) | open | owner, policy of 2026-12-19 (open, fixed through HR-011) |

## History
| Iteration | Date | Requirement | From → to | Evidence | Amendment | Decided by |
|---|---|---|---|---|---|---|
| 0 | 2026-12-19 | all 51 | – → as above | pre-sort, round 01 validation, A-324 validity runs | – | owner, questionnaire 2026-12-19 |
