# A-383 (proposed): TC-OPR-011 reads the lock (REQ-OPR-011, REQ-DEPS-009)

Proposed by the agent, 2026-12-24 (task T-03). Change of the fixed set: none.

| File | Change |
|---|---|
| `tests/acceptance/test_view_backend.py` (protected) | TC-OPR-011 asks for `pip install -r …requirements.lock` in the release stage, and for every package of `requirements-db.txt` in the lock |
| `specs/mia/nodes/N-4-evaluation-operation/nodes/N-4.2-operation/test-spec.md` | row and scenario of TC-OPR-011 say the same |

Why: TC-DEPS-005 (REQ-DEPS-009) allows the Containerfile no requirements file but the lock; the old TC-OPR-011 asks for an install of
`requirements-db.txt`. Both cannot hold. The text of REQ-OPR-011 ("with the packages of `requirements-db.txt`") stays true and unchanged.
Until installed, TC-OPR-011 is red on `goal/v4.deps`.

Run: `bash specs/mia/amendments/A-383/apply.sh` (the owner; it commits nothing).
