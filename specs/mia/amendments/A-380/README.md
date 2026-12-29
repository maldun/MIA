# A-380 (proposed): install the checks of G-V4.DEPS

Proposed by the agent, 2026-12-24. Change of the fixed set: none (new checks of a new goal).
Installs `tests/acceptance/deps/` (TC-DEPS-001 to 010, with the recorded replies of the flaw service and the venv's package list of 2026-12-24)
and appends TR-DEPS-001 to 006 to `specs/mia/test-requirements.md`. The checks are red until T-01 to T-04.
Run: `bash specs/mia/amendments/A-380/apply.sh` (the owner; it commits nothing).
