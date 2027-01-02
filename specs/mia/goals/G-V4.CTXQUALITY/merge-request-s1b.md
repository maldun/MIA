## G-V4.CTXQUALITY, slice S1b: create a graph, readable labels, plain drag (no version)

**Goal:** G-V4.CTXQUALITY (subgoal of G-V4; supervised). This merges slice S1b only; the goal stays open.   **Branch:** goal/v4.ctxquality → goal/v4
**Goal record:** specs/mia/goals/G-V4.CTXQUALITY/goal.md; plan: `plan.md`, `s1b-plan-notes.md`
**Verification report:** `verification-report-s1b.md`, second re-verification on `b0fc48b8` (verdict: verified with accepted deviations), accepted by the owner 2027-01-01 (D-1094)
**Implementation log:** `implementation-log.md`

### What changes
- Graph page: "New graph" button and form for the owner; a step shows its name, a connection its relation, the panel the state and the ID; a plain drag moves, Shift-drag connects in edit mode; the "later" lines of EDIT and REPLAY are gone.
- API: route 15 creates an empty graph (IF-104 v4); a refused write changes nothing; broken or too long IDs are refused (IF-102 v11, v12).
- Options in `setup_cfg.json`: `reader_docling_seconds` (120), `char_limit_ctx_name` (50), `graph_id_max_chars` (64, at most 80).
- Core: MIA-Kokoro `ef8d8a7` (D-1085, D-1088, D-1091, D-1093, D-1095).
- From `master` (`50278285`): among others the ROCm override is unset by default (`compose.rocm-gfx.yaml`), the stack test unloads its models.
- Docs only: `BIBLIOGRAPHY.md` (F-18).

### Requirements implemented
REQ-API-105 to 112, REQ-GA-212 to 223, REQ-CTQ-055, REQ-CTQ-056. The matrix is in the report.

### Agent changes
None: no model step, prompt, skill, pipeline, tool, budget or model pin. `library/`, `skills/` and `eval/` are unchanged.

### Plan amendments
A-348, A-400 to A-410, A-412, A-413, A-414. A-412 and A-413 change IF-102 (frozen at N-0): their agreement boxes in `goals/G-V4/goal.md` are the owner's.

### After the verified commit
A-414 (one test requirement moved), the core `7203dba` → `ef8d8a7` (one warning in the log and its test, F-19), documents, and the merge of `goal/v4` (`465ed317`, five files of CHATPIPE's Explore note, no conflict). No third re-verification.

### Known issues / accepted deviations
- F-06 (D-1090); F-18, F-20, F-21 and, with the new warning, F-19 (D-1094). Long names make a large picture small: FB-033.
- TR-CTQ-027 and THR-023 are Draft. Two server processes on one files store: open deferral.
- Test modules that start `localhost/mia:latest` skip or fail while that image holds an older core.
- `test_checkout_untouched.py` is red on its first run in a fresh checkout (it makes the certificates).

### Checks on the merge candidate
Run 2027-01-01, venv `mia312` with core `ef8d8a7`. Containers and stack on `b34b3126`, the rest on the merged state `0caa192c`; between the two only files under `specs/` changed.

| Check | Commit | Result |
|---|---|---|
| Python without browser or container, 378 modules | `0caa192c` | all OK (3441 tests, 41 skipped) |
| `tests/js`; acceptance `.test.mjs` | `0caa192c` | 448 pass; 139 pass, 36 skipped |
| Browser, container, stack, PostgreSQL, 62 modules, image `localhost/mia:ctxq-b34b3126` | `b34b3126` | all OK; TC-CGB-051 (real model) skipped; four needed a second run (setup of the scratch clone, see the log) |
| `test_delivery_on_stack.py` (real model server) | `b34b3126` | 6 of 6 OK |
| `tools/contract_postgres.sh` | `b34b3126` | 14 and 3 OK |
| `test_checkout_untouched.py` | `b34b3126` | red, then OK (known) |
| `check_sysml.sh` | `b0fc48b8` | 5 files, 0 errors; no model file changed since |
| `check_sysml_model.py`; trace check; `goal_check.py` | `0caa192c` | OK; 620 errors (622 before A-414); 599, as at the first verification |

`merge_gate.py` was not run; lint, type and security tools are not configured for MIA.

### History
The branch is pushed and holds merges of `goal/v4` and `master`; its commits are kept as they are (merge commit, no rewrite), as for S1a.

### After the merge
- Refresh the living MVP with `deploy/deploy-current.sh`.
- Record the merge commit in the Phases table of `goal.md`.
- Next slice: S1 (review comparison).
