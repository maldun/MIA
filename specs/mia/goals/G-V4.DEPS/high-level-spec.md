# High-Level Specification: third-party parts without known flaws (G-V4.DEPS)

Sign with: M-x requirement-approve-drafts (items), M-x requirement-sign (document status)

**Status:** Approved
**Top-level spec:** `top-level-spec.md` (FR-142, NFR-041, NFR-042, STAB-010)   **Owner:** Stefan Reiterer   **Date:** 2026-12-24
**Basis:** `research.md` (flaws, trial of the new versions), decisions D-1025, D-1040, D-1041, D-1042. No prototype (top-level spec §6).

## 1. Big parts and technology
No part, flow or interface of MIA changes; `../../architecture.sysml` stays. Versions move inside existing parts, and two things are new: one lock file and one check tool.

**Changes to the overall architecture:** none.

| Part | Purpose | Technology | New / existing | Decided in |
|---|---|---|---|---|
| Dependency files | say which versions are delivered and tested | `requirements.txt`, `requirements-db.txt` (direct, as today), `requirements.lock` (all, with hashes, made by pip-tools) | lock new, the rest changed | D-1040, D-1042 |
| Web libraries | the chat page's and graph page's copies | vendored files, `VENDOR.md`, `graph_app/vendor/README.md` | changed (chat page) | D-1042 |
| Release image | what is delivered | `deploy/Containerfile` | changed | D-1042 |
| Flaw check | tells the maintainer which delivered parts have known flaws | `tools/flaw_check.py`, Python standard library, public OSV service | new | D-1042 |

### Key decisions and alternatives
| Decision | Alternatives considered | Rationale | Record |
|---|---|---|---|
| The lock holds the versions the tests ran on | the image's newer indirect versions | no run has tested the image's set with the test venv; "tested is delivered" | D-1042 (2) |
| Lock with hashes | without hashes | pip refuses a download that differs from the recorded file | D-1042 (2) |
| pip 26.2.2 in the image | remove pip; accept the flaws | small change, the venv's version already | D-1042 (3) |
| Check beside the quality gate | a step of `tools/quality_gate.sh` | the gate moves with the core to its own repository, the web libraries stay with MIA | D-1042 (4) |
| Ask OSV directly | pip-audit plus a second tool for JavaScript | one method for Python and JavaScript, no new dependency | D-1042 (4) |

## 2. Dependencies
| ID | Kind | What | Pin / version | Why we need it | If it fails or changes | Used by | Update policy | Contract tests (what we rely on) |
|---|---|---|---|---|---|---|---|---|
| DEP-1 | library | Flask, Flask-SocketIO | 3.1.3, 5.6.1 (move together) | the web app and the live connection of the chat | Flask 3.1.3 with an older Flask-SocketIO breaks every socket event | HR-001 | exact | the web and socket tests of the root suite |
| DEP-2 | library | requests, lxml, Markdown | 2.34.2, 6.1.1, 3.11.4 | web tools, scholarly sources, page rendering | recorded replies differ: listed and decided (STAB-010) | HR-001 | exact | `tests/test_scholar.py`, `tests/test_web_tools*.py`, TC-KOK-010, 011, 017 |
| DEP-3 | library (vendored) | DOMPurify | 3.5.1 | cleans model and web text in the chat page | the old file stays in git | HR-003 | exact | JavaScript and chat page tests |
| DEP-4 | library (vendored) | socket.io-client, with socket.io-parser built in | 4.8.4 | live connection of the chat page | the old file stays in git | HR-003 | exact | browser tests of the chat |
| DEP-5 | tool | pip-tools | 7.7.0 (pinned in `requirements-dev.txt`) | makes the lock | the lock is a plain text file and can be written by another tool | HR-002 | exact | the lock check of HR-006 |
| DEP-6 | tool | pip in the image | 26.2.2 | installs the lock | the base image's pip is used and its flaws return | HR-004 | exact | the image check of HR-006 |
| DEP-7 | service | OSV (`api.osv.dev`) | no pin | the public list of known flaws | unreachable: the check names every part as not checked and fails | HR-007 | track latest | a fixture with a known flawed version |

No new library or tool is added to MIA; OSV is a new service, asked by the maintainer's check only.

## 3. High-level requirements
Hard bounds: **none**; no user task depends on a time limit.

### HR-001 – New versions of the Python packages
- Kind: dependency
- Parent: NFR-041
- Text: MIA and her core shall pin Flask 3.1.3, Flask-SocketIO 5.6.1, requests 2.34.2, lxml 6.1.1 and Markdown 3.11.4 wherever they pin these packages.
- Rationale: these remove the 6 known flaws (`research.md`); approved in D-1042 (1). The pins stand in `requirements.txt`, `requirements-core.txt` and `requirements-dev.txt`.
- Depends on: DEP-1, DEP-2
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-24

### HR-002 – One lock for tests and delivery
- Kind: rule
- Parent: NFR-042
- Text: MIA shall install every third-party Python package of the app, direct or indirect, from one lock with exact versions and file hashes, in the release image and in the test environment.
- Rationale: D-1040 (3), D-1042 (2). Versions other than the approved ones are those of the test venv on 2026-12-24. Test-only tools (`requirements-dev.txt`, `requirements-browser.txt`) stay in their own files and agree with the lock where they share a package.
- Depends on: DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-24

