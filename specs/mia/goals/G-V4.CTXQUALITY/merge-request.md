## G-V4.CTXQUALITY, slice S1a: shared review steps (no version)

**Goal:** G-V4.CTXQUALITY (subgoal of G-V4; supervised). This merges slice S1a only; the goal stays open.   **Branch:** goal/v4.ctxquality → goal/v4
**Accepted by:** the owner (merge by the owner; re-verification approved 2026-12-27)
**Goal record:** specs/mia/goals/G-V4.CTXQUALITY/goal.md
**TLS, HLS, plan:** `top-level-spec.md`, `high-level-spec.md`, `plan.md` in the goal folder
**Verification report:** `verification-report-s1a-rerun.md`, at `89a09660` (verdict: verified with accepted deviations; approved). First report `verification-report-s1a.md` ("not verified") led to the fixes.
**Implementation log:** `implementation-log.md`

### Transcript review
**Waived for S1a by the owner, 2026-12-28.** The verification verdict depended on a person doing it; it was not done.

### What changes
- The review's search, snowballing, ordering and paper reading are shared steps (`review_steps_core.py`, `paper_reader.py`), also in the library as `code.review_search`, `code.review_snowball`, `code.review_order`, `code.read_paper`.
- OpenAlex access with a key from the keyring or a secret file, sent as a header only (`openalex_access.py`, overlay `deploy/compose.openalex.yaml`).
- Docling as the paper reader, in a container with no route out; pdftotext as fallback.
- Docs only: two experiment records (`experiment-graph-*.md`, `experiment-battletech.md`), not part of the verdict.

### Requirements implemented
REQ-CTQ-034 to REQ-CTQ-054, measure HR-030 (54 of 102 gold studies within the first 800; at least 45 asked). REQ-CTQ-054 has an acceptance check (12 of 12) but no eval criterion, suite or holdout (F-06).

### Agent changes
**Models:** no pin changes. MP-light `38044be4f923`.

| Skill / pipeline | Old | New | What changed |
|---|---|---|---|
| `review_keywords` / `review.keywords` | skill 3 / @3 | skill 5 / @5 | field `core_term` added to schema and prompt |
| `review_core_term` / `review.core_term` | – | skill 1 / @1 | new: second look at the core term, checked in code |
| `review.read` | – | @1 | new: paper reader step |
| `review.search` | – | @2 | new: search, snowball, order with venue value |
| `ctxquality.corpus` | – | @2 | corpus recording with the same steps |

`review_abstract` is unchanged; the age of a work is now decided in code (`_check_age`, D-1018).

**Eval results:** no suite and no holdout exists for this slice, so no baseline is recorded and nothing is claimed as better than before on a model step.
**Red-team / budgets:** RT-010 is in no suite; VRAM and time budgets were not measured.

### Plan amendments
A-341 to A-347 (amendment folders under `specs/mia/amendments/`). A-345 `installed.txt` still says `approved by YOUR NAME` (F-07).

### Frozen requirements unchanged (goal_check.py)
`goal_check.py` against `goal/v4` reports no changed frozen requirement. Its additional errors on the branch are record errors of G-V4.CTXQUALITY itself (GL3 scope items, GL4 agreement line, GL10 derivations).

### Known issues / accepted deviations
- Accepted with the report: F-05 to F-11, N-01 to N-05, N-07, N-08. N-06 is fixed (`639ef0cc`).
- **N-01 (security):** the Docling container can call `mia` (tried: answered 200); the default configuration has no login.
- Host: browser test modules fail with `localhost/mia:latest` (older core, KOKORO F-14) and pass with `localhost/mia:dev`.
- No static or security tools were run.

### History
The branch is pushed and holds merges of `goal/v4`; its commits are kept as they are (merge commit, no rewrite).

### Checks on the merge candidate
`goal/v4` (`cc6cdc28`) has nothing the branch lacks, so the branch head is the merge result. Real-model checks (TC-CTQ-024, 027, 028) were not repeated: no product file changed since `89a09660`.

Run 2026-12-28 on `663a649d` in a fresh detached checkout, venv mia312, stub `tailscale`.

| Check | Result |
|---|---|
| Acceptance, 143 modules as scripts | 141 OK; `test_skill_run_view_browser`, `test_skill_run_view_restart` red with `localhost/mia:latest`, OK with `:dev` |
| `unittest discover` | 2822 run: 4 setUpClass errors (the four known browser modules, OK with `:dev`), 8 skips, 2 expected failures |
| JavaScript, PostgreSQL (contract, storage), SysML syntax, model consistency | exit 0 |
| Trace and agent check | not repeated (no specification or product file changed after the verified commit, except A-347 in the threat model) |

### After the merge
- Refresh the living MVP with `deploy/deploy-current.sh`: it now also starts `docling` (up to 8 GB memory, local image, `pull_policy: never`). The OpenAlex key is used only where the podman secret `openalex_key` exists.
- Record Commit (merge commit) in the Phases table of `goal.md`; the rows Plan, Implement and Verify still read `open`.
- Then S1 (review comparison), its tasks go into `plan.md`.
