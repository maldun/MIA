# Handover 2026-11-29: G-V4.REPLAY, Plan step 0 drafted

Branch `goal/v4.replay` (worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`), cut from `goal/v4` at `d3d449bb`. Other sessions: EDIT T-07 (`.claude/worktrees/goal-v4-edit`), CONTEXT A-227 (`.claude/worktrees/goal-v4-context`).

## State
- Plan step 0 drafted in `specs/mia/goals/G-V4.REPLAY/goal.md`: statement narrowed to what is left after VIEW and EDIT (show, play back, compare); exit criterion OC-1 to OC-5; OC-2 narrowed (the comparison is now OC-3), OC-3 to OC-5 new (FR-79; NFR-20; FR-80 and FR-81 seen from the page); a section "What is left for REPLAY"; scope rows per item (FR-76, FR-77, FR-80, FR-81 partly; FR-78, FR-79, NFR-20 in; VIEW's, TRANSFER's and EDIT's record requirements out, used unchanged); parts, dependencies (no new dependency, no model step, no hard bound), split check (keep together, do not fold into EDITPLUS); Phases: Plan in progress since 2026-11-29.
- Step 1a (`high-level-spec.md`) is **not drafted**: Q-1 (where playback and comparison are computed) is the technology choice of the high-level spec and changes the Parts table of step 0 (N-2.1 real and IF-104 v4 under option B); Q-2 changes the wording of OC-1 and OC-4.
- No model step: REPLAY has no prompt, pipeline or model call, so `agent-app` and `agent-app-plan` were not loaded and no eval suite is decided here.
- Numbers reserved for REPLAY: decisions **D-690 to D-719**, amendments **A-250 to A-259** (A-250 is kept for an IF-104 v4 if Q-1 = B). No TD number taken (the next free one is shared by EDIT and CONTEXT from TD-99).
- Nothing recorded in `review-log.md` yet: no decision was made in this session.

## Read before deciding (sources of this draft)
- `specs/mia/goals/G-V4.REPLAY/top-level-spec.md` (FR-76 to FR-81, NFR-20; D-390), `specs/mia/goals/G-V4.VIEW/research.md`, decisions D-360, D-363, D-365, D-366, D-371, D-430 (7), D-471, D-472, D-610, D-612, D-677 (on `goal/v4.edit`).
- What exists: VIEW's record of changes and route 7 (`graph_api_v2.py`: `derive`, `apply_change`, `editor_entries`; REQ-API-037 to 042, 051, REQ-RTB-011); EDIT's entries and `change_header` (`git show goal/v4.edit:specs/mia/goals/G-V4.EDIT/requirements.md`, REQ-API-077, 078, REQ-GA-065; `git show goal/v4.edit:contracts/IF-104-graph-api.md` v3 "Entries"); TRANSFER's REQ-SLY-030.
- Prototype round 02, CP11 and CP12 (`prototype/g-v4` at `4e9b9777`): `graph_changes.py`, `graph_app_v2/replay.js`, `compare.js`, `change-log.js`; reuse map R4 and R6 (keep+tests; open: "whether one side serves the other"). `specs/mia/goals/G-V4/prototype/status.md` still lists CP11 and CP12 as "not yet" (lags behind the reuse map; to be corrected when REPLAY's work makes them real).

## Checker findings for REPLAY
- `goal_check.py --spec-dir specs/mia`: 14 errors for REPLAY, all one kind: GL10 "derived from FR-76 … NFR-20, which is not in top-level-spec.md" (7) and GL3 "scope item 'FR-76' … 'NFR-20' is no top-level item" (7). Cause: the checker reads only the system-level spec (`specs/mia/high-level-spec.md`, as legacy, since `specs/mia/top-level-spec.md` does not exist), not the subgoal's own `top-level-spec.md`; VIEW and EDIT have the same errors for their FR items (FR-48 to FR-55, FR-72 to FR-94). Not fixable inside REPLAY's goal record without dropping the items; a checker or layout question for the owner (no REPLAY decision). Whole tree: 182 errors, 53 warnings, the rest from other goals and unchanged by this session (before: 168 and 53; the difference is exactly these 14).
- `spec_check.py --spec-dir specs/mia`: TS1 (no `top-level-spec.md` at system level) and HS6 (no Dependencies section in `specs/mia/high-level-spec.md`), both older and not REPLAY's. `spec_check.py --spec-dir specs/mia/goals/G-V4.REPLAY`: 7 top-level items, no TS findings; HS6 warning "high-level-spec.md missing" (step 1a, waits for Q-1, Q-2).

## What the owner decides (questionnaire drafts)
Each question stands alone; the recommended option is first.

**Q-0 – G-V4.REPLAY goal and scope (Plan step 0 gate).** The draft in `goal.md` narrows REPLAY to the page side (show each change with who, when, what, why; play back; compare two versions; explain every version without a gap; FR-80 and FR-81 checked from the page), five outcome criteria, keep together as one goal, and assumes that the entries of one version show that version's account and time (entries have no time of their own). Approve?
1. Approve as drafted (Recommended)
2. Approve with changes (name them)
3. Not yet: discuss

**Q-1 – G-V4.REPLAY: where playback and comparison are computed.** VIEW's backend already plays the editor's entries back to check a save (`apply_change`) and derives entries between two graphs (`derive`); prototype round 02 did playback and comparison in the page (`replay.js`, `compare.js`) with a Python copy. Where should REPLAY compute them?
1. In the page, from routes 4 and 7 as they are, no interface change; the page checks the end of every playback against the kept version and says so if they differ; one contract check shows that the page's playback and difference agree with the backend's on the golden store (Recommended: no joint amendment, the prototype's validated modules rewritten test-first, REPLAY stays page work as D-472 put it; cost: the playback rule exists in Python and in JavaScript, held together by that check)
2. Behind new backend routes `replay` and `compare` (IF-104 v4, joint amendment A-250 agreed by VIEW, EDIT, EDITPLUS, CONTEXT), reusing `apply_change` and `derive`: one implementation, as for the rules (D-363 (1)); cost: an amendment with Python and JS mocks and suites, a backend task, about one task more
3. Playback in the page, comparison behind a backend route

**Q-2 – G-V4.REPLAY: span of one playback.** FR-78 plays the changes back on "the starting version"; NFR-20 asks for every version explained "from the starting version" without a gap; G-V4's measure idea plays the record from the first version to the last. What may one playback span?
1. Any span: from any earlier version to a later one, the records of the versions between chained, each version boundary marked; a version kept before the record (or a restore) inside the span is shown as a jump to that version, named (Recommended)
2. One version at a time: one version's record from its start version to it; a longer span by stepping version by version

**Q-3 – G-V4.REPLAY: start of Implement beside G-V4.EDITPLUS.** Both change the graph app's page after EDIT's merge (REPLAY: the replay part of the history row and new modules; EDITPLUS: the arrangement save, the status band, the marks). REPLAY's Plan steps 1a to 3 go on now either way; its red tests (step 4) need EDIT's page and v3 JS mock in `goal/v4`. When does REPLAY's Implement start?
1. After EDIT is merged into `goal/v4`, beside EDITPLUS; whichever merges second first merges `goal/v4` into its branch (Recommended: the two touch different areas of the page; no line waits for the other)
2. After EDITPLUS is merged into `goal/v4` (one page change at a time, like D-472 for EDIT; REPLAY waits about one plan and one Implement longer)

**Q-4 – G-V4.REPLAY: a prototype round before the requirements.** Round 02 built the record, playback and comparison (CP11, CP12), validated by the owner (D-400, R4 and R6 keep+tests); the page has since moved to VIEW's frame and EDIT's layout B. A round before step 1b?
1. No round: round 02 is the reference; the layout follows the owner's sketch (history row with replay buttons, D-425) and VIEW's history row (Recommended)
2. A short round on `prototype/g-v4` for the replay part in today's page (one checkpoint, the owner authorizes its `run.md`), before step 1b

**Q-5 – G-V4.REPLAY: the `data-later=REPLAY` line (can wait for step 1b).** VIEW's REQ-GA-013 and its protected check TC-GA-033 want each area of a later subgoal empty with one line naming it ("Playing back the record of changes comes with G-V4.REPLAY."). For EDIT the owner kept its line beside the Edit button (D-677). When REPLAY fills the replay part:
1. One amendment in REPLAY's plan changes REQ-GA-013 and TC-GA-033 so that a filled area drops its line (REPLAY's and EDIT's, which both then say something no longer true), installed by the owner (Recommended)
2. Keep the line beside the replay controls, as D-677 for EDIT; no protected change

## Steps after the answers
- Record the answers as D-690 and up in `specs/mia/review-log.md` (the owner's words; the main session or the next Plan session).
- Q-0: update `goal.md` with any change; the owner sets the gate (no box ticked by an agent).
- Q-1, Q-2: write `specs/mia/goals/G-V4.REPLAY/high-level-spec.md` (step 1a: parts, technology, dependencies, no hard bound, split proposal); under Q-1 option 2 also a draft of A-250 (IF-104 v4) for the joint agreement at G-V4 and the row in G-V4's Joint amendments table; adjust OC-1 and OC-4 to Q-2.
- Q-3: Phases and Dependencies rows of `goal.md`.
- Q-4 option 2: a `run.md` for the owner to authorize before step 1b.
- Q-5: carried into step 1b (requirement and amendment draft) or dropped.

## Start prompt for the next Plan session
> Continue Phase 2 (Plan) of G-V4.REPLAY in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay` (branch `goal/v4.replay`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-29-g-v4-replay-plan-step0.md`, `specs/mia/goals/G-V4.REPLAY/goal.md` and `top-level-spec.md`, and the owner's answers to Q-0 to Q-5 (review log, D-690 and up). Load `dev-workflow` and `plan-phase` (no model step: not `agent-app`). Apply the answers to `goal.md`, then draft step 1a, `specs/mia/goals/G-V4.REPLAY/high-level-spec.md` (parts, technology per Q-1, dependencies, hard bounds only, split proposal; pattern: `git show goal/v4.edit:specs/mia/goals/G-V4.EDIT/high-level-spec.md`), and, under Q-1 option 2, the A-250 draft of IF-104 v4. Read EDIT's text with `git show goal/v4.edit:<path>` until EDIT is merged into `goal/v4`; never touch the EDIT or CONTEXT worktrees. Numbers: D-690 to D-719, A-250 to A-259. Run `goal_check.py` and `spec_check.py` (the 14 GL3/GL10 errors on FR-76 to NFR-20 are the known checker limitation of subgoal top-level specs). Collect open decisions as questionnaire drafts; never tick a box or set Approved. Stop at the owner's gate on the high-level spec. Commit in one `docs:` commit naming the paths; do not push.
