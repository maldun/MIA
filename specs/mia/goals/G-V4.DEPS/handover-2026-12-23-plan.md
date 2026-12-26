# Handover: Plan G-V4.DEPS (dependencies without known flaws), 2026-12-23

For a fresh session (Sonnet, `CLAUDE.md`). Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-deps`, branch `goal/v4.deps`, Explore closed at `52dc3fff`. Only the owner pushes (`git push -4`). Replaces `handover-2026-12-23.md`.

Read first: `CLAUDE.md`, the memory index, then in this folder `goal.md`, `top-level-spec.md`, `research.md`; D-1025, D-1040, D-1041 in `specs/mia/review-log.md`. Skills: `dev-workflow`, `plan-phase`, `agent-app`, `agent-app-plan` (only to record that no eval criterion is touched, if that holds).

## State
| Item | State |
|---|---|
| Top-level spec | Approved 2026-12-23: FR-142, NFR-041, NFR-042, STAB-010 |
| Goal | Agreed again 2026-12-23, OC-1 to OC-5, supervised; `Accepted by` empty until the merge |
| Row in G-V4's Agreement table | added 2026-12-23 with an empty box; the owner ticks it (GL4 warns until then) |
| Plan | nothing written: no high-level spec, requirements, test spec or plan |
| Goal check | GL3 and GL10 errors for this goal: it does not find top-level specs kept in goal folders; the sibling goals have them too |

## Decided by the owner
- In scope: the Python packages, the JavaScript libraries shipped inside MIA, one lock for the indirect packages, shared by image and test environment (D-1040).
- OC-2 is decided at the merge into the parent's line; the owner looks at GitHub's reports once after the push of `master` (D-1041).
- The flaws known on the day Verify starts count (D-1041).
- No exception in the core's `audit` (D-1025). No prototype (top-level spec §6). No split; four steps in the order of the top-level spec §2.
- **The versions of the trial are approved for the trial only.** Nothing may be installed in `mia312` or pinned before the owner approves it.

## What the trial showed (details in `research.md`)
| Package | Now | Trial | Pinned in |
|---|---|---|---|
| Flask | 3.1.0 | 3.1.3 | `requirements.txt`, `requirements-core.txt` |
| Flask-SocketIO | 5.5.1 | 5.6.1 | `requirements.txt` |
| requests | 2.32.3 | 2.34.2 | `requirements.txt`, `requirements-core.txt`, `requirements-dev.txt` (with hashes) |
| lxml | 5.3.0 | 6.1.1 | `requirements.txt`, `requirements-core.txt` |
| Markdown | 3.7 | 3.11.4 | `requirements.txt` |
| DOMPurify | 3.1.6 | 3.5.1 | `templates/static/vendor/VENDOR.md` (version, two SHA-256, update recipe) |

- **Flask and Flask-SocketIO move in the same task:** Flask 3.1.3 with Flask-SocketIO 5.5.1 or 5.6.0 breaks every socket event of the chat.
- Tests green on the trial versions, except three modules that are red on the old versions too. Not covered: 13 modules (release image, sandbox), real model runs, the page seen by a person.
- The trial's copies are in a temporary folder that goes away with that session; do not build on them.

## Questions for the owner (questionnaire)
1. The versions above for real use.
2. Where the wider flaw check (FR-142) lives: in `tools/quality_gate.sh` or beside it. The gate is the core's, is protected and goes with the core to KOKORO.REPO, while the page's libraries stay with MIA; the Explore session leans to "beside it".
3. Who runs that check, and how often.
4. How the lock is made. pip-tools 7.7.0 is already pinned in `requirements-dev.txt`; with hashes or without is open.
5. The amendments of work item 5, once drafted.

## Work for Plan
1. High-level spec: the lock, the flaw check, a measure for each of FR-142, NFR-041, NFR-042, STAB-010, the new versions as DEP items.
2. **pip-audit does not see JavaScript.** Explore asked the public OSV service by package name and version; decide the way and how the versions are read from `VENDOR.md` and `graph_app/vendor/README.md`. A part that could not be checked must be named (FR-142).
3. socket.io-client 4.7.5: read the version of its bundled socket.io-parser from the file (Explore only inferred it, `~4.2.4`; 2 high flaws, fixed in 4.2.7). Find a client build that bundles a fixed one, or prepare the owner's decision.
4. pip in the image (25.0.1 from the base image, 6 flaws, used while building only): new version or recorded decision.
5. Amendments from the block A-380 to A-389: the pins in `requirements-core.txt` and `requirements-dev.txt`; TC-KOK-015 compares `requirements-core.txt` with A-328 (`CONFIGURATION` in `tests/acceptance/kokoro/test_kokoro_quality.py:20`, protected) and stays red until it names the new amendment.
6. STAB-010: which checks compare before and after. Candidates: the root suite, the JavaScript, browser and PostgreSQL tests, TC-KOK-010, 011 and 017. Explore expects no eval run, because no model, prompt or `ollama` version changes; Plan confirms it.
7. Deploy tasks: rebuild the image (`deploy/Containerfile`), check whether the browser image is affected, refresh the current-state deployment; the 13 modules left out of the trial run then.
8. A look at the chat page by the owner after the DOMPurify change (VAL item).
9. TD-80 in `deferred.md` (protected): its closing text as an amendment, with the count 6 instead of 25.

## IDs
From the register only (`python3 -I /home/maldun/prog/Python/MIA/id_registry.py`). Blocks of this goal: D-1040 to 1059 (1040, 1041 used), A-380 to 389, TD-190 to 199.

## Known red before any change
`test_kokoro_quality` (`audit`) and TC-RCX-013 (branch diff).
