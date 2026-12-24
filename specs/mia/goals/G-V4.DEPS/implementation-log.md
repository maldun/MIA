# Implementation log: G-V4.DEPS (dependencies without known flaws)

Goal: G-V4.DEPS   Line of work: goal/v4.deps   Supervision: supervised

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-00 Before side | done | this commit | none to turn green; the before side is recorded below | TC-DEPS-012, old side. Reported, not verified. |
| T-01 Python versions | done | this commit | TC-DEPS-001; unit suite 3089 run, 1 error (below); Python acceptance scripts, JavaScript and `contract_postgres.sh` as before or better | `mia312` upgraded in place: `pip freeze` differs from the before side in the five packages only, `pip check` clean. Reported, not verified. |
| T-02 Web libraries | done | this commit | TC-DEPS-002; `tests/js` 404/404; JavaScript acceptance 91 pass, 1 skipped; all `tests/test_chat*.py` and the run line, speak again, task files, page request, event, account and character modules | DOMPurify 3.5.1, socket.io-client 4.8.4. `test_deps_files.py` keeps 6 red, all T-03. Full unit suite not re-run (only vendored files changed). Reported, not verified. |
| T-03 Lock, image, pip | done | `49d9a3c5` | TC-DEPS-003 to 006 (`test_deps_files.py` 10/10, `test_deps_image.py` 2/2 on `localhost/mia:deps` of that commit); `test_delivery_on_stack.py` 5/5, `test_deploy_current.py` 3/3, `test_requirements.py`, `test_python_version.py` (1 skipped), `test_check_free.py`; `test_view_backend.py` 9/9 with A-383 | 61 packages in the lock. Full unit suite not re-run (no program file changed, the venv's packages unchanged). Reported, not verified. |
| T-04 Flaw check | done | this commit | TC-DEPS-007 to 010 (10/10 with A-384); `tests/test_flaw_check.py` 9/9 | `tools/flaw_check.py`, `tests/test_flaw_check.py`, `README.md`. Reported, not verified. |

## Before side (TC-DEPS-012, TR-DEPS-005)
2026-12-24, owner's host, code of `plan-baseline-deps` (HEAD differed only in this goal's documents). Venv `mia312` with the old packages (`pip freeze` equals `tests/acceptance/deps/data/venv_2026-12-24.txt`, plus pip 26.2.2). Release-image tests: `localhost/mia:deps-base` (built from the tag, pip layer from the cache, no network: Flask 3.1.0, Flask-SocketIO 5.5.1, requests 2.32.3, lxml 5.3.0, Markdown 3.7), tagged `localhost/mia:latest` for the run; the former `latest` (`9206eeb93719`) is back.

Every test by name: `compare/before/results.tsv`; result line per script: `compare/before/scripts.txt`.

| Set | pass | red | skipped | expected failure |
|---|---|---|---|---|
| Unit suite (`unittest discover -s tests`, browser, podman and PostgreSQL modules included) | 3087 | 0 | 4 | 2 |
| Python acceptance scripts | 1134 | 31 | 37 | 1 |
| JavaScript, `tests/js` | 404 | 0 | 0 | 0 |
| JavaScript, `tests/acceptance` | 133 | 0 | 33 | 0 |
| `tools/contract_postgres.sh` | exit 0 (12 tests, not in `results.tsv`) | | | |

Red (31):
- 29 of `tests/acceptance/deps/` (`test_deps_files.py` 9, `test_deps_flaw_check.py` 20): new checks, red until T-01 to T-04.
- `tests/acceptance/kokoro/test_kokoro_quality.py` `test_the_gate_is_clean_over_the_package`: the gate's `audit` names PYSEC-2026-1377, -2151 (Flask), -87 (lxml), -1872, -2275 (requests). Known.
- `tests/acceptance/test_reviewctx_routes.py` `NoProgramFile.test_the_branch_changes_no_program_file` (TC-RCX-013, branch diff). Known.

Skipped: the reasons are not recorded; names in `results.tsv`. 33 JavaScript real-side cases (IF-104 and IF-111 run in Python or Godot, one needs REPLAY), 37 Python acceptance cases (mostly the real side of contract suites; the 2 image checks of TC-DEPS-006 without `MIA_DEPS_IMAGE`), 4 unit tests (`test_seed_workflows` 3, `test_python_version` 1).

## How to run the after side
Build the branch image (`podman build --pull=never -f deploy/Containerfile -t localhost/mia:deps-after .`), then from a clean checkout:
`bash specs/mia/goals/G-V4.DEPS/compare/side.sh <absolute scratch dir> localhost/mia:deps-after`. `compare/record.py` writes `unit.tsv` and `acceptance.tsv`; T-00 merged them with the TAP lines into one `results.tsv` sorted by name.

