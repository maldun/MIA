# A-391 (G-V4.KOKORO, Verify F-10 and F-11): the model and the specification hold the core's files and requirements

Proposed by the agent 2026-12-26 (owner's request in chat: add the missing requirements; duplicates are accepted). Status: proposed (the owner installs).
Install first, then A-392: `bash tools/apply_amendment_a391.sh` (shows the files), then `--do`.

- `architecture.sysml`: the two moved files are named as the core's (F-10); the generated block is written again and holds REQ-KOK-052, 053 (F-11). The large diff is reordering.
- `specs/mia/test-requirements.md`: TR-KOKORO-001 to 016 copied unchanged from the goal, their IDs added to the groups EX, DA, EP, CR.
- `specs/mia/nodes/N-7-kokoro-core/`: REQ-KOK-001 to 053 (with their status lines as the goal has them, plus a History line) and the test specification, copied from the goal.
- Tried in a scratch clone (2026-12-26): `check_sysml_model.py` OK, `check_sysml.sh` 0 errors, `quality_check.py` ok, `trace_check.py` 622 -> 620 errors and no new one.
- **Cost:** `decomp_check.py` goes from 543 to 649 errors: N-7 is a high-level node in the record and the copies are low-level with parents in the goal's own spec.
