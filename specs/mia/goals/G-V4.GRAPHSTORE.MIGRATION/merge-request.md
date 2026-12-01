# Merge request: G-V4.GRAPHSTORE.MIGRATION, today's graphs moved, skills imported and run from their stored graph, snapshots of stored graphs

**Goal:** G-V4.GRAPHSTORE.MIGRATION (subgoal of G-V4.GRAPHSTORE, supervised)   **Branch:** `goal/v4.graphstore.migration` → `goal/v4` (no version, no tag: a subgoal merge)
**Accepted by:** Stefan Reiterer (owner)   **Merged by:** the owner (agents hold no integration rights)
**HLS:** `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/high-level-spec.md` (HR-001 to HR-010)   **Goal record:** `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/goal.md`   **Plan:** `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/plan.md`
**Verification report:** `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/verification-report.md` (first Verify `360b5589`; re-verify of A-244 accepted `5dc60cc5`; re-verify of A-245 `f9fbc2f5`; verdict box ticked by the owner `5df439db`, 2026-12-01)
**Implementation log:** `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/implementation-log.md`
**Interfaces:** IF-203 v4 (A-240, joint, frozen at G-V4), IF-302 v16 (A-241); `interface.md` of the goal (texts of the report, the commands and the fingerprint)
**Drafted:** 2026-12-01 by the agent (Commit phase); Merge: [ ] the owner

## What MIGRATION delivers
- **OC-1:** the graphs stored today (documents) are moved to the stored form, each version with the record of where it came from; a report compares old and new before anything old is removed; the trial runs on a copy; the removal of the old rows is the owner's separate step (`python -m MIA.migrate` with `move`, `trial`, `retire`, `import`).
- **OC-2:** snapshots hold stored graphs; a snapshot taken before the move restores the moved graphs as new versions (IF-203 v4); items not restorable are skipped with a note.
- **OC-3:** a skill with a stored graph runs from it and its run record names the graph and version; a skill without one runs as before and its run says why (`graph_unused`); the import of the six converted skill pipelines as stored graphs; the document form gets no new rows.
- TD-96, TD-97, TD-99 are settled by REQ-RUN-062 to 064.

