# A-350 – red check TC-KOK-015 (the quality gate)

Plan step 4 of G-V4.KOKORO, after A-328 (the gate's configuration). Draft in `specs/mia/amendments/A-350/`, installed by `bash tools/apply_amendment_a350.sh --do` (new files only). The handover of 2026-12-20 called it "A-329"; the register refused that number (the block A-320..329 counts as used up because the handover names A-329), so the owner gave the block A-350..359 (2026-12-20; A-340..349, first named by the owner, is CTXQUALITY's, D-1000).

## What it adds (1 file)
| File | Check | Fails today because |
|---|---|---|
| `tests/acceptance/kokoro/test_kokoro_quality.py` | TC-KOK-015, two tests: (1) REQ-KOK-047: `ruff.toml`, `pyrightconfig.json`, `tools/quality_gate.sh`, `requirements-core.txt` are byte for byte the drafts in `specs/mia/amendments/A-328/`; (2) REQ-KOK-046: `bash tools/quality_gate.sh mia_kokoro` exits 0 and prints `quality gate: clean` (the gate includes the per-line exception search) | (1) green; (2) no package `mia_kokoro` (FOLDER T-11). After FOLDER it stays red on `audit` until the dependency goal moves Flask 3.1.0, lxml 5.3.0, requests 2.32.3 (owner decision 3 in `A-328-note.md`) |

## Validity, run on a scratch copy (HEAD `9febedbe`, this draft, a stub package `mia_kokoro` as in A-328)
- Clean stub: test (1) green; test (2) red only on `audit` (the same 5 advisories as A-328, pip-audit lists each twice), the other eleven checks ok. Run time about 75 s.
- `requirements-core.txt` without the three packages: test (2) green, test (1) red naming `requirements-core.txt`: both tests can pass and can fail.
- Planted `# noqa` and `max-complexity = 9` in `ruff.toml`: test (1) names `ruff.toml`; test (2) reports `lint` and `exceptions`.
- Readability check (`test_doc_check.py`): 0 errors, 0 warnings.

## For the owner
- The draft is staged outside the repo (the deny rule `Edit(tests/acceptance/**)` also matches the drafts folder): `cp -r /tmp/claude-1000/s/180452330469/scratchpad/A-350 specs/mia/amendments/A-350` would also copy this note and the script, so copy only the test: `mkdir -p specs/mia/amendments/A-350/tests/acceptance/kokoro && cp /tmp/claude-1000/s/180452330469/scratchpad/A-350/tests/acceptance/kokoro/test_kokoro_quality.py specs/mia/amendments/A-350/tests/acceptance/kokoro/`.
- Then install with `--do` and commit; the file falls under the protected `tests/acceptance/**` already.

## Next
Checks still not writable: TC-KOK-008, 009, 010, 011, 013, 016, 017 (reasons in `A-324-note.md`); then `plan.md` (handover step 3).
