# A-381 (proposed): the core's and the gate tools' pins move with G-V4.DEPS

Proposed by the agent, 2026-12-24 (task T-01, REQ-DEPS-001). Change of the fixed set: none.

| File | Change |
|---|---|
| `requirements-core.txt` | Flask 3.1.0 → 3.1.3, lxml 5.3.0 → 6.1.1, requests 2.32.3 → 2.34.2; the comment about the known advisories is replaced |
| `requirements-dev.txt` | requests 2.32.3 → 2.34.2 with the sha256 of the wheel, as published on PyPI |
| `tests/acceptance/kokoro/test_kokoro_quality.py` (protected) | TC-KOK-015 compares `requirements-core.txt` with this folder instead of A-328; docstring says so. No check, limit or exception changes |

Why: TC-DEPS-001 needs the new versions in every pin file; TC-KOK-015 stays red until it names the amendment that installed the core's pins last.

Run: `bash specs/mia/amendments/A-381/apply.sh` (the owner; it commits nothing). Then T-01 moves `requirements.txt` and upgrades `mia312`;
until then the core's file and `requirements.txt` differ, so both belong to T-01's commits.
