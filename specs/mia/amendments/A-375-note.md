# A-375 (G-V4.KOKORO.REPO): checks that move to the core's repository

Proposed by the agent 2026-12-24. Status: **part 1 installed by the owner 2026-12-25** (MIA-Kokoro `f818738`), part 2 (MIA's side) still open, with T-23.

| Check in MIA | Why it cannot stay as it is |
|---|---|
| `test_kokoro_quality.py` (TC-KOK-015) | runs the gate over the folder `mia_kokoro`; the gate and its configuration move to the core |
| `test_kokoro_own_tests.py` (TC-KOK-009) | copies MIA and runs the core's tests; those tests move (D-1034) |
| `test_kokoro_description.py` (TC-KOK-013) | reads `mia_kokoro/README.md`, which is not part of an installed package |
| `stages.yaml`, `conv-*` paths | name `mia_kokoro/*.py`; after the split the change that matters is the pin in `requirements.txt` |

Each check is moved, not dropped: MIA removes it only in the same change that shows it running in MIA-Kokoro.

## Part 1: the gate of MIA-Kokoro (drafted at T-22, `A-375/`)
`bash tools/apply_amendment_a375.sh`, then `--do`; it writes into the clone `/home/maldun/prog/Python/MIA-Kokoro` (`MIA_KOKORO_DIR`), not into MIA.

| File there | Compared with MIA's |
|---|---|
| `ruff.toml`, `pyrightconfig.json` | byte for byte the same |
| `tools/quality_gate.sh` | the same checks and limits; the repository root is copied to `mia_kokoro/` in a temporary folder first, `PKG` is fixed, the default interpreter is `python3` |
| `tests/acceptance/test_kokoro_quality.py` (TC-KOK-015) | the digests of the four configuration files stand in for the comparison with the amendment folder (not in that repository) |
| `.claude/settings.json` | new: deny rules for these files, `tests/helpers/`, `requirements-core.txt` and `git push` |

Tried on a copy of the clone (2026-12-25): TC-KOK-015 two tests OK; a planted file gave findings in pep8, format, lint, types and exceptions.
