# Requirements: G-V4.DEPS (low level)

**Top-level spec:** `top-level-spec.md` (FR-142, NFR-041, NFR-042, STAB-010)   **High-level spec:** `high-level-spec.md` (HR-001 to HR-008, Approved 2026-12-24)   **Status:** Draft (2026-12-24, Plan step 1b, written by the agent for the owner's review by group)

<!-- No part, flow or interface of MIA changes (HLS §1), so the architecture stays and no interface requirement is added. No model step, prompt, tool or eval suite of the app agent is touched: no eval criterion. Subjects are parts of the model: WebFrontEnd for the chat page's files, MiaSystem for the rest (dependency files, image, flaw check). -->

## Groups
| Order | Group | What it covers | Review | Requirements |
|---|---|---|---|---|
| 1 | VR | New versions: pins of the Python packages, the two web libraries of the chat page and their records (HR-001, HR-003) | accept – the versions are approved (D-1042); the chat page's behaviour is judged in group RS | REQ-DEPS-001, REQ-DEPS-002, REQ-DEPS-003, REQ-DEPS-004, REQ-DEPS-005 |
| 2 | LK | One lock: what it holds, who installs from it, what the release image holds, pip (HR-002, HR-004, HR-006) | accept – internal to build and tests, shown by file and image checks | REQ-DEPS-006, REQ-DEPS-007, REQ-DEPS-008, REQ-DEPS-009, REQ-DEPS-010, REQ-DEPS-011, REQ-DEPS-012, REQ-DEPS-013 |
| 3 | FC | The flaw check: what it names, asks and reports, and how it fails (FR-142, HR-007) | discuss – the maintainer reads its output and relies on its exit status | REQ-DEPS-014, REQ-DEPS-015, REQ-DEPS-016, REQ-DEPS-017, REQ-DEPS-018, REQ-DEPS-019, REQ-DEPS-020, REQ-DEPS-021, REQ-DEPS-022, REQ-DEPS-023 |
| 4 | RS | Results and removal: nothing accepted changes, no listed flaw stays without your decision (HR-005, HR-008) | discuss – this is what you accept at the merge | REQ-DEPS-024, REQ-DEPS-025, REQ-DEPS-026 |

### REQ-DEPS-001 – New versions of the Python packages
- Level: low   Subject: MiaSystem
- Group: VR
- Text: MIA's files `requirements.txt`, `requirements-core.txt` and `requirements-dev.txt` shall pin Flask 3.1.3, Flask-SocketIO 5.6.1, requests 2.34.2, lxml 6.1.1 and Markdown 3.11.4 wherever they name these packages.
- Rationale: These remove the 6 listed flaws; approved in D-1042 (1). Flask and Flask-SocketIO move together.
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: each of the three files: every line naming one of the five packages carries exactly that version (exact)
- Binding: fixed
- Verified by: TC-DEPS-001
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-002 – DOMPurify of the chat page
- Level: low   Subject: WebFrontEnd
- Group: VR
- Text: The chat page shall serve DOMPurify 3.5.1 from `templates/static/vendor/`.
- Rationale: 3.1.6 has 25 advisories; 3.5.1 has none (research.md).
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: header of `purify.es.js` names 3.5.1 and its SHA-256 equals the value in `VENDOR.md` (exact)
- Binding: fixed
- Verified by: TC-DEPS-002
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-003 – socket.io client of the chat page
- Level: low   Subject: WebFrontEnd
- Group: VR
- Text: The chat page shall serve socket.io-client 4.8.4 from `templates/static/vendor/`.
- Rationale: 4.7.5 carries a socket.io-parser with 2 high flaws; the file of 4.8.4 holds both fixes.
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: header of `socket.io.esm.min.js` names 4.8.4 and its SHA-256 equals the value in `VENDOR.md` (exact)
- Binding: fixed
- Verified by: TC-DEPS-002
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-004 – Record of each vendored file
- Level: low   Subject: WebFrontEnd
- Group: VR
- Text: The chat page's record `templates/static/vendor/VENDOR.md` shall hold for each vendored file its version, the SHA-256 of the file and the SHA-256 of its npm package.
- Rationale: The record lets a replaced file be traced to its source.
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: one table row per `.js` file in the folder, with both hashes as 64 hex digits; the file hash matches (exact)
- Binding: open
- Verified by: TC-DEPS-002
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-005 – Libraries built into a vendored file
- Level: low   Subject: WebFrontEnd
- Group: VR
- Text: The chat page's record `VENDOR.md` shall name for each vendored file every library built into it, with its version and the evidence for that version, or state that there is none.
- Rationale: The flaw check can only ask about parts somebody has named; D-1042 (5).
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: socket.io-client names at least socket.io-parser with a version of 4.2.7 or later; marked and DOMPurify state none
- Binding: fixed
- Verified by: TC-DEPS-002
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-006 – Content of the lock
- Level: low   Subject: MiaSystem
- Group: LK
- Text: MIA's lock `requirements.lock` shall name every third-party package that `requirements.txt` and `requirements-db.txt` need, directly or indirectly, each with one exact version and its file hashes, except MIA's own core, which it shall name by the source archive of one commit of MIA-Kokoro and that archive's hash.
- Rationale: HR-002: nothing unpinned reaches tests or delivery.
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: every entry is `name==version` with at least one `--hash=sha256:`, the core's entry alone is `mia-kokoro @ .../archive/<40 hex>.tar.gz` with such a hash; every direct package and every package it requires on Python 3.12 Linux x86_64 is an entry
- Binding: fixed
- Verified by: TC-DEPS-003
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24; A-377 (2026-12-25): the core's entry excepted (D-1038 (2))

### REQ-DEPS-007 – Versions in the lock
- Level: low   Subject: MiaSystem
- Group: LK
- Text: MIA's lock `requirements.lock` shall hold for each package the version of the test venv `mia312` of 2026-12-24, except the packages of REQ-DEPS-001 at their new versions and MIA's own core, which has no version to compare.
- Rationale: Tested is delivered: no run has tested the image's newer set (D-1042 (2)).
- Parent: HR-002
- Priority: Must
- Verification method: Analysis
- Acceptance criterion: 0 differences to the recorded list of 2026-12-24 other than the five packages; the core's entry is not compared
- Binding: open
- Verified by: TC-DEPS-004
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24; A-377 (2026-12-25): the core's entry excepted (D-1038 (2))

### REQ-DEPS-008 – Lock agrees with the pin files
- Level: low   Subject: MiaSystem
- Group: LK
- Text: MIA's lock `requirements.lock` shall hold the same version as `requirements.txt`, `requirements-db.txt`, `requirements-core.txt` and `requirements-dev.txt` for every package that both name.
- Rationale: OC-5: one state of MIA has one set of versions.
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: 0 shared packages with a version outside what the other file allows
- Binding: fixed
- Verified by: TC-DEPS-003
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-009 – Release image installs from the lock
- Level: low   Subject: MiaSystem
- Group: LK
- Text: The release image shall install the app's third-party packages from `requirements.lock` with hash checking, as `deploy/Containerfile` says.
- Rationale: pip then refuses a download that differs from the recorded file.
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the install line has `--require-hashes -r MIA/requirements.lock` and no other requirements file
- Binding: fixed
- Verified by: TC-DEPS-005
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-010 – Test environment installs from the lock
- Level: low   Subject: MiaSystem
- Group: LK
- Text: MIA's `tools/run_merge_gate.sh`, `README.md` and `CLAUDE.md` shall install the app's third-party packages from `requirements.lock`.
- Rationale: A test environment set up weeks later must hold the delivered versions (AC-2).
- Parent: HR-002
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: none of the three names `requirements.txt` or `requirements-db.txt` in an install command
- Binding: open
- Verified by: TC-DEPS-005
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-011 – Packages of the test venv
- Level: low   Subject: MiaSystem
- Group: LK
- Text: MIA's test venv shall hold every package of `requirements.lock` at the lock's version.
- Rationale: HR-006, the test side.
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: 0 lock entries missing or differing in the interpreter that runs the check
- Binding: fixed
- Verified by: TC-DEPS-004
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-012 – Packages of the release image
- Level: low   Subject: MiaSystem
- Group: LK
- Text: The release image shall hold exactly the packages of `requirements.lock`, each at the lock's version, and pip; MIA's own core it shall hold as built from the commit whose archive the lock names.
- Rationale: HR-006, the delivery side.
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: `pip list` of an image built from the commit equals the lock's names and versions plus pip; for `mia-kokoro`, which has no version in the lock, the commit the installed core reports is the one of the lock's archive
- Binding: fixed
- Verified by: TC-DEPS-006
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-013 – One pip in the image
- Level: low   Subject: MiaSystem
- Group: LK
- Text: The release image shall hold pip 26.2.2 and no other copy of pip, including the wheel bundled with `ensurepip`.
- Rationale: The base image ships 25.0.1 twice: installed and as a bundled wheel; both have 6 advisories (D-1042 (3)). `python -m venv` with pip is not used in the image.
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: a file search of the image finds pip metadata and wheels of version 26.2.2 only (exact)
- Binding: fixed
- Verified by: TC-DEPS-006
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-014 – Parts the flaw check names
- Level: low   Subject: MiaSystem
- Group: FC
- Text: When the maintainer runs `tools/flaw_check.py`, the flaw check shall name with its version every package of the lock, pip of the image, every vendored web library and every library built into one.
- Rationale: FR-142: every delivered part is covered.
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the repository: the report's part set equals the set read from the lock, `deploy/Containerfile` and the two vendor records (0 missing, 0 extra)
- Binding: fixed
- Verified by: TC-DEPS-007
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-015 – Parts named as not checked
- Level: low   Subject: MiaSystem
- Group: FC
- Text: The flaw check shall name as not checked the parts built into vis-network, the Python interpreter and the operating system packages of the images.
- Rationale: D-1042 (5), (6): what is not looked at is said.
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: the three appear in a "not checked" list of every report, each with a reason
- Binding: fixed
- Verified by: TC-DEPS-007
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-016 – What the flaw check sends
- Level: low   Subject: MiaSystem
- Group: FC
- Text: The flaw check shall send the OSV service each part's name, version and ecosystem and no other information about MIA or its host.
- Rationale: Top-level spec 3.6: a public service learns parts only.
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: every request body holds only package name, ecosystem and version or a flaw id; no file paths, host or user names
- Binding: fixed
- Verified by: TC-DEPS-008
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-017 – Report of a flaw
- Level: low   Subject: MiaSystem
- Group: FC
- Text: When a part has a known flaw, the flaw check shall report the part, its version, the flaw's ids and the version that removes it, or `no fixed version`.
- Rationale: FR-142 outcome.
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: for a known flawed fixture the line holds name, version, id and fixing version; a flaw without fix says `no fixed version` (exact)
- Binding: fixed
- Verified by: TC-DEPS-008
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-018 – One flaw, one entry
- Level: low   Subject: MiaSystem
- Group: FC
- Text: When the OSV service gives one flaw under several ids, the flaw check shall report it once with all those ids.
- Rationale: OSV returns GHSA and PYSEC entries for one flaw; counted twice, the list never matches the owner's.
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: two fixture entries that name each other as alias give one report entry with both ids
- Binding: open
- Verified by: TC-DEPS-008
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-019 – Service not answering
- Level: low   Subject: MiaSystem
- Group: FC
- Text: If the OSV service cannot be reached or gives an unreadable answer, then the flaw check shall name every unanswered part as not checked and report none of them as clean.
- Rationale: A silent check must not look like a clean one.
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: with no listener, an HTTP 500 and a cut-off reply: 0 parts reported clean, every asked part listed as not checked
- Binding: fixed
- Verified by: TC-DEPS-009
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-020 – Unreadable part list
- Level: low   Subject: MiaSystem
- Group: FC
- Text: If a list of delivered parts is missing or cannot be read, then the flaw check shall stop and name that file.
- Rationale: A missing list would shrink the check without anyone seeing it.
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: lock, Containerfile or vendor record removed or without a single part: the message names the file; exit status 2
- Binding: fixed
- Verified by: TC-DEPS-009
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-021 – Exit status
- Level: low   Subject: MiaSystem
- Group: FC
- Text: The flaw check shall end with status 1 if it found a flaw, else 2 if a part it has to check was not checked, else 0.
- Rationale: One value for a script or a person in a hurry. The parts of REQ-DEPS-015 do not count as missed.
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: the three cases give 1, 2 and 0; a flaw together with an unanswered part gives 1
- Binding: fixed
- Verified by: TC-DEPS-008
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-022 – Only on request
- Level: low   Subject: MiaSystem
- Group: FC
- Text: MIA shall call the public flaw service only when a person runs the flaw check.
- Rationale: D-1042 (4): no gate, test or start of MIA depends on the network.
- Parent: HR-007
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: no gate, stage, test or product module runs `tools/flaw_check.py` against the public service or names `api.osv.dev` outside the tool
- Binding: fixed
- Verified by: TC-DEPS-010
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-023 – Flaw check needs nothing to install
- Level: low   Subject: MiaSystem
- Group: FC
- Text: The flaw check shall use only the Python standard library.
- Rationale: No new dependency, and it runs where the lock is broken.
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: an import scan of the tool finds standard library modules only
- Binding: open
- Verified by: TC-DEPS-010
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-024 – No listed flaw without your decision
- Level: low   Subject: MiaSystem
- Group: RS
- Text: When Verify starts, MIA's delivered parts shall carry no known flaw without the owner's recorded decision.
- Rationale: OC-1, OC-2; for the core's own parts only removal counts (D-1025).
- Parent: HR-005
- Priority: Must
- Verification method: Analysis
- Acceptance criterion: flaw check and `tools/quality_gate.sh` step `audit` on the commit: 0 undecided flaws, 0 exceptions; every open GitHub report answered line by line
- Binding: fixed
- Verified by: TC-DEPS-011
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-025 – Passing checks stay passing
- Level: low   Subject: MiaSystem
- Group: RS
- Text: When a check passed on the old versions, MIA shall pass it on the new versions.
- Rationale: STAB-010, HR-008.
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: 0 tests that passed on the base commit and fail or are skipped on the branch
- Binding: fixed
- Verified by: TC-DEPS-012
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24

### REQ-DEPS-026 – Differences are accepted before the merge
- Level: low   Subject: MiaSystem
- Group: RS
- Text: If a result differs between the old and the new versions, then MIA's implementation log shall list it for the owner's decision before the merge.
- Rationale: OC-3: the owner decides every difference; the look at the page and the spoken answer are VAL-DEPS-001.
- Parent: HR-008
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: every difference of TC-DEPS-012 and VAL-DEPS-001 has a row with the owner's decision
- Binding: fixed
- Verified by: TC-DEPS-012
- Status: Approved
- History: G-V4.DEPS Plan step 1b, 2026-12-24, new; Approved in batch in Emacs on 2026-12-24
