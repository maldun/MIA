## G-V4.BUILDER: tool to build context graphs from documents (no version, subgoal merge)

**Goal:** G-V4.BUILDER (subgoal of G-V4; supervised)   **Branch:** goal/v4.builder -> goal/v4
**Accepted by:** Stefan Reiterer (owner); verdict ticked 2026-12-05: Verified with accepted deviations
**TLS:** specs/mia/goals/G-V4.BUILDER/top-level-spec.md   **HLS:** specs/mia/goals/G-V4.BUILDER/high-level-spec.md
**Goal record:** specs/mia/goals/G-V4.BUILDER/goal.md
**Plan:** specs/mia/goals/G-V4.BUILDER/plan.md
**Verification report:** specs/mia/goals/G-V4.BUILDER/verification-report.md (verdict: Verified with accepted deviations)
**Implementation log:** specs/mia/goals/G-V4.BUILDER/implementation-log.md

Status: DRAFT, written 2026-12-05 on `6eb5b5f3`. Not merged, not tagged, not pushed. Subgoal merge: no version, no release, no new baseline. 133 commits after `fd38db20` (the head of `goal/v4`, an ancestor of this branch; `git log --oneline HEAD..goal/v4` is empty, so the merge is a fast-forward-able join without conflicts today). Most are not on GitHub yet (the owner pushes, `git push -4`).

### What changes
- Stored workflow `context.build` (pipeline `context.build@1`, 10 library nodes) and `tools/build_context.py`: documents (text, Markdown, PDF) are read, cut into chunks at sentence borders, run through a model step each (items and relations, definitions and facts), quote-checked and merged into proposals. The workflow writes into no context graph.
- Route `POST /api/builder/runs` (IF-106; result shape IF-107, REQ-API-090 to 095); a run is recorded like any run.
- Read stage `code.read_context` (only confirmed items are read by steps).
- Editor additions in `graph_app/` (proposals, marks, confirm and reject, changed passages; REQ-GA-200 to 211); `viewer.js` and `edit-model.js` changed by T-10 (relevant for G-V4.EDITPLUS, which merges after or before this one).
- T-10: quote check, dropped connection ends a run with "Can't reach my brain", changed passages named in the editor.
- A new eval suite `eval/suites/builder_equiv` and run logs `eval/runs/builder_equiv__*.jsonl` (installed by A-295). `tests/smoke/smoke_builder.py` installed by an amendment.

### Requirements implemented
REQ-CGB-001 to 050, REQ-GA-200 to 211, REQ-API-090 to 095, IF-106, IF-107. 58 of 62 in scope were clean in round one; the four others (REQ-CGB-003, 028, 029, 037) were settled by A-306 and later rounds (see the report). Requirement Status lines are set by people only and were not touched here.

### Plan amendments (fixed set, installed; copies in `specs/mia/amendments/`)
A-294, A-296 to A-304, A-306 to A-308, A-310 to A-316 (and the earlier A-290 to A-293, A-295 that created the contract, helpers and eval material). Decisions D-945 to D-951; scoring rule D-948 (TC-CGB-054: 40 of 40 relations right, met). A-306 settled V-1: REQ-CGB-028 is equality on the same scripted replies only. A-310: skills now 17. A-316: dropped connection (V-18 to V-20). No frozen requirement of the parent changed (goal_check: no frozen-change finding; its ERROR lines are about goal records outside this branch, see below).

### Frozen requirements unchanged (goal_check.py --parent-ref goal/v4)
`goal_check.py --spec-dir specs/mia --parent-ref goal/v4` exits 1 with 272 ERROR lines, none about a changed frozen requirement. Two concern G-V4.BUILDER and are record issues, not code: GL1 (G-V4 `Subgoals` list lacks G-V4.KOKORO, a parent-record matter) and GL10 (OC-5 derived from FR-110, "not in top-level-spec.md": the FR numbers live in the parent TLS). The rest belong to other goals (KOKORO, EDIT, VIEW, ...). Owner may want a look.

### Resolved feedback items
None. Feedback slices 1 and 2 are open (see below).

