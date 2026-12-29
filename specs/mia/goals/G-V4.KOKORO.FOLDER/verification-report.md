# Verification report: G-V4.KOKORO.FOLDER

**Goal:** G-V4.KOKORO.FOLDER (subgoal of G-V4.KOKORO), supervised (quality slices T-11 to T-16 unsupervised, accepted at this gate, D-978)
**Branch:** goal/v4.kokoro.folder @ `2f1ba60d`   **Parent line of work:** goal/v4.kokoro @ `69c8abc5`   **Plan baseline:** `plan-baseline-kokoro`
**Date:** 2026-12-23 (second re-verification; earlier: 2026-12-23 at `2961b529`, 2026-12-22 at `0f9b1b34`)   **Reviewers:** – (human), Claude Sonnet 5.6, fresh session (AI verifier, no subagents)

## Verdict
**Verified with accepted deviations** (proposal). The approver has to accept the items under "Open for a person (second re-verification)".

- F7, F12 and F14 behave as on the parent line; F8 is fixed (gate clean but `audit` in a folder `mia` and in a folder `MIA`). F15 is closed (TC-KOK-015 approved, `review-log.md`).
- The README lookup example works as written from the package alone.
- No check was weakened; no protected file changed since `2961b529`.
- Deviations: `audit` (dependency goal); REQ-KOK-048 (TC-KOK-014) stays open, building a context is not described (F6).
- New, all low: F16 to F18.

Proposed by: Claude Sonnet 5.6, 2026-12-23.   Approved by: Mal'Dun Finsterschreck, 2026-12-23 (verdict with `audit`, REQ-KOK-048 staying open and F16 to F18 accepted; merge requested; recorded by Claude at their request)

## Second re-verification 2026-12-23 (`2961b529..2f1ba60d`)

### Automated checks
Fresh clones under the session scratchpad, existing venv `mia312` (not rebuilt from a lock file), this machine, no CI, no real model. Logs are not kept.

| Check | Result |
|---|---|
| `python -m unittest discover -s tests` (alone, 720 s, folder `mia`) | 3093 run, OK, 4 skipped, 2 expected failures |
| `tests/acceptance/` (kokoro, contract, others; 135 files) | all pass but `test_kokoro_quality` (gate: `audit`) and `test_reviewctx_routes` TC-RCX-013 (branch changes program files, expected) |
| Quality gate, folder `mia` and folder `MIA` | both: only `audit` (Flask 3.1.0, lxml 5.3.0, requests 2.32.3) |
| `tests/test_storage_postgres.py`; `tools/contract_postgres.sh` | 45 pass; 12 pass |
| JavaScript tests | 404 pass |
| `trace_check.py`, `goal_check.py` | output identical to the parent line |
| `check_sysml_model.py` | OK; no `.sysml` file changed, pilot parser not re-run |
| gitleaks over `2961b529..2f1ba60d` (7 commits) | no leaks |
| Protected material, `ruff.toml`, `pyrightconfig.json`, `tools/`, `stages.yaml`, requirements, `eval/`, `skills/`, `library/` | unchanged since `2961b529`; no eval, holdout, red-team, budget or pin check applies |
| semgrep, bill of materials, container image build, mutation testing | **not run** |