### HR-003 – New versions of the web libraries
- Kind: dependency
- Parent: NFR-041
- Text: The chat page shall serve DOMPurify 3.5.1 and socket.io-client 4.8.4 as copies inside MIA, each recorded with version and SHA-256 and with the parts built into it.
- Rationale: DOMPurify 3.1.6 has 25 advisories. socket.io-client 4.7.5 carries a socket.io-parser with 2 high flaws; the file of 4.8.4 holds both fixes (limit of attachments, refusal of zero attachments), checked in the file on 2026-12-24.
- Depends on: DEP-3, DEP-4
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-24

### HR-004 – pip in the image
- Kind: dependency
- Parent: NFR-041
- Text: The release image shall install its packages with pip 26.2.2 and shall hold no other version of pip.
- Rationale: the base image's pip 25.0.1 has 6 advisories; D-1042 (3).
- Depends on: DEP-6
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-24

### HR-005 – Removal of the listed flaws
- Kind: measure
- Parent: NFR-041
- Text: Every flaw known on the day Verify starts shall be removed, or carry the owner's recorded decision.
- Rationale: OC-1, OC-2, D-1041 (3). For the core's own parts only removal counts (D-1025).
- Method: `tools/flaw_check.py` on the commit under verification; `tools/quality_gate.sh` step `audit`; the list of GitHub's open reports the owner provides that day, matched line by line.
- Metric: 0 flaws without a recorded decision; `audit` passes with 0 exceptions; 100 % of the reports are fixed, accepted with a reason or dismissed with evidence.
- Reference: the public lists on the day Verify starts.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-24

### HR-006 – Tested is delivered
- Kind: measure
- Parent: NFR-042
- Text: The release image, the test environment and the pin files of one commit shall hold the lock's versions.
- Rationale: OC-5. Today image and venv differ in about 20 packages.
- Method: compare the package list of an image built from the commit, the package list of the test venv, and the pins of `requirements.txt`, `requirements-core.txt` and `requirements-dev.txt` with the lock.
- Metric: 0 differing versions among shared packages; every package of the image except pip is in the lock.
- Reference: `deploy/Containerfile` on the owner's host; venv `mia312`.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-24

### HR-007 – What the flaw check reports
- Kind: measure
- Parent: FR-142
- Text: The flaw check shall name every delivered third-party part, each known flaw with part, version and fixing version, and each part it could not check.
- Rationale: FR-142, OC-4. Delivered parts: the lock, pip in the image, the vendored web libraries and the parts built into them. A built-in part without a stated version is checked at the lowest version the evidence allows and reported so; the parts built into vis-network are named as not checked (D-1042 (5)). Interpreter and operating system packages are named as not checked (D-1042 (6)). It runs on request only (D-1042 (4)).
- Method: the check run on a fixture with a known flawed version, with the service unreachable, and on the commit under verification; its part list compared with the lock, `VENDOR.md`, `graph_app/vendor/README.md` and `deploy/Containerfile`.
- Metric: the fixture's flaw is named with its fixing version; unreachable service gives 0 parts reported as clean and a failing exit; 0 delivered parts missing from the report.
- Reference: recorded OSV replies for the tests; the live service in Verify.
- Depends on: DEP-7
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-24

### HR-008 – Accepted results before and after
- Kind: measure
- Parent: STAB-010
- Text: The checks that pass on the old versions shall pass on the new ones, and every difference shall be listed for the owner before the merge.
- Rationale: OC-3. No model, prompt or `ollama` version changes, so no eval suite is run (confirmed by the trial lock: `ollama` stays 0.6.3).
- Method: root suite, JavaScript, browser, PostgreSQL, podman and release-image tests on the base commit with the old versions and on the branch with the new ones; the owner looks at the chat page (a lookup, a scholarly search, a formatted answer) and listens to one spoken answer on the new image.
- Metric: 0 tests that passed before and fail after; 0 differences the owner has not accepted.
- Reference: known red before any change: `test_kokoro_quality` (`audit`), TC-RCX-013.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-24

## 4. Split proposal
Keep together (owner, `goal.md`): one risk, one supervisor, no new node. The order of the work does the cutting, one task each: (1) Python versions, with Flask and Flask-SocketIO together; (2) web libraries; (3) lock, image and pip; (4) flaw check.

## 5. Integration with the existing system
- Pins: `requirements.txt`, `requirements-core.txt`, `requirements-dev.txt` (with hashes).
- `deploy/Containerfile:8-10` installs from the lock; `tools/run_merge_gate.sh:23` too.
- Protected: `requirements-core.txt` is compared with its amendment by TC-KOK-015 (`tests/acceptance/kokoro/test_kokoro_quality.py:20`); the new pins come with an amendment (A-380 to 389).
- `tests/test_delivery_on_stack.py` builds without network: after the lock the image is built once with network (`deploy/RUNBOOK.md:54`).
- MIA sends no binary socket data, so the client's new limit of 10 attachments does not apply to her.

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| The image gets older indirect packages than it has today (e.g. phonemizer 3.6.0 to 3.4.0, onnxruntime 1.32.0 to 1.31.0) | the voice could sound different | HR-008: the owner listens once; HR-007 shows no flaw in the lock |
| socket.io-client 4.8.4 was not in the trial | the chat page may break | browser tests and the owner's look (HR-008) |
| The check runs on request only | a new flaw stays unseen until someone asks | accepted by the owner (D-1042 (4)) |
| Vendored versions are renewed by hand | as above | the check names them; update steps in `VENDOR.md` |
