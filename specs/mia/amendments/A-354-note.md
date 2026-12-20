# A-354 – real side of IF-408 (context graphs as a service of the core)

G-V4.KOKORO.SEAMS T-03 (product commit after `cb9c756c`). One protected helper changes: `tests/helpers/contract.py` gets `_KokoroContextAdapter` and a `real_subject` branch for IF-408, so TC-IF-408-01..04 run on the real core instead of skipping. The adapter wraps the services of `kokoro_setup.build`: the real `BuilderRuns`, the stored `context.build` skill under a scripted model (one item per document line), the services' own `read_context`; it translates the core's `BuilderRefused` into the mock's class, background runs into waited results, and `graphs[id]["version"]` into the stored current version. Draft staged outside the repository (written by `mia-implementer`, reviewed by the main session), installed by `bash tools/apply_amendment_a354.sh --do`.

## Validity (export of the T-03 state with the draft laid over)
- TC-IF-408: 8 run, OK, none skipped.
- Planted, one at a time: dropping the `proposed` filter fails TC-IF-408-01; `max` for the budget fails -03; disabling the `bad_model` check fails -02.
- The real side also found a defect first (REQ-KOK-019: a missing context graph raised the storage layer's `StorageError`, not the contract's `ValueError`); fixed in `context_builder.StoredContexts.read` with a unit test.

## For the owner (not in this amendment)
- Four re-exports of `graph_api_v2` stay only because protected files import them: `apply_change`, `content` (`tests/helpers/replay_*.py`, `test_replay_move.py`), `derive` (`test_replay_contract.py`), `restore_version` (`test_reviewctx_editor.py`). A small amendment switching those imports to `graph_edit` lets them go (D-975).