### Fixes against the parent line
| Finding | Own check | Result |
|---|---|---|
| F14 positional arguments (`2ae79d32`) | AST comparison of all signatures of the parent's modules with the package; for every public callable that now takes `*positional`, `*args` or a settings object, the order of the named positionals equals the parent's list: `Runner`, `Runner.run`, `Core`, `RunLog.start`, `EventStream`, `emit`, `Library.select`/`add_case`, `checked`, `judge`, `build`, `record_of`, `node_collect`, `run_converted`, `Toolbox`, `WorkflowLibrary`, `keep`, `date_claim`, `web_confirm`, `script_check`, `Harness.run`, `WebClient`, `build_web_tools`, sandbox `run`, `RunResult`, `SandboxResult`. One value too many and a value given twice raise `TypeError`; unknown keywords are still refused. `test_kokoro_parent_behaviour.py`: 24 pass on the branch and on the parent, fails on `2961b529` (25 failures, 15 errors) | fixed |
| F7 broken passage number | 270 combinations of answer and passages through `research.anchor_answer` on both trees: identical result or exception type (90 raise) | fixed |
| F12 export message | same text as the parent: "ships with MIA and has no code text to export." With the neutral default an agent of its own reads "ships with agent" | fixed |
| F8 root `__init__.py` (`3ad3395d`) | gate as above; folder `MIA`: `python -m MIA --version`, `python -m MIA.migrate --help`, import of all 125 root modules; full start of `python -m MIA` in the present image `localhost/mia:dev` with this tree mounted, `--network none`, a scripted model server and the voice model: `/` answers 200, the same as the parent tree (also `/graph/` 404 on both, that path is served elsewhere). A clone under another name is not startable as `MIA` on either tree | fixed, see F16 |

**Checks weakened?** No. The `interface` digest in `tests/test_workflow_library_characterization.py` changed: I compared the recorded signature shapes of parent and branch, only `keep` differs (`*positional, **made` in place of three named parameters, which the test above calls by position). The other printed differences are how constants are written (`MappingProxyType`), older than these commits. The other test changes only add cases. `WorkflowLibrary` shows a declared signature (`__signature__`) equal to the parent's, as the other converted callables already do.

### README lookup example (`fce386e7`)
Followed literally: new venv with only the `pip install` line of the chapter (it got jsonschema 4.26.0, networkx 3.7, ollama 0.6.5, PyYAML 6.0.5, referencing 0.37.0, requests 2.34.2), a copy of `mia_kokoro` alone, the five files cut from the README into an empty folder, the command line as written. The real `ollama` client talked to a scripted server on `localhost:11434` inside its own network namespace, so no model was called. Output equals the sample output; the request carried the pinned model name, `num_ctx` 8192, temperature 0, the schema, the question and the source; the run log is in `data/runs`. Without a server the script ends with `error: The model server cannot be reached right now.`, as the text says. The implementer's run against the real model was not repeated.

### Requirements and findings
| Item | State |
|---|---|
| REQ-KOK-046 | met except `audit` |
| REQ-KOK-048 | open: a person's demonstration (TC-KOK-014); the lookup example does not replace it |
| F7, F8, F12, F14 | fixed |
| F6 | open; owner 2026-12-23: context graphs come into the README with the first built context graph (`implementation-log.md`) |
| F10, F15 | closed (owner confirmed A-359 and A-360; TC-KOK-015 approved) |
| F11 | stays as history (not selected for a fix) |
| F13 | open, for REPO |

| # | New item | Severity | Destination |
|---|---|---|---|
| F16 | Without the root `__init__.py` any regular package `MIA` later on the path wins over the checkout one stands in. Reproduction: a folder `x/MIA/` with `__init__.py` and `__main__.py`, then from the folder above the checkout `PYTHONPATH=x python -m MIA --version` runs `x`. No such package or `PYTHONPATH` found in `mia312`; the log names the risk | low | accept |
| F17 | README "Set-up" asks for the packages of `requirements-core.txt`, which is not in `mia_kokoro/` (older than these commits). The lookup chapter's `pip install` is unpinned, so a user gets other versions than the audited ones | low | REPO (HR-011) |
| F18 | The comment above the `interface` digest still says `keep` takes its options "by keyword"; the next line says by position | trivial | next edit of that test |

### Open for a person
- Approve the verdict; accept `audit` (already decided, until the dependency goal) and F16 to F18.
- REQ-KOK-048 (TC-KOK-014): accept that it stays open at this gate, or do the demonstration.
- Still open from before: saving a graph through the container stack is not checked; `Status:` lines, D numbers, DEP-6, `decomposition.yaml` entries for IF-406 to 411; the goal's Phases table (not edited by the verifier).

