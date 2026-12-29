# Handover G-V4.CTXQUALITY, 2026-12-29 (Plan: triage of FB-024 to FB-031, slice S1b)

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`, last commit `ad64d5af`; about 40 commits ahead of `origin/goal/v4.ctxquality`, not pushed (only the owner pushes: `git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality push -4`). 0 behind `goal/v4`. Working tree clean. Phase: Plan.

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

## Update of the same day (after the owner's answers; supersedes "Waiting for the owner" and step 1 below)
- **Done:** D block **D-1080 to D-1099** registered for CTXQUALITY. Logged in `specs/mia/review-log.md`: D-1080 (triage decisions), D-1081 (S1a/S1b verdicts), D-1082 (A-400: `from_version` is **`null`**, key present), D-1083 (the label limit option is renamed **`char_limit_ctx_name`**, default 50, named constant plus option in `setup_cfg.json`; wire key `limits.label_chars` unchanged). **Next free D: D-1084.**
- **Review finished:** all 143 items approved (76 requirements, 41 checks, 26 test requirements); verdicts recorded by the agent at the owner's request. After the rename, group LB, TC-API-105 and TC-GA-214 were approved again.
- **A-400** patch, note and TC-IF-104-36 now say `from_version` null and use `char_limit_ctx_name`. Applies cleanly to a scratch copy; JavaScript mock cases pass. The Python contract suite could not run in the scratch copy (`tests/helpers/core_stores.py` loops searching the repo root), so the Python mock edit is checked by reading only; run it after install, in the real worktree. Still not installed.
- **Owner's rule (limits):** limits like character counts are named constants and, where it makes sense, an option.
- **Still waiting for the owner:** Status lines of the S1b requirements (Draft until Approved in Emacs); install of A-400 and the tick in G-V4's Joint amendments table; pushing (`git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality push -4`).
- **Next:** steps 2 to 5 below (A-401 to A-404, the two TLS amendments, cross-goal check, red tests, plan.md). Step 1 is done.

## Known facts and traps
- FB-029 names REQ-GA-058; the connect-by-drag requirement is **REQ-GA-059** (TC-GA-054).
- IF-104 is v3; the create route is row 15 of **v4**. The core (the backend's real code) is in the MIA-Kokoro repo (`/home/maldun/prog/Python/MIA-Kokoro`), not in this worktree; the 64-character ID limit is a proposal to check against the core's own ID rule.
- The agent cannot write into `tests/helpers/`, `tests/acceptance/`, `contracts/` (deny rules, also via `cp`): stage files in the scratchpad and hand them over as an amendment patch.
- `req_review.py mark` for the owner's verdicts: only on the owner's explicit answer; note "executed by agent at the owner's request".
- Earlier handovers still hold: `handover-2026-12-28.md` (experiments, the planned Q1 reading test, S1a commit state), `handover-2026-12-28-persona.md` (persona spike, decision open), `specs/mia/handover-2026-12-29-g-v4-builder-deploy.md`. The living MVP `mia-live` runs dev+bd086898; real model runs only after `ListAgents` and a message to running sessions; models that fit the card (12B, not 26b).
- Rules: never push, name the paths in every `git add`, IDs only through `id_registry.py`, no Status line edits, no protected edits, venv `/home/maldun/prog/Python/venvs/mia312/bin/python`.
- Two stale entries in the goal's review log (`test-spec:fixture-overview`, `threat-model`) are only noise.