## Commits per task
| Task / item | Commit(s) | Requirements |
|---|---|---|
| Plan: step 0 to the gate (D-561 to D-572), A-240, A-241 | `cd16c95f` to `a636540c`, `6a83c828` (red tests, A-240 and A-241 installed), `ba1694cc` (Plan done) | REQ-WFM-200 to 233, REQ-SLY-040, REQ-RTB-040, REQ-RUN-060 to 064 (40 in scope; REQ-WFM-220 withdrawn, D-571) |
| T-01 the move of the old graph documents and its report | `9eaed472` | REQ-WFM-200 to 208, 210 to 212, REQ-RTB-040 |
| T-02 trial, removal of the old rows, the migrate commands | `f0ac320b` | REQ-WFM-209, 213 to 215, 228, REQ-SLY-040 |
| T-05 stored graphs in snapshots (IF-203 v4) | `f7163166` | REQ-WFM-222 to 225 |
| T-06 the document form gets no new rows | `1736ea32` | REQ-WFM-226, 227 |
| T-03 the import of a skill's pipeline | `483754ef` | REQ-WFM-216 to 219, 221 |
| A-242 (fixtures with the skill's budget), A-243 (library store and graph store) | `45260553`, `bf59018d`, `c7b89a25` (owner), `66c1b6e1`, `84e8f6ed` | REQ-WFM-229 to 233 |
| T-04 skills run from their stored graph in the app | `4190e499` | REQ-RUN-060 to 064 (REQ-RUN-060 renumbered REQ-RUN-065 by A-246, D-582) |
| Verify (first round, V-1 to V-10) | `360b5589` | – |
| Fix round, A-244 (D-578, D-579) | `0f97bc1c`, `a6846ed9` (owner), `b4a89111`, `e4b48926`, `18d02bc9`, `50d03186`, `8235ebbe` | REQ-WFM-206, 207, 211, 225, 226, REQ-RTB-040, REQ-RUN-063 (criteria; per the A-244 note) |
| Re-verify of A-244 | `9feb7346`, `5dc60cc5` (accepted) | – |
| Second fix round, A-245 (D-580, D-581), R-2, V-7a | `d5cf563f`, `ca8565bd`, `8aa288f5` (owner, install), `53cb830c`, `4b4fe26c` (owner, Status lines) | REQ-WFM-206, 207, 225, REQ-RUN-063 (criteria) |
| Re-verify of the second round, verdict | `f9fbc2f5`, `5df439db` (owner) | – |
| Commit phase: `goal/v4` merged in | `efdbb310` | – |
| Commit phase: R-3 wording, this merge request | `cd012b72` (with D-582, A-246 drafts), `ca39df6a` (A-246 installed) | REQ-RUN-065 |
| Commit phase: requirements and checks moved into the node files, model, owner script | (this commit) | REQ-WFM-200 to 234 (without 220), REQ-SLY-040, REQ-RTB-040, REQ-RUN-061 to 065 |

The other commits are handovers and decisions (`docs:`) and other lines' work that came in with the merge of `goal/v4`. One commit per task (T-01 to T-06); the history is kept as it is: no squash, no rebase (the branch is pushed).

## Plan amendments
A-240 (IF-203 v4, joint at the parent; installed with the red tests `6a83c828`), A-241 (IF-302 v16, `migrate` entry in `graph_changes`), A-242 (graph fixtures with the skill's budget, F-1), A-243 (library store and graph store as two options of `migrate`, F-2), A-244 (fix round: V-1 to V-4, V-6, V-7b), A-245 (R-1: TC-WFM-203 (d), 204 (A, B, A), 214 (c), TC-RUN-063 library error). A-246 (Commit: MIGRATION's REQ-RUN-060 and TC-RUN-060 collided with G-V4.TINY's, renumbered REQ-RUN-065 and TC-RUN-065, D-582; drafted, the owner installs it). Next free amendment A-247.

## Decisions
D-561 to D-581 of MIGRATION's block (D-561 to D-599). Verify and fix rounds: D-578 (answers to V-1 to V-9, every group as recommended), D-579 (A-244, IF-203's change by the owner's install counts as the joint amendment), D-580 (R-1 by acceptance cases in A-245, R-2 fixed, V-7a text follows the built order), D-581 (exact cases of A-245). D-582 in Commit (the renumbering above). Next free D-583.

## Verification
**Result: verified with accepted deviations; the owner ticked the verdict (`5df439db`).**
- **First Verify (2026-11-29, f7b792a3):** all 40 requirements had a green check run in a clean checkout; protected material differed from the baseline only by A-242 and A-243 (byte for byte the staged drafts); six planted defects of the reviewer each failed a check. Findings V-1 to V-10.
  - V-1 (a second move adds a wrong version), V-2 (a move stops half done on a refused record), V-3 (a driver error stops every skill), V-4 (dropped fields not reported), V-6 (old snapshots after the removal), V-7b (`migrate` entry without `n`), V-8 (traceback on an unreadable report): fixed in the A-244 round, each with a failing check first (`fix-round/defects.json`, 10 of 10 caught).
  - V-5 (two-store trial counts old rows twice): known limit; `deploy/RUNBOOK.md` says to run the real move and `retire` on the files store before `files-to-db` (D-553).
  - V-9 (`/review` fails when the graph store is down): the seed failure is logged and the review runs on.
  - V-7a (fingerprint sort order): the interface text follows the built order (A-245).
  - V-7c (derived row of a skill imported under a newer pipeline version): note for SWITCH. V-10 (defect scripts not kept): closed, kept in `fix-round/`.
- **Re-verify of the A-244 round (accepted 2026-11-30):** every rule built as D-579 says; every new case fails on f7b792a3 and passes now. Findings R-1 (four A-244 rules not tied down by a check) and R-2 (`retire` with a report without `fingerprint` ended in a traceback).
- **Re-verify of the A-245 round (2026-12-01):** the owner's install equals the drafts; the four cases against D-580 and D-581; `fix-round/defects-a245.json` all five caught; R-2 refusal `refused: cannot read the report <path>: no fingerprint`, exit 1; the V-7a text equals `graph_migration.fingerprint`; unit suite 2707 OK.
  - R-1: resolved by A-245 (acceptance cases) and confirmed.
  - R-2: resolved (`ca8565bd`).
  - R-3 (low, the log's wording said each planted defect was "caught by its new case only" and that all four R-1 defects were NOT CAUGHT before A-245; measured: only V-1 and V-2 were; V-6 and V-3 as written were caught by older tests too): **resolved in this Commit** by correcting the wording in `implementation-log.md` (doc only, no code or test change). The optional finer V-3 and V-6 defect is not done and not needed (the new cases still discriminate).

## Frozen requirements and protected material
No protected file changed in this Commit; the merge of `goal/v4` brought no conflict in `tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `benchmarks/`, `eval/` or an approved requirement file. The single conflict is in the model (below). IF-203 is frozen at G-V4: its v4 change (A-240, A-244 row 26, the error row, golden 17) is joint by D-579; `goal_check.py` reported nothing for MIGRATION in the verification.

## Agent changes
None to a prompt, skill, pipeline, model call, tool or model pin. The import writes stored graphs of the six converted skills; run behaviour changes only in which graph a run reads and what its record says. No eval suite, baseline or model pin changes. **Quick eval subset: not run here (no model runs in this phase by instruction).** As an owner or main-session step, with Ollama up and `ListAgents` checked first, the commands are those of `ui/README.md`, "Core, phase 3": `python tools/eval.py run <suite> --pin <MP-id> --repeats 3` for the six skills' dev suites, then `eval_decide.py` against the baselines. This is not a gate for the merge because no prompt, skill or pin changed (as for CONTEXT); record it if the owner wants it.

## Known limitations
- V-5: the two-store trial counts old rows twice if the database holds them too; run the real move before `files-to-db` (runbook).
- V-7c: SWITCH imports the other nine skills and must look at derived rows of a skill imported under a newer pipeline version.
- The nine user-interface skills are refused by the import until SWITCH (REQ-WFM-221).
- The real move and `retire` on the owner's data have not been run; the trial ran on copies. SMOKE-MIGRATION-001 is the owner's first Deploy step (see below).
- Open feedback candidate: the graph page shows no description (`708c9bea`).

## Checks on the merged branch (2026-12-01, at `efdbb310`; venv `mia312` Python 3.12, node 22; no model runs)
| Check | Result |
|---|---|
| Merge of `goal/v4` (head `d4bd4ed3`, 253 commits) | one conflict: `specs/mia/architecture.sysml`, part `graphRecords` (both lines wrote the doc text and `@Implementation`). Kept both doc texts (CONTEXT's lines and MIGRATION's line) and CONTEXT's status `partly`. No other file conflicted |
| Unit suite `python -m unittest discover -s tests` | Ran 2772 tests, OK (skipped 4, expected failures 2), 688 s |
| JavaScript `node --test "tests/js/*.test.mjs" "tests/acceptance/*.test.mjs"` | 333 tests, 333 pass, 0 fail, 0 skipped |
| PostgreSQL | `tests/test_storage_postgres.py`: 45 tests OK (throwaway postgres:16, not skipped); `contract_postgres.sh` (IF-102): 12 tests OK |
| Model | `check_sysml.sh`: 4 files, 0 errors, 0 warnings; `check_sysml_model.py`: OK (notes only: parts without a requirement, among them `taskRuntime.graphMigration`; 40 acceptance criteria) |
| Traceability (at `efdbb310`; after the move 622 on the branch, 581 with the owner's drafts installed, simulated on a copy; 582 on `goal/v4`) | 613 ERROR lines against 582 on `goal/v4`; the 31 more are all MIGRATION's requirements (REQ-WFM-200 to 233, REQ-SLY-040, REQ-RTB-040, REQ-RUN-060 to 064) named in test markers but not yet in a node file; they go away when the requirements move (see "Done in Commit before the merge"). Nothing else changed |
| `agent_check.py` | 6 ERROR lines (THR-009, THR-011 and others), the same 6 on `goal/v4`; none is MIGRATION's |
| Eval subset | not run (see Agent changes) |

## What the owner does by hand
**Before the merge, in this order:** (0) `bash tools/apply_merge_g_v4_migration.sh` (look first), then `--do`: it installs TR-MIGRATION-001 to 012 into `specs/mia/test-requirements.md` and closes TD-96, 97, 99 in `specs/mia/deferred.md`, and prints the number of MIGRATION trace errors left (expected 0); commit the two files as "plan: MIGRATION test requirements installed, TD-96, 97, 99 done". A-246 is installed already (`ca39df6a`). If `goal/v4` changed either file since, merge `goal/v4` into this branch first and have the drafts made again.

1. `git push -4 origin goal/v4.graphstore.migration` (the branch has an upstream).
2. **Ask the other sessions first.** The merge triggers the post-merge hook in the `goal/v4` worktree: it refreshes the living MVP (new copy of the data, one full-model call at its start) and commits `current-state.md` on `goal/v4` by itself. Check that Ollama is up: `curl http://127.0.0.1:11434/api/tags` (the refresh of `04781d02` failed because it was not). Look at `ListAgents` and ask the sessions that use the living MVP or `goal/v4`: **TINY** (Validate on the living MVP: no `/review`, smoke check or validation task during the refresh), **BUILDER**, **REPLAY**, **EDITPLUS** (they merge `goal/v4` later; MIGRATION changes `core.py`, `web_app.py`, `record_tables.py`, `snapshot_store.py`, `graph_migration.py`, `migrate.py`, `extensions/review/`, `run_log.py`, `run_explain.py`, `skill_converter.py`, `graph_import.py`, `tools/eval.py`; no page modules).
3. In `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4` (branch `goal/v4`): `git status` (nothing of another session), then `git merge --no-ff goal/v4.graphstore.migration`. Expected: no conflict (the merge here already contains `goal/v4` at `d4bd4ed3`; if `goal/v4` has moved since, merge it into this branch again first).
4. `git push -4 origin goal/v4`.
5. A session records Commit `done` with the merge commit in MIGRATION's `goal.md`.
6. **D-863:** SMOKE-CONTEXT-001 is re-run after MIGRATION's import (it reads the release's live store read only; the import adds stored graphs for the six skills).
7. **Deploy:** SMOKE-MIGRATION-001 stays the owner's first Deploy step (test stack `mia-migtest`, port 8595, is a copy for a look, not the deployment). Order with D-553: the real move, comparison report and `retire` on the files store first, then the switch to the database (`files-to-db`).

## Done in Commit before the merge, and what stays owed
Done on this branch (the same steps as CONTEXT's Commit, `b75df827`, `f1357d0d`):
- **Requirements moved into the node files** (41, none changed): REQ-WFM-200 to 219 and 221 to 234 (34) into N-2.3, REQ-SLY-040 into N-3.1, REQ-RTB-040 into N-3.3, REQ-RUN-061 to 065 into N-2.4.1 (REQ-RUN-065 beside TINY's REQ-RUN-060), each in the section "Iteration 4 (goal G-V4.GRAPHSTORE.MIGRATION ...)"; the terms are in N-2.3. Status lines unchanged (Approved). The goal files keep their record with a "Moved at the merge" note.
- **Checks moved into the node test specs:** 30 rows, 15 edge inputs, SMOKE-MIGRATION-001 and 31 scenarios; TC-IF-203-18 to 22 split into one row and scenario each (same text, as CONTEXT did for IF-301).
- **TD-96, 97, 99:** `Relaxed: TD-96` and `Relaxed: TD-97` with their Target lines removed from REQ-RUN-042 and REQ-RUN-046 (N-2.4.1; Text and criterion unchanged; History lines), because the trace check refuses a done deferral on a still relaxed requirement.
- **Model** regenerated (844 node requirements: 803 + 41; `check_sysml.sh` and `check_sysml_model.py` in the table above).
- **Staged for the owner (protected files):** `tools/apply_merge_g_v4_migration.sh` with the drafts in `specs/mia/amendments/merge-g-v4-migration/specs/mia/`: TR-MIGRATION-001 to 012 into `specs/mia/test-requirements.md` (new section at the end; groups EX, DA, EP, CR, SM as rows of the shared table) and TD-96, 97, 99 `Status: done` with a Closed line in `specs/mia/deferred.md`.

Owed:
- **The owner's script step** (see "What the owner does by hand", step 0): the 31 trace lines about missing test requirements (613 before the move, 622 on the branch now, 581 simulated with the drafts, against 582 on `goal/v4`) go away only when the script has installed the drafts.
- **Verified status**, when the owner sets it (all items are Approved): the 41 requirements above and TR-MIGRATION-001 to 012. Check Status and History lines afterwards (`requirement-approve-drafts` can leave an in-force bracket behind).
- **Notes for SWITCH:** TD-96, 97, 99 are closed; the import's refusal of the nine user-interface skills is to lift (REQ-WFM-221); V-7c; the retirement of the document form (IF-104 v1, `graph_rules.py`, library kinds `workflows`, `context_graphs`) is its own amendment after the owner confirms the real move (D-368 (2)).

## Release and changelog notes
A subgoal merge: no version, no tag, no `CHANGELOG.md` entry now (`[Unreleased]` stays). For the G-V4 release notes:
- **Added:** the move of the stored graph documents into stored graphs with a comparison report and a separate removal step (`python -m MIA.migrate`, runbook in `deploy/RUNBOOK.md`); the one-time import of the six skills' pipelines; stored graphs in snapshots (IF-203 v4); skill runs name their graph and version, or why none was used.
- **Changed:** the document form gets no new rows; a store error while looking for a skill's stored graph no longer stops the skill (REQ-RUN-063).
- **Known limitations:** V-5, V-7c and the nine user-interface skills (above).
- **For deployment:** the real move is the owner's, on the files store, before the switch to the database; keep the report for `retire`.

## Sign-off
- [ ] Merge into `goal/v4` done by the owner. Date:
- [ ] Commit phase accepted by the owner (Owed-after-merge items handled or deferred). Date:
