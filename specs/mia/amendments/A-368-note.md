# A-368 – gate exceptions for the sandbox and one seeded shuffle

G-V4.KOKORO.FOLDER T-18: after the redesign (commit `2fcc6b19`), these findings remain because they are what the code is for. The draft excepts them per file, in the gate's configuration, each with its reason. No per-line comment in code (REQ-KOK-046, TC-KOK-015), no raised limit, no excluded file.

## The exceptions
| Finding | File (`mia_kokoro/`) | Reason |
|---|---|---|
| ruff S311 | `harness_suite.py` | seeded shuffle for a reproducible case sample |
| ruff S603 (4 sites) | `sandbox.py` | starting the sandbox wall and podman is the point |
| ruff S108, bandit B108 | `sandbox_constants.py` | `/tmp` is the private tmpfs inside the sandbox |
| ruff S102, bandit B102 | `sandbox_runner.py` | exec of the script is what the runner is for |

A per-file exception also covers later sites of the same rule in that file (e.g. a fifth `subprocess` call in `sandbox.py`). Review has to watch this.

## What changes (5 files, drafts under `specs/mia/amendments/A-368/`)
- `ruff.toml`: four entries in `per-file-ignores`.
- `tools/quality_gate.sh`: bandit has no per-file setting for B102 and B108, so `sast` runs the package without the two files and then each of them with only its own test skipped.
- `tests/acceptance/kokoro/test_kokoro_quality.py` (protected): it pinned all four configuration files to the A-328 drafts and would fail. It now names the amendment per file (`ruff.toml` and the gate: A-368; the other two: A-328). Still byte for byte, so any further exception needs a new amendment.
- `requirements.md`, REQ-KOK-046 and its mirror in `architecture.sysml`: "no exception" becomes "no exception other than the per-file exceptions of amendment A-368". Without this the configuration contradicts the requirement.

`pyrightconfig.json` and `requirements-core.txt` do not change. TR-KOKORO-013 and the TC-KOK-015 rows of `test-spec.md` stay true ("0 exceptions" there means per-line ones).

## For the owner to decide
- Outcome criterion OC-3 in `goals/G-V4.KOKORO/goal.md` and `goals/G-V4.KOKORO.FOLDER/goal.md` still says that no exception was granted. This draft does not change the goals: either amend OC-3 too, or Verify records the five exceptions against it.
- To the earlier question about these findings the recorded answer was "Redesign the code". This draft is for what the redesign did not remove.
