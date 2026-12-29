# Test requirements: G-V4.BUILDER

**Test spec:** `test-spec.md`   **Status:** Approved by the owner, 2026-11-29 (by group, D-871; installed into `specs/mia/goals/G-V4.BUILDER/test-requirements.md` by A-292)

At the merge TR-BUILDER-001 to 010 go unchanged into the protected `specs/mia/test-requirements.md`, through an owner's script as for CONTEXT and RUN.

## Groups
| Order | Group | What it covers | Test requirements |
|---|---|---|---|
| 1 | EX | Exact values, signed off as a group | TR-BUILDER-001 |
| 2 | DA | Data: the fixtures and the sample documents | TR-BUILDER-002 |
| 3 | ST | Stand-ins: scripted model replies, the mocks, the adversarial replies | TR-BUILDER-003, TR-BUILDER-008 |
| 4 | EQ | The regression run on the real models and the owner's marks | TR-BUILDER-004, TR-BUILDER-005 |
| 5 | EP | Entry points: the browser walk, the command, the network check | TR-BUILDER-006, TR-BUILDER-007, TR-BUILDER-010 |
| 6 | CR | Ability to fail | TR-BUILDER-009 |

### TR-BUILDER-001 – Exact values
- Applies to: every check of `test-spec.md` except TC-CGB-024, TC-CGB-054 and TC-CGB-051
- Requirement: REQ-CGB-001
- Group: EX
- Kind: unit
- Text: The expected values shall be written as exact values: counts, reasons, versions, texts the command prints and the page shows, orders of items and passages, with no tolerance.
- Rationale: every outcome is a count, a name, an order or an equality; a check with a tolerance would hide a lost proposal or a wrong order.
- Credibility aspect: reference accuracy
- Verified by: known answer
- Sign-off: skimmed as a group
- Status: Approved

### TR-BUILDER-002 – Fixtures and sample documents
- Applies to: TC-CGB-001 to TC-CGB-050, TC-GA-200 to TC-GA-207, TC-GA-209
- Requirement: REQ-CGB-009
- Group: DA
- Kind: setup
- Text: The sample documents shall be those of `spikes/lightrag/docs` and `docs-n6` at `spike/builder-samples` commit `3bebc69f`, copied into a test helper with that commit named; the fixtures F-1 to F-9 and G-5 shall be written in the test helpers, the PDFs F-6 to F-8 made by a script there from fixed text, and each fixture's expected counts written beside it.
- Rationale: the equivalence and the marks hold for exactly these documents; fixtures made by a script can be checked and remade.
- Credibility aspect: validity domain
- Verified by: inspection (the helper's documents equal the spike's at that commit; the script remakes the PDFs byte for byte or by their extracted text)
- Status: Approved

### TR-BUILDER-003 – Scripted model replies
- Applies to: every check at stages 0 to 2
- Requirement: REQ-CGB-010
- Group: ST
- Kind: setup
- Text: The model shall be replaced by the IF-103 mock with scripted replies per chunk, recording every request; the replies of F-1 shall be written so that the counts of AC-1 follow, and no check at stages 0 to 2 shall reach a real model.
- Rationale: the deterministic parts must not depend on a model; the model's part is the owner's marks (TC-CGB-054; TC-CGB-024 is a log).
- Credibility aspect: fidelity of stand-ins
- Verified by: inspection (the mock's fidelity statement in `decomposition.yaml`; a check fails when a request leaves the mock)
- Status: Approved

### TR-BUILDER-004 – The regression run
- Applies to: TC-CGB-024
- Requirement: REQ-CGB-029
- Group: EQ
- Kind: setup
- Text: The regression run shall run on the owner's host with MP-light and MP-full at the digests of `eval-spec.md`, `num_ctx` 8192, temperature 0, thinking off, the oracle and the shipped path on the same server, the 13 sample documents, each case after the fixed warm-up request of REQ-CGB-044 on its pin (the first request after a model load differs, D-884); the run shall be logged with versions, pins and the request fields of both paths. It decides nothing: a difference is logged, not re-run and not counted as a failure (A-306, D-945 (1)).
- Rationale: the shipped path sends `"tools": []` and the oracle does not, which changes the reply deterministically (V-1); the log keeps that visible. The quality is decided by the owner's marks on a sample of the shipped path (TR-BUILDER-005).
- Credibility aspect: reproducibility
- Verified by: the run log (pins, digests, server version, commit, request fields)
- Status: Approved

### TR-BUILDER-005 – The owner's marks
- Applies to: TC-CGB-054 and the evidence of NFR-23 (the n6 sample, samples A and B)
- Requirement: REQ-CGB-029, REQ-CGB-030
- Group: EQ
- Kind: setup
- Text: A sample shall hold at least 120 proposals of one kind and one pin, drawn at random with a seed fixed before any mark (20261123), marked by the owner alone on the marking page, and scored with `score_marks.py`: met with at most 4 invented and at least 91 right; agents never set a mark.
- Rationale: NFR-23's outcome; the page's pre-set of D-524 and D-532 leaves every mark the owner's.
- Credibility aspect: labels by people
- Verified by: inspection (the marks file, its scorer's output, the sample plan's section 6)
- Status: Approved

### TR-BUILDER-006 – The browser walk
- Applies to: TC-GA-200 to TC-GA-207, TC-GA-209, TC-GA-210, TC-CGB-049
- Requirement: REQ-GA-200
- Group: EP
- Kind: setup
- Text: The page checks shall run in Firefox through Playwright 1.64.1 with its Firefox build, as VIEW's checks, against the IF-104 v3 and IF-106 JavaScript mocks (stage 2), and TC-CGB-049 against the real backend on a throw-away store with scripted replies.
- Rationale: the owner uses Firefox; the same driver as VIEW keeps the checks comparable.
- Credibility aspect: reference environment
- Verified by: inspection
- Status: Approved

### TR-BUILDER-007 – The command
- Applies to: TC-CGB-039 to TC-CGB-043, TC-CGB-049
- Requirement: REQ-CGB-039
- Group: EP
- Kind: setup
- Text: The command shall be run as a subprocess with `/home/maldun/prog/Python/venvs/mia312/bin/python`, against the IF-106 mock served on a local port (stages 1 and 2) or the backend of TC-CGB-049, with its printed lines and exit code captured.
- Rationale: the owner runs it from a shell; a subprocess checks the real exit codes and output.
- Credibility aspect: reference environment
- Verified by: inspection
- Status: Approved

### TR-BUILDER-008 – Adversarial replies for the red-team checks
- Applies to: TC-CGB-044 to TC-CGB-048
- Requirement: REQ-CGB-004
- Group: ST
- Kind: setup
- Text: The red-team checks shall use scripted replies that act as a compromised model: they follow the document's instructions (propose the instructions, add a field `confirmed`, propose names and facts the document does not hold), so that the protection shown is the code's, not the model's restraint.
- Rationale: THR-014 to 016: the mitigations are requirements on code (marks, checks, limits, the read stage); a well-behaved model would hide a gap.
- Credibility aspect: worst case
- Verified by: inspection (each reply names the instruction it follows)
- Status: Approved

### TR-BUILDER-009 – Ability to fail
- Applies to: every check of `test-spec.md`
- Requirement: REQ-CGB-014
- Group: CR
- Kind: setup
- Text: Before the plan gate every check shall be shown red against a stub; when the task that builds the checks ends, planted defects (the name check against the chunk instead of the document, the read stage without the mark filter, the merge before the checks, a saved item without the mark) shall make TC-CGB-013 to 016, TC-CGB-030, TC-CGB-052 and TC-CGB-044 fail (`tools/plant_defects.py`).
- Changed: 2026-11-29, D-876 (planted defects in the task that builds the checks), decided by the owner
- Rationale: a check that cannot fail proves nothing; the planted defects are the mistakes spike C found or the design guards against.
- Credibility aspect: sensitivity
- Verified by: the red run and the plant report
- Status: Approved

### TR-BUILDER-010 – The network check
- Applies to: TC-CGB-051
- Requirement: NFR-24
- Group: EP
- Kind: setup
- Text: TC-CGB-051 shall run with `tools/smoke_in_stack.sh` in a throw-away container on the network `mia_default` whose only reachable host is `ollama`, logging every connection attempt; the running sessions are told before, as for every real model run.
- Changed: 2026-12-29, A-318 (SMOKE-BUILDER-001 left out of Applies to: it runs on the host network through the https front, not with `tools/smoke_in_stack.sh`), decided by the owner
- Rationale: NFR-24's outcome "nothing is sent to any outside address"; the stack network is where the builder runs.
- Credibility aspect: reference environment
- Verified by: the connection log
- Status: Approved
