# Goal G-V4.CONTEXT – Context graphs in the graph app

Proposed 2026-11-20 by the owner (maldun), D-369: editing context graphs is its own subgoal of G-V4. Draft for Explore and Plan; no requirements or tests exist yet.

- Kind: subgoal
- Parent: G-V4
- Statement: The owner can change a stored context graph in the web app with the same checks, versions and restore as a workflow graph.
- Exit criterion: OC-1 (tests still to be written in Plan); OC-2 moved to a later VIEW slice with FR-97 (D-635)
- Supervision: supervised
- Accepted by: Stefan Reiterer (owner)
- Line of work: goal/v4.context
- Subgoals: –
- Depends on: G-V4.GRAPHSTORE (context graphs in the stored form), G-V4.VIEW, G-V4.EDIT (the editor core; CONTEXT's Implement starts after it is merged, D-631)
- Order: planned before G-V4.EDIT (D-606, 2026-11-28); EDIT's Plan is paused. Step 0 decided 2026-11-28 (D-630 to D-637): EDIT builds the editor core (D-631); categories, relations and budget per graph in the header, re-used by copy (D-632, applies D-429); CP21's field list as the profile language, the schema derived from it and checked on the backend (D-633); seven rules of the context kind (D-634); FR-97 and OC-2 to a later VIEW slice, CONTEXT is the first slice of BUILDER (D-635); prototype round 06 before the requirements (D-636); A-189 agreed (D-637)
- Status: Agreed

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given a stored context graph, when the owner changes and keeps it in the web app, then the same versions and restore apply as for a workflow graph and a change that breaks a structural, category or budget rule is refused with the rule named | OC-8 of G-V4 |

## Source
`../G-V4.EDIT/top-level-spec.md` (FR-75 moved here), REQ-GA-006 (approved in G-V1, assigned to EDIT by D-367, now to this subgoal). Settled by the owner: viewing stored context graphs stays in VIEW (FR-48) and storing them in GRAPHSTORE (FR-57); CONTEXT adds only the run's rebuilt context graph, read-only (FR-97; D-379, `../G-V4/consistency-review.md`); FR-97 later moved to a later VIEW slice (D-429 (2), applied by D-635). Goal C (builder, categories as schemas) does not join: it is G-V4.BUILDER, after CONTEXT (D-379, D-380).

## Scope
Inside the scope of G-V4 (`../G-V4/goal.md`). Items are the existing top-level items and requirements; the new items of this subgoal's top-level spec (FR-48 and later) are listed here when Plan step 1b writes them into `requirements.md`.

| Item | In/Out | Reason |
|---|---|---|
| REQ-GA-006 | in | edit a context graph (FR-75); the rules for categories and budgets are an extension of the one rule set (FR-7 of G-V4.GRAPHAPI) |
| FR-30 | out | the stored form of context graphs is G-V4.GRAPHSTORE; here only editing; the header gains categories, relations and budget by an IF-301 amendment (D-632, D-634) |
| REQ-GA-002, REQ-GA-003, REQ-GA-004 | out | the general editor is G-V4.EDIT; CONTEXT adds the context-graph part on top |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-5 Graph app (page, vendored vis-network) | real | context graph editing (EDIT's core with the context profile) |
| N-3.2 Workflows and context graphs (graph tables, rules) | real | context tables and rules |
| N-2.1 API and accounts | stand-in | mocks of IF-104 v2 |

## Agreement
| Subgoal | Agreed by | Date |
|---|---|---|
| G-V4.CONTEXT | [x] Stefan Reiterer (owner) | 2026-11-20 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | `top-level-spec.md` approved 2026-11-20 (D-389 to D-391) |
| Plan | open | started 2026-11-28 on `goal/v4.context` from `goal/v4` at `1a0aefed`; step 0 decided (D-630 to D-637); TLS amended (D-638); prototype round 06 ran CP26 to CP29 on `prototype/g-v4` (report `../G-V4/prototype/rounds/06/prototype-report.md`), open decisions F2 to F11 decided (D-639: eighth rule `header`, `change_header`, `toolbox_id` not empty, category look from a page table, open categories, JSON editing plus copy), carry-over accepted (D-640); round 06 validated by the owner, all four outcome rows met (D-645); drafts A-225 (IF-301 v6, on RUN's v5) and A-226 (CONTEXT's part of IF-104 v3, for EDIT's A-210) written, review points decided (D-641); agreed by VIEW, EDIT and the run (D-642 to D-644); high-level spec and requirements (steps 1a, 1b); high-level spec approved by the owner (D-646, D-647); requirements drafted (29: 27 new, 2 changed) and reviewed by group, all seven groups approved (2026-11-28, `review-log.md` of this goal); requirements signed by the owner; step 2 done (CONTEXT parts and ContextGraphContent in the model, the 27 new requirements in the generated block; the two changed ones join at the merge); step 3 done: `test-spec.md` (37 checks with scenarios, SMOKE-CONTEXT-001) and `test-requirements.md` (TR-CONTEXT-001 to 010) reviewed by group and accepted (2026-11-28); Verified by filled; test requirements signed by the owner; step 5 drafted (`plan.md`, seven tasks, gate open); step 4 waits for RUN's merge (backend red tests, start prompt in `../../handover-2026-11-28-g-v4-context-red-tests.md`) and EDIT's core (page red tests) |
| Implement | done | started 2026-11-29 on `goal/v4.context`; T-01 to T-07 done 2026-11-29 (`implementation-log.md`, open questions for Verify listed there); `goal/v4` with EDIT merged in (`4d48f26c`, 2026-11-29); A-230 installed (`b4067cf0`), EDIT's 12 checks green again with T-04 (D-655); TD-120's target built in T-04 (API) and T-05 (page), its record closes at CONTEXT's merge; T-06 with D-856's copy change done; T-07 with D-858's copy change, TC-GA-051 shown able to fail, SMOKE-CONTEXT-001 on copies (test store red with exactly the planted graphs, clean copies green) |
| Verify | done | `verification-report.md`: first Verify `8725cd54` (V-1 to V-7; D-860 to D-863), A-231 for V-1 (`676ae61d`, approved `6348fd38`), re-verify `5abf3970` (V-1 closed, V-8, V-9; D-864); verified with accepted deviations, all boxes ticked by the owner (`8a3cb349`, 2026-11-30) |
| Commit | done | 2026-11-30: merged into `goal/v4` by the owner in two steps: `04781d02` (at `9b34feff`; its living MVP refresh failed because Ollama was not running after the reboot, the previous MVP restarted, record `2644510d`) and `d89d6371` (the records and TD-120 install `520d4dd0`, the Verified marks of N-3.2 and N-2.3 `f8d0881a`); refresh to dev+d89d6371 ran (`376a3e02`). REQ-API-067, 068 (N-2.1) and REQ-GA-046 to 055 (N-5) set Verified by the owner on `goal/v4` afterwards; all 29 moved items Verified. Before: `goal/v4` merged in (`ebe25922`), requirements and checks moved into the node files, the model updated (V-3), REQ-API-072 superseded (V-7), TR-CONTEXT-001 to 010 and TD-120 (done) staged for the owner's script `tools/apply_merge_g_v4_context.sh`, `merge-request.md` drafted; the merge into `goal/v4` is the owner's |
| Deploy | done | 2026-11-30, on the owner's go: CONTEXT runs on the living MVP since the merge `d89d6371` (refresh to dev+d89d6371, record `376a3e02`). SMOKE-CONTEXT-001 (D-863) on the release's live store `mia_mia-data` (files store, folder `db`), read only: a throw-away container of `localhost/mia:dev-d89d6371` without network, the volume mounted `:ro`, `python MIA/tests/smoke/smoke_context.py --files /data/db` -> `store: files /data/db, 0 graphs`, `SMOKE-CONTEXT-001 green: nothing found`, exit 0. Nothing found because the store has no `graphs` collection yet (only accounts, reports, votes, workflows: 6 records); the owner's pipelines come with MIGRATION's import, and the check is to be run again then (D-863). |
| Validate | open | the first test run, G-V5 (parked, D-386) |
