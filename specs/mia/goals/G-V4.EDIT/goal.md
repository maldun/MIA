# Goal G-V4.EDIT – Graph viewer: editing in the web app

Proposed 2026-11-20 by the owner (maldun), D-360. Draft for Explore and Plan; no requirements or tests exist yet.

- Kind: subgoal
- Parent: G-V4
- Statement: The owner edits nodes and edges of a graph in the web app, and the graph rules are applied before a change is saved. Since the split (D-608) this goal is the editor core; the arrangement save, the copy of a step, the live-store writes and TD-91 to TD-94 are G-V4.EDITPLUS.
- Exit criterion: an edit of a valid graph is saved as a new version and a rule-breaking edit is refused with the rule named (tests still to be written in Plan)
- Subgoals: –
- Supervision: supervised
- Accepted by: Stefan Reiterer (owner)
- Line of work: goal/v4.edit
- Sibling after it: G-V4.EDITPLUS (D-608), which builds on this goal's core
- Depends on: G-V4.VIEW (merged into `goal/v4` at `34fb0534`: IF-104 v2 routes, the page); G-V4.GRAPHAPI.RULES (merged at `ceb7097a`: IF-301 v4 `kinds()` and `rule_report`); G-V4.GRAPHSTORE.TRANSFER (merged at `f6ccde75`: the live store and its copy, for FR-95); IF-104 v3 written by EDIT's plan (D-471 (2))
- Status: Agreed
- History: agreed 2026-11-20; Plan step 0 drafted by the agent 2026-11-27 from D-600 to D-605 (scope rows per item, TD-91 to TD-94, OC-9 and OC-10 drafted, dependencies, split check), for the owner's gate; Plan resumed 2026-11-28 (D-607); narrowed to the core by the split of D-608 (OC-3, OC-7, OC-8, OC-10 and their items moved to G-V4.EDITPLUS), for the owner's gate

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given a stored graph open in the web app, when the owner changes it in a way that keeps the graph rules, then the change is kept as a new version and the earlier version stays reachable | OC-8 of G-V4 (FR-22) |
| OC-2 | Given a change that breaks a graph rule, when the owner tries to keep it, then it is refused and the broken rule is named | OC-8 of G-V4 (FR-22) |
| OC-4 | Given changes in an open editing session that are not yet kept, when the owner undoes and redoes them, then the picture follows and nothing is kept or recorded as a version | OC-8 of G-V4 (FR-22) |
| OC-5 | Given a step of any kind, when the owner opens it for change, then its known fields are a checked form and any other field is editable text | OC-8 of G-V4 (FR-22) |
| OC-6 | Given an account other than the owner's, when it opens a graph, then it can look and cannot change anything | OC-8 of G-V4 (FR-21, NFR-6) |
| OC-9 | Given a graph of a kind the editor cannot change (a context graph, or a kind the program does not know), when the owner opens it, then it can be looked at, nothing can be changed, kept, copied or restored, and the page says why | OC-8 of G-V4 (FR-22; FR-72, FR-73, FR-94; D-404, D-602). Drafted 2026-11-27, for the owner's gate |

OC-3, OC-7, OC-8 and OC-10 moved to G-V4.EDITPLUS with the split (D-608); their IDs are not reused here.

## Explore result (2026-11-20, D-363)
`../G-V4.VIEW/research.md`. Decision: the graph rules are checked by a backend check route that the page asks before saving (one rule set after G-V4.GRAPHAPI; the route is an amendment of IF-104 in Plan); the backend still validates on save. Open for Plan: the protected mock of the graph interface for the JavaScript tests (A-36 drafts), conflict handling (`expected_version`).

**Plan start (2026-11-27, D-600 to D-605):** numbers D-600 to D-629 and A-210 to A-224 (D-600 to D-629 used up; continued with D-660 to D-689, D-660); TD-91 to TD-94 in scope; a prototype round 05 for the editor before the requirements (D-601, `run.md` to be authorized by the owner); a context graph is read-only in EDIT with a note (D-602); `rt_edit` handed to G-V4.GRAPHAPI.CODE, THR-009 updated (D-603); EDIT agrees to RUN's A-189 (D-604); REQ-API-048 stays (D-605).

**Plan points decided before Plan (2026-11-23, D-471):** Plan starts when VIEW is merged into `goal/v4`; IF-104 v3 adds `copy-step`, `kinds` and `toolbox` (joint amendment at G-V4); EDIT builds the live-store writes while MIA runs on a copy in its last task, after TRANSFER is merged; EDIT stays one goal with its tasks ordered core first. VIEW builds the backend side of FR-70 to FR-74, FR-95 and NFR-19 (D-430 (7)).

## Source
REQ-GA-002, REQ-GA-003 (N-5 T-02, open Q-2: where the rules run in the page); the backend still validates (TB-edit).

## Scope
Inside the scope of G-V4 (`../G-V4/goal.md`). Items are the existing top-level items and requirements; the new items of this subgoal's top-level spec (FR-48 and later) are listed here when Plan step 1b writes them into `requirements.md`.