## Findings
| Finding | Task | Covered by test |
|---|---|---|
| Release-image tests hard-code `localhost/mia:latest` (only `test_container_alone.py` reads `MIA_IMAGE`): without retagging they test whatever old image carries the tag, here one of four weeks ago. An after run that does not set `latest` to the branch image would not test the new packages. | T-00 | none (protected and existing tests unchanged); `compare/side.sh` retags and restores |

## T-01 compared with the before side
Same method (`compare/side.sh`, image `localhost/mia:deps-base`: the containers still hold the old packages). `test_kokoro_quality` `test_the_gate_is_clean_over_the_package` (with A-381) and TC-DEPS-001 went from red to green. One difference in the other direction:

- `test_delivery_on_stack`: `setUpClass` error, its 4 tests did not run. It builds an image without network and the pip layer cache has no layer with the new pins (`No matching distribution found for Flask==3.1.3`). Expected until T-03 builds once with network; T-03's "Green when" names this test.

## T-02 (2026-12-24)
- Files taken from the npm packages by the recipe of `VENDOR.md`; the recipe first reproduced both old files byte for byte.
- DOMPurify 3.5.1 ships its licences as `LICENSE` and `LICENSE-MPL`: `licenses/dompurify.LICENSE` is now both, one after the other. The socket.io-client licence text changed in its copyright line only.
- Built-in parts of `socket.io.esm.min.js`, named in `VENDOR.md`: socket.io-parser 4.2.7, engine.io-client 6.6.7, engine.io-parser 5.2.3, @socket.io/component-emitter 3.1.1. The package's own `package.json` would have allowed parser 4.2.4: its range says nothing about what is in the file.
- Browser tests of the chat page mount the checkout over `localhost/mia:latest`, so they ran the new files against that image's server (old Python packages). The new server with the new client is covered by the socket tests of the venv and by the owner's look.
- Branch image `localhost/mia:deps-t02` (commit `fcd0ff0a`, label `dev+fcd0ff0a`, built with network, `latest` unchanged): holds the five new packages; `test_chat_views_browser.py` pointed at it passes 12 of 12 (new server and new client in one browser).
- Throwaway check in the browser image (not kept): DOMPurify reports 3.5.1; `renderMarkdown` and `renderReport` drop script, iframe, image, `javascript:` address, style and data attribute, and keep bold text and web links.

## T-03 (2026-12-24)
- `requirements.lock`: pip-compile 7.7.0, first run held to `venv_2026-12-24.txt` with the five new versions, second run without that file (same versions and hashes). The command is in `deploy/RUNBOOK.md`, "The lock".
- `deploy/Containerfile`: pip 26.2.2 is downloaded, checked against the SHA-256 that `requirements-dev.txt` records and installed; the base image's wheel of pip 25.0.1 in `ensurepip` is removed, so `python -m venv` inside the image no longer gets a pip. Nothing in MIA makes a venv in the image.
- The image built once with network; the layers are now in the cache, so `test_delivery_on_stack.py` builds without network again (the T-01 difference is gone).

| Finding | Task | Covered by test |
|---|---|---|
| TC-OPR-011 (protected) asks for `pip install -r requirements-db.txt` in the image, TC-DEPS-005 allows only the lock; not seen in Plan | T-03 | A-383 (proposed) |

## VAL-DEPS-001 (2026-12-24, done by the owner)
On the branch image `dev+a46620a3` (T-03), second stack `mia-deps` on a copy of the data folder. It also covers the feedback slice after T-02. T-04 changes no file of the running MIA; Verify decides whether that suffices or the look is repeated on the final image.

| Check | Result (owner) |
|---|---|
| One lookup | as before |
| One formatted answer in the chat | as before |
| One spoken answer heard | as before |
| One scholarly search (`tools/scholar_check.py`, in the container) | as before; see below |

Seen in the scholarly search: PubMed "Network is unreachable" once, the other sources answered. Sent again to PubMed alone, the new image and the old `localhost/mia:latest` both answered 3 of 3 (new: one live, two from its cache). The container network has no IPv6 route and the message names the last address tried. Taken as passing, not as a difference of the new image.

Checked again after Verify (2026-12-24, run by the main session, reported to the verifier): fresh containers, `tools/scholar_check.py "retrieval augmented generation" --retraction --backends pubmed` on the network `mia-deps_default`, alternating: `localhost/mia:deps` (`dev+49d9a3c5`) 5 of 5 answered with 5 works and no error, the old image `9206eeb93719` 5 of 5 the same; the full search on the new image 18 works, PubMed among them. Not reproduced.

**Owner's decision (2026-12-24, REQ-DEPS-026), in his words: "yes, accept the PubMed error as passing".**

