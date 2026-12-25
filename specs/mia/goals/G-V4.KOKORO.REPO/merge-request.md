## G-V4.KOKORO.REPO: MIA-kokoro in a repository of its own (no version, subgoal)

**Goal:** G-V4.KOKORO.REPO (subgoal of G-V4.KOKORO, supervised)   **Branch:** goal/v4.kokoro.repo → goal/v4.kokoro
**TLS / HLS / plan:** the parent's (`../G-V4.KOKORO/`: `high-level-spec.md`, `plan.md`)
**Goal record:** `goal.md`   **Implementation log:** `../G-V4.KOKORO/implementation-log.md`
**Verification report:** `verification-report.md` (approved by the owner 2026-12-25; verdict: verified with accepted deviations)

### What changes
- The core leaves MIA: `mia_kokoro/`, its tests and its quality gate now live in https://github.com/maldun/MIA-Kokoro.
- MIA names one commit of it, `f818738`, in `requirements.txt` and the lock file with its hash.
- MIA hands the core its root folder; the core reports which commit it is.

### Requirements implemented
REQ-KOK-040, 041, 044, 046, 050, 051 (6 of 6 verified). One commit for T-21 and T-23; T-22 has three `docs` commits (its program work is in the other repository).

### Plan amendments
A-373 (TC-KOK-016, stage step `core-version`), A-374 (tests find the core through the import system), A-375 (gate and checks move to the core), A-376 (node N-7, IF-406 to 411): installed by the owner. D-1032 to D-1038.
Change of the fixed set (M52): `relax` of REQ-DEPS-006 and 007 (D-1038, A-375); their text is not yet changed (F-2).

### Agent changes
None: no skill, pipeline, prompt, eval suite, model pin or budget changed. No new baseline. No quick eval subset and no real model run, neither in Verify nor here.

### Frozen requirements unchanged (goal_check.py --parent-ref goal/v4.kokoro)
No frozen requirement changed. The three errors found in Verify (F-3) are resolved; no error is new against the parent.

### Resolved feedback items
None.

### Known issues / accepted deviations
- F-1: the five `conv-*` stage 4 runs were not run (accepted by the owner).
- F-2: the text of REQ-DEPS-006 and 007 lags their relaxation; amendment to follow.
- F-3 (resolved after Verify): IF-406 to 411 approved by the owner 2026-12-25; IF-408's parent re-mapped to NFR-8. The header of the N-7 requirements file still says `Draft`.
- F-5: graph ids and list order are observable and stated in no requirement.
- F-6: the rebuild check ran for one module; TR-KOKORO-016 asks for each moved module.
- F-7: several core modules have little or no direct test in MIA-Kokoro.

### Conflict resolutions
None. `goal/v4.kokoro` (`d6c4e51b`) is already contained in the branch.

### Checks on the merged state
See the table in the verification report (program unchanged since `e3d1e675`). Re-run for this request:
| Check | Result |
|---|---|
| JavaScript | 404/404 |
| `check_sysml_model.py` | OK |
| Unit suite (in the worktree) | 2772 run, 7 skipped, 2 expected failures, 4 errors: four browser test classes, whose mock server runs in the old `localhost/mia:latest`, which has no `mia_kokoro` |
| Those four classes on an image built from this branch | 18/18 OK (`MIA_IMAGE` set from outside, no file changed; `latest` not touched; image removed) |

### After the merge
- An existing checkout keeps a `mia_kokoro/` folder holding only `__pycache__`; it is a leftover and can be deleted.
- Every venv and image that runs the merged line needs the pinned core (`pip install -r requirements.txt`).
- Rebuild `localhost/mia:latest` from the merged line (`bash deploy/build.sh <tag>`); until then the four browser test classes fail.