## Re-verification of `2961b529` (kept)
Verdict then: **Verified with accepted deviations** (proposal, Claude Sonnet 5.6, 2026-12-23): F1 closed by A-370; F2 to F5 as on the parent line; F9 fixed; OC-1, OC-2, OC-4 held as far as their checks went, OC-3 except `audit`; REQ-KOK-048 not demonstrated (F6); two new low items F14 and F15.

## Owner decisions after the re-verification (questionnaire, 2026-12-23; recorded by Claude)
| Item | Decision |
|---|---|
| `audit` | accepted as open until the dependency goal |
| REQ-KOK-048 / F6 | wanted: a very simple lookup example with its command line in the README (added after this report; building a context is still not described) |
| A-359, A-360 (F10) | owner confirms they installed them |
| TC-KOK-015 (F15) | new scenario approved (`review-log.md`) |
| F7, F8, F12, F14 | fix (done after this report, **not yet verified**) |
| F11 | not selected for a fix: stays as history |
| Error class names | stay as they are |
| `ruff.toml`, `tools/quality_gate.sh`, `stages.yaml` | accepted |

The verdict above covers `2961b529`. The later commits `3ad3395d`, `fce386e7`, `2ae79d32` need a verification of their own before the gate.

## Re-verification 2026-12-23

### Automated checks
Fresh clone in a lowercase folder, venv `mia312` (existing, not rebuilt from a lock file), this machine, no CI, no model. Logs are in the session scratchpad and are not kept.

| Check | Result |
|---|---|
| `python -m unittest discover -s tests` (alone, 701 s) | 3072 run, OK, 4 skipped, 2 expected failures |
| `tests/acceptance/kokoro/*.py` | all pass but `test_kokoro_quality` (only `audit`) |
| `tests/acceptance/contract/*.py` | all pass |
| `tests/acceptance/test_*.py` | all pass but `test_reviewctx_routes` TC-RCX-013 (branch changes program files, expected) |
| `tests/test_storage_postgres.py`; `tools/contract_postgres.sh` | 45 pass; 12 pass |
| JavaScript tests | 404 pass |
| Quality gate, lowercase folder | only `audit` (Flask 3.1.0, lxml 5.3.0, requests 2.32.3) |
| `tools/check_sysml.sh specs/mia/architecture.sysml`; `check_sysml_model.py` | both clean |
| `trace_check.py`, `goal_check.py` | output identical to the parent line |
| Protected material vs. parent | the same 17 files as on 2026-12-22; the fix commits change none, nor `ruff.toml`, `pyrightconfig.json`, `tools/quality_gate.sh`; A-370 commit `8de961ed` equals its drafts (it also touches one line of this report) |
| gitleaks over `579b63d9..2961b529` | 2 hits, false positives (`REQ-API-103` lines in an A-370 draft) |
| Licence headers; dependencies | 105 of 105 `.py` files; no requirements file changed by the fixes |
| `eval/`, `skills/`, `library/` | unchanged, so no eval, holdout, red-team, budget or pin check applies |
| semgrep, bill of materials, deployable container build, mutation testing | **not run** |

Not repeated on 2026-12-23: the clone in a folder named `MIA` (F8), the differential review of the old modules against the package beyond the points below.

### Fix commits (each compared with goal/v4.kokoro)
`tests/test_kokoro_parent_behaviour.py`, run by the verifier: 16 failures on the tree before the fixes (`9518d8c3`), OK on the branch and OK on the parent line, so it states the parent's behaviour.

| Finding | Own comparison with the parent | Result |
|---|---|---|
| F2 (`c79b8677`) unknown keywords | every signature compared by AST; no parameter name of the parent is missing from the new signatures or option types (`is_owner` of `create_graph_v2_blueprint` became `access`, T-17); required keywords are still required; an unknown keyword on 22 public callables raises `TypeError` on both trees (25 probes, identical output); the private `Runner._emit` still accepts any keyword, as the log says | fixed |
| F3 (`4ffa7f26`) forwarded `chat_with_usage` | plain, direct, `__getattr__`, instance attribute, usage `None`, attribute `None`: identical status and token count | fixed |
| F4 (`56a6a751`) damaged record | ten file contents (object, string, number, null, bool, list, empty, not JSON): same exception type and same file content | fixed |
| F5 (`49ae8cb5`) recursion depth | deepest working recursion 996 on both, bubblewrap and podman (the log had not measured podman) | fixed |
| F9 (`6d2198e6`) CON-1 line | `check_sysml_model.py` OK | fixed |

