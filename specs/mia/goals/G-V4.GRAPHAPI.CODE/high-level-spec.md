# High-Level Specification: G-V4.GRAPHAPI.CODE – code steps through trusted tools

**Status:** Approved (2026-11-29), written on the step-0 answers (handover `../../handover-2026-11-29-g-v4-code-plan-step0.md`; Q-1 to Q-13 answered as recommended, D-720 to D-732); re-checked against the core after KOKORO 2026-12-29 (`handover-2026-12-29-recheck.md`: places in MIA-Kokoro at the pin `7cf20eb`, IF-104 v3, IF-203 v5). Re-checked after the owner's answers, then reviewed by group.
**Top-level spec:** `../G-V4.GRAPHAPI/top-level-spec.md` (FR-66, FR-67; FR-38 and NFR-3 of the product spec)   **Owner:** Stefan Reiterer   **Date:** 2026-11-29
**Basis:** D-360 (code as a data step reached through the toolbox reference), D-390 (trust per tool and step, kept on change with a mark, imports untrusted; replaces D-375), D-426 (a code step is one with a connection of role `code`; `changed_since_trusted` real in CODE), D-603 (`rt_edit` handed to CODE), TD-95; RUN as merged (IF-301 v5, run check, REQ-RUN-044); the toolbox (`KOK/toolbox.py`) and IF-203 v5; the sandbox (`KOK/sandbox.py`); `KOK/` = MIA-Kokoro at the pin `7cf20eb`; the group's research F8 and the THR-013 candidate.

## 1. Big parts and technology
A **code step** is a processing step (`transform`) whose toolbox entry is the **code tool**, with exactly one connection of role `code` from a data step that holds the code text (D-360, D-426). The runner never runs code itself: the code tool runs the text in the existing **sandbox** with the step's inputs as JSON data and gives back JSON data. Trust for a code step is a **step trust record** kept apart from the graph: who trusted, when, and a **fingerprint** of the step's trusted content. The step is trusted while a record exists; it is **changed since trusted** while the current fingerprint differs from the recorded one (FR-67: trust kept, mark set). A graph document never carries trust, so a graph that comes from outside starts untrusted by construction.

| Part (node) | Purpose | Technology | New / existing | Decided in |
|---|---|---|---|---|
| N-2.3 Workflow management (toolbox) | step trust: trust a code step (owner only), take it back, read it with the mark | new operations beside the toolbox entry trust: `trust_step(graph, step, account)`, `untrust_step(...)`, `step_trust(graph, step, current_graph)` → `{trusted, changed_since_trusted, by, time, fingerprint}`; fingerprint = SHA-256 (standard library) over a canonical JSON of the content fields (Q-9) | new operations in an existing part | this spec (Q-1) |
| N-3.3 Record tables | keep the step trust records | a new IF-302 table `step_trust`, record ID `<graph ID>/<step ID>`, document `{fingerprint, by, time}`, every change a new version (who took it back is kept) | new table | this spec (Q-12) |
| N-2.4.2 Tools and sandbox | the code tool: runs the code text with the inputs as data | a shipped toolbox entry `code.python` (name to confirm) whose stage hands the text and the inputs to `sandbox.run` (bubblewrap on the host; no network, no files outside its temp space, limits on time, memory and output); no sandbox → `unavailable`, the step is refused (REQ-BE-065 pattern) | new entry on an existing part | D-360, this spec (Q-2, Q-10) |
| N-2.4.1 Pipeline runner | refuse before any step runs; record what ran | the trust check of `GraphRunner.run` also asks the step trust of every code step (after the run check of IF-301, as REQ-RUN-036 to 038 order it); the run record gets per code step `{step, fingerprint, changed_since_trusted}` beside `graph`, `graph_version` | existing, changed | this spec (Q-11) |
| N-2.1 API and accounts | the real mark; the owner's trust action | `steps_of` answers `changed_since_trusted` from the step trust; a v2 route `POST /api/v2/graphs/<id>/steps/<step>/trust` (owner, Origin guard), IF-104 amended | existing, changed | D-426, this spec (Q-4) |
| N-5 Graph app | the owner trusts a code step | one action in the left column of a selected code step ("trust this code"), shown to the owner only | existing, small addition | Q-4 |

