# A-374 (G-V4.KOKORO.REPO): protected tests find the core where Python imports it

Proposed by the agent 2026-12-24. Status: proposed. Can be installed now: it holds with the folder in MIA and with the core installed.
Install: `bash tools/apply_amendment_a374.sh` (shows the diff), then `--do`.

- `tests/helpers/kokoro_core.py` (`package_dir`) and `test_graph_loader`, `test_run_graph_order`, `test_eval_platform`, `test_graph_records`,
  `test_migration_writers`: the path of a core file comes from the import system, not from `REPO/mia_kokoro`. Change of the fixed set: none; no expected
  value changes.
- Checked by the agent (2026-12-24, `mia312`, folder in MIA), installed and draft alike green: the five test files (7, 6, 17, 20 and 1 tests) and,
  with the draft helper, `test_kokoro_` scan, defaults, web_part, edit, core_services and trust. Not run with the draft helper: the other KOKORO tests.
  Not checked: with the core installed (no project file before T-21).
