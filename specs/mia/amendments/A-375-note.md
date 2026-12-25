# A-375 (G-V4.KOKORO.REPO): checks that move to the core's repository

Proposed by the agent 2026-12-24. Status: **part 1 installed by the owner 2026-12-25** (MIA-Kokoro `f818738`), part 2 (MIA's side) installed by the owner 2026-12-25 (MIA-Kokoro `aa38613`).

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

## Part 2: MIA's side (drafted at T-23)
`bash tools/apply_amendment_a375_part2.sh`, then `--do`. It changes MIA and adds one file to the clone of MIA-Kokoro. Install it with the T-23 commit: the tree is not
green without it.

| Check | What part 2 does | Where the check runs afterwards | Change of the fixed set |
|---|---|---|---|
| TC-KOK-015 (`test_kokoro_quality.py`), `tools/quality_gate.sh`, `ruff.toml`, `pyrightconfig.json` | removed from MIA (the script compares the configuration with the clone first) | MIA-Kokoro (part 1; run by the owner's install and at T-22) | none |
| TC-KOK-009 (`test_kokoro_own_tests.py`) | the list is the tests of core modules that stay in MIA (9 files), run against the installed core without MIA's modules | these in MIA; the 45 moved ones in MIA-Kokoro, whose checkout holds no module of MIA (`tools/run_tests.sh`; test and skip counts per file equal to MIA's before the removal) | `relax`: in MIA-Kokoro no test marked REQ-KOK-039 removes anything, the absence of MIA is by the checkout |
| TC-KOK-013 (`test_kokoro_description.py`) | reads the README from the installed core's package metadata, examples run against the installed core | MIA, on the pinned text | none |
| TC-DEPS-003, 004 (`test_deps_files.py`) | the lock may hold the core's one entry `mia-kokoro @ .../archive/<40 hex>.tar.gz`; it must equal the dependency file, be hashed, and the installed core must report that commit; it has no version to compare with the venv record | MIA | `relax`, needs the owner: REQ-DEPS-006 (Binding: fixed) says every entry is `name==version`; REQ-DEPS-007 compares versions with a list that has no core |
| TC-DEPS-007, 010 (`test_deps_flaw_check.py`) | the core is no part asked of the advisory service; the search for the service's address covers the installed core | MIA | none (the core was never a part) |
| `stages.yaml`, `conv-*` paths | `mia_kokoro/...` becomes `requirements.txt` | MIA: a change of the core arrives only as another commit there | every other commit of the core now starts the five stage 4 runs, also one that does not touch the run machinery |
| the install checks of `tests/test_core_package.py` (build back end, install from a copy and from a commit's archive, no commit for a folder) | new `tests/test_core_package.py` in MIA-Kokoro (4 tests; tried on a copy of the clone, gate clean) | MIA-Kokoro; MIA's file keeps the checks on the installed core | none |

Proposed text for REQ-DEPS-006 (not edited): "... each with one exact version and its file hashes; the core of MIA's own repository by the source archive of one commit and its
hash." REQ-DEPS-007: "... except the packages of REQ-DEPS-001 ... and the core."

Not drafted: the entries of IF-406 to IF-411 in `specs/mia/decomposition.yaml` (D-1031). They need nodes, interface requirements and ports, that is a new cut of the node tree
(skill `decomposition`), not a path change; no check is red for it.

Tried by the agent (2026-12-25, `mia312`) on a throw-away copy of the worktree with the script run by `--do`: see the implementation log, REPO T-23.
