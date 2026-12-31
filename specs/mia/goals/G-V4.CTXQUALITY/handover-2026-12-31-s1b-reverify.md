# Handover: G-V4.CTXQUALITY slice S1b, before the second re-verification (2026-12-31)

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`. State described: commit `e8cf055a`; this file comes after it. The owner pushed the branch up to `f5af3c68`; only the last change of this file is later.

## Where it stands
Phase 4 (Verify) of S1b. The first re-verification proposed "Verified with accepted deviations" with new findings F-10 to F-18. The owner had F-10 to F-14 fixed first and asked for another short re-verification before accepting S1b (D-1092). All fixes are in; **the second re-verification has not started.**

| Finding | State |
|---|---|
| F-10, F-11, F-12 (core: 500 on a broken ID, part of a refused graph written, ID too long for a file name) | fixed in core `7203dba`, pushed by the owner, pinned in MIA (D-1093, `1b66cf0d`) |
| F-13 (no check of the relations in a playback), F-14 (new graph hidden by the filter) | fixed, `0559123d` |
| F-15 (no test requirement for TC-IF-102-013), F-17 (guest half of the Firefox case) | in A-413, installed by the owner (`176d6848`); TR-CTQ-027 is Draft |
| F-16 (row A-412 in `goals/G-V4/goal.md`) | state text corrected for A-412 and A-413; the agreement boxes are the owner's |
| F-18 (bibliography commit without a requirement) | open, no decision asked yet |
| F-07 | "Yes, still approved" for REQ-API-107, 111, REQ-GA-214, 215, 217 (D-1092); A-413 then changed REQ-GA-214 again, see below |

## Checks on these fixes (feedback, not verification)
Details: `implementation-log.md`, entries of 2026-12-31.
- Core `7203dba`: 49 of 49 test files, quality gate clean.
- MIA on the installed core, commit `1b66cf0d`, before A-413: 217 storage, graph and core modules OK; 53 browser, container and stack modules OK with the image `localhost/mia:ctxq-1b66cf0d`. Skipped there: TC-CGB-051 (needs a real model run).
- After A-413: IF-102 suites 24 and 4 OK, S1b's Firefox module 6 OK, `tests/js` 448 of 448, `contract_postgres.sh` 14 and 3 OK, `check_sysml_model.py` OK.
- `tools/check_sysml.sh` on `e8cf055a`: **not done.** Started and stopped before it had a result, at the owner's word; to be run in the next session (Next, 1).
- Not run again after A-413: the acceptance `.test.mjs` files (before it: 139 pass, 36 skipped) and the 217 and 53 modules above. A-413 changes no product code.

## Next
1. Run `bash tools/check_sysml.sh` in the worktree (all models, several minutes, in the background). A-413 changed one requirement text in `architecture.sysml`.
2. Second re-verification of S1b by a fresh Sonnet agent, as short as the first one: range `9fa91605..HEAD` plus the core `10119aa..7203dba`; findings F-10 to F-17; protected material changed only by A-413; pin; planted defects. It appends to `verification-report-s1b.md` and leaves "Accepted by: –" empty.
3. Its findings to the owner as a questionnaire, together with F-18.
4. After acceptance: Commit phase of S1b.

## With the owner
- Confirm REQ-GA-214 with the text of A-413; its Status line still says Approved from before. TR-CTQ-027 and THR-023 are Draft.
- Sign the verdict in the report; look at the page at 1280 x 800.
- Optional, offered for after S1b is accepted: retag `localhost/mia:latest`. It holds an old core (`f818738`), and three test modules skip on it instead of failing.
- Older points: agreement of the rows A-400 to A-409 in `goals/G-V4/goal.md`, FR-153, a deferral for two server processes on one files store, the note on `from_version` 0 (D-1086), five entries marked `[unchecked]` in `BIBLIOGRAPHY.md`.

## Good to know
- **Venv:** `/home/maldun/prog/Python/venvs/mia312` is shared and holds core `7203dba`. Branches that pin another core fail their version check with it.
- **Core worktree:** `/home/maldun/prog/Python/MIA-Kokoro-worktrees/ctxq-create`, branch `goal/v4.ctxquality`, equal to the core's `main`.
- **Eight test files name `localhost/mia:latest`.** For the runs above that name was replaced by the new tag in a scratch clone only. `tests/test_skill_path_doc.py` needs the venv's `bin` first in `PATH`.
- **`test_checkout_untouched.py`** is red on its first run in a fresh checkout (it makes `ui/certs/mia.crt` and `mia.key`) and green on the second. `test_rules_rule_set.py` needs a local branch `goal/v4` in a clone.
- **Container `mia-test-db-129618_db_1`** runs and mounts `deploy/db` of this worktree; stop it before the worktree is removed, or the next boot can fail. Its restart policy is "no".
- **Scratch files** (verifier's probes, clones, logs) are under `/tmp/claude-1000/s/637550305213/scratchpad` and may be gone after a restart; nothing there is needed.
- **Numbers used:** D-1092, D-1093, A-413, TC-IF-102-014, TR-CTQ-027.
