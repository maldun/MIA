# Handover G-V4.KOKORO, Plan phase, 2026-12-14

For a fresh session. Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro`, branch `goal/v4.kokoro` (cut from `goal/v4`, pushed by the owner only: `git push -4`). Earlier handover: `handover-2026-12-13-plan.md` (same folder; its "next steps" are mostly done, this file replaces it). Read first: `CLAUDE.md`, the memory index, `goal.md`, `high-level-spec.md`, `requirements.md`, `test-spec.md`, `test-requirements.md`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro/specs/mia/amendments/A-324-note.md`.

## State (last commit `d8219c2f`, all committed, nothing pushed)
| Item | State |
|---|---|
| HLS (HR-001..020) | Approved |
| Low-level spec `requirements.md` | 51 requirements REQ-KOK-001..051 in 9 groups, **Approved** by the owner (gate delegated, executed by the agent 2026-12-14), lint 0/0 |
| Checks | 22 contract checks TC-IF-406-01..411-03 and 19 behaviour checks TC-KOK-001..019 in `test-spec.md`; every requirement has a check; reviewed and approved by group (review log `review-log.md`: 108 items reviewed, 0 pending). The `Status:` of checks and test requirements is still Draft (gate not delegated for those two files) |
| Test requirements | TR-KOKORO-001..016 |
| Reuse map | signed by the owner 2026-12-13 |
| Installed amendments | A-321 (contracts IF-406..411, mocks, six suites), A-322 (helper `mia_agent.py`, 43 test files), A-323 (suite markers to REQ-KOK), **A-324** (red checks TC-KOK-001, 002 (two tests), 004, 005, 006 (two tests), 007, 018 + helper `tests/helpers/kokoro_core.py`; red here for the named right reasons, the planted-import test is green) |
| **A-325** | **not written.** The shell command that drafts it was denied by the permission check; nothing exists under `specs/mia/amendments/A-325/`. Do not retry the same shell command another way without asking the owner |

## A-325 (next): what it contains (owner decisions 2026-12-14, in `A-324-note.md`)
Two contract changes, drafts under `specs/mia/amendments/A-325/contracts/`, installed by the owner with `tools/apply_amendment_a325.sh` (use `tools/amendment_lib.sh`, as `tools/apply_amendment_a323.sh`):
1. `contracts/IF-410-access-check.md` v2: the agent hands its check as **one object `access`** (`account_of(request)`, `is_owner(account)`); `create_graph_v2_blueprint(backend, store, access, allowed_origins, *, live=None, log=None)` and `create_builder_blueprint(backend, access, allowed_origins, build=None)` take it in place of `is_owner` and the `g.account` session lookup; no accounts module, no account, password or session in the part (REQ-KOK-029); `create_app` of `graph_api_v2` is MIA's composition and goes to K-mia. IF-104 needs no change (HTTP only). Add a History table.
2. `contracts/IF-406-core-setup.md` v2: setting `trusted_code` (default `True`, MIA unchanged; `False` refuses every trusted transform of that agent, REQ-KOK-045), one error row for the refusal, History table. The mock only keeps the setting; the behaviour is checked by TC-KOK-012 on the real core.
Today's code: `graph_api_v2.py` lines 499, 515, 614, 630, 699, 700 use `is_owner` and `accounts.owner_check({}, accounts_store)`.

Then **A-326**: red tests TC-KOK-003 (a web part with an `access` that denies everything: three accounts, a read and a write each, all refused, no account/session record stored, no accounts import) and TC-KOK-012 (hello agent with an untrusted and a trusted transform; both run; with `trusted_code: False` the trusted one is refused; the untrusted one has no internet and keeps its budgets). Style and helper: copy `tests/helpers/kokoro_core.py` and `tests/acceptance/kokoro/test_kokoro_*.py` (given/when/then comments, `mark.req`, `kc.need(...)` fails with the task that builds the part).

