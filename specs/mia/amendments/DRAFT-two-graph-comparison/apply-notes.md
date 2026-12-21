# Apply notes for A-TBD (list only; no script, nothing edited)

When the owner approves and gives real IDs, an install would touch these files. Protected ones are the owner's to apply (script written then, built on `tools/amendment_lib.sh`, one `! bash <path>` line).

Product text, goal folder `specs/mia/goals/G-V4.CTXQUALITY/`:
- `requirements.md`: new REQ-CTQ-TBD-1, -2, -3, -4, -5, -6, -7 (replacing the placeholders); history lines on REQ-CTQ-004, REQ-CTQ-007, REQ-CTQ-019 to REQ-CTQ-022; a new group (SG) in the groups table.
- `high-level-spec.md`: N-4.3 and N-6 rows, HR-007, HR-010, HR-019, new HR-TBD-1.
- `test-spec.md`: TC-CTQ-TBD-1 and TC-CTQ-TBD-2; the rule fixed in advance under "Statistical checks".
- `eval-spec.md`: cost row of one comparison.
- `goal.md`: scope line (slice S2 builds both graphs; S1 comparison reads them).
- `top-level-spec.md`: only a FR-140 line, if the owner wants it.
- `architecture.sysml`: attributes listed in the proposal; run `bash tools/check_sysml.sh` and `python3 -I tools/check_sysml_model.py .` after.

Protected (owner applies):
- `test-requirements.md`: TR entries for the new TCs.
- `decomposition.yaml`, `stages.yaml`: new subject attributes, order S1 node first then S2 builds both graphs.
- `tests/acceptance/` for the scripted comparison: new red tests written in Plan, not by amendment.

Not touched: `tests/helpers/`, `contracts/`, `eval/`, `deferred.md`, any `Status:` line (the owner approves in the usual way).

After install: `python ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests`.
