# A-353 – real sides of IF-406 and IF-407; the corpus hands MIA's registry to the core

G-V4.KOKORO.SEAMS T-02 (product commit `62266aaa`). Two protected helpers need a change; both found by the implementer, reproduced by the main session. Drafts staged outside the repository, copied by the owner into `specs/mia/amendments/A-353/tests/helpers/`, installed by `bash tools/apply_amendment_a353.sh --do`.

## What changes
| File | Change | Why |
|---|---|---|
| `tests/helpers/contract.py` | `real_subject` gives `_KokoroSetupAdapter` (IF-406: `kokoro_setup.build`, an `echo` skill on the `chat` pipeline whose `converse` is the model handed in) and `_KokoroRegistryAdapter` (IF-407: `agent_registry.registry`, `AgentParts`, `TableSet`, a shared files store whose `view(sets)` is a `Storage` and whose `records` lists the backend names) | the real sides of TC-IF-406-01..04 and TC-IF-407-01..04 were skipped for lack of an adapter (`REAL_NOT_READY`) |
| `tests/helpers/kokoro_corpus.py` | `mia_core` passes `registry=mia_registrations.registry()` | the core has no default for MIA since T-02 (D-973); TC-KOK-017 failed on `skill/old|converted/check_speech`, which needs MIA's `apply_rules`; the app (`web_app`) passes the same registry, so the recorded behaviour is the app's |

## Validity (export of `62266aaa` with the drafts laid over, 2026-12-20)
- TC-IF-406: 8 run, OK, none skipped. TC-IF-407: 8 run, OK, none skipped. TC-KOK-017 (`test_kokoro_references.py`): 3 run, OK (without the second file: 1 failure naming `check_speech`).
- Planted: `TableSet.namespace` always empty: TC-IF-407-03 and -04 real sides fail; the mock sides stay green.

## For the owner (not in this amendment)
- `contracts/IF-406-core-setup.md` (protected) lists an `is_owner` argument of `build`; v2 and the code have `access` (D-1021: `AccessCheck` object) instead. The text needs the correction by an amendment of its own.
- The core's notice bus is in-process only (D-1020): services in two processes on one data folder do not hear each other on the files store (PostgreSQL does, TC-IF-411-01). Say so in IF-411/IF-406 if that should be written.
