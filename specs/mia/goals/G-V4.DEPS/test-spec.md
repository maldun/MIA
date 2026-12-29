# Test specification: G-V4.DEPS

**Requirements:** `requirements.md` (REQ-DEPS-001 to 026)   **Test requirements:** `test-requirements.md` (TR-DEPS-001 to 006)   **Status:** Draft (2026-12-24, Plan step 3, written by the agent)

No model step, prompt, tool or eval suite of the app agent is touched and the `ollama` version stays: no eval criterion, no eval run (HR-008). No trust boundary of MIA changes. The one new outward call is the maintainer's flaw check (REQ-DEPS-016, 019, 022): no `threat-model.md` of its own.

## Test cases
| ID | What | Verifies | Kind, stage | Where |
|---|---|---|---|---|
| TC-DEPS-001 | Pins of the five packages | REQ-DEPS-001 | file check, 1 | `tests/acceptance/deps/test_deps_files.py` |
| TC-DEPS-002 | Vendored web libraries and their record | REQ-DEPS-002 to 005 | file check, 1 | same |
| TC-DEPS-003 | Lock content and agreement with the pin files | REQ-DEPS-006, 008 | file check, 1 | same |
| TC-DEPS-004 | Versions of the lock and of the test venv | REQ-DEPS-007, 011 | environment check, 1 | same |
| TC-DEPS-005 | What installs from the lock | REQ-DEPS-009, 010 | file check, 1 | same |
| TC-DEPS-006 | Packages and pip of the release image | REQ-DEPS-012, 013 | podman, 3 | `tests/acceptance/deps/test_deps_image.py` |
| TC-DEPS-007 | Parts the flaw check names | REQ-DEPS-014, 015 | component, 1 | `tests/acceptance/deps/test_deps_flaw_check.py` |
| TC-DEPS-008 | Report of a flaw, what is sent, exit status | REQ-DEPS-016, 017, 018, 021 | component, 1 | same |
| TC-DEPS-009 | Service and list failures | REQ-DEPS-019, 020 | component, 1 | same |
| TC-DEPS-010 | Standard library only, only on request | REQ-DEPS-022, 023 | file check, 1 | same |
| TC-DEPS-011 | No undecided flaw on the day Verify starts | REQ-DEPS-024 | analysis, live service, 4 | Verify |
| TC-DEPS-012 | Results before and after | REQ-DEPS-025, 026 | comparison of two suite runs, 4 | Verify |

## Edge inputs
| Rule | Edges covered |
|---|---|
| Lock entries | an entry without a hash; a range instead of `==`; a package name written with `_` or capitals |
| Flaw report | no flaw; two parts flawed; a flaw with no fixed version; one flaw under two ids; the same name in two ecosystems |
| Service | no listener; HTTP 500; reply cut off; reply of the wrong shape; only the second request fails |
| Part lists | file missing; file empty; table without a row |

## Smoke tests (run in Phase 6, target environment)
The delivery check of the stack (`tests/test_delivery_on_stack.py`, after one build with network) and TC-DEPS-006 on the deployed image.

## Validation criteria
| ID | Criterion | How and by whom | Requirements |
|---|---|---|---|
| VAL-DEPS-001 | The new image behaves as before for its user | the owner, on the image of this branch: one lookup, one scholarly search, one formatted answer in the chat, one spoken answer heard | REQ-DEPS-025, 026 |

## Scenarios

### TC-DEPS-001 – The new versions are pinned
- Verifies: REQ-DEPS-001
- Given: the three pin files of the repository
- When: every line that names Flask, Flask-SocketIO, requests, lxml or Markdown is read
- Then: each carries 3.1.3, 5.6.1, 2.34.2, 6.1.1 or 3.11.4 of its package

### TC-DEPS-002 – The web libraries are the new ones and are recorded
- Verifies: REQ-DEPS-002, REQ-DEPS-003, REQ-DEPS-004, REQ-DEPS-005
- Given: `templates/static/vendor/` with `VENDOR.md`
- When: the headers and hashes of the files are compared with the record
- Then: DOMPurify is 3.5.1 and socket.io-client 4.8.4; every `.js` file has one row whose file hash matches, with a package hash
- And: socket.io-client names socket.io-parser at 4.2.7 or later; marked and DOMPurify say that nothing is built in