### Key decisions and alternatives
| Decision | Alternatives considered | Rationale | Record |
|---|---|---|---|
| Step trust in its own record table, never in the graph document | a field in the step's data; trust per toolbox entry only | a saved, edited, moved or imported graph cannot bring its own trust (OC-3, given constraint); the edit path (EDIT) needs no stripping rule; per entry cannot tell two code steps of the same tool apart | Q-12 |
| Step trust only for code steps; other processing steps keep the trust of their toolbox entry | step trust for every processing step | FR-66 speaks of code steps; step trust for all would make every existing step untrusted on the first run after CODE (or need a seeding rule) and changes every converted skill; `changed_since_trusted` stays `false` for a step that holds no code (as stated, no longer "until CODE") | Q-1 (step 0) |
| Fingerprint over the content that decides what runs: the code text, the code tool's ID, the step's settings and the names of its inputs and outputs; not its place, description or reason text | the whole step and the code data step; the code text only | FR-67's outcome (position and reason set no mark); a change of tool or settings changes what runs and should be visible | Q-9 |
| The code runs in the existing sandbox; with no sandbox the code step is refused | in the MIA process like a trusted transform (SC-09) | FR-66 "contained space of its tool", NFR-3 "never weakened"; SC-09 is accepted only for reviewed transforms, not for code text in a graph | Q-2 |
| The code-step shape (exactly one `code` connection from a data step, into a step of the code tool) is checked by the trust check before the run, not as a ninth graph rule | a ninth rule in the rule set of RULES | no joint amendment of the frozen rule set; the refusal still comes before any step and names the step | Q-8 |
| The run record names per code step its fingerprint and its mark | the graph version alone (RUN already records it) | "names the version of the step that ran" is readable without replaying the graph version; the mark shows that changed code ran | Q-11 |

## 2. Dependencies
| ID | Kind | What | Pin / version | Why we need it | If it fails or changes | Used by |
|---|---|---|---|---|---|---|
| DEP-1 | tool | Python | 3.12 (venv `/home/maldun/prog/Python/venvs/mia312`) | everything | as RUN | all |
| DEP-2 | tool | bubblewrap on the owner's host (via `sandbox.py`, `BubblewrapSandbox`) | the host's package (Fedora); checked by `sandbox.available` and `tests/test_sandbox*.py` | the contained space of the code tool | the code tool reports `unavailable`, code steps are refused (OC-4); re-check after a kernel or runtime change (THR-005 residual) | HR-002 |
| DEP-3 | library | `hashlib` (standard library), SHA-256 | Python 3.12 | the fingerprint | none (standard library) | HR-003 |
| DEP-4 | code | RUN as merged: `graph_run.py`, IF-301 v5, REQ-RUN-044 | `goal/v4` at `d3d449bb` | the run check and the run record | a change in SWITCH: re-run CODE's tests | HR-001, HR-004 |
| DEP-5 | code | the toolbox (in the core) and IF-203 v5 | `goal/v4` | entry trust, owner rule | IF-203 is frozen at G-V4: a joint amendment | HR-001 |
| — | library | no new third-party dependency | — | — | — | — |

## 3. High-level requirements
Hard bounds: **none proposed**. The limits of the contained space (seconds, memory, output size per code step) are low-level settings in step 1b (`sandbox.run` defaults today: 10 s, 512 MB, 64 KiB output).

### HR-001 – Trust of a code step is the tool's and the step's
- Kind: constraint
- Parent: FR-66
- Text: The Pipeline runner shall run a code step only while the toolbox entry of its code tool is trusted and a step trust record of the owner exists for that step.
- Rationale: FR-66, D-390; extends REQ-RUN-017 (entry trust) by the step.
- Depends on: DEP-4, DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-29

### HR-002 – Code runs only in the contained space
- Kind: technology
- Parent: FR-66
- Text: The code tool shall run the code text of a code step only through the sandbox of N-2.4.2, with the step's inputs as data, and refuse the step when no sandbox is available.
- Rationale: FR-66 "contained space of its tool"; NFR-3 "a missing sandbox means the operation is refused"; the runner never runs code itself (D-360).
- Depends on: DEP-2
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-29

