# A-331: the red tests of G-V4.REVIEWCTX (G-V4.REVIEWCTX, 2026-12-13)

Status: **Proposed** (Plan step 4, written by the agent; staged under `specs/mia/amendments/A-331/`, nothing installed). The owner approves it and installs it with `tools/apply_amendment_a331.sh --do`. The agent may not write `tests/acceptance/`, `tests/helpers/` or `tests/smoke/` (deny rules), so the files are staged for the owner, as the earlier subgoals' tests were. Needs A-330 (the test requirements TR-RCX-001 to 010 that these files carry out) installed first.

- From: Plan step 4 of G-V4.REVIEWCTX; test spec `specs/mia/goals/G-V4.REVIEWCTX/test-spec.md` (scenarios TC-RCX-002 to 014, SMOKE-REVIEWCTX-001 and 002).
- Requirement: none changes; four new files. Nothing existing is edited.

## What
| File (installed path) | Holds | Test requirement |
|---|---|---|
| `tests/helpers/reviewctx_fixtures.py` | the fake graph store, the five graphs and the registry of the shared fixture, the scripted models, and the readers of skill files, library files, run records and prompts | TR-RCX-001 to 004 |
| `tests/acceptance/test_reviewctx_routes.py` | TC-RCX-003 to 014 (22 tests) | TR-RCX-003, 004, 007 |
| `tests/acceptance/test_reviewctx_editor.py` | TC-RCX-002 (5 tests): the review's own graph (save, restore, refusal, newest version in a run) on a real graph model over a throw-away files store | TR-RCX-004 |
| `tests/smoke/smoke_reviewctx.py` | SMOKE-REVIEWCTX-001 (the seven graphs in a store, read only) and, with `--host`, SMOKE-REVIEWCTX-002 (one real review step, new and previous pipeline) | TR-RCX-005, 006 |

Written directly, not part of this amendment (`tools/` is not protected): `tools/check_reviewctx_nocode.sh` (TC-RCX-013, REQ-RCX-029) and `tools/apply_amendment_a331.sh`.

## The state of the checks (run from the staged copy on the branch)
- **19 of 27 tests are red, each on an assertion** (no read in the record, no heading in the prompt, skill version not raised, pipeline file missing the reads); none on an import or set-up error.
- **8 are green on purpose:** the three editor checks of today's function (save, restore, refusal, the read of the newest version), the unchanged research pipelines (TC-RCX-009), the unchanged skill review_summary (TC-RCX-010), the previous research pipeline (TC-RCX-012), and the two checks of the no-code script (TC-RCX-013, a guard that stays green only while the branch keeps to data).
- **They can be met.** On a scratch clone (`git clone --shared`, outside the repository) the five consumers were built as library data and skill files only (new node, pipeline and skill versions: three read steps in front of the model step, the registry route, `on_error: default` with an empty paragraph, steps raised by three): all 27 tests turned green. The scratch is not kept; it is the proof that the contract of the tests is reachable with no program code (spike S-5, to be written into `research.md`).
- **One expected value by hand:** `ALGFACT-1 every finite integral domain is a field; a group has one operation, a ring has two` has 92 characters, so 23 tokens (92 / 4); the check with a header budget of 23 expects exactly one item, because the next item (`ALGINSTR-1 ...`, 70 characters, 18 tokens) does not fit (23 + 18 > 23).
- `test_doc_check.py` reports 0 errors and 0 warnings on the four files.
- SMOKE-REVIEWCTX-001: on an empty throw-away store it prints seven findings and exits 1; on a throw-away store holding the fixture graphs it prints `green: nothing found` and exits 0; with `--budget 500` it names the five knowledge graphs.

## What the tests fix that the specification leaves open (the contract of the first tasks)
1. A read node is `code.read_context@1` with `wire.descriptor = {"graph": ..., "budget": n}` (a positive whole number); the field graph's descriptor names it by reference (`$registry.items.0.graph`).
2. The prompt has the two headings on lines of their own, each once, before the research question; the text under a heading is the numbered lines `[n] ...` of the read stage (an empty paragraph is no line).
3. The run record shows a read in the done event of its step (graph and version in the first 200 characters of the output, form `"graph": "...", "version": n, "items": n, "tokens": n`); this is D-983's FR-126 in done-event form.
4. The previous pipelines are named in the tests (`PREVIOUS`): review.abstract@1, review.full@2, review.section@1, review.keywords@2, research.escalate@1; the files "before" are read from commit `81f49212` of goal/v4.
5. The graphs of the fixture are the shared fixture of the test spec; the keywords of the registry in the tests are the test spec's, not the owner's (VAL-018 settles those).

## Install (the owner, on `goal/v4.reviewctx`)
```
bash tools/apply_amendment_a331.sh             # look (the files are new, so "MISSING: --do creates it")
bash tools/apply_amendment_a331.sh --report    # the same, readable
bash tools/apply_amendment_a331.sh --do        # install
git add tests/helpers/reviewctx_fixtures.py tests/acceptance/test_reviewctx_routes.py tests/acceptance/test_reviewctx_editor.py tests/smoke/smoke_reviewctx.py specs/mia/amendments/A-331-note.md specs/mia/amendments/A-331 tools/apply_amendment_a331.sh
git commit -m "test: G-V4.REVIEWCTX acceptance, helper and smoke tests (red), A-331"
/home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_reviewctx_routes.py   # 22 tests, 17 red
/home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_reviewctx_editor.py   # 5 tests, 2 red
```
After the install the agent runs the same checks from `tests/` and tags `plan-baseline` only on the owner's word.

## Approval
- [ ] A-331 approved by the owner
