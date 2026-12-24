## G-V4.DEPS: dependencies without known flaws (no version, subgoal)

**Goal:** G-V4.DEPS (subgoal of G-V4, supervised)   **Branch:** goal/v4.deps → goal/v4.kokoro (KOKORO is not merged into goal/v4)
**TLS:** `top-level-spec.md`   **HLS:** `high-level-spec.md`
**Goal record:** `goal.md`   **Plan:** `plan.md`   **Implementation log:** `implementation-log.md`
**Verification report:** `verification-report.md` (approved by the owner 2026-12-24; verdict: verified with accepted deviations)

### What changes
- New versions of Flask (3.1.3), Flask-SocketIO, requests (2.34.2), lxml (6.1.1), Markdown (3.11.4) and pip (26.2.2); DOMPurify 3.5.1 and socket.io-client 4.8.4 in the chat page.
- One `requirements.lock` with hashes for the tests and the image; the quality gate's venv follows it at every run.
- New `tools/flaw_check.py`: asks for known flaws of the delivered third-party parts and names what it does not check.

### Requirements implemented
REQ-DEPS-001 to 026 (26 of 26 met). One commit per task (T-00 to T-04); two fix commits and one test-data commit from Verify kept separate.

### Plan amendments
A-380 (the checks), A-381 (new pins), A-383 (TC-OPR-011 reads the lock), A-384 (normalised name in TC-DEPS-008): installed by the owner. A-382 (close TD-80): at this merge. Change of the fixed set (M52): none.

### Agent changes
None: no skill, pipeline, prompt, eval suite, model pin or budget changed. No new baseline. The quick eval subset and a real model run were **not** run, neither in Verify nor here.

### Frozen requirements unchanged (goal_check.py --parent-ref goal/v4.kokoro)
The goal has no frozen requirement; `goal_check.py` added no error over the baseline (Verify).

### Resolved feedback items
None. Closes TD-80 (A-382).

### Known issues / accepted deviations
- HR-007: a part checked at its lowest possible version is not marked in the report (F-6; waiver by the owner).
- REQ-DEPS-015 names three kinds as not checked, the tool names five (accepted by the owner).
- Godot's engine and the native libraries inside Python packages are named but **not checked** for flaws (F-2).
- `specs/mia/amendments/A-328/requirements-core.txt` keeps the old pins; GitHub may read it as a manifest (F-4).
- A-381, A-383, A-384 still say `Status: proposed` in the log; some `Draft` headers remain (F-7).
- F-9: smaller items, backlog.
- GitHub closes its alerts only once the default branch holds the new versions.

### Conflict resolutions
None. `goal/v4.kokoro` (5 commits, `a552a517`) merged into the branch without conflict (`b8d55372`); it brought only specs, apply scripts and protected tests (A-374).

### Checks on the merged state (`b8d55372`)
| Check | Result |
|---|---|
| Image build from the commit | built; `localhost/mia:latest` restored afterwards |
| Whole set (TC-DEPS-012, `compare/side.sh`), Python | 4286 results: 4240 pass, 41 skip, 3 expected failures, 2 failures (below) |
| `test_reviewctx_routes`, "the branch changes no program file" | red before the version changes too |
| `test_checkout_untouched` | failed because the report was ticked during the run; passed when run alone on the clean checkout |
| JavaScript; PostgreSQL contract | 404/404; 133 pass, 33 skipped; contract exit 0 |
| Quality gate; live flaw check | clean, 0 audit exceptions; 70 parts, 0 with a flaw |

### For deployment
The running `mia-live` stack is untouched. It gets the new versions when an image is built from the merged line.
