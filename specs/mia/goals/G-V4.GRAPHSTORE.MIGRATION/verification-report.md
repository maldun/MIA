# Verification report: G-V4.GRAPHSTORE.MIGRATION (today's graphs moved, skills imported and run from their stored graph, snapshots of stored graphs)

**Goal:** G-V4.GRAPHSTORE.MIGRATION (subgoal of G-V4.GRAPHSTORE), supervised, accepted by Stefan Reiterer (owner)
**Branch:** `goal/v4.graphstore.migration` @ f7b792a3 (`goal/v4` @ 6044cb33 merges in without conflict, docs only; not merged by me)   **Plan baseline:** `plan-baseline-migration` (ba1694cc); A-242 fixtures 45260553; A-242 and A-243 installed c7b89a25, item statuses approved f7b792a3
**Date:** 2026-11-29   **Reviewer:** an independent AI reviewer (Opus 5.5, fresh context, never saw the implementation chat). Two read-only review agents (same model, fresh context, no access to the implementation log) read the code against the specification, one for T-01/T-02/A-243 and one for T-03 to T-06; I reproduced every finding of theirs that this report keeps. No person has read this report yet.
**Decision record:** the owner's answers to the questions below get the next free numbers of MIGRATION's block (D-578 and up; amendments A-244 and up; Verify findings V-1 and up).

## Re-verify of the fix round (A-244), 2026-11-29
**Scope:** only the amendment A-244 (`360b5589..a6846ed9`) and the fix commits (`a6846ed9..50d03186`: b4a89111, e4b48926, 18d02bc9, 50d03186). The later commits 8235ebbe and 708c9bea change docs only. **Reviewer:** an AI reviewer (Opus 5.5) that started with a fresh context (after `/clear`) from the handover, D-578, D-579 and this report, and never saw the fix-round chat. It runs in the same background job folder that the fix round used, so the clean clones are new folders (`<job tmp>/rv/`). No real model, no real data, no push.

**Proposal: the fix round of V-1 to V-4, V-6, V-7b, V-8 and V-9 is verified.** Every A-244 rule is built as D-579 says, every new case fails on f7b792a3 and passes now, and the protected material changed only in the owner's install commit. No finding blocks. The goal's verdict waits for the second round of D-580 (R-1 through A-245, R-2, V-7a), the re-verify of that round, and the owner's Status lines of A-244 and A-245.

- [X] Re-verify of the A-244 fix round accepted by the owner. Date: 2026-11-30

