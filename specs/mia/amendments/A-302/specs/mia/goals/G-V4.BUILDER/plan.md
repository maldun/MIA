# Plan: G-V4.BUILDER – Tool to build context graphs

**Goal:** `goal.md` (OC-1 to OC-5; D-522)   **Requirements:** `requirements.md` (REQ-CGB-001 to 046, REQ-GA-200 to 208, REQ-API-090 to 095, IF-106, IF-107; all approved, D-533 to D-537, changed by D-872, D-874)   **High-level spec:** HR-001 to HR-015 (approved)   **Tests:** `test-spec.md` (approved, D-871, D-876), `test-requirements.md` (TR-BUILDER-001 to 010, installed by A-292)   **Line of work:** `goal/v4.builder`   **Status:** Approved by the owner, 2026-11-29 (plan gate ticked; condition: A-294, part 3 of the red tests, after CONTEXT's merge)

## Deployment and feedback (M51)
- **Current state:** the living MVP of G-V4 (`specs/mia/deployment/current-state.md`: http://127.0.0.1:8686, deploy command `deploy/deploy-current.sh [<commit>]`, refreshed after each local merge into `goal/v4`). BUILDER's line is shown there after its merge; before it, `deploy/deploy-current.sh <commit of goal/v4.builder>` puts any commit of this line on the same port for a look (no release, no tag).
- **Feedback slices:**
  - **Slice 1 after T-07** (the command builds proposals into a context graph): the owner runs `tools/build_context.py` on a few of their own documents and looks at the result in the viewer (proposed items, refusals, the warning); feeds VAL-014 (the limits) and VAL-015 (the relation rule) early. Protocol: `deployment/feedback/builder-slice-1-protocol.md`, written at T-07.
  - **Slice 2 after T-09:** confirming in the editor, building from the editor, a skill reading the confirmed part.
- **Model runs:** T-01 and the equivalence of T-04 use the shared Ollama server (about 40 and 90 minutes); the running sessions are told first (CLAUDE.md), and only on the owner's word.
- **Source of each fact (P26):** `requirements.md` of this folder; the generated block of `specs/mia/architecture.sysml` (`python3 -I tools/gen_node_requirements_model.py .`); the eval material in `eval/suites/builder_equiv` and `specs/mia/eval-spec.md`.

## Before the first task (the owner)
1. Merge CONTEXT into `goal/v4` (its Commit), then `goal/v4` into `goal/v4.builder` (the agent asks before that merge): T-05, T-06 and T-08 need CONTEXT's header and editor profile (DEP-6).
2. Install A-294 (the editor checks TC-GA-200 to 208 and TC-CGB-050), written after step 1.
3. Tick TD-150's sign-off in `specs/mia/deferred.md`.
4. Sample B (MP-full) may be marked at any time; until then MP-full runs stay unmeasured (REQ-CGB-031).

## Interface fixed by the red tests
- `context_builder.py` (repository root): the functions named in `tests/acceptance/builder_common.py` (read, chunk, ask, check, flag, checked, build, saved_version, read_context, DEFAULTS, MEASURED; the clock and token rules).
- `tools/build_context.py`: arguments, output lines and exit codes as in `tests/acceptance/test_builder_command.py`.
- `graph_api_v2.create_app(..., build=...)`: the seam of the build route; `POST /api/builder/runs`, `GET /api/builder/runs/<run>` (IF-106 v0).
- `skills/context_build.md` with pipeline `context.build` (steps read, flag, chunk, map, merge, collect; inputs `{"name", "text", "sha256"}`).
- The page hooks of `page-interface-note.md`.

## State at the red commit
| Tests | Installed by | State |
|---|---|---|
| TC-IF-106-01 to 07, TC-IF-107-01 to 05 | A-291 | mock side green, real side skipped (not integrated) |
| TC-CGB-005 to 030, 039 to 048, 052 | A-292 | red: 136 not implemented, 7 assertions |
| TC-CGB-001 to 004, TC-API-090 to 095 | A-293 | red by assertion; TC-API-094 green (a guard) |
| TC-CGB-024 | A-295 | skipped without `MIA_BUILDER_EQUIV=1` (stage 4) |
| TC-GA-200 to 208, TC-CGB-050 | A-294 | after CONTEXT's merge |
| TC-CGB-049, 051, SMOKE-BUILDER-001 | written in T-09 from their approved scenarios (stack and browser) | – |

## Tasks
Riskiest first: T-01 decides whether the owner's marks can carry over at all.

| Task | Requirements | Green when | Depends on |
|---|---|---|---|
| T-01 Spike: the spike reproduces its marked runs (**done 2026-11-30, D-882:** items and relations 13 of 13; definitions and facts 2 of 13, the difference stays: unmeasured until a new sample) | REQ-CGB-029 | TC-CGB-024 with `MIA_BUILDER_EQUIV_SELECT=req:REQ-CGB-029,pin:MP-light`: 26 of 26 equal (a difference re-run once in a fresh process); the log in `eval/runs/` | the owner's word; sessions told |
| T-02 Reading, chunks, model steps, checks | REQ-CGB-005 to 018 | TC-CGB-005 to 016, 052; the planted defects of TR-BUILDER-009 for the checks | – |
| T-03 The record of a run: merge, limits, flag, measured pairs, saved form | REQ-CGB-019 to 027, 030 to 032, REQ-API-092, 093 (the pure saved form) | TC-CGB-017 to 023, 025, 026, 044 to 048; TC-IF-107 real side; `web_tools._INJECTION` with the builder's phrases (D-874) | T-02 |
| T-04 The stored workflow `context.build` | REQ-CGB-001 to 004, 028 | TC-CGB-001 to 004; then TC-CGB-024 `req:REQ-CGB-028,pin:MP-light` 26 of 26 (on the owner's word) | T-03 |
| T-05 The read stage `code.read_context` | REQ-CGB-033 to 038 | TC-CGB-027 to 030, 050; the planted defect "no mark filter" | T-03; CONTEXT merged; A-294 |
| T-06 The build route (IF-106) | REQ-API-090 to 095 | TC-API-090 to 095; TC-IF-106 real side | T-04; CONTEXT merged |
| T-07 The command | REQ-CGB-039 to 043 | TC-CGB-039 to 043; **feedback slice 1** | T-06 |
| T-08 The editor's additions | REQ-GA-200 to 208 | TC-GA-200 to 208 | T-06; A-294 installed |
| T-09 End to end, documents stay on the host, smoke | HR-013, HR-015, HR-001, HR-010 | TC-CGB-049, 051, SMOKE-BUILDER-001 (written first from their scenarios, as an amendment); **feedback slice 2**; the current state refreshed | T-05, T-07, T-08 |

Nine tasks, one over the signal of about eight: T-01 is a run, not code, and T-09 mostly checks; no cut proposed (the goal was kept together, D-522 (2)).

### T-01: The spike reproduces its marked runs
Runs only the oracle (no product code) on MP-light over the 26 marked documents. If a run is not reproduced after one re-run, the marks do not carry over for that kind: stop and report (a new sample of at least 120 is the owner's decision).
- Demonstrator after this task: unchanged; the log says whether the marks carry over.

### T-02: Reading, chunks, model steps, checks
`context_builder.read_document`, `chunk`, `ask_items`, `ask_definitions`, `check`, `checked`: option 1 ported unchanged (D-525 (1), D-872), PDF through pypdf. Planted defects at the end (TR-BUILDER-009).
- Reuses: the oracle's code as the reference, not as a module of the product.
- Demonstrator after this task: unchanged (library code only).

### T-03: The record of a run
`build` (merge after the checks, limits with the time gate, flag with the sentence around each phrase, measured pairs, unmeasured kinds) and `saved_version` (items marked proposed, categories and relations added). The shared phrase list of `web_tools.py` gains the builder's phrases.
- Demonstrator after this task: unchanged.

### T-04: The stored workflow
`skills/context_build.md`, `library/pipelines/context.build/1.json`, the node types for the steps (`code.read_*`, `view.*` with option 1's prompts, the checks, the merge, the time gate), converted and run from the store; then the equivalence on MP-light on the owner's word.
- Demonstrator after this task: `context.build` is listed in the graph viewer with its steps (FR-110, AC-4).

### T-05: The read stage
`code.read_context` as a library node and `context_builder.read_context`; a model node that wants the context names `{{context.text}}` (none does yet, D-530; A-302, D-941).
- Demonstrator after this task: unchanged for the owner; a test workflow reads a context graph.

### T-06: The build route
`POST /api/builder/runs`, `GET /api/builder/runs/<run>` in `graph_api_v2`, the run in the background, the save through the graph model with CONTEXT's header.
- Demonstrator after this task: a build can be started over HTTP.

### T-07: The command
`tools/build_context.py` as fixed by its tests; then feedback slice 1 with its protocol.
- Demonstrator after this task: the owner builds proposals from files and folders and sees them in the viewer.

### T-08: The editor's additions
The dashed look, multiple selection, 'confirm selected', 'confirm all proposed', 'Build from file' with the warning and the summary, source and original, who confirmed.
- Demonstrator after this task: the owner confirms proposals in the editor.

### T-09: End to end, the network, the smoke check
TC-CGB-049 (the command on a folder and the editor in Firefox), TC-CGB-051 (in the stack, only to `ollama`), SMOKE-BUILDER-001; the current state refreshed; feedback slice 2.
- Demonstrator after this task: the whole of OC-1 to OC-5 on the living MVP after the merge.

## Open points before the gate
- A-294 (editor checks, TC-CGB-050) is written after CONTEXT's merge; the gate may be ticked before it with A-294 named as its condition, as CONTEXT did for its page tests.
- The binding pass (M52, fixed and open) is not run: no plan of G-V4 has done it; the interfaces (IF-106, IF-107), the checks of the equivalence and the red-team protections are covered by protected tests anyway.

## Deploy preflight (D-882)
- After every re-creation of the Ollama container or update of its image: the items part of REQ-CGB-029 (`MIA_BUILDER_EQUIV=1 MIA_BUILDER_EQUIV_SELECT=req:REQ-CGB-029,pin:MP-light,kind:items`, about 20 minutes) before builder results count as measured.
- A-296 (the measured pairs of today in the tests) is installed before T-03.

## At the merge (Commit phase, not a task)
- REQ-CGB into the N-6 node files, REQ-GA-200 to 208 into N-5, REQ-API-090 to 095 into N-2.1, IF-106 and IF-107 into their owners' files (the decomposition check's IF-106 error then goes away); TR-BUILDER-001 to 010 into `specs/mia/test-requirements.md` by the owner's script.

## Plan gate
- [X] Plan package approved by maldun (owner): goal, high-level spec, requirements, checks and test code (parts 1 and 2 installed; part 3, A-294, after CONTEXT's merge). Date: 2026-11-29
