# A-375 (G-V4.KOKORO.REPO): checks that move to the core's repository

Proposed by the agent 2026-12-24. Status: **announced, no drafts yet**. Draft after T-22 (the layout of MIA-Kokoro) and install with T-23.

| Check in MIA | Why it cannot stay as it is |
|---|---|
| `test_kokoro_quality.py` (TC-KOK-015) | runs the gate over the folder `mia_kokoro`; the gate and its configuration move to the core |
| `test_kokoro_own_tests.py` (TC-KOK-009) | copies MIA and runs the core's tests; those tests move (D-1034) |
| `test_kokoro_description.py` (TC-KOK-013) | reads `mia_kokoro/README.md`, which is not part of an installed package |
| `stages.yaml`, `conv-*` paths | name `mia_kokoro/*.py`; after the split the change that matters is the pin in `requirements.txt` |

Each check is moved, not dropped: MIA removes it only in the same change that shows it running in MIA-Kokoro.
