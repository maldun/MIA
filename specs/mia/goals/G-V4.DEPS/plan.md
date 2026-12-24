# Plan: G-V4.DEPS (dependencies without known flaws)

Sign with: M-x requirement-sign

**Goal:** `goal.md`   **Requirements:** `requirements.md` (REQ-DEPS-001 to 026)   **Checks:** `test-spec.md` (TC-DEPS-001 to 012, VAL-DEPS-001); test requirements not written yet

**Status:** Draft, 2026-12-24 (Plan step 5, written by the agent for the owner's plan gate)

Line of work `goal/v4.deps`, merges into `goal/v4.kokoro` (or `goal/v4`, if KOKORO is merged by then); supervised. No prototype (top-level spec §6): nothing to reuse, no foundation slice.

## Deployment and feedback (M51)
- **Environment:** substitute. The living MVP (`deploy/deploy-current.sh`) follows `goal/v4` and sees this goal at the merge. Until then: an image built from the branch's commit (`podman build`, one build with network after the lock).
- **Refresh cadence:** the branch image after T-02 and T-03; the living MVP after the merge.
- **Feedback slices:** one, after T-02: the owner looks at the chat page (VAL-DEPS-001 is done on the final image after T-03).

## Before T-00 (Plan)
1. Test requirements, then the red tests under `tests/acceptance/deps/` with the recorded replies of the service: protected files, installed by the owner (**A-380**).
2. Tag `plan-baseline-deps`.

## Test environment
**Proposal:** the goal works in a venv of its own, `/home/maldun/prog/Python/venvs/mia312-deps` (outside the repository), and `mia312` is brought to the lock at the merge. Reason: `mia312` is shared by every worktree, so an upgrade there changes the results of other lines of work; and the untouched venv gives the "before" side of TC-DEPS-012.

## Tasks
| Task | Implements | Green when | Depends on | Demonstrator after this task |
|---|---|---|---|---|
| T-00 Before side | TC-DEPS-012 (old side) | the list of passed, red and skipped tests on the base commit is in `implementation-log.md` | A-380 | nothing new |
| T-01 Python versions | REQ-DEPS-001 | TC-DEPS-001; root suite | T-00 | MIA runs on the new packages; the core's `audit` is green |
| T-02 Web libraries | REQ-DEPS-002 to 005 | TC-DEPS-002; JavaScript and chat browser tests | T-00 | the chat page with the new libraries |
| T-03 Lock, image, pip | REQ-DEPS-006 to 013 | TC-DEPS-003 to 006; `tests/test_delivery_on_stack.py` | T-01 | tests and image hold the same versions |
| T-04 Flaw check | REQ-DEPS-014 to 023 | TC-DEPS-007 to 010 | T-02, T-03 | one command names every delivered part and its flaws |

After T-04: Verify (TC-DEPS-011, 012, VAL-DEPS-001).

### Files per task
| Task | May touch | Also needs |
|---|---|---|
| T-01 | `requirements.txt`; `tests/test_check_free.py` only if it fails | **A-381** (owner): `requirements-core.txt`, `requirements-dev.txt` with new hashes, `CONFIGURATION` of TC-KOK-015 |
| T-02 | `templates/static/vendor/` | – |
| T-03 | `requirements.lock`, `deploy/Containerfile`, `tools/run_merge_gate.sh`, `README.md`, `CLAUDE.md`, `deploy/RUNBOOK.md` | one image build with network |
| T-04 | `tools/flaw_check.py`, `tests/test_flaw_check.py`, `README.md` | – |

At the merge: **A-382** closes TD-80 in `deferred.md`, with the count 6 instead of 25.

## Rules for every task
Test first; one commit per task with its requirement IDs; no version other than the approved ones is installed or pinned; no product code changes beyond what a new version forces (such a change is reported first); protected files only by the amendments above.

## Open for the owner before the plan gate
1. The venv of the goal (proposal above).
