# A-377 (G-V4.KOKORO.REPO, finding F-2): the text of REQ-DEPS-006 and 007 names the core's lock entry

Proposed by the agent 2026-12-25 at the owner's request. Status: **accepted by the owner 2026-12-25** (told the session to commit it).

- Change of the fixed set (M52): `relax` of REQ-DEPS-006 (Binding: fixed), already decided in D-1038 (2) and installed for the tests with A-375 part 2. REQ-DEPS-007 is `open`.
- `specs/mia/goals/G-V4.DEPS/requirements.md`: text and acceptance criterion of REQ-DEPS-006 and 007 except the one entry of MIA's own core; history lines.
- `specs/mia/goals/G-V4.DEPS/test-spec.md`: the Then line of TC-DEPS-003 and 004.
- `specs/mia/architecture.sysml`: the two doc lines of the generated block (`tools/gen_node_requirements_model.py`).
- No test, program or lock file changes: `tests/acceptance/deps/test_deps_files.py` already checks exactly this.