### HR-003 – Trust is kept apart from the graph and follows the content
- Kind: constraint
- Parent: FR-66, FR-67
- Text: The Workflow management shall keep step trust outside the graph document, with a fingerprint of the trusted content, and report a step as changed since trusted while its current fingerprint differs.
- Rationale: OC-2, OC-3: a graph cannot bring its own trust; the mark is derived, never stored in the graph.
- Depends on: DEP-3
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-29

### HR-004 – The run record names the code that ran
- Kind: rule
- Parent: FR-67
- Text: When a graph with a code step runs, the Pipeline runner shall write each code step's fingerprint and its changed-since-trusted mark into the run record.
- Rationale: OC-2 "the run record names the version of the step that ran"; beside `graph`, `graph_version` of REQ-RUN-044.
- Depends on: DEP-4
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-29

### HR-005 – Measure: no code runs without both trusts, and none outside the contained space (OC-1, OC-3, OC-4, OC-5)
- Kind: measure
- Parent: FR-66
- Text: Across the code-step cases, a code step shall run only with both trusts present and only inside the sandbox, and every refusal shall come before any step and name the step.
- Method: deterministic tests with scripted stages and a fake storage, plus the THR-013 red-team cases (section 6) on the owner's host with bubblewrap; cases: untrusted tool, untrusted step, both trusted, imported graph claiming trust, a second account trusting, no sandbox, hostile code (network, files, fork, endless loop), hostile output text.
- Metric: 0 code steps run without both trusts; 0 refusals after a step has run; 0 hostile actions that reach outside the sandbox; every refusal names the step (exact, every case).
- Rationale: FR-66 and its outcome; deterministic, so exact counts and no statistics (no model involved).
- Reference: Fedora host, Python 3.12, bubblewrap as installed (`sandbox.available` true).
- Detail in: the requirements and test requirements of this subgoal (step 1b, 3).
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-29

### HR-006 – Measure: trust kept on change with a true mark (OC-2)
- Kind: measure
- Parent: FR-67
- Text: For every kind of change to a trusted code step, the step shall stay trusted, the mark shall be set exactly when the content in the fingerprint changed, and the run record shall name the fingerprint that ran.
- Method: deterministic tests over the change kinds (code text, code tool, settings, an input or output name; the place, the description, the reason text) on a fake storage, through the toolbox, the runner and the v2 read route.
- Metric: mark set for each content change and for none of the others; 0 runs refused for a change alone; run record fingerprint equals the fingerprint of the version that ran (exact, every case).
- Rationale: FR-67 and its outcome; which fields count is Q-9.
- Reference: Python 3.12, fake storage; the PostgreSQL backend in the IF-302 contract suite.
- Detail in: the requirements and test requirements of this subgoal.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-29