No check was weakened. The one changed existing test, `tests/test_runner_interfaces.py` (REQ-RUN-012), adds `keywords` to the runner's allowed imports; the module imports only `collections.abc`.

### A-370 and REQ-KOK-046
Search of `mia_kokoro` for code run from a text: `exec` in `sandbox_runner.py` (A-368) and `compile` with `types.FunctionType` in `toolbox.py` (A-370), nothing else that takes input. `sandbox_constants.RUNNER_MAIN` is a fixed text of two lines that `sandbox.py` writes as `__main__.py` of the runner's zip; I count it as part of the sandbox runner. The owner approved the new text on 2026-12-23 (`G-V4.KOKORO/review-log.md`); the logged fingerprint `3a4720c7a5c1` matches the current text.

| Requirement | Result (other rows of the matrix below are unchanged) |
|---|---|
| REQ-KOK-040, 041, 044 | met (F4 fixed) |
| REQ-KOK-046 | met except `audit` (deviation to accept); F1 closed by A-370 |
| REQ-KOK-048 | open, a person's demonstration |

### State of the earlier findings
| Finding | State |
|---|---|
| F1 | closed by A-370 |
| F2, F3, F4, F5, F9 | fixed (table above) |
| F6 | open, accepted by the owner as a known limit until REPO |
| F7, F11, F12 | open, low; proposal: accept |
| F8 | open, low: N999 will show `lint` in the main checkout (folder `MIA`) after the merge (not re-run) |
| F10 | open: the owner confirms A-359 and A-360 (no draft or note to compare with) |
| F13 | open, for REPO |

### New items
| # | Item | Severity | Destination |
|---|---|---|---|
| F14 | Options that are now typed `**options` can no longer be given by position: `Core(dir, library, runs, model)`, a fifth argument of `Runner`, `Toolbox(library, is_owner, events, False)`, `Library.select(type, tags)`, `EventStream(id, sink, on_event, clock)`, `RunLog.start(task, skill, version, pipeline)`, `date_claim` with four. All work on the parent and raise `TypeError` on the branch (probe). It fails loudly, the implementation log lists the change, and I found no caller in the repository that does it | low | accept |
| F15 | A-370 changed the scenario of TC-KOK-015; `req_review.py status` lists it as "Changed since review". The owner's approval of 2026-12-23 names REQ-KOK-046 only | low | owner reviews TC-KOK-015 |

### Open for a person
- Accept `audit` as open until the dependency goal.
- Accept that REQ-KOK-048 (TC-KOK-014) stays open until REPO, or do the demonstration.
- F10: confirm A-359 and A-360. F15: review TC-KOK-015. F7, F8, F11, F12, F14 and the listed changes of the implementation log: accept.
- Read the `ruff.toml`, `tools/quality_gate.sh` and `stages.yaml` changes.
- Saving a graph through the container stack is not checked.
- `Status:` lines, D numbers, DEP-6, `decomposition.yaml` entries for IF-406 to 411.

## Verification of 2026-12-22 (kept; its verdict is superseded)
Verdict then: **Not verified** (proposal, Claude Sonnet 5.6, 2026-12-22): OC-1, OC-2 and OC-4 held as far as their checks went; OC-3 was not met as written (F1); four behaviour differences were not listed in the log (F2 to F5).

### Automated checks
No CI: all runs were made by the verifier on this machine, in a fresh clone (folders `MIA` and `lower/mia`), venv `mia312` (existing venv, not rebuilt from a lock file), no model. Logs were in the session scratchpad and are not kept.