### TC-DEPS-003 – The lock is complete and agrees with the pin files
- Verifies: REQ-DEPS-006, REQ-DEPS-008
- Given: `requirements.lock` and the four pin files
- When: they are read, and the requirements of each direct package are followed for Python 3.12 on Linux x86_64 (from the installed packages' metadata)
- Then: every entry is `name==version` with a sha256 hash, the core's one entry the archive of one commit with a sha256 hash; no needed package is missing; no shared package differs

### TC-DEPS-004 – The test venv holds the lock
- Verifies: REQ-DEPS-007, REQ-DEPS-011
- Given: the lock, the list of the venv's versions of 2026-12-24, the running interpreter (Python 3.12)
- When: versions are compared
- Then: the lock differs from the recorded list only in the five packages of TC-DEPS-001; the core's entry is not compared
- And: every lock package is installed here at the lock's version

### TC-DEPS-005 – Image and test set-up install from the lock
- Verifies: REQ-DEPS-009, REQ-DEPS-010
- Given: `deploy/Containerfile`, `tools/run_merge_gate.sh`, `README.md`, `CLAUDE.md`
- When: their install commands are read
- Then: the image installs the lock with `--require-hashes`; none of the four installs from `requirements.txt` or `requirements-db.txt`

### TC-DEPS-006 – The image holds the lock and one pip
- Verifies: REQ-DEPS-012, REQ-DEPS-013
- Given: the release image built from the commit under test
- When: its packages are listed and its files are searched for pip, with no network
- Then: the packages are the lock's, at its versions, and pip
- And: pip metadata and pip wheels exist in version 26.2.2 only

### TC-DEPS-007 – The report names every delivered part
- Verifies: REQ-DEPS-014, REQ-DEPS-015
- Given: the repository and a local stand-in of the service that knows no flaw
- When: the flaw check runs
- Then: its parts are those of the lock, pip of the Containerfile and the vendored libraries with their built-in ones
- And: the parts inside vis-network, the interpreter and the system packages are listed as not checked, each with a reason

### TC-DEPS-008 – A flaw is reported with its fix
- Verifies: REQ-DEPS-016, REQ-DEPS-017, REQ-DEPS-018, REQ-DEPS-021
- Given: a small fixture tree with one flawed Python part and one flawed web part, and a stand-in that records every request: one flaw under two ids with a fixed version, one flaw without
- When: the flaw check runs on it, again with no flaw, and with one part unanswered
- Then: each flawed part is named with its version, its ids once and the fixing version or `no fixed version`
- And: requests hold names, versions, ecosystems and ids only; the exit status is 1 with a flaw (also when a part is unanswered too), 2 unanswered without flaw, 0 otherwise

### TC-DEPS-009 – A check that did not happen does not look clean
- Verifies: REQ-DEPS-019, REQ-DEPS-020
- Given: the fixture tree; a stand-in that is absent, answers 500, cuts off, or answers in the wrong shape; a tree with a missing or empty list
- When: the flaw check runs
- Then: every unanswered part is listed as not checked, none as clean, status 2
- And: with a bad list the message names the file and no report of parts follows

### TC-DEPS-010 – The tool stands alone and runs only on request
- Verifies: REQ-DEPS-022, REQ-DEPS-023
- Given: the repository
- When: the tool's imports and every mention of it and of `api.osv.dev` are searched
- Then: it imports the standard library only; no gate, stage, test or product module calls the public service

### TC-DEPS-011 – Verify day
- Verifies: REQ-DEPS-024
- Given: the commit under verification and the owner's list of open GitHub reports of that day
- When: the flaw check runs against the public service, and the quality gate's `audit`
- Then: no flaw without the owner's recorded decision; `audit` passes with no exception; every report has a line "fixed", "accepted" or "not reachable" with evidence

### TC-DEPS-012 – The same results before and after
- Verifies: REQ-DEPS-025, REQ-DEPS-026
- Given: the base commit with the old versions and the branch with the new ones, same host
- When: the root suite, JavaScript, browser, PostgreSQL, podman and release-image tests run on both
- Then: no test that passed before fails or is skipped after
- And: every other difference has a row in the implementation log with the owner's decision