### Known issues / accepted deviations
Accepted by the owner's tick on 2026-12-05:
- V-5: `c10f6e35` is labelled `refactor` but removes the single-`passage` form of the mark and changes a JS test input (A-303 installed it beforehand).
- V-6: the record names the pin while the model is whatever the app's profile holds; `think` relies on `OllamaModel`'s default `False` (D-946). Deploy preflight checks the profile against the pin.
- V-9: `test_decide_guard.py`, `test_judge_calibration.py` do not start as scripts (module shadowing); pre-existing, outside BUILDER.
- V-10: static and secrets tools did not run (`tool_env.sh` refuses without gitleaks).
- V-11: feedback slice 1 (after T-07) was not held.
- V-24: the test of the removed fallback guards only against a future regression; unreachability is argued and holds in a 60,000-case search.
- V-25: `ReadTimeout` is matched by name in a shared function, but no client in the repo can raise it (the app's client has no read timeout). If a read timeout is ever set, a slow model answer ends every run (also chat and skills) with "Can't reach my brain".
- Contract real sides that skip: 7 in IF-106, 6 in IF-107 (protected registry, A-291).
Open, not deviations: SMOKE-BUILDER-001 on the living MVP with the owner's login (D-944); feedback slices 1 and 2 (`specs/mia/deployment/feedback/builder-slices-protocol.md`); V-1 / TC-CGB-024 real-model equivalence (stage 4, non-gating, `MIA_BUILDER_EQUIV=1`); NFR-23 measured on items and relations on MP-light from the n6 sample only (D-882); VAL-014, VAL-015 for Validate.

### Checks re-run on the integration candidate (`6eb5b5f3`, 2026-12-05)
| Check | Result |
|---|---|
| Unit suite (`unittest discover -s tests`, venv mia312, foreground) | 2828 tests, OK, 4 skipped, 2 expected failures (816 s) |
| Acceptance, one script per module (112 modules, 108 pass, 969 tests ran) | 4 red, all known and not BUILDER's: `test_decide_guard.py`, `test_judge_calibration.py` (V-9, do not start as scripts), `test_migration_move.py` (failures 1, errors 4), `test_migration_two_stores.py` (failure 1) (V-13, MIGRATION tests red on `goal/v4`) |
| Node (`tests/js`, acceptance and contract `.mjs`) | 427 tests, 397 pass, 0 fail, 30 skipped |
| `check_sysml_model.py` | OK |
| Trace check | exit 1, known kind on a goal branch (requirements of subgoals checked against the system spec): the only BUILDER lines are "test marker points to unknown requirement" for REQ-CGB-048, 049, 050 (their requirements sit in the goal's `requirements.md`, not in `specs/mia`); no signal beyond that |
| `check_sysml.sh` | 4 files, 0 errors, 0 warnings (architecture.sysml, MIA_Behavior, MIA_Context, number-gate) |
| Not run here | TC-CGB-051 (real stack, `MIA_BUILDER_NETCHECK=1`) and the quick eval subset: not run here, needs ListAgents and a message to running sessions ("real run for about 20 minutes, please hold model tests"). TC-CGB-051 was green on the real model before T-10; run it again at Deploy. TC-CGB-024 skipped (stage 4, non-gating). |
| Skips in the unit and node runs | TC-CGB-024, TC-CGB-051 (env-gated), contract real sides (A-291) |

### History
133 commits, not squashed on purpose (most were pushed): task commits, plan commits (`plan: A-nnn installed`) and the T-10 fix commits (`18e49fde`, `7a8fbd9a`, `7634105b`) stay as they are; V-5's `c10f6e35` stays a noted deviation. Recommendation: no squash. `git range-diff` is only needed if the owner asks for a cleanup.

### Conflict resolutions after rebase
None. `goal/v4` (`fd38db20`) is an ancestor; it was merged in earlier at `f8fb2fee`, nothing since. `goal/v4.replay` (`2d79f4bf`) and `goal/v4.editplus` are not merged; whichever merges second is updated with the first (EDITPLUS touches `graph_app/`, where T-10 changed `viewer.js` and `edit-model.js`).

## Agent changes

### Models
| Pin | Model | Digest | Change |
|---|---|---|---|
| MP-light | gemma4:12b-it-qat | sha256:38044be4... | unchanged |
| MP-full | gemma4:26b | sha256:001e5daf... | unchanged |

### Skills and pipelines
| Skill / pipeline | Old version | New version | What changed (one line) |
|---|---|---|---|
| skills/context_build.md (profile light) | none | 1 | new skill for the builder's model steps; `tools: []` |
| skills/context_build_full.md (profile full) | none | 1 | same for MP-full; skills now 17 (A-310) |
| pipeline context.build | none | 1 | new stored workflow (`library/pipelines/context.build/1.json`) |
| library nodes | none | 1 | new: `code.check_chunk`, `code.chunk_document`, `code.collect_record`, `code.flag_document`, `code.gate_chunk`, `code.merge_chunks`, `code.read_context`, `code.read_document`, `view.builder_definitions`, `view.builder_items` |

### Eval results (holdout, from the verification report)
No holdout exists for this goal: the equivalence of the workflow with the spike is exact (REQ-CGB-028 on the same scripted replies), not sampled. Suite `builder_equiv` (new, A-295) has dev runs in `eval/runs/builder_equiv__20261129T22*` to `...T232546Z.jsonl`. TC-CGB-054 (owner's marks, relations on MP-light): 40 of 40 right, rule D-948 met. Wording: "meets the rule", not "better". Definitions, facts and MP-full stay unmeasured (D-882). The untracked `eval/runs/builder_equiv__20261201T191608Z.jsonl` is not part of this request.

### Red-team and budgets
- Red-team cases: none added by this goal; no change to the threat model beyond `tools: []` for both skills and the builder's read stage reading confirmed items only.
- Budgets: no change. VRAM: MP-light 7.97 GB fully in VRAM, context 8192 (`ollama ps`, as pinned). Tokens and seconds per run not measured (no model run of the shipped path in Verify).

### Baselines
No eval suite baseline of this goal changed; `eval/baselines/` is untouched. No baselines to record after the merge (subgoal, no release).

### For deployment (Deploy is the owner's, after the merge)
- No model pulls: pins unchanged.
- Rebuild the image: `podman build --pull=never -f deploy/Containerfile -t localhost/mia:g-v4-builder .`
- TC-CGB-051 on the real stack: `MIA_BUILDER_NETCHECK=1 MIA_IMAGE=localhost/mia:g-v4-builder PODMAN=<wrapper> python tests/acceptance/test_builder_host_only.py` (the wrapper adds `--add-host ollama:host-gateway`, D-944).
- SMOKE-BUILDER-001 on the living MVP with the owner's login (D-944); feedback slices 1 and 2.
- Preflight for V-6: the profile's model against the pin.

### After the merge (for the owner's session)
Check the tests on `goal/v4` (red: revert first); refresh the living MVP record (`specs/mia/deployment/current-state.md`) and ask the sessions on the living MVP first; Status lines are set by people only; the Commit row of `goal.md` becomes `done` with the merge commit only after the merge.