| Item | In/Out | Reason |
|---|---|---|
| REQ-GA-002 | in | edit nodes and edges; refined by FR-68, FR-92 (a form per kind of step plus text) |
| REQ-GA-003 | in | graph rules before saving; amended so that the page asks the backend check route (D-363, D-367) |
| REQ-GA-004 | in | versions, history, diff and restore: split in Plan; save and restore (FR-71, FR-73) stay here, history goes to VIEW, comparison to REPLAY |
| FR-7 | out | the rules themselves are owned by G-V4.GRAPHAPI; the editor uses them |
| REQ-GA-001, REQ-GA-005, REQ-GA-007, REQ-GA-009, REQ-GA-010, REQ-GA-011 | out | the viewer's requirements are G-V4.VIEW; the editor builds on them |
| REQ-GA-006 | out | context graph editing is G-V4.CONTEXT |
| FR-68 | in | add, remove and change steps and connections and their fields in a working copy (page) |
| FR-69 | in | the rule report of the graph's kind after every change, through the check route (page; the route is VIEW's) |
| FR-70 | in | page side: keeping disabled while a rule is broken, the refusal shown with the rule; backend side built by VIEW (D-430 (7)) |
| FR-71 | in | page side: keep as a new version with an optional reason; backend side VIEW's |
| FR-72 | in | page side: `expected_version` sent, the conflict told without losing the working copy; an unknown kind refused (D-404) |
| FR-73 | in | page side: restore a version from the history list; backend side VIEW's |
| FR-74 | out | G-V4.EDITPLUS (D-608), the arrangement save; was in: page side: the arrangement save (the backend route is VIEW's; AC-014's save step witnessed here, D-425 B) |
| FR-91 | in | undo and redo over the working copies of the session; nothing kept or recorded |
| FR-92 | in | the form built from the kinds answer of IF-104 v3 (workflow profile), other fields as text; the tool list from the toolbox answer of IF-104 v3; the layout of the editing panel chosen after round 05 CP24 and CP25 (D-609) |
| FR-94 | out | G-V4.EDITPLUS (D-608), copy of a step; was in: copy of a step into another graph of the same kind: route `copy-step` of IF-104 v3 and the page |
| FR-95 | out | G-V4.EDITPLUS (D-608), writes to the live store; was in: writes go to the live store while MIA runs on a copy; read-only from `store.live_reachable` and `me.owner` (D-471 (3)); last task, TRANSFER is merged |
| NFR-18 | in | validation criterion (first change in under three minutes without instructions; settled in Validate, G-V5) |
| NFR-19 | in | page side: the editor offered only to the owner; a changed trusted step marked (the mark's data, `changed_since_trusted`, becomes real in G-V4.GRAPHAPI.CODE, REQ-API-028) |
| REQ-GA-045 | out | G-V4.EDITPLUS (D-608), TD-91; was in: TD-91: one line in the status band for any other failure, the picture stays (D-600 (2)) |
| REQ-GA-027 | out | G-V4.EDITPLUS (D-608), TD-92; was in: TD-92, its Target: an untrusted and a missing step differ at a glance (D-600 (2)) |
| REQ-GA-037 | out | G-V4.EDITPLUS (D-608), TD-93; was in: TD-93, its Target: every processing or loop-controlling step shows its trust fields (D-600 (2)) |
| REQ-GA-021 | out | G-V4.EDITPLUS (D-608), TD-94; was in: TD-94, its Target: only the graph chosen last is drawn (D-600 (2)) |
| REQ-API-027 | out | TD-95: the made-up toolbox reason is G-V4.GRAPHAPI.CODE's |
| REQ-API-032, REQ-API-033, REQ-API-034, REQ-API-036, REQ-API-041, REQ-API-044, REQ-API-048, REQ-API-050 | out | the backend side of keep, conflict, restore, arrangement save and refusals, Verified in G-V4.VIEW; EDIT's page uses them unchanged; REQ-API-048 is not tightened (D-605) |

Also out, by decision: editing a context graph (read-only in EDIT with a note; the context profile and its rule set are G-V4.CONTEXT's, D-602); the target of the red-team suite `rt_edit` (THR-009, RT-012; handed to G-V4.GRAPHAPI.CODE, D-603).

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-5 Graph app (page, vendored vis-network) | real | editor panel and checks |
| N-2.1 API and accounts | real | VIEW's IF-104 v2 routes; EDIT writes IF-104 v3 (A-210 with A-226) and builds `kinds`, `toolbox`, `change_header` and restore with the rule report; `copy-step` is written here and built by G-V4.EDITPLUS; the page's JavaScript tests use the protected JS mock of IF-104 (extended by the v3 amendment) |
| N-3.2 Workflows and context graphs (graph tables, rules) | real | the one rule set behind the check route |
| N-3.1 Storage layer (files and PostgreSQL backends, copy) | real | through VIEW's routes; writes to the live store while MIA runs on a copy are G-V4.EDITPLUS (D-608) |

## Agreement
| Subgoal | Agreed by | Date |
|---|---|---|
| G-V4.EDIT | [x] Stefan Reiterer (owner) | 2026-11-20 |

As a consumer of IF-301, EDIT agrees to RUN's joint amendment A-189 (D-604, 2026-11-27).

## Dependencies and bounds
| Item | Real or stand-in | Note |
|---|---|---|
| IF-104 v3 (`kinds`, `toolbox`, `copy-step`, header fields, `change_header`, restore with the rule report; amendment A-210 with A-226 merged in, joint at G-V4: VIEW, REPLAY, CONTEXT, EDITPLUS agree) | real; JS and Python mocks for the page tests | written in EDIT's Plan; v2's other points unchanged (D-605); REPLAY asked after the draft (D-610) |
| IF-301 v4 `kinds()` and `rule_report` (RULES) | real | the one rule set per kind behind the check and save routes |
| IF-302 v15 `arrangements`, `graph_changes` (VIEW) | real | the arrangement save and the record of changes |
| live store and its copy (TRANSFER, `move_graph`) | not used | FR-95 moved to G-V4.EDITPLUS (D-608) |
| vis-network 10.1.2 (vendored), Playwright for Python with Firefox (`requirements-browser.txt`) | real | as in VIEW (D-430 (4)); no new dependency planned |
| model server | not used | EDIT has no model step; no eval suite is decided in EDIT (D-603) |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| EDIT as one goal (12 top-level items, 8 outcome criteria) | keep together (D-471 (4)) | tasks ordered core first, then arrangement save, copy of a step, live store | 2026-11-23 |
| EDIT with TD-91 to TD-94 added (16 items, 10 outcome criteria) | superseded by the next row | proposed by the agent 2026-11-27: keep together, the four as one task early in the order | |
| EDIT's core apart from the rest, since CONTEXT's Implement waits for the core (D-631) | split (D-608): EDIT = the core, merged into `goal/v4` alone; G-V4.EDITPLUS (arrangement save, copy, live store, TD-91 to TD-94) after it | the core reaches CONTEXT about four tasks earlier; cost: a second small plan and merge | 2026-11-28 |
| EDIT's core after step 1b: 46 requirements (above the signal of about 25); backend IF-104 v3 and the read path as a subgoal of its own | keep together (D-622) | review group by group in about two sittings; tasks ordered backend first; the page groups depend on each other, a cut costs a plan and a merge | 2026-11-28 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | `top-level-spec.md` approved 2026-11-20 (D-389 to D-391) |
| Plan | open | started 2026-11-27 on `goal/v4.edit` (D-600); step 0 drafted; prototype round 05 ran CP21 to CP23 (`prototype/g-v4`, report `rounds/05/prototype-report.md`); paused 2026-11-28 until G-V4.CONTEXT is planned (D-606); resumed 2026-11-28 (D-607); split (D-608); round 05 reopened for CP24 and CP25 (D-609), closed (D-616 to D-619); step 1b and 2 drafted 2026-11-28 (`requirements.md`, 46 items in nine groups; D-620 to D-622; the editor core in `architecture.sysml`); all groups accepted (D-623 to D-629, D-660, D-661); step 3 written and accepted 2026-11-28 (`test-spec.md`, `test-requirements.md`; D-662 to D-667); step 4: page interface note (D-668), A-210 mocks and suites and A-211 installed by the owner, red tests at `plan-baseline-edit` (D-669 to D-674); step 5 `plan.md` drafted (seven tasks), for the plan gate |
| Implement | done | T-01 to T-07, 2026-11-28 to 2026-11-29 (`c3c676ba` to `f3e022ec`; T-03 merged `b1a3c1d2`); `implementation-log.md`; decisions D-676 to D-679; amendment A-212 installed by the owner (`0dc5bc6e`); REQ-GA-067 and TR-EDIT-007 re-approved; T-08 (A-213, D-681, D-682: one check at Edit, the status bar's edit state) done 2026-11-29 after Verify, for the short re-verify |
| Verify | done | `verification-report.md`: first Verify `0f1e202e` (V-1 to V-9, D-680 to D-684), re-verify of T-08 and A-213 `c86523ba` (V-10 to V-12, D-685); verified with accepted deviations, both boxes ticked by the owner (`b28ce4e5`, 2026-11-29); V-1, V-2 deferred as TD-120 |
| Commit | done | 2026-11-29: `goal/v4` merged in (`9207abb6`), requirements and checks moved into the node files, TR-EDIT-001 to 010 staged for the owner's script `tools/apply_merge_g_v4_edit.sh`, `merge-request.md` drafted; the merge into `goal/v4` is the owner's; test requirements installed by the owner (`4ed075b0`, `e5409080`), approval records completed (`884995dd`); merged into `goal/v4` by the owner (`25bf33b6`, 2026-11-29) |
| Deploy | done | SMOKE-EDIT-001 green with TINY's Deploy on the living MVP, 2026-11-29 (dev+7752f431; D-816 (1), (4)): kinds as the owner (`workflow` editable, `context` not), the graph page as a second account without editor controls, GET only; one graph saved into the MVP's copy store first (the store was empty, finding F-2); `specs/mia/goals/G-V4.TINY/deployment-record.md` |
| Validate | open | the first test run, G-V5 (parked, D-386) |