## Rest of Plan (in this order)
1. A-325, A-326 (above). Verify each draft on a scratch copy of the worktree (`tar` without `.git` into `$CLAUDE_JOB_DIR/tmp/...`), and, for the tests, on a scratch export of `prototype/g-v4.kokoro` with the goal branch's `tests/helpers` and `tests/acceptance` overlaid (`git archive prototype/g-v4.kokoro | tar -x`): it shows which checks can pass.
2. Checks that cannot be written yet (reasons in `A-324-note.md`): TC-KOK-008 (list of MIA words in the core, from a scan of the core's strings), 009 (which tests are the core's own, FOLDER), 010/011/017 (recorded references from before the separation, recorded on `goal/v4` at the cut; corpus size counted when recorded, TR-KOKORO-008), 013 (description, FOLDER), 015 (DEP-5 configuration, quality baseline), 016 (REPO), 014/019 (a person, Verify).
3. SysML mirror: `model_sync.py --write`, the interface requirements and port defs for IF-406..411 in the owner nodes, `satisfy` links (the trace check lists all 51 as "not in architecture.sysml"; `decomp_check` entries for IF-406..411 were left out of A-321, see `A-321-note.md`). `tools/check_sysml.sh` after every `.sysml` change.
4. Binding pass (`binding-map.md`, `accepted-cases.md`), STAB-006 rebuild runs.
5. Quality baseline (NFR-034): the DEP-5 tools are approved, none installed; show the owner exact pins with hashes for `requirements-dev.txt`, install only after his go; config files are protected, via an amendment.
6. `plan.md`: T-01..T-06 (SEAMS) and T-11..T-17 (FOLDER) from the reuse map, deploy command, current-state deployment, red tests, tag `plan-baseline`.
7. Three subgoal records SEAMS, FOLDER, REPO after the owner ticks the Agreement boxes in `goal.md`.

## Owner-side open items (do not do them)
- A **new D number block** (D-960..979 is used up; the three decisions of 2026-12-14 have no D number yet: notice bus for the files store, `AccessCheck` object, `trusted_code`). Ask via questionnaire when a D is needed.
- `rounds/01/run.md` fingerprint row `a4281f743763` (spec_check PT9) and NFR-034's row in the validation table (PT11); NFR-034 confirmation.
- Agreement boxes in `goal.md`; delegation of the gate for `test-spec.md` and `test-requirements.md` (their Status stays Draft until then); `M-x revert-buffer` for files open in Emacs before an agent edit.
- Leftovers of EDITPLUS (not Plan's): TC-GA-145 amendment, IF-104 amendment for route 14's `version` read, HLS §5 wording (D-909), stale tables in `implementation-log.md` and `goal.md` Phases.
- Untracked, not ours: `eval/baselines/verdicts_*__devsample.jsonl`, `master.txt`, `specs/mia/goals/G-V2.CONVERT/*`, `specs/mia/goals/G-V4/layout.drawio`, `templates/UI/`.

## Facts and rules that bit this session
- Auto mode denies Edit on protected paths (`tests/acceptance`, `tests/helpers`, `contracts`, `eval/*`, `specs/mia/test-requirements.md`, `stages.yaml`, `deferred.md`, `decomposition.yaml`, ...), Read of `*.holdout`, `ollama pull/rm`, `git push`. Protected files change only by amendment: draft under `specs/mia/amendments/A-nnn/`, an apply script, the owner runs `--do`, then you commit by named paths. A shell command that drafts such files was denied once (A-325); the owner has been asked how to proceed.
- IDs only from the register: `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve|add|check` (A-325 and A-326 are not reserved yet; TC-KOK-001..019 and TR-KOKORO-001..016 are).
- Statuses `Approved` only through `requirement_set_status` after the owner delegates the gate for that file; after any status change re-log the group verdicts (`req_review.py mark --group ... --result approved`), because the fingerprint changes.
- I once generated the 19 behaviour scenarios with shifted fields (found and fixed in `48a76fd1`, re-approved). When generating text from tuples, assert the field count and read one block back.
- Commits: trailer `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`; name the paths in every `git add`; never bare `git stash`.
- Test python: `/home/maldun/prog/Python/venvs/mia312/bin/python`; run a test file as a script. Readability check: `python3 ~/.claude/skills/dev-workflow/scripts/test_doc_check.py --tests-dir tests/acceptance/kokoro`.
- Memory notes of the owner's preferences are in `/home/maldun/.claude-work/projects/-home-maldun-prog-Python-MIA/memory/` (questionnaires for decisions, full paths in reports, empty sign-off boxes, no plausibility records).
