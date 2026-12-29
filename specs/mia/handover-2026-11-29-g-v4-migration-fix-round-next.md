# Handover: G-V4.GRAPHSTORE.MIGRATION, Verify drafted, fix round next (2026-11-29)

Replaces `handover-2026-11-29-g-v4-migration-verify-next.md` (kept as history). Line of work `goal/v4.graphstore.migration`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration`, verified commit `f7b792a3`. Plan and Implement by delegation (D-560).

## State
| Item | Record |
|---|---|
| Verify | `goals/G-V4.GRAPHSTORE.MIGRATION/verification-report.md` (independent AI reviewer, 2026-11-29): every check green on a clean checkout, protected material only A-242/A-243; code review found V-1 to V-10. Proposal: verified with accepted deviations after the fix round |
| Owner's answers | D-578 (`specs/mia/review-log.md`): fix V-1, V-2, V-3, V-4, V-6, V-7b, V-8; V-5 known limit (runbook order); V-9 seed failure logged, review runs on; U-1 to U-20 accepted, texts into `interface.md` |
| Reproductions | `goals/G-V4.GRAPHSTORE.MIGRATION/verify-repro/repro_findings.py CHECKOUT` prints FOUND for V-1 to V-5, V-7a, V-7b on f7b792a3 (run with the venv mia312, `PYTHONDONTWRITEBYTECODE=1`); `verify-repro/defects.json` (the reviewer's planted defects) |
| Test stack for the owner | project `mia-migtest`, http://localhost:8595, image `localhost/mia:g-v4-migration` (f7b792a3), volume `mia-migtest_mia-data` (a copy of `mia_mia-data`); stack folder in a job scratch dir; stop: `bash deploy/up.sh down` there; `podman volume rm mia-migtest_mia-data` afterwards |

## Fix round (fresh Implement session)
1. Draft **A-244** (one amendment, staged in `red-tests/` and `specs/mia/amendments/A-244/`, install script `tools/apply_amendment_a244.sh`), each case red on f7b792a3:
   - V-1: TC-WFM-204 case "old versions A, A, B, move run twice: same versions and records as once"; REQ-WFM-207 states that a version not kept as same content counts as moved on a re-run.
   - V-2: TC-WFM-203 case "an old row whose `migrate` record would be refused (empty author): nothing saved, the graph named"; REQ-WFM-206 names record schema refusals beside IF-301.
   - V-3: TC-RUN-063 case with a backend that raises a non-`StorageError` (driver error): the run ends `done`, `graph_unused` `store_error`.
   - V-4: TC-WFM-206 case: an old step with `label`/`inputs` and a connection with `label` are reported as differences.
   - V-6: REQ-WFM-225 amended (derived documents and not-kept versions in a snapshot are skipped with a note, or a not-kept version maps to the stored version of its predecessor; the owner chose "fixed", the exact rule is the draft's to propose); a TC-WFM-214 case.
   - V-7b: an IF-302 v16 golden variant "entry without `n`" → `{schema, n}` (real and mock).
   - V-8, V-9: unit tests suffice (not protected): one line and exit 1 for a missing or broken `--report`; a failed review seed is logged and the review runs on (REQ-WFM-226 sentence in A-244).
   - V-5: runbook sentence: the real move and `retire` run on the files store before `files-to-db` (D-553 order).
   - U-1 to U-20: their texts into `interface.md`.
2. The owner installs A-244 (`bash tools/apply_amendment_a244.sh`, then `--do`), commits it.
3. Fix test-first, one commit per finding group, regression set after each (`bash tools/regress.sh --out <scratch>`), planted defect per new case logged in `implementation-log.md`.
4. Then a fresh Verify session re-verifies the fix commits only.

## Numbers
MIGRATION's block: decisions D-561 to D-599 (next D-579), amendments next A-244, deferrals TD-100 and up (none used). Verify findings V-1 to V-10 used; re-verify findings R-1 and up.

## Start prompt
> Fix round of G-V4.GRAPHSTORE.MIGRATION (Phase 3). Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration` (branch `goal/v4.graphstore.migration`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-29-g-v4-migration-fix-round-next.md`, the findings V-1 to V-10 in `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/verification-report.md` and D-578; load `dev-workflow`, `implement-phase`, `agent-app`, `agent-app-implement`. First draft amendment A-244 as the handover lists it and stop for the owner's install; after the install fix each finding test-first. Do not run the real-data steps (owner's, Deploy). Do not push; hand the owner `git push -4`.
