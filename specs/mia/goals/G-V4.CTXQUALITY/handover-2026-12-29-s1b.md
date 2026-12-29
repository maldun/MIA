# Handover G-V4.CTXQUALITY, 2026-12-29 (Plan: triage of FB-024 to FB-031, slice S1b)

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`, last commit `eca1d9e7`; 37 commits ahead of `origin/goal/v4.ctxquality`, not pushed (only the owner pushes: `git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality push -4`). 0 behind `goal/v4`. Working tree clean. Phase: Plan.

## What happened
1. **Triage** of FB-024 to FB-031 (all routed to CTXQUALITY by the owner): `triage-fb-024-031.md` (table, decisions, protected material per item).
2. **Owner's decisions** (questionnaire 2026-12-29), not yet logged as D-numbers (see "Waiting for the owner"):
   - New slice **S1b "app and API"** inside CTXQUALITY for FB-024 (create a graph), FB-027 (names, state, relations on the picture), FB-029 (edit mode), FB-031 ("later" lines). FB-025 (builder limits), FB-026 (injection phrases), FB-030 (relation names) go into **S2**. FB-028 (source layer) gets **a new FR now, built in S3**.
   - FB-029: **Shift-drag connects**, a plain drag moves steps and view; a hint in the editor panel. Touch devices: the editors' controls are out of scope for now.
   - FB-031: remove the EDIT and REPLAY "later" lines; TC-GA-033 asks a line only in areas still empty (reverses D-677, D-695; D-703 foresaw it).
   - Any editable kind can be created. Limits are **options with defaults, not numbers in code**: `graph_label_max_chars` 50, `graph_id_max_chars` 64, `reader_docling_seconds` 120. OpenAlex result counts 50/200 (REQ-CTQ-035) stay fixed; statistics of S1 never become options.
   - Named constants of the search and reading steps go to **`review_constants.py`** beside the steps (structure-only task, own commit).
3. **S1a/S1 re-review:** the 25 items that had changed after the 2026-12-20 verdicts are approved again (groups SS (10), RD (9), OA (4)); REQ-CTQ-053 moved from SS to OA. Review status: 76 requirements reviewed, none changed or pending.
4. **S1b requirements** (all Draft in `requirements.md`; verdicts of groups NG, LB, ED logged as approved 2026-12-29; Status lines are the owner's to set in Emacs): REQ-API-105 to 112, REQ-GA-212 to 223, plus REQ-CTQ-055, 056.
5. **S1b scenarios and test requirements** in `test-spec.md` (TC-API-104, 105, TC-GA-213 to 216, TC-IF-104-36 to 38) and `test-requirements.md` (TR-CTQ-019 to 026), written, **not yet reviewed** (9 checks and 8 test requirements pending).
6. **Amendment A-400 staged** (IF-104 v4: route 15 `create`, `limits.label_chars` in route 1, golden 18 to 20, v4 mocks and contract suites in Python and JavaScript): `specs/mia/amendments/A-400.patch`, `A-400-note.md`, `tools/apply_amendment_a400.sh`. Checked in a scratch copy: JavaScript suite 4 mock cases pass; Python mock cases pass; the 6 real-provider cases fail red (405, missing key), as intended. Nothing installed.

IDs used: A-400 to A-409 (new block, A-400 used); REQ-API-105 to 112, REQ-GA-212 to 223, REQ-CTQ-055, 056, TC-API-104, 105, TC-GA-213 to 216, TC-IF-104-36 to 38, TR-CTQ-019 to 026 (registry). Next free FR: FR-152.

## Waiting for the owner
- **A D block** (CTXQUALITY's D-1000 to D-1019 is used up; `id_registry.py next D` refuses). Until it comes, the decisions above, the triage and the S1b verdicts are not logged in `specs/mia/review-log.md` (the review log of the goal has the verdict rows). Ask the owner for a block, register it (`id_registry.py block D <first> <last> --owner G-V4.CTXQUALITY --source "..."`), then log.
- Review of the 9 pending checks and 8 test requirements (S1b scenarios; TC-IF-104-36 to 38; TR-CTQ-019 to 026), group by group.
- Install of A-400: `bash tools/apply_amendment_a400.sh` (look), `--do --approved-by "<name>"` (install). IF-104 is frozen at G-V4 (D-368): it is a joint amendment, the owner ticks row A-400 in G-V4's Joint amendments table.
- Open point in A-400: in the record of a created graph, `from_version` is absent (the draft) or `null`.
- Status lines of the S1b requirements (Draft until the owner sets Approved).

## Next steps (Plan, in this order)
1. Review the S1b checks and test requirements (`req_review.py ... next`), fix what the owner finds.
2. Draft the remaining amendments from A-401 (`amendments.py new`, as A-400 did; staged files in a scratch folder, because `tests/` is protected for the agent):
   - **A-401** TC-CTQ-026 in `tests/acceptance/test_read_step.py` (the option `reader_docling_seconds`, REQ-CTQ-055, 056).
   - **A-402** EDIT gesture: REQ-GA-059 superseded by REQ-GA-219 to 221; TC-GA-054 changed. Protected hits: `tests/js/graph-drawing-edit.test.mjs` (line 81), `tests/acceptance/graph_edit_page.test.mjs`, `context_edit_page.test.mjs`, `tests/js/graph-view.test.mjs:71`.
   - **A-403** later lines: REQ-GA-013 superseded by REQ-GA-222; TC-GA-033 changed. Hits: `tests/acceptance/test_graph_view_browser.py` (LATER loop, lines 24, 119-128), `tests/js/graph-viewer-frame.test.mjs:35-42`, `tests/acceptance/test_graph_replay_browser.py:305-317`, `tests/js/graph-replay-list.test.mjs:51-59`, EDIT's TC-GA-039.
   - **A-404** labels: REQ-GA-052 and REQ-GA-200 refined by REQ-GA-215 to 218; hits `tests/js/graph-picture.test.mjs`, `graph-view.test.mjs`, `graph-theme.test.mjs`, TC-GA-048, TC-GA-200.
   - **TLS amendments** (owner approves): an outcome for creating a graph (G-V4, FR-22/FR-41), and the new FR-152 for FB-028 (source layer) with the note on the frozen read stage `code.read_context@1`.
3. Cross-goal check before the red run: edge labels of REPLAY's compare view, the graph list markup, then run the page suites of VIEW, EDIT, EDITPLUS, REPLAY, CONTEXT, BUILDER (TR-CTQ-025).
4. Red tests (TC-API-104, 105, TC-GA-213 to 216 in `tests/acceptance/`, via a plan amendment, written outside the implementing session), negative controls of TR-CTQ-024; then `plan.md` with an S1b section (deploy command, slices, tasks) and the first S1a follow-up task: **`review_constants.py`** (structure-only, own commit) before the option of REQ-CTQ-055.
5. Not S1b, still in S2/S3: FB-025, 026, 030 (S2; FB-026 and FB-030 start as proposed eval cases in `eval-drafts/` that the owner labels, never set a truth label), FB-028 (S3).

## Known facts and traps
- FB-029 names REQ-GA-058; the connect-by-drag requirement is **REQ-GA-059** (TC-GA-054).
- IF-104 is v3; the create route is row 15 of **v4**. The core (the backend's real code) is in the MIA-Kokoro repo (`/home/maldun/prog/Python/MIA-Kokoro`), not in this worktree; the 64-character ID limit is a proposal to check against the core's own ID rule.
- The agent cannot write into `tests/helpers/`, `tests/acceptance/`, `contracts/` (deny rules, also via `cp`): stage files in the scratchpad and hand them over as an amendment patch.
- `req_review.py mark` for the owner's verdicts: only on the owner's explicit answer; note "executed by agent at the owner's request".
- Earlier handovers still hold: `handover-2026-12-28.md` (experiments, the planned Q1 reading test, S1a commit state), `handover-2026-12-28-persona.md` (persona spike, decision open), `specs/mia/handover-2026-12-29-g-v4-builder-deploy.md`. The living MVP `mia-live` runs dev+bd086898; real model runs only after `ListAgents` and a message to running sessions; models that fit the card (12B, not 26b).
- Rules: never push, name the paths in every `git add`, IDs only through `id_registry.py`, no Status line edits, no protected edits, venv `/home/maldun/prog/Python/venvs/mia312/bin/python`.
- Two stale entries in the goal's review log (`test-spec:fixture-overview`, `threat-model`) are only noise.