| Check | Result |
|---|---|
| `python -m unittest discover -s tests` (11 min, alone) | 3058 run, 1 failure, 7 skipped, 2 expected failures. The failure is from the clone's folder name (`test_make_voice_lines` wants a folder not named `MIA`); in the worktree the module passes |
| `tests/acceptance/kokoro/*.py` | all pass but `test_kokoro_quality` (gate) |
| `tests/acceptance/contract/*.py` | all pass |
| `tests/acceptance/test_*.py` | all pass but `test_reviewctx_routes` TC-RCX-013 (branch changes program files, expected) and, in the clone only, `test_rules_rule_set` (no local `goal/v4`; 9 of 9 in the worktree) |
| `tests/test_storage_postgres.py`; `tools/contract_postgres.sh` | 45 pass; 12 pass |
| JavaScript tests | pass |
| Quality gate, lowercase folder | only `audit` (Flask 3.1.0, lxml 5.3.0, requests 2.32.3) |
| Quality gate, folder `MIA` | `audit` and `lint` N999 (F8) |
| `tools/check_sysml.sh specs/mia/architecture.sysml` | clean |
| `tools/check_sysml_model.py` | CON-1: parent line is OK, this branch is not (F9) |
| `trace_check.py`, `goal_check.py` | output identical to the parent line (old errors, none new) |
| Protected material vs. parent | 17 files; A-362 to A-368 commits equal their drafts byte for byte; A-359 and A-360 have no draft or note (F10) |
| `eval/`, `skills/`, `library/` | unchanged |
| `refactor_check.py --base goal/v4.kokoro` | R1: refactor commits `46b18450`, `558ad63f`, `738d3818` also change unit test files; R3: no `Kind:` line (F11) |
| `agent_config_diff.py` | `ruff.toml`, `stages.yaml` changed (amendments); for a person to read |
| Secrets: gitleaks over `69c8abc5..HEAD` (52 commits) | 6 hits, all false positives (`REQ-API-103` requirement lines in amendment drafts); package scan clean |
| Dependencies | `requirements-core.txt` unchanged; `requirements-dev.txt` adds `types-networkx` with hash (noted there as owner approved 2026-12-20, no D number) |
| Licence | 105 of 105 `.py` files of `mia_kokoro` carry the MPL-2.0 header; `LICENSE` present (D-1023) |
| semgrep | **not run** (not installed) |
| License bill of materials, deployable container build, mutation testing | **not run** |

### Verification matrix
| Requirement | Method | Evidence | Result |
|---|---|---|---|
| REQ-KOK-026 to 028, 030 | test | IF-410 suite (real side), `test_graph_web_access.py` | met |
| REQ-KOK-029 | test | TC-KOK-003, `test_graph_web_access.py` | met |
| REQ-KOK-034, 036 | test | TC-KOK-007, TC-KOK-006 | met |
| REQ-KOK-037, 038 | test | TC-KOK-008 | met (one message now says "ships with the core", F12) |
| REQ-KOK-039 | test | TC-KOK-009 | met |
| REQ-KOK-040, 041, 044 | test | TC-KOK-010, 011, 017 | met on the reference corpus; see F4 for a damaged record |
| REQ-KOK-042, 045 | test, differential review | TC-KOK-012; no security regression found | met |
| REQ-KOK-043, 049 | test | TC-KOK-013 | met |
| REQ-KOK-046 | static analysis | TC-KOK-015 | **not met**: `audit` open (accepted earlier for the dependency goal); F1 |
| REQ-KOK-047 | test | TC-KOK-015 configuration equals A-328 / A-368 | met |
| REQ-KOK-048 | demonstration | TC-KOK-014, a person's | **open**; dry run by an agent did 5 of 6 steps (F6) |

Test requirements (M41): no model, fake fidelity through the contract suites (fake and real sides run), TR-KOKORO references of the cut used as installed. I did not rebuild the table per TR.

