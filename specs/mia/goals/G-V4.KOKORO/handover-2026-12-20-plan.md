# Handover G-V4.KOKORO, Plan phase, 2026-12-20

For a fresh session. Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro`, branch `goal/v4.kokoro` (cut from `goal/v4`; only the owner pushes: `git push -4`). This file replaces `handover-2026-12-14-plan.md`. Read first: `CLAUDE.md`, the memory index, `goal.md`, `high-level-spec.md`, `requirements.md`, `test-spec.md`, `test-requirements.md`, `binding-map.md`, and the notes `specs/mia/amendments/A-324-note.md`, `A-325-note.md`, `A-327-note.md`, `A-328-note.md`.

## State (last commit `f2b7f3b3`, all committed, nothing pushed)
| Item | State |
|---|---|
| HLS (HR-001..020), `requirements.md` (REQ-KOK-001..051) | Approved; REQ-KOK-005 and REQ-KOK-014 carry `Binding: fixed` |
| Checks in `test-spec.md`, test requirements TR-KOKORO-001..016 | reviewed and approved by group; review log 108 items, 0 pending (TC-KOK-012 re-approved 2026-12-19 after its rewording). `Status:` of both files still Draft (gate not delegated) |
| Installed amendments | A-321..A-325, A-327, A-328 (A-326 was skipped by the register because the old handover named it) |
| A-325 | IF-410 v2 (the web part takes one object `access`: `account_of`, `is_owner`), IF-406 v2 (`build(..., access=None)`, setting `trusted_code`, error `ToolboxError("trusted_code_off")`), mocks, helper `kokoro_core.py` |
| A-327 | red tests TC-KOK-003 (`test_kokoro_web_part.py`, red: FOLDER T-17) and TC-KOK-012 (`test_kokoro_trust.py`, red: SEAMS T-02); TC-KOK-012 checks today's trust rules (owner 2026-12-19) |
| SysML mirror | `architecture.sysml`: `KokoroCore` as `mia.kokoro` (parts `services`, `graphWeb`), port defs and links for IF-406..411, interface requirements with satisfy/allocate; `tools/gen_node_requirements_model.py` maps the two subjects, so the 51 REQ-KOK have defs, satisfy, allocate. `check_sysml_model.py` OK, `check_sysml.sh` 0 errors |
| Binding pass, iteration 0 | `binding-map.md` signed by the owner: 2 of 51 fixed (policy: an LLS requirement that only restates its fixed parent, HR rule or IF contract, stays open and is fixed through it). `accepted-cases.md`: AC-042 (FR-112, hello agent), AC-043 (FR-116, save and refusal both ways), accepted by the owner. `binding_check.py` clean |
| Quality baseline | `requirements-dev.txt` (45 pins with sha256, resolved against the mia312 venv; installed there, MIA's packages unchanged); gitleaks v8.30.1 as image `ghcr.io/gitleaks/gitleaks@sha256:b109bc5f…721dbb` (pulled). A-328: `ruff.toml`, `pyrightconfig.json`, `tools/quality_gate.sh`, `requirements-core.txt` |

## Next (in this order)
1. **TC-KOK-015 as a red test** (amendment A-329, the last number of the block A-320..329; reserve it with `id_registry.py`): `bash tools/quality_gate.sh` over the package gives 0 findings, and the four A-328 files equal `specs/mia/amendments/A-328/`. Red today because there is no `mia_kokoro` (gate exit 2, FOLDER). It stays red after FOLDER on `audit` until the dependency goal (owner decision 3 in `A-328-note.md`). Use `kc.need(...)` with the task name, as the other KOKORO tests.
2. **Checks still not writable** (reasons in `A-324-note.md`): TC-KOK-008 (MIA words in the core, from a scan of its strings), 009 (the core's own tests, FOLDER), 010/011/017 (recorded references at the cut on `goal/v4`, corpus counted first, TR-KOKORO-008), 013 (description, FOLDER), 016 (REPO); 014/019 are a person's, in Verify.
3. **`plan.md`:** T-01..T-06 (SEAMS) and T-11..T-17 (FOLDER) from `prototype/reuse-map.md`, the deploy command, current-state deployment, the red tests per task (TC-KOK-003: T-17; TC-KOK-012: T-02; ...), the DEP-6 skills commit, tag `plan-baseline`.
4. **Subgoal records** SEAMS, FOLDER, REPO after the owner ticks the Agreement boxes in `goal.md`.
5. `decomposition.yaml` entries for IF-406..411 (protected, an amendment): now or at REPO, owner's choice (see `A-321-note.md`).

## Owner-side open items (do not do them)
- Protected set: add `ruff.toml`, `pyrightconfig.json`, `tools/quality_gate.sh`, `requirements-core.txt` to the deny rules (REQ-KOK-047), if not done yet.
- **Deny rules match any folder of that name:** `Edit(contracts/**)` and `Edit(tests/helpers/**)` also block drafts under `specs/mia/amendments/A-nnn/contracts/` and `.../tests/`. Until the owner anchors them (`Edit(/contracts/**)` ...), drafts of protected tests and contracts are staged in `$CLAUDE_JOB_DIR/tmp/A-nnn/` and the owner copies them (`cp -r <tmp>/A-nnn specs/mia/amendments/A-nnn`). Never route around a denied write.
- A new D number block (D-960..979 used up). Undocumented decisions waiting for D numbers: notice bus, `AccessCheck` object, `trusted_code` (2026-12-14); TC-KOK-012 reading, binding policy, REQ-KOK-005/014 fixed, pip-audit scope, no jscpd, audit stays red (2026-12-19).
- The dependency goal must move Flask 3.1.0, lxml 5.3.0, requests 2.32.3 before KOKORO's Verify, or Verify records `audit` as open.
- `Status:` of `test-spec.md` and `test-requirements.md` (gate delegation); Agreement boxes in `goal.md`; the date after the box in `accepted-cases.md`; `rounds/01/run.md` fingerprint row and NFR-034's validation row; EDITPLUS leftovers (see the old handover).

## Facts that bit this session
- The ID register skips numbers that any branch already mentions (A-326, AC-037..041): always take the number `reserve` prints.
- The goal trace check needs the main model: `python ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia/goals/G-V4.KOKORO --tests-dir tests --config <json>` with `{"files": {"architecture": "../../architecture.sysml"}}`; without it all 51 REQ-KOK show as "not in architecture.sysml". The 37 remaining errors belong to other goals.
- `check_sysml_model.py` wants interface allocations to a sub-part (`mia.X.Y`).
- Binding lines do not change the review fingerprints; a changed check text does (re-log with `req_review.py mark`).
- Commits: trailer `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` (or the model of the session); name the paths in every `git add`.
- Shared Ollama: before a real model run, `ListAgents` and a message; another session (REVIEWCTX / CTXQUALITY) runs model spikes and announces them.