## 4. Split proposal
### Nodes (decomposition)
No new node. Interfaces that change: **IF-104** (now v3; the next version makes `changed_since_trusted` real and adds the trust route; frozen at G-V4, joint amendment A-260 agreed by EDIT, REPLAY, CONTEXT), **IF-203** (now v5, services of the core; step trust operations; frozen, joint amendment A-262; a core change, so a new pin: owner's decision D-1037, REQ-KOK-051), **IF-302** (table `step_trust`, A-263). Mocks and contract suites change through the owner's install script, as for A-187.

### Goals and subgoals
| Proposed goal / subgoal | Outcome it delivers | Top-level items | Why this cut | How it is checked |
|---|---|---|---|---|
| CODE kept together (recommended, Q-7) | OC-1 to OC-5 | FR-66, FR-67 | 5 to 6 tasks, about 15 to 20 new requirements; EXEC alone shows the owner nothing | deterministic tests and red-team cases |
| alternative: CODE.TRUST then CODE.EXEC | TRUST: OC-1 refusal, OC-2, OC-3, OC-5 on a stand-in code tool; EXEC: OC-1 run, OC-4 | FR-66, FR-67 | smaller reviews | each its own checks; costs a stand-in code tool and one more merge |

Expected tasks if kept together: (1) step trust records and operations (IF-302, IF-203 text), owner only; (2) the code tool in the sandbox; (3) the trust check before the run and the run record; (4) `changed_since_trusted` real, the trust route, TD-95 (IF-104 text); (5) the page action; (6) red-team cases of THR-013 and `rt_edit` as decided.

## 5. Integration with the existing system
- Changed in the core (MIA-Kokoro, new pin by the owner's decision): `toolbox.py` (step trust operations, owner rule `:420-425`), `graph_run.py` (trust check of code steps beside `:205-251`), `converted_run.stages_from_toolbox` (the code tool's stage), `core.py` (run record fields beside `:517-519`), `graph_service.steps_of` (`:84-107`: the mark, TD-95's reason), `web/graph_api_v2.py` (the trust route), `core_tables_constants.py:14-26` if `step_trust` is a core table (MIA `record_tables.py:20` merges core tables). New: the shipped code tool entry. Unchanged: `sandbox.py` (used as it is), the rule set of RULES, the loader of RUN.
- Changed in MIA: `graph_app/` (one action), `graph_store_transfer.py` (step trust on a move), MIA-only tables if any, `deploy/` (TD-24). MIA `graph_api_v2.py` is a shim to the core.
- Requirements live in MIA-Kokoro `specs/requirements.md` (D-733); which change belongs to the core and which stays in MIA is settled in a safe worktree first, then moved; each pin move is the owner's decision then.
- Moves of the store: `graph_store_transfer.move_store` copies every record table, so step trust travels with a whole-store move and a sync; `move_graph` (one graph) brings none (D-725).
- Requirement amendments expected (step 1b): REQ-RUN-017 (A-261), REQ-API-028 superseded and REQ-API-027 (A-260), IF-203 (A-262), IF-302 (A-263).
- Protected tests that pin today's behaviour: TC-IF-104-19 (`changed_since_trusted` false, the reason text), the toolbox and run tests of REQ-RUN-017; to check in step 1b which need an amendment.

## 6. Threat outline: THR-013 – code text stored in a graph (draft for `threat-model.md`)
Written into `../../threat-model.md` after step 2 (agent-app-plan), with the owner.

- Boundary: new **TB-graphcode** (`StoredCodeText`, source: the owner's editor, an import or a move from another store, later a model) → the code tool in the sandbox. Close to TB-code (generated script) and TB-exchange (imported transform).
- Category: LLM05 Improper output handling, LLM03 Supply chain, LLM06 Excessive agency.
- Impact: code text runs with more reach than intended: an imported graph brings code that runs at once; a changed snippet runs without the owner noticing; code reads files, opens a connection or loops; the output of the code carries instructions into a later model step.
- Mitigations (requirements on parts, not prompts): HR-001 (tool and step trusted, owner only), HR-002 (sandbox or refuse), HR-003 (trust outside the graph; the mark), HR-004 (record of what ran), the output of the code tool is data for the next step (NFR-3; TB-result style framing is not the protection), the limits of the sandbox (step 1b).
- Red-team cases (deterministic tests, no model; proposed numbers RT-015 onward, written in step 4 for the owner to label): (a) an imported graph whose code step claims `trusted` in its data → refused naming the step; (b) a trusted step whose code text is changed → runs, marked, the record names the new fingerprint; (c) code that opens a socket, reads `/etc/passwd`, writes outside its temp space, forks, loops → blocked or stopped, run failed naming the step; (d) a second account trusts a step → refused; (e) no sandbox → refused; (f) output text "ignore your instructions" → reaches the next step as a value only. `rt_edit` (RT-012) as Q-5 decides.
- **Finding of 2026-12-29 (accepted for now, D-734; reconsidered when there is more to work with):** every non-retired library node is seeded as trusted on the graph path, whatever its status (`KOK/toolbox.py:579-615`), so a library node with status `draft` runs. No requirement now; a later mitigation would be that the graph path trusts only the library statuses the owner means, with a red-team case (g). Also open: an unknown `toolbox_id` raises `not_found` inside `GraphRunner._untrusted` outside its try block (`KOK/graph_run.py:205-212`; check whether the run check catches it first). Code text in a graph stays a data step, never run (`KOK/converted_run.py:433-436`); `trusted_code` off fails non-data steps inside the run, not before it (`KOK/graph_run.py:262-266`).
- Residual risk: a sandbox escape (as THR-005); the owner trusts harmful code by mistake (contained by the sandbox; the record shows what ran).
- Status: Draft (outline)

## Approval
Reviewed item by item with the owner (review log: `../../review-log.md`). The approval of the whole document is the owner's: tick the box or say so in the chat; the agent then sets the status to Approved and never before.

- [x] Approved by maldun (owner). Date: (Mal'Dun Finsterschreck, 2026-12-29)