### Specification vs. code (M42)
| Direction | Item | Finding | Destination |
|---|---|---|---|
| specified, not done | NFR-034 / REQ-KOK-046 | F1 | owner, then Implement or amendment |
| done, not specified | unknown keywords accepted, usage detection, record overwrite | F2 to F4 | Implement |
| specification contradiction | REQ-KOK-027 / IF-410 `not_logged_in` vs IF-104 `unauthenticated` | built as `not_logged_in`, translated for MIA | owner |

Differential review (old root modules against `mia_kokoro`): toolbox, sandbox, web tools, storage, web routes, runner, library, graph modules, research and check functions, shipped skills on fake models. Not compared: `web_app.py` started, PostgreSQL side by side, stored-graph runs through `Core`, successful save/restore/move through the web routes; `core`, `converted_run`, `harness*`, `graph_service`, `graph_edit` by reading only. I did not review the 52 commits one by one.

### Review findings
| # | Finding | Severity | Destination |
|---|---|---|---|
| F1 | `mia_kokoro/toolbox.py:516` runs trusted transform code with `types.FunctionType(compile(...), ns)()`. Probe: the same code with `exec` gives ruff S102 and bandit B102, this form gives neither. The log (T-11 leftovers) says so; no owner decision is recorded and the handover does not mention it. In effect an exception without an amendment (OC-3, REQ-KOK-046, P9). The `OpenTable` registries passing the constants check are the milder case of the same kind | high | owner: A-368-style listed exception (needs an amendment block), or another design |
| F2 | Unknown or misspelled keywords are silently dropped where signatures became `**options`: `Runner`, `Runner.run`/`Core.run`, `RunLog.start`, `Library.add_case`, `EventStream`, `emit`, `context_builder.build`, `checked`, `node_collect`. The parent raises `TypeError`. A misspelled `should_stop` or `on_event` is lost. No current caller does it | medium | Implement (`keywords.check_keywords`), test first |
| F3 | `mia_kokoro/pipeline.py:1083` uses `isinstance(model, UsageChatModel)` instead of `hasattr`: a model that offers `chat_with_usage` through `__getattr__` is not seen, and its token budget is then estimated. Reproduced: budget 100, 10000 tokens: parent `budget`, branch `done`. MIA unaffected | medium | Implement, test first |
| F4 | `mia_kokoro/storage_files.py:161`: a record file holding a JSON object or string is overwritten instead of refused (`[*old, entry]` unpacks keys). Reproduced: parent `TypeError`, file kept; branch writes `["k", {...}]`, old content gone. Only with a damaged or hand-edited file | medium | Implement, test first |
| F5 | Sandboxed scripts have about 6 fewer recursion frames (runner now started through `runpy` from a zip): `f(995)` works on the parent, `RecursionError` on the branch (reviewer's reproduction, not repeated by me) | low | Implement or accept |
| F6 | From `mia_kokoro/README.md` alone, a context cannot be built: line 397 says `context_build` and `context.build` are not part of the package. TC-KOK-014 asks for exactly that from the description. Also unclear: graph format, `graph_items`/`model` of `build_context`, wire names as keyword arguments, `status` and `inputs.schema` of a pipeline | medium | owner / Implement; before REPO at the latest |
| F7 | `research.anchor_answer` with a non-dict answer and an unhashable passage number answers `unknown` where the parent raised (reviewer's reproduction). Cannot come from `collect_passages` | low | accept |
| F8 | N999 does not vanish in a folder named `MIA` (the main checkout): the gate and TC-KOK-015 will show `lint` there after the merge. A lowercase folder is clean | low | owner (delete the root `__init__.py`, decided for later) |
| F9 | CON-1 check fails since `527b15ae` (D-1023): the high-level spec sentence changed, the `doc` in `architecture.sysml` did not. The handover calls it older than the goal | low | Implement (one doc line) |
| F10 | A-359 and A-360 have no draft or note under `specs/mia/amendments/`; the commits carry the agent's co-author line. Approval rests on the log only, and cannot be compared with a patch. For A-362 to A-369 the drafts match; approval also rests on the log | medium | owner confirms at the gate |
| F11 | Three `refactor:` commits change unit tests (stand-in paths, new characterization tests), no `Kind:` line | low | note |
| F12 | `toolbox` `not_exportable` text changed from "ships with MIA" to "ships with the core", not listed as a change | low | accept |
| F13 | `storage_postgres_constants.SCHEMA_DIR` reads MIA's `deploy/db`: the package alone cannot set up a database | low here, blocks REPO | owner, REPO |

Known and listed in the implementation log, to be accepted with the goal: `...Error` class names (`type(e).__name__` differs), stored graph with only `model.name` runs on the default model until saved, `transform_replaced` run-log line (REQ-WFM-093 is `Draft`), neutral messages, `Runner` without model raises `NodeError`, number gate detail not cut (old defect). v1 graph routes let every logged-in account write and the core's v1 routes have no Origin check (as before, no requirement).

### Quality evidence per characteristic (M32)
Not rebuilt per characteristic; this goal is structure only. Functional suitability: reference and contract suites. Security: differential review, gate `sast`/`secrets`, gitleaks. Maintainability: gate (F1). Flexibility: TC-KOK-006 to 009. Performance: not measured.

### Agent verification
No model step, prompt, skill, pipeline file or suite changed (`eval/`, `skills/`, `library/` unchanged), so no eval run, holdout, red-team, budget or pin check applies. Replay: TC-KOK-011 (reference corpus of the cut) passes.

### Owner decisions on the findings (questionnaire, 2026-12-22)
| Finding | Decision | Applied by |
|---|---|---|
| F1 `FunctionType` | **Accept as is**, recorded openly as an exception to the gate: trusted transform code runs in the MIA process through `types.FunctionType` (SC-09), which ruff S102 and bandit B102 do not see | amendment below; no code change |
| OC-3 wording | **Amend OC-3**: no exception other than those listed by amendment | amendment below |
| F2 to F5 | **Fix all four** before the FOLDER gate (includes the sandbox recursion depth) | Implement, `handover-2026-12-22-verify-fixes.md`; then re-verification |
| F6 README gap | **In REPO**; known limit until then: TC-KOK-014 can pass only with MIA's repository at hand | REPO plan |

**Amendment A-370 (drafted 2026-12-22, installed by the owner 2026-12-23; block A-370..379 from the owner; `specs/mia/amendments/A-370-note.md`, `tools/apply_amendment_a370.sh`).** It has to cover both decisions, or F1 stays in conflict with the text: OC-3 in `G-V4.KOKORO/goal.md` and `G-V4.KOKORO.FOLDER/goal.md`, and REQ-KOK-046 (today "no exception other than the per-file exceptions of amendment A-368") with its mirror in `architecture.sysml`; each names the in-process execution of trusted transforms as a listed exception.

### Accepted deviations
| Deviation | Reason | Accepted by |
|---|---|---|
| `audit` open | dependency goal (owner 2026-12-19) | earlier decision, to be confirmed |
| F1, hidden-form `exec` in `toolbox.py` | SC-09 | owner, 2026-12-22 (questionnaire); text change pending |
| F6, context build not buildable from the README | solved in REPO | owner, 2026-12-22 (questionnaire) |

### Still to be done by a person
- TC-KOK-014: build an agent from the README alone.
- Done, owner 2026-12-22: MIA from this branch (`579b63d9`, second instance through `deploy/deploy-current.sh`, container image built, the script's version and SMOKE-RULES-001 checks included) answered a chat. Through the containers `/graph/` opens with an empty list: the release data holds no graph records (neither files nor database). The graphs the owner saw before were the test graphs of a throwaway server (`tests/helpers/graph_view_server.py` on this branch, before the Verify handover, account `anna`); the owner then reported that graphs seem to work. **Saving a graph through the container stack is not checked.**
- Read `ruff.toml`, `tools/quality_gate.sh`, `stages.yaml` changes.
- `Status:` lines, D numbers, DEP-6, `decomposition.yaml` entries for IF-406 to 411 (open, as in the handover).