## T-04 (2026-12-24)
- `tools/flaw_check.py`: one `/v1/query` per part, all pages; records sharing an id or alias are one flaw; withdrawn records are none; the fix named is the lowest one above the part's version (several records: the highest of theirs). After three failures in a row the rest is not asked and counts as not checked.
- One live run against `api.osv.dev` (feedback only, not TC-DEPS-011): 70 parts, 0 with a flaw, 0 not checked, exit 0, 26 s.
- A vendored file without any row of built-in parts (not even `none`) stops the check like a missing list (REQ-DEPS-020).
- ruff with the core's strict rules (the gate runs it on `mia_kokoro` only): docstring case and punctuation in the style of `tools/`, one `zip` without `strict`, and S310/B310 on `urlopen`, whose address is checked to be http or https. No suppression added.

| Finding | Task | Covered by test |
|---|---|---|
| TC-DEPS-008 looks up `("npm", "socket.io-parser")` in an index of normalised names: no tool can pass it | T-04 | A-384 (proposed) |

## After the first Verify run (2026-12-24)
`verification-report.md`, proposed Not verified (F-1). The owner's answers: F-1 accept (the owner adds the data files); F-2 name the parts; F-3, F-6, F-8 to be discussed; F-5 and F-10 left open.

| Finding | Task | Covered by test |
|---|---|---|
| F-2: Godot's engine and native libraries inside Python packages are delivered, neither checked nor named | T-04 | `tests/test_flaw_check.py` (NeverChecked) |
| F-3: no check for "a flaw and an unanswered part give 1" | T-04 | `tests/test_flaw_check.py` (Status); fails with the two conditions swapped |
| F-8: the gate script used an existing `.venv-gate` as it was | T-03 | `tests/test_run_merge_gate.py` |

REQ-DEPS-015 still names three kinds; the tool names two more. Not amended.

Then the owner (2026-12-24, "yes, do all three"): F-3 add the test; F-8 install from the lock at every run; F-6 **waiver** (HR-007 "reported so" is not done; the one case, component-emitter, is stated in `VENDOR.md`).

## Decisions
- The old side used a freshly built base image, not the old `latest`, so that before and after differ in the packages and not also in four weeks of code.

## Open questions for Phase 4
- TC-DEPS-012 needs the after side run with `compare/side.sh` on the final image (build it from the commit under test; `test_deps_image.py` needs its label).
- The full unit suite was last run at T-01; T-02 to T-04 ran the affected modules only.
- VAL-DEPS-001 was done on the image of T-03: whether it stands for the final image is Verify's call (the running MIA's files have not changed since, but for the version label).
- A-384's log entry is not signed yet.

## Amendment A-381 (proposed 2026-12-24): new pins of the core and the gate tools (REQ-DEPS-001, REQ-KOK-047)

Sign with: M-x requirement-sign
- Found in: T-01 (before its start)
- Problem: `requirements-core.txt` and `requirements-dev.txt` hold the old versions; TC-KOK-015 compares the core's file with A-328, and it is protected.
- Decision: Flask 3.1.3, lxml 6.1.1, requests 2.34.2; TC-KOK-015 reads the core's file from `amendments/A-381/`.
- Kind: amendment
- Change of the fixed set (M52): none
- Status: proposed
- Patch: `specs/mia/amendments/A-381/` (install: `bash specs/mia/amendments/A-381/apply.sh`)
- Decided by: Mal'Dun Finsterschreck
- Date: 2026-12-24

## Amendment A-383 (proposed 2026-12-24): TC-OPR-011 reads the lock (REQ-OPR-011, REQ-DEPS-009)

Sign with: M-x requirement-sign
- Found in: T-03
- Problem: TC-OPR-011 asks for an install of `requirements-db.txt` in the image; REQ-DEPS-009 and TC-DEPS-005 allow only the lock.
- Decision: TC-OPR-011 asks for the install of `requirements.lock` and for every package of `requirements-db.txt` in the lock; REQ-OPR-011 unchanged.
- Kind: amendment
- Change of the fixed set (M52): none
- Status: proposed
- Patch: `specs/mia/amendments/A-383/` (install: `bash specs/mia/amendments/A-383/apply.sh`)
- Decided by: Mal'Dun Finsterschreck
- Date: 2026-12-24

## Amendment A-384 (proposed 2026-12-24): TC-DEPS-008 looks up the normalised name (REQ-DEPS-017)

Sign with: M-x requirement-sign
- Found in: T-04
- Problem: one key of a protected test can match no report: names are normalised in the index and not in the lookup.
- Decision: the key is written normalised; what is checked stays.
- Kind: amendment
- Change of the fixed set (M52): none
- Status: proposed
- Patch: `specs/mia/amendments/A-384/` (install: `bash specs/mia/amendments/A-384/apply.sh`)
- Decided by: Mal'Dun Finsterschreck
- Date: 2026-12-24