| Check | Result |
|---|---|
| Protected material `360b5589..HEAD` (`tests/acceptance`, `tests/helpers`, `tests/smoke`, `tests/integration`, `contracts`, `benchmarks`, `stages.yaml`, both `test-requirements.md`, `deferred.md`, `eval/`, `threat-model.md`, `eval-spec.md`, `decomposition.yaml`) | changed only by a6846ed9 (owner, no agent co-author; 11 files). Each of these files is byte-identical to its draft: the eight test and helper files in `red-tests/`, `IF-203`, `IF-302` and `test-requirements.md` in `specs/mia/amendments/A-244/`. No protected file has changed since a6846ed9. `skills/`, `library/`, `eval/`, `.claude/`, `requirements*.txt` and Containerfile are unchanged, and no `.sysml` file changed |
| Each A-244 case red before the fix, green after (clean clones; base = f7b792a3 code with a6846ed9's tests, head = 50d03186; venv `mia312`, PostgreSQL ran) | base: `test_migration_move` 2 F + 1 E (TC-WFM-203 c, 204 equal versions, 206 d), `test_migration_run` 1 F (TC-RUN-063 driver error), `test_migration_snapshots` 2 E (TC-WFM-214 a, b), `test_record_changes_migrate` 1 F (TC-RTB-040 no n), IF-302 contract 1 F (TC-IF-302-15 real), IF-203 v4 contract 1 F (TC-IF-203-22 real). Every mock side and every older case was green. head: all six OK (IF-203 v4: 2 skips, golden 16 as before) |
| Regression set `tools/regress.sh --base a6846ed9` on the head clone | unit suite 2706 tests OK (skipped 4, expected failures 2). Acceptance scripts not OK: `test_decide_guard.py`, `test_judge_calibration.py` (`behaviour.FUNCTIONS`, red on every base, outside this goal) and `test_rules_rule_set.py`. That one fails only because the clone has no local branch `goal/v4` (`git diff goal/v4` exit 128); it is OK in the worktree. Against a6846ed9 the A-244 scripts and both contract suites went red → OK. `test_graph_loader`, `test_migration_import`, `test_run_graph_order` and `test_stored_graph_run` are red only in the base export (no git there), as in the first Verify |
| `trace_check.py` | no new line against 360b5589 |
| `goal_check.py --parent-ref goal/v4`, `agent_check.py` | no MIGRATION item; agent_check unchanged (one WARN of another suite) |
| ruff (`E9,F,C901`), bandit on the 7 changed production files, base vs head | no new finding (no complexity increase reported) |
| Fix-round defects `fix-round/defects.json` (`plant_defects.py`, head clone) | 10 of 10 caught, each by its new case |
| My defects (`<job tmp>/rv/my-defects.json`, `my-defects2.json`) | 5 of 9 caught: V-3 re-raise, V-4 graph fields, V-4 connection fields, V-8 broken JSON, V-9 re-raise. One more of mine was a no-op and is not counted. **Not caught:** V-1 compared with the *first* old version instead of the one before; V-2 record check only for version 1; V-6 `min` instead of `max` of the earlier named versions; V-3 catch moved around the library lookup (rule 4). → R-1 |
| `verify-repro/repro_findings.py` | base: V-1 to V-5, V-7a, V-7b FOUND. head: V-1, V-2, V-3, V-4, V-7b not found; V-5 and V-7a still FOUND (as decided: V-5 is a known limit, V-7a is open) |
| My probes (`<job tmp>/rv/scripts/repro_reverify.py`, temp stores) | old versions A, B, A moved twice: stored `A, B, A` both times (correct). An empty author only in version 2 of `z9`: nothing saved, `z9` refused `schema source_author` (correct). `retire` with a report `{"kind": "real", "moved": ["g"]}` (no fingerprint): traceback `KeyError: 'fingerprint'`, exit 1 → R-2 |

**The rules of D-579 against the code (inspection):**
| Rule | Requirement / interface | Code | Agrees |
|---|---|---|---|
| (1) V-6 | REQ-WFM-225, IF-203 v4 row 26, error row, golden 17 | `snapshot_store._resolved`: no entry → `None` (skipped, listed under `skipped` only if non-empty); otherwise the greatest named old version ≤ the item's; none ≤ → `not_found`. `workflow_library.migrated_versions` maps old version → stored version. Mock does the same | yes. No production code reads the answer beyond `kept_as` (grep: only tests call `restore_snapshot`), so the change is additive as D-579 says |
| (2) V-1 | REQ-WFM-207 | `_save_versions`: not kept ⇔ converted content equals the converted old version before it, checked before the `moved` skip on every run | yes |
| (3) V-2 | REQ-WFM-206 | `_problems`: `record_tables.validate("graph_changes", …)` for every old version in `_plan`, before the first write; refusal `{graph, rule: schema, detail: <field>}` | yes |
| (4) V-3 | REQ-RUN-063 | `core._lookup`: `except Exception` around `graph_versions` and `read_graph` only (the library `resolve` is outside), logged with the class, raised as `StorageError("unavailable")` | yes (by inspection; no check, R-1) |
| (5) V-4 | REQ-WFM-211 | `_not_moved` with `CARRIED`, steps, connections (stored ID), document, sorted; before `_differences` | yes; `CARRIED` is the field set of `to_stored` |
| (6) V-9 | REQ-WFM-234, TC-WFM-220 (unit) | `extensions/review/entry.py`: seed wrapped, one warning, review runs on | yes |
| (7) V-8 | interface | `migrate._readable_report`: `refused: cannot read the report <path>: <reason>`, exit 1 for a missing file, broken JSON or a non-object | yes, except a readable object without the fields `retire` needs (R-2) |
| (8) V-5 | runbook | `deploy/RUNBOOK.md`: the real move and `retire` on the files store before `files-to-db` | yes |
| V-7b | REQ-RTB-040, IF-302 v16 golden 6 | `record_tables._migrate_entries` checks that `n` is present first, like the mock | yes |

**Changed unit tests:** `test_snapshot_graphs.py` replaced the old `not_found` case for an unnamed item with two cases: an item named only for later versions (still `not_found`) and an unnamed item (skipped). It also added a case for a version between two named ones. `test_review_entry.py` and `test_migrate_documents.py` each got one case. None of these was weakened.

**IF-203 frozen at G-V4:** row 26, the error row and golden 17 changed on the subgoal's line of work. D-579 treats the owner's install as the joint amendment. `goal_check.py --parent-ref goal/v4` reports nothing for MIGRATION. Sibling goals that call `restore_snapshot` see one more key only when an item was skipped.

### Re-verify findings
| ID | Severity | Finding | Proposed destination |
|---|---|---|---|
| R-1 | low (checks only; the code is right) | Three A-244 rules are not tied down by any check. The checks pass if V-1 compares with the first old version instead of the one before it (an A, B, A history would lose its last version), if V-2 checks only version 1's record, or if V-6 picks the smallest earlier named version instead of the greatest. Rule (4), the catch staying outside the library lookup, has no check either | Phase 3: four unit cases (A, B, A moved twice keeps three versions; a refused record only in version 2 saves nothing; entries for old versions 1 and 2, item old version 3 → the stored version of old 2, not of old 1; an error of the library's `resolve` still raises), no amendment needed. Or accept |
| R-2 | low | `migrate retire` with a JSON object that lacks `fingerprint` (a hand-edited or truncated report with `kind: real` and `moved`) still ends in a traceback. V-8 covered only a missing file, broken JSON and a non-object | Phase 3: the same one-line refusal when `fingerprint` is missing, with a unit case in `test_migrate_documents.py`. Or accept: `migrate` itself never writes such a report |
| V-7a | low (open since Verify) | the fingerprint sorts rows by their JSON text; the interface says "the sorted list of [table, id, version, …]"; they differ from 10 versions of one record on | interface text to the built order (an amendment of the interface wording; reports already written stay valid), or code sorts by `[table, id, version]` (changes every fingerprint) |

### Owner's decisions (re-verify)
**Answered 2026-11-29 (D-580):** R-1 by acceptance cases in amendment A-245, not by the unit cases I recommended. A-245 is drafted by a fresh Plan session and installed by the owner; its V-6 case touches IF-203 v4 only if it needs a golden. R-2 is fixed in the same round, as recommended. V-7a: the interface text follows the built order, as recommended. Next: `specs/mia/handover-2026-11-29-g-v4-migration-a245-next.md`.

## Re-verify of the second fix round (A-245, R-2, V-7a), 2026-12-01

