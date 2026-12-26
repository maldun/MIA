# A-390 (G-V4.KOKORO T-24): protected checks find the files that moved to the core

Proposed by the agent 2026-12-26 (D-1060, D-1061 (3)). Status: proposed (the owner installs).
Install: `bash tools/apply_amendment_a390.sh` (shows the diff), then `--do`.

- `tests/helpers/rules_graphs.py`: the converted skills (TR-RULES-004) are built from MIA's and the core's skills; the expected count stays 17.
- `tests/acceptance/`: `test_builder_limits`, `test_builder_workflow`, `test_common_operations`, `test_contracts`, `test_migration_run`, `test_migration_writers`,
  `test_pipeline_graph`, `test_skill_binding`, `test_stored_graph_run` read a moved file from the core (`DEFAULT_LIBRARY_DIR`, `DEFAULT_SKILLS_DIR`, `node_entries`,
  `seed_shipped(..., with_core=True)`). No expected value changes.
- `stages.yaml`: the trigger paths of three `conv-*` stages lose the moved files; a new core still triggers them through `requirements.txt`.
- Tried by the agent (2026-12-26, scratch clone of `6cd9475a` with this patch, `mia312`): the failing modules among these, the other modules that failed only on the
  skill count, and `tests/test_deploy_current.py` pass.
- **Not changed, pass today but see only MIA's files:** for example the shipped-nodes case of `test_toolbox` and the conversion records of `test_skill_conversion`;
  the core's own files are tested in MIA-Kokoro and by TC-KOK-020.
- Red before this goal and still red: `test_reviewctx_routes` TC-RCX-013.
