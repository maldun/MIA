# A-366 – stages.yaml and architecture.sysml name the moved modules

G-V4.KOKORO.FOLDER T-11 to T-19. Two files: `stages.yaml` (repository root) and `specs/mia/architecture.sysml`.

## What changes
- `stages.yaml`, the five `conv-*` steps: `common_operations.py` and `harness.py` named the stand-ins, so a change of the code did not invalidate a long run. Now `mia_kokoro/common_operations*.py` and `mia_kokoro/harness*.py` (with their split parts). Added for the same reason: the parts of `pipeline` and `pipeline_graph`, and `mia_kokoro/converted_run*.py` (the run of a converted skill left `skill_converter` in T-19). `merge_gate.py` matches with `fnmatch`.
- `architecture.sysml`: 46 entries of `modules` lists renamed to `mia_kokoro/...` and `mia_kokoro/web/...`. Every listed path exists. Nothing else changes.

## Left as prose (owner may want a later pass)
Comments and `doc` texts that mention old file names: `architecture.sysml` (for example "Today its modules are still woven into MIA's" and "Today: graph_api_v2.py ..."), `specs/mia/model/*.sysml`, the goal's `architecture-preview.sysml` (history), `decomposition.yaml`, `plausibility.yaml`. The requirement doc texts mirror requirement sentences and must not change alone. No `.sysml` file but `architecture.sysml` has a `modules` list. `mia_graph_web.py` (MIA's composition of the web part) is in no list.

## Also to know
T-12 had already renamed some `stages.yaml` paths in place; this amendment does the rest as a draft, since the plan counts `stages.yaml` as protected.

## Validity (scratch clone of 188cdcbd, 2026-12-22)
- `bash tools/check_sysml.sh` with the drafted model: 5 files, 0 errors, 0 warnings.
- `tools/check_sysml_model.py`: the head reports two problems (`sandbox_runner.py` not found; CON-1: doc differs from the HLS sentence); with the draft only CON-1 is left, which this amendment does not touch.
- `run_stages.py --dry-run` reads the drafted stage file.