Reviewer: AI reviewer (fresh session, Sonnet 5.5), no code or test changed. Scope: `d5cf563f` (drafts), `8aa288f5` (the owner's install), `ca8565bd` (R-2). Python 3.12 venv `mia312`; planted defects ran on a scratch copy of the tracked files, the worktree stayed clean.

**Proposal: the second fix round is verified; no finding blocks.** R-3 (low, wording of the log) only. The goal's verdict box below stays open for the owner.

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Install equals drafts; no other protected change | pass | `cmp` of the three `red-tests/acceptance/*.py` against `tests/acceptance/*.py`: identical. `test-requirements.md` differs from `amendments/A-245/test-requirements.md` only in TR-MIGRATION-009's Status line (Draft text to `Approved`, the owner's sign-off). `git log 5dc60cc5..HEAD -- tests/acceptance tests/helpers tests/smoke benchmarks eval/suites eval/baselines`: only `8aa288f5`; `tests/helpers`, `tests/smoke`, `benchmarks`, `eval/*` show no diff. (`tests/test_migrate_documents.py` also changed since 5dc60cc5: R-2's unit case in `ca8565bd`, not a protected file) |
| 2 | The four cases against D-580 (1), D-581 | pass | TC-WFM-203 (d): `z9` v1 owner, v2 other content and empty author, nothing written, `schema`/`source_author` (D-581 (3)). TC-WFM-204 (A, B, A): versions [1,2,3], third equals first, records (1,1),(2,2),(3,3), second run write log empty. TC-WFM-214 (c): real `WorkflowLibrary`, no golden (D-581 (1)), old A, B, B, entries old 1 and 2, item old 3 gives stored 2's content, not 1's. TC-RUN-063 (library error): the library breaks after `Core.graph`, error is neither `LibraryError` nor `StorageError` (D-581 (2)), run raises it, 0 model and 0 tool calls. The three acceptance scripts run OK (26, 8, 6 tests) |
| 3 | `defects-a245.json` | pass | `tools/plant_defects.py` on the scratch copy: all five caught, none NOT CAUGHT. V-1: `test_a_version_equal_to_an_older_one_but_not_to_the_one_before_is_kept`; V-2: `test_a_refused_migrate_record_of_a_later_version_stops_the_whole_move`; V-6: `test_a_version_not_kept_restores_the_greatest_earlier_moved_version`; V-3: `test_an_error_of_the_library_lookup_is_not_taken_for_a_store_error`; R-2: `test_retire_with_a_report_without_fingerprint_says_so_in_one_line`. With the pre-A-245 acceptance files restored, V-1 and V-2 are NOT CAUGHT (R-1 confirmed). Extra probe: a finer V-3 defect (`_lookup` catches `Exception`) is also caught by the new library-error case |
| 4 | R-2 refusal | pass | `python -m MIA.migrate retire --report r.json --data D` with `{"kind":"real"}`: `refused: cannot read the report <path>: no fingerprint`, exit 1. A JSON array gives `not a JSON object`, a missing file gives its OS error, both exit 1 |
| 5 | V-7a text | pass | `interface.md` line 10: rows sorted by `json.dumps(row, sort_keys=True)` (default separators, `ensure_ascii`); `graph_migration.fingerprint` sorts with exactly that key, hashes with `sort_keys=True, separators=(",", ":"), ensure_ascii=False`. The claim that the two orders differ from version 10 on is right (`"g",10,` sorts before `"g",9,`). Code unchanged by the round |
| 6 | Regression | pass | `python -m unittest discover -s tests` in the worktree: `Ran 2707 tests ... OK (skipped=4, expected failures=2)`, about 9 minutes. Same count as the handover |

### Re-verify findings (second round)
| ID | Severity | Finding | Destination |
|---|---|---|---|
| R-3 | low (info) | The implementation log says each planted defect of `defects-a245.json` is "caught by its new case only" and that all four R-1 defects were NOT CAUGHT before A-245. Measured: the V-6 and V-3 defects as written are also caught by tests that existed before A-245 (V-6 by `test_a_snapshot_names_the_stored_graphs_and_restores_them_as_new_versions`; V-3 by eight existing tests, because the planted text uses the raw pipeline name as graph ID and breaks every stored-graph run). Only V-1 and V-2 are NOT CAUGHT before A-245. The new cases are still discriminating (all four fail under their defect; a finer V-3 defect is caught too), so no test is missing | Correct the log wording; optionally a finer V-3 and V-6 defect in a later round. No code or test change |

No stop condition applied: no protected test looks wrong, no requirement is ambiguous, nothing outside scope needed a change.

## Verdict (first Verify, 2026-11-29)
**Proposal: verified with accepted deviations, after a small fix round (Phase 3) for V-1, V-2, V-3, V-7b and V-8, and the owner's answers on V-4 to V-6.**

Every one of the 40 requirements in scope has a green check that I ran myself in a clean checkout with the venv `mia312`. The PostgreSQL checks ran on a throw-away postgres:16 and did not skip. The protected material differs from the baseline only by A-242 and A-243. Both match their staged drafts byte for byte; the owner installed them and approved their items. My six planted defects each fail a check, and so do the 28 of the implementation log.

The code review found defects that the checks do not catch. None of them touches the owner's live data as it is today (one old graph `review`, one version, author `library`, only `id`/`kind`/`note` fields; checked on a copy). They are latent, but they sit in the commands the owner will run on real data, or in the run path once the live store moves to PostgreSQL (D-553):
- **V-1 (medium, Phase 3):** a second run of the move adds a wrong newest version when an old graph has two equal versions in a row. That is the re-run REQ-WFM-207 promises is harmless.
- **V-3 (medium, Phase 3):** a store error other than `StorageError` stops every skill instead of running it without its stored graph (REQ-RUN-063). PostgreSQL raises `psycopg.OperationalError` unwrapped.
- **V-2 (low–medium, Phase 3):** an old row with an empty author makes the move stop after the first graph, half done, and every re-run stops at the same place (REQ-WFM-206).
- **V-4 to V-6 (low, Phase 2 questions):** fields the conversion drops are not reported; the two-store trial counts old rows twice once the database holds them too; snapshots from before the move cannot be restored after the removal if they hold derived rows or not-kept versions.
- **V-7, V-8 (low):** the fingerprint sort order differs from the interface text; a `migrate` entry without `n` is accepted, unlike the mock; a missing or broken `--report` file ends in a traceback.

- [X] Verified by the owner (verdict, and the answers to the questions in "Owner's decisions" below). Date:

## Automated checks (all run by me, 2026-11-29, Python 3.12 venv `mia312`; clean detached checkout of f7b792a3 at `/home/maldun/.claude-work/jobs/0c1f13f9/tmp/verify/MIA`, scratch output beside it)
| Check | Result |
|---|---|
| Regression set `bash tools/regress.sh --out <scratch>/regress --base plan-baseline-migration` (bytecode removed first) | unit suite 2702 tests, 1 failure, skipped 4, expected failures 2. The failure is `test_make_voice_lines…test_the_speaker_is_found_in_a_checkout_not_named_mia`, caused by my checkout folder being named `MIA`; it is OK from a copy named `MIA-verify-alt`. So the unit suite is green. Acceptance scripts (88): red only the known `test_decide_guard.py` and `test_judge_calibration.py` (`behaviour.FUNCTIONS`, red at the base too). Against the base, the six MIGRATION scripts, `test_record_changes_migrate.py`, the IF-203 v4 and IF-302 contract suites went red → OK. `test_graph_loader.py`, `test_rules_rule_set.py`, `test_run_graph_order.py`, `test_stored_graph_run.py` are red only in the base export (they ask git) |
| PostgreSQL (TR-MIGRATION-005) | `test_migration_move.py` and `test_migration_two_stores.py` OK without skips: TC-WFM-200, 205, TC-SLY-042, TC-WFM-218, 219 ran on the throw-away postgres:16 |
| `goal/v4` merge | `git merge-tree` of f7b792a3 and goal/v4 6044cb33: clean (three docs commits) |
| `trace_check.py --spec-dir specs/mia --tests-dir tests` | no new error against the baseline except the expected markers of REQ-WFM-2xx, REQ-RUN-060 to 064, REQ-SLY-040, REQ-RTB-040 that point to requirements still in the goal folder (`plan.md`: moved into the node files at Commit). Warnings as on `goal/v4` (TD-99 not listed in the node reports, credibility aspects of other goals) |
| `goal_check.py --spec-dir specs/mia --parent-ref goal/v4` | errors and warnings of other goals only (GL10 of EDIT and VIEW, GL3, GL4, GL6); none for MIGRATION |
| `agent_check.py --spec-dir specs/mia --eval-dir eval` | no new error against the baseline |
| `python3 -I tools/check_sysml_model.py .`, `bash tools/check_sysml.sh` | OK (40 acceptance criteria); 4 files, 0 errors, 0 warnings. No `.sysml` file changed since the baseline |
| ruff 0.17.6 (`E9,F,C901`) on the 18 changed production files, against the baseline | no new error; complexity up by one in `core._run_converted` (15) and `record_tables.validate` (34), new `migrate._migration_command` at 12 |
| bandit 1.9.4 on the changed production files, against the baseline | no new finding |
| gitleaks, pip-audit, jscpd, import-linter | not run: gitleaks is not installed (`tool_env.sh` stops on it), the others are not configured in the project (CLAUDE.md). No dependency changed (`requirements*.txt`, Containerfile, `.claude/` unchanged since the baseline) |
| Planted defects (`verify-repro/defects.json`, `python tools/plant_defects.py`) | 6 of 6 caught, every file restored, checkout clean afterwards (table below) |
| Findings reproduced (`verify-repro/repro_findings.py CHECKOUT`) | V-1 to V-5, V-7a, V-7b FOUND |
| Deployable artifact | `localhost/mia:g-v4-migration` (id 7143685ddef9) built with `podman build --pull=never` from a `git archive` of f7b792a3; `localhost/mia:latest` untouched (build.sh not used, it retags :latest). Started as stack `mia-migtest` (port 8595) on a copy of `mia_mia-data` at the owner's request: page, https front and graph page answer 200; the start wrote no `graphs` record into the copy (D-576) |

## Protected material (check 2)
`git diff --stat plan-baseline-migration -- tests/acceptance tests/helpers tests/smoke tests/integration contracts benchmarks stages.yaml specs/*/test-requirements.md specs/*/deferred.md eval/ specs/mia/threat-model.md specs/mia/eval-spec.md` and the goal's `test-requirements.md`:
- `tests/acceptance/test_migration_import.py`, `test_migration_run.py`, `test_migration_two_stores.py` (new), `tests/helpers/migration_stores.py`, the goal's `test-requirements.md`: A-242 and A-243, installed by the owner in c7b89a25 (`tools/apply_amendment_a242.sh`, no agent co-author). Every installed file is byte-identical to its staged draft in `red-tests/` and `specs/mia/amendments/A-242-243/` at that commit. f7b792a3 (owner) changes only Status lines and the TC-WFM-218/219 approval box.
- `tests/fixtures/graphs/research.escalate@1.json`, `verify.computable@2.json` (45260553, an ordinary commit decided by the owner, D-574): only `stop.max_seconds` changed (300 → 600, 600, 240). Unchanged since then (TR-MIGRATION-003).
- Every staged red test in `red-tests/` equals the installed file at HEAD. `specs/mia/deferred.md` unchanged since the baseline (the staged copy differs only by the owner's three ticked closing sign-offs).
- `eval/`, `skills/`, `library/`: unchanged. No skip or xfail in the MIGRATION acceptance tests apart from the visible PostgreSQL skip and golden 16 (TC-IF-203-21, until IF-301 v6 of CONTEXT is merged, as planned).
- IF-203 v2/v3 rows and IF-302 v15 rows unchanged against d3d449bb (TR-MIGRATION-010): the only change in `tests/helpers/mocks/if_302_record_tables.py` is A-241's v16 addition, present at the baseline.

## Verification matrix
Method: test (the check's acceptance script, green in my regression run). Review column: the code read against the requirement (both directions) by the review agents and checked by me where a gap was claimed.

| Requirement | Check | Result | Review |
|---|---|---|---|
| REQ-WFM-200 | TC-WFM-200 (files, PostgreSQL) | pass | implemented; re-run defect V-1 |
| REQ-WFM-201, 202, 203 | TC-WFM-201 | pass | implemented |
| REQ-WFM-204 | TC-WFM-202 | pass | implemented; edge case V-7c |
| REQ-WFM-205 | TC-WFM-200 | pass | implemented (`from_version` 0 for version 1) |
| REQ-WFM-206 | TC-WFM-203 | pass | **gap V-2** |
| REQ-WFM-207 | TC-WFM-204 | pass | **gap V-1** |
| REQ-WFM-208 | TC-WFM-203 | pass | implemented |
| REQ-WFM-209 | TC-WFM-205 (files, PostgreSQL) | pass | implemented (one store); two stores V-5 |
| REQ-WFM-210 | TC-WFM-206 | pass | implemented; extra header line (unspecified U-1) |
| REQ-WFM-211 | TC-WFM-206 | pass | **gap V-4** |
| REQ-WFM-212 | TC-WFM-206 | pass | implemented; interface wording V-7a |
| REQ-WFM-213, 214 | TC-WFM-207 | pass | implemented |
| REQ-WFM-215 | TC-WFM-208 | pass | implemented |
| REQ-WFM-216, 217 | TC-WFM-209 | pass | implemented |
| REQ-WFM-218, 219 | TC-WFM-210 | pass | implemented; extra `graph` difference item (U-12) |
| REQ-WFM-221 | TC-WFM-211 | pass | implemented |
| REQ-WFM-222, 223 | TC-WFM-212, TC-IF-203-18 | pass | implemented |
| REQ-WFM-224 | TC-WFM-213, TC-IF-203-19 | pass | implemented |
| REQ-WFM-225 | TC-WFM-214, TC-IF-203-20 | pass | implemented as worded; **spec gap V-6** against OC-2 |
| REQ-WFM-226 | TC-WFM-215 | pass | implemented; failure mode V-9 |
| REQ-WFM-227 | TC-WFM-216 | pass | implemented (no production writer of `workflows`/`context_graphs` outside `workflow_library.py`, `graph_api.py`) |
| REQ-WFM-228 | TC-WFM-217 | pass | implemented |
| REQ-WFM-229, 230, 231 | TC-WFM-218 (files + PostgreSQL) | pass | implemented; **V-5** when the database also holds the old rows |
| REQ-WFM-232, 233 | TC-WFM-219 (files + PostgreSQL) | pass | implemented |
| REQ-SLY-040 | TC-SLY-042 (files, PostgreSQL) | pass | implemented |
| REQ-RTB-040 | TC-RTB-040, TC-IF-302-15 | pass | **gap V-7b** (`n` not checked) |
| REQ-RUN-060 | TC-RUN-060 | pass | implemented (`graph_model.live_store`, called once in `web_app.py`) |
| REQ-RUN-061 | TC-RUN-061 | pass | implemented (only with a graph store, U-16) |
| REQ-RUN-062 | TC-RUN-062 | pass | implemented |
| REQ-RUN-063 | TC-RUN-063 | pass | **gap V-3** |
| REQ-RUN-064 | TC-RUN-064 | pass | implemented (checked before any model or tool call) |

Outcome criteria: OC-1 (move, read back, compare before removal) is shown by TC-WFM-200 to 208 on test stores; on the owner's data it is SMOKE-MIGRATION-001 and the real move, both Deploy (owner). OC-2 by TC-WFM-214, with the gap V-6. OC-3 by TC-RUN-060 to 064, with V-3.

## Test requirements (M41)
| TR | Applies to | How verified | Met |
|---|---|---|---|
| TR-MIGRATION-001 exact values | 30 checks | read the asserts of the six files: `assertEqual` on whole values; refusals by their fixed first words | yes |
| TR-MIGRATION-002 review from the extension | TC-WFM-200, 201, 206, 215 | `review_entry.review_workflow()` at test time, counts 17/16 asserted | yes |
| TR-MIGRATION-003 fixtures = RUN's graphs | TC-WFM-209, 210, TC-RUN-060, 062, 064 | `git diff 45260553 HEAD -- tests/fixtures/graphs` empty; the A-242 diff is `max_seconds` only | yes |
| TR-MIGRATION-004 hand-computed fingerprint | TC-WFM-206, 207 | recomputed by me: SHA-256 of `migration_stores.CANONICAL` (read with `ast`, not imported) equals `FINGERPRINT` | yes |
| TR-MIGRATION-005 both backends | TC-WFM-200, 205, TC-SLY-042, 218, 219 | ran on postgres:16 under podman with `mia312`, no skip | yes |
| TR-MIGRATION-006 failing backend | TC-WFM-204, 207, 208, 213 | `core_stores.FailingBackend` with write counts asserted first (read) | yes |
| TR-MIGRATION-007 fake model | TC-RUN-060 to 064 | no MIGRATION check imports an Ollama client (grep) | yes |
| TR-MIGRATION-008 the app's wiring | TC-RUN-060 | `web_app.py` builds its Core's store only through `graph_model.live_store` (line 692, used at 701) | yes |
| TR-MIGRATION-009 each check can fail | 26 checks | the log lists 28 defects with results; its scripts were not kept. TC-WFM-206 and 208 had no row: my defects cover both (below) | yes, with my rows |
| TR-MIGRATION-010 protected rows unchanged | IF-203, IF-302 | `git diff d3d449bb HEAD`: only additions of A-240, A-241 | yes |
| TR-MIGRATION-011 no owner data | 9 checks | `migration_stores.assert_throw_away` called in each of the six files (1 to 6 times) | yes |
| TR-MIGRATION-012 smoke on a copy | SMOKE-MIGRATION-001 | not run: the owner's step in Deploy (D-560) | Phase 6 |

### My deliberate defects (`verify-repro/defects.json`)
| Defect | Failing checks |
|---|---|
| fingerprint with other JSON separators | TC-WFM-206 (hand-computed fingerprint), TC-WFM-207 (archive, removal) |
| an interrupted removal not accepted again | TC-WFM-208 |
| a fingerprint of other rows accepted | TC-WFM-207 (b) |
| an import never `unchanged` | TC-WFM-209 |
| no `graph_unused` on the old runner | TC-RUN-061, 062, 063 |
| a snapshot without graph items | TC-WFM-212, 214, TC-IF-203-18 |

## Agent checks (agent-app-verify)
- **A (eval material):** `eval/suites`, `eval/baselines`, `threat-model.md`, `eval-spec.md`: unchanged. No skill, pipeline or prompt changed (`skills/`, `library/` unchanged), so no version bump is due.
- **C, D, E, F, F2 (suites, red team, budgets, transcripts, prompts):** empty. MIGRATION has no model step, prompt or eval criterion (`plan.md`); the six skills' stored-graph path was decided in RUN (D-495) and TC-WFM-209 shows the import gives exactly those graphs (TR-MIGRATION-003). No eval path changed, so RUN's decisions stand. No real model was called by me.
- **D (trust):** every path that saves graph content runs the rule check first (import through `save_graph`; snapshot restore and put back through `keep` → `rule_report` → `save_graph`; the review seed through `save_graph`); a run checks `_refusal` and the answer step before any model or tool call. Snapshot IDs go through `FileBackend`'s quoting.
- **G (proposed cases):** none.

## Specification vs. code (M42)
**Specified, not (fully) built (reproduced with `verify-repro/repro_findings.py`):**
- **V-1, REQ-WFM-207 (TC-WFM-204).** `graph_migration._save_versions` decides "same content" against the newest stored version, not against the old version before it; a not-kept version has no `migrate` record. Old versions A, A, B: run 1 stores 1 = A, 2 = B; run 2 sees old version 2 as not moved and saves version 3 = A. Its report says `versions 3/3, differences none`. The newest stored version is then wrong, and a re-run is exactly what the runbook advises after an interruption. TC-WFM-204's store has no two equal versions, so it stays green. The requirement text ("skip each version a `migrate` entry names, save only the others") does not say what happens to a not-kept version either.
- **V-2, REQ-WFM-206.** The plan checks conversion and the rule set before the first write, but not the `migrate` record's own schema. An old row with author `""` is accepted by `Storage.put` (in the old tables), but its record is refused (`source_author` must be non-empty). With `a1` (owner) and `z9` (`""`), `real_move` saves `a1`, raises `StorageError invalid: schema`, writes no report, and stops the same way on every re-run.
- **V-3, REQ-RUN-063.** `core._lookup` catches only `StorageError`. `storage_postgres.py` raises `psycopg.OperationalError` unwrapped and `_LiveStore` opens the backend lazily, so with `"store": "database"` and the database down every skill run raises, chat included. TC-RUN-063 injects `StorageError("unavailable")`, which no production backend raises. The IF-104 v2 routes treat any exception as unreachable (`graph_api_v2.reachable`).
- **V-4, REQ-WFM-211.** `_differences` compares the converted graph with the stored one, not the old document. Fields `to_stored` drops (a step's `label`, `inputs`; a connection's `label`; the graph kind) never show; the report says `differences none`.
- **V-7b, REQ-RTB-040.** `record_tables.validate` checks every field of the `migrate` entry except `n`; the mock (`if_302_record_tables._migrate_entry`) refuses a missing `n`. The contract golden has no missing-`n` variant, so the real side and the mock differ unseen.

**Built, not specified, needing a decision (not in the implementation log's table):**
- **V-5, REQ-WFM-230.** The two-store trial appends every table of both stores into one copy. After `files-to-db` (TRANSFER copies every table), both stores hold `workflows/review`; the copy then holds it twice, the trial reports `versions 2/1` with "not kept", and its fingerprint differs from the library's, so the trial no longer predicts the real move. The runbook's trial step (step 2, `cp -a data/db`) also leaves out the database, so on a database installation the trial cannot see conflicts with stored graphs there (REQ-WFM-208).
- **V-6, OC-2 against REQ-WFM-225.** A snapshot holds every `workflows` record, also derived documents (REQ-WFM-204: reported, not moved) and versions not kept as same content. The removal deletes them, no `migrate` entry names them, and `snapshot_store._resolved` then refuses the whole restore `not_found`. The requirement is built as worded; OC-2 ("either snapshot restores") is not met for such snapshots.
- **V-9, REQ-WFM-226/233.** `/review` now calls `ensure_review_graph` before every run: with the graph store down, or a refused seed (`ValueError`), the review fails although it never reads that graph.
- **V-7a, REQ-WFM-212 / interface.** The fingerprint sorts rows by their JSON text, the interface says "the sorted list of [table, id, version, …]". Equal for fewer than 10 versions; with 10 or more, `"10"` sorts before `"2"`. The code agrees with itself, so removal works; an outside recomputation by the interface text differs.
- **V-7c, REQ-WFM-204 (plausible, not run).** A derived row says `not imported yet` when its skill was imported under a newer `pipeline@version` than the one it pinned.
- **V-8, usability.** `migrate retire --report` with a missing or broken file ends in a traceback (exit 1, nothing changed). An unknown skill or a missing data folder gives one line and exit 1.

**The implementation log's "Unspecified behavior" table (U-1 to U-20, in its order) — my proposal:** accept all as built, and write the texts the owner sees into the interface in one amendment together with the fixes:
U-1 report header line, U-2 difference texts (`description: title differs`, `<step|connection> <id> added`, `version <n>: ` prefix), U-3 one ID in both old tables refused as `conflict`, U-4 rule refusal parts joined by `, `, U-5 trial store left in `/tmp` and its path printed (accept: the owner can look into it), U-6 archive beside the report, U-7 an interrupted removal accepted only with its archive (that is REQ-WFM-215), U-8 a v2 library has no graph items, U-9 an unmapped old item refused before the automatic snapshot (safer than the minimum), U-10 put-back reason text, U-11 `WorkflowLibrary.storage`, U-12 `sync_skills` report and `tools/sync_workflows.py` without `--do`, U-13 `migrate import` lines and exit codes (CLI prints `chat: refused, …`, the check reads `refused: …`), U-14 `migrate import` reads the skills beside `migrate.py`, U-15 separate library graph store only with `"store": "database"`, U-16 `graph_unused` only with a graph store (REQ-RUN-060 makes the app always have one: accept), U-17 answer step = the converted pipeline's `result` step and its refusal text, U-18 `graph_unused` on the old runner through `RunLog.next_run_fields`, U-19 `run_explain show` line, U-20 report file names with microseconds. Two more from the review: `move-documents --database-url` alone needs `--reports`; a refused move writes no comparison rows (REQ-WFM-210 says one row per old graph; the refusals are listed instead).

**Tests mirror their scenarios:** the six files follow their Given / When / Then; their docstrings name the TC rows. The T-06 decisions (TC-WFM-018's promotion check dropped, TC-RUN-014's sync test replaced) follow REQ-WFM-226/227: the stored `review` has no `workflow_meta` lifecycle, so REQ-WFM-018 ("a library entry") is met by the stored graph. I accept them.

**Security (inspection):** old rows are removed only in `remove_old_rows`, only in `workflows`/`context_graphs`, only after a durable archive (`FileBackend._replace`: fsync, rename, fsync of the folder). The trial reads the live stores only. No subprocess or shell; paths are the owner's arguments. No new write outside the data folder (`migrate import` builds its Core in a temporary folder). No finding beyond V-1 and V-2.

## Quality evidence per characteristic (M32, the goal's share)
| Characteristic | Evidence | Gap |
|---|---|---|
| Functional suitability | the matrix above | V-1 to V-7 |
| Performance efficiency | not now: no bound in the goal's HLS (no hard bounds expected, `goal.md`) | – |
| Compatibility | IF-203 v4, IF-302 v16 contract suites (real and mock) green; v2/v3/v15 rows unchanged; IF-104 v2 restore route answers unchanged after the `graph_api_v2` refactor (review) | V-7b (mock and real differ on `n`) |
| Interaction capability | `migrate` texts and exit codes (U-13, V-8); runbook section "Move of the old graph documents" | V-8; V-5 runbook step |
| Reliability | all-or-nothing move, re-runnable state, interrupted removal (TC-WFM-203, 204, 207, 208 with the failing backend) | V-1, V-2, V-3 |
| Security | inspection above; bandit no new finding | – |
| Maintainability | ruff: no new error, complexity +1 in two functions | new `migrate._migration_command` at 12 |
| Flexibility | both backends, two-store installation (A-243) | V-5 |
| Safety | not now (no physical effect) | – |

## Open deferrals (M26)
TD-96, TD-97, TD-99 are settled by REQ-RUN-062 to 064 (TC-RUN-062 to 064 green); their closing sign-offs are ticked, but `Status: open` stays in the protected `specs/mia/deferred.md` until Commit closes them through the owner's script (`plan.md`). With V-3 open, TD-99's "a store error runs the skill without its stored graph" holds only for `StorageError`. No other deferral touches this goal; none is added.

## Review findings
| ID | Severity | Finding | Proposed destination |
|---|---|---|---|
| V-1 | medium | a second move adds a wrong version (REQ-WFM-207) | Phase 3 fix; a new TC-WFM-204 case (old versions A, A, B, run twice) by amendment; REQ-WFM-207 states what a not-kept version is on a re-run |
| V-2 | low–medium | a move can stop half done on a record schema refusal (REQ-WFM-206) | Phase 3: validate each `migrate` record (and the moved author) before the first write; REQ-WFM-206 names record schema refusals beside IF-301; a TC-WFM-203 case by amendment |
| V-3 | medium | a store outage other than `StorageError` stops every skill (REQ-RUN-063) | Phase 3: wrap the backend's errors (or catch them in `_lookup`) as `store_error`; a TC-RUN-063 case with a driver error by amendment |
| V-4 | low (latent) | dropped fields not reported (REQ-WFM-211) | Phase 3: compare the old document's fields with the stored graph after the renaming; a TC-WFM-206 case by amendment |
| V-5 | low for the owner (real move before the switch to the database, D-553) | the two-store trial counts old rows twice; the runbook's trial leaves out the database | Phase 2 question (below) |
| V-6 | low for the owner (no derived rows, no snapshots today) | old snapshots not restorable after the removal (OC-2) | Phase 2 question (below) |
| V-7a | low | fingerprint sort order differs from the interface | interface text corrected to the built order (amendment), or the code sorts by `[table, id, version]` |
| V-7b | low | a `migrate` entry without `n` accepted | Phase 3 fix; a contract golden variant by amendment |
| V-7c | low (plausible) | derived row of a skill imported under a newer pipeline version | note for SWITCH (it imports the other skills) |
| V-8 | low | traceback on a missing or broken `--report` | Phase 3: one line, exit 1 |
| V-9 | low | `/review` fails when the graph store is down or the seed is refused | Phase 2 question (below) |
| V-10 | info | the implementation log's planted-defect scripts were not kept; TC-WFM-206 and 208 had no defect row | closed by my defects above; keep defect files in `verify-repro/` next time |

## Answers to the handover's open questions
- **Difference texts:** accept as built (U-2), written into the interface with the fix round.
- **F-1 / A-242:** checked: only `stop.max_seconds` of `research.escalate@1` (`step.read`, `step.escalate`: 600) and `verify.computable@2` (`step.repair`: 240) changed; unchanged since 45260553.
- **F-2 / A-243, D-577:** the combined `--data` + `--database-url` option is a thin layer over the functions TC-WFM-218 checks; covered by `test_migrate_documents.py` (green). Accept; but see V-5 for the two-store trial.
- **F-3 / D-576:** confirmed on the test stack: the start wrote no `graphs` record into the copy; TRANSFER's TC-API-062, 064 green. Failure mode V-9.
- **Status lines:** set by the owner in f7b792a3 (REQ-WFM-229 to 233 Approved, TR-MIGRATION-001, 003, 005, 009, 011 Approved, TC-WFM-218/219 box ticked).
- **`graph_unused` only with a graph store (U-16), the answer-step text (U-17), `run_explain show` (U-19):** accept.
- **TD-96, 97, 99:** settled (see Open deferrals), closed at Commit.
- **`web_app.py` block moved before the Core:** confirmed as a move; TC-API-062, 064 green.

## Accepted-deviation candidates
V-5 and V-6 if the owner keeps them as known limits (his installation is not affected: one store at the real move, no derived rows, no snapshots); V-7c as a note for SWITCH; the complexity of `migrate._migration_command`.

## Owner's decisions (prepared; batched by group, recommended option first)
**Answered 2026-11-29 (D-578), every group as recommended:** FX (a) fix round with A-244; V-4 (a) fixed in the round; V-5 known limit (runbook order), V-6 (a) REQ-WFM-225 amended and fixed; V-9 (a) logged, the review runs on; U (a) accepted, texts into `interface.md` with A-244. The verdict waits for the re-verify of the fix commits.

**Group FX (fix round, Phase 3):** V-1, V-2, V-3, V-7b, V-8. (a) Recommended: one fix round in a fresh Implement session, each with a failing check first; the new acceptance cases of V-1, V-2, V-3, V-4, V-7b as one amendment (A-244) drafted by the agent and installed by the owner; then re-verify the fix commits only. (b) Accept V-1 and V-2 as deviations because the owner's data does not trigger them, fix only V-3 (needed for the database switch, D-553).
**Group V-4 (dropped fields):** (a) Recommended: fix in the same round (the report must show what the move loses). (b) Accept: no old graph of the owner has such fields.
**Group V-5 (two-store trial):** (a) Recommended: known limit; the runbook says to run the real move before `files-to-db` (as D-553 plans), and the trial reads old rows only from the library store when a second store is given. (b) Change now: the trial copies the old tables only from the library store and every other table from the graph store (an amendment of REQ-WFM-230).
**Group V-6 (old snapshots after the removal):** (a) Recommended: amend REQ-WFM-225: derived documents and not-kept versions are skipped with a note in the restore answer, and a not-kept version maps to the stored version of its predecessor; fixed in the round. (b) Known limit: the owner has no snapshots and no derived rows today.
**Group V-9 (review needs the graph store):** (a) Recommended: the seed failure is logged and the review runs on (REQ-WFM-226 gets a sentence). (b) Keep: the review fails visibly.
**Group U (unspecified behaviour):** (a) Recommended: accept U-1 to U-20 and the two review items; their texts go into `interface.md` with A-244. (b) Discuss single items.

## Notes for Commit, Deploy and Validate
- Commit: move the requirements into the node files, TR-MIGRATION-001 to 012 into `specs/mia/test-requirements.md` (owner's script), close TD-96, 97, 99 in `deferred.md`, regenerate the model (`plan.md`, "At the merge"). Add `verify-repro/` to the record.
- Deploy: the test stack `mia-migtest` (port 8595, volume `mia-migtest_mia-data`, image `localhost/mia:g-v4-migration`) is a copy for the owner's look, not the deployment. SMOKE-MIGRATION-001 stays the owner's first Deploy step; run it after the fix round. Order with D-553: real move and `retire` on the files store first, then the switch to the database.
- Validate: check the report texts with the owner (U-1, U-2, U-13), and whether a run record's `graph_unused` is clear in `run_explain show`.

## Re-Verify of A-247 (V-13)

Reviewer: fresh reviewer, Claude Sonnet 5.5, 2026-12-06. Scope: commits 13b4bb7c and ab414e61 on goal/v4.graphstore.migration against base 5b5496d6. **Verdict: PROPOSAL, pass** (no sign-off box touched, no Status edited).

Checks:
1. Diff touches only the named files (plus the amendment drafts under specs/mia/amendments/A-247/ and the review-log line D-583). `graph_migration.py` and all other code: unchanged. The six protected/spec files are byte-identical to the A-247 drafts (cmp). ID-REGISTRY is not tracked.
2. No assertion loosened: removed `ctx` assertions are exactly those the note lists; TC-WFM-208 now interrupts the removal of `scratch` (still tests "interrupted removal ends with the same report, one archive"); TC-WFM-217 expects only `workflows|review` (still tests "removes name only old tables"). TC-WFM-221 is meaningful: in a COPY (scratchpad), `to_stored` no longer marking kind `context` makes it FAIL (27 tests, 1 failure); unmutated it passes.
3. REQ-WFM-206 Text/Rationale/criterion changed (meaning: context graph refused by design); 200, 228, 229, 230, 231 only lose `ctx` in the criterion; each has an A-247 History line. No Status line edited. TC-WFM-221 is registered once (goal/v4.graphstore.migration); the stray `TC-WFM-221-001` line is gone.
4. Runs (venv python, as scripts): test_migration_move 27 OK, two_stores 2 OK, import 3 OK, run 8 OK, snapshots 6 OK, writers 1 OK; tests/test_graph_migration.py 5, test_migrate_documents.py 7, test_snapshot_graphs.py 6, all OK. No migration JS test exists. check_sysml_model: OK, same as base. trace_check: 588 errors / 1065 warnings on base and on HEAD (no new). goal_check: 343 errors (GL2 188, GL3 96, GL10 35, GL6 7, GL9 6), all about G-V4 scope as a whole; base not measurable without git refs, none is specific to A-247.

| id | severity | evidence | proposed destination |
|----|----------|----------|----------------------|
| V-25 | low | REQ-WFM-200, 206, 228 to 231 History say "Draft until the owner approves", but their Status lines still read `Verified` (the amendment left Status unedited by design) | owner approves (Status to Draft/Approved), agent sets Verified after re-run; check brackets (approve-drafts) |
| V-26 | low (accepted cost) | note open point 1: one old context graph blocks all workflows (REQ-WFM-206 states it in the Rationale) | accepted; reported by the trial before anything is written |
| V-27 | low (gap, optional) | open point 2: report text has no "rebuild with the builder" hint; no requirement demands it, TC-WFM-221 checks only the names | accepted unless owner wants the hint: then new requirement + code in Implement |
| V-28 | low (real test gap) | open point 3: REQ-WFM-228's `context_graphs` half is not exercised by any real-move flow after the move | owner decision: accept as untested, or add a check that writes a `context_graphs` row after the move (the fingerprint refuses it, so needs design) |
| V-29 | info | open point 4: TR-MIGRATION-009 defect list / fix-round defects file lacks TC-WFM-221 (my throwaway mutation shows it can fail) | next fix round: extend list, run plant_defects |
| V-30 | info | open point 5: goal-folder requirements.md (line 285 still names `context_graphs/ctx`), test-spec.md, red-tests copies and this report are records of their day, not updated | accepted; V-13 recorded here |

Real-data claim ("no old context graph in the owner's data"): evidenced only by the note's own statement (real data has no `context_graphs` table, only `workflows/review.json`); nothing in the repo shows it, and I did not open the database. Treat as unverified by me; the real-move trial report would show it before anything is written.

Owner's decisions on the re-Verify of A-247, 2026-12-06 (D-583 follow-up): V-26, V-27, V-28 accepted (V-28 as untested, V-27 without the hint); V-29 and V-30 accepted as info. The six edited requirements (REQ-WFM-200, 206, 228 to 231) are Approved and Verified by the owner.
