# A-357 – protected importers use graph_edit; TC-IF-409-02 frees the turn for another thread

G-V4.KOKORO.SEAMS, findings of T-03 and T-04. Seven protected files change; drafts staged outside the repository, installed by `bash tools/apply_amendment_a357.sh --do`.

## What changes
| Files | Change | Why |
|---|---|---|
| `tests/helpers/replay_sequences.py`, `replay_contract.py`, `replay_generator.py`; `tests/acceptance/test_replay_move.py`, `test_replay_contract.py`, `test_reviewctx_editor.py` | `graph_api_v2.apply_change / content / derive / restore_version` become `graph_edit.…` (and the matching `import`); `create_app` and `GraphReader` calls stay on `graph_api_v2` | D-975: the web layer no longer re-exports the core's names; four names stay in `graph_api_v2` only for these files and can go after this amendment |
| `tests/acceptance/contract/test_if_409_model_access.py` | TC-IF-409-02: the turn must be free for a second thread (acquire, release, within 2 s) | the turn table lets a holder pass itself, so a failed call that kept the turn went unseen when the same thread acquired again (found by T-04's planted defect) |

## Validity (export of the branch head with the drafts laid over)
- TC-IF-409: 8 run, OK; `test_replay_move` 1, `test_replay_contract` 4, `test_reviewctx_editor` 5: OK.
- Planted (the mock keeps the turn after an unreachable call): the new TC-IF-409-02 fails on the mock side; the installed version hangs on it (the same thread waits for its own lock), so the change is a real tightening.

## After install (product, not protected)
Remove the four re-exports `apply_change`, `content`, `derive`, `restore_version` from `graph_api_v2.py` (the session does it with a unit test that the module no longer has them).
