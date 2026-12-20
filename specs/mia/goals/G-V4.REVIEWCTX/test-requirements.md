# Test requirements of G-V4.REVIEWCTX

Draft by the agent, 2026-12-13 (staged in A-330). Protected like the tests after the plan gate. No catalog of shared test requirements exists in this project (M43), so every item is product specific. They apply to the checks of `test-spec.md` of this folder.

### TR-RCX-001 – Fake graph store
- Applies to: TC-RCX-003 to TC-RCX-006, TC-RCX-008 to TC-RCX-012, TC-RCX-014
- Group: setup
- Kind: setup
- Text: The checks shall read graphs from a fake store that offers the two reading calls of the Graph model (the list of versions and the read of a version, versions from 1) and can be told to raise on named graphs; no check shall reach a real store.
- Rationale: the checks decide which graphs are read and what reaches the prompt, not how the store works; the fake takes the calls the read stage makes (`context_builder.StoredContexts`)
- Credibility aspect: stand-in fidelity
- Verified by: inspection in Verify against `context_builder.StoredContexts`
- Status: Draft

### TR-RCX-002 – Scripted model
- Applies to: TC-RCX-003 to TC-RCX-006, TC-RCX-008 to TC-RCX-012, TC-RCX-014
- Group: setup
- Kind: setup
- Text: The checks shall use a scripted model that records every prompt and answers with fixed valid replies, and scripted tools for the research run; no check shall reach a model server or the web.
- Rationale: the prompt is the observable result; a real model would make a deterministic check noisy
- Credibility aspect: stand-in fidelity (replies valid for the node's output schema)
- Verified by: inspection in Verify
- Status: Draft

### TR-RCX-003 – The real library and skills
- Applies to: TC-RCX-003 to TC-RCX-012, TC-RCX-014
- Group: setup
- Kind: setup
- Text: The checks shall run `Core` on the `skills/` and `library/` of the checkout under test, not on copies made for the check, so that a missing new version makes them fail.
- Rationale: a check on a private copy of the pipeline would stay green while the shipped files are wrong
- Credibility aspect: measurement conditions (what is measured is what ships)
- Verified by: each of the checks red on `goal/v4` before the first task
- Status: Draft

### TR-RCX-004 – Isolation of copies
- Applies to: TC-RCX-007, TC-RCX-014
- Group: setup
- Kind: setup
- Text: A check that compares files or adds a graph shall work on a temporary copy and shall leave the checkout and the owner's data unchanged.
- Rationale: TC-RCX-014 must prove that no file changed; it must not change one itself
- Credibility aspect: measurement conditions (independence of checks)
- Verified by: `tests/test_checkout_untouched.py`; inspection
- Status: Draft

### TR-RCX-005 – Smoke on a copy of the store
- Applies to: TC-RCX-001
- Group: setup
- Kind: setup
- Text: SMOKE-REVIEWCTX-001 shall read the store through a read-only mount or a copy, shall write nothing, and shall name every finding with its graph.
- Rationale: the owner's store is real data (D-863); the check of CONTEXT works the same way
- Credibility aspect: measurement conditions (reference environment)
- Verified by: the smoke record in Verify and Deploy
- Status: Draft

### TR-RCX-006 – Smoke on the owner's host
- Applies to: SMOKE-REVIEWCTX-002
- Group: setup
- Kind: setup
- Text: The smoke check shall run on the owner's host with MP-light at its digest of `eval-spec.md`, after a `ListAgents` message to running sessions, and shall run the previous and the new pipeline on the same input.
- Rationale: only the real server shows the seconds and tokens of the reads; the Ollama server is shared
- Credibility aspect: measurement conditions (reference environment, pins)
- Verified by: the smoke record in Deploy
- Status: Draft

### TR-RCX-007 – Exact comparisons
- Applies to: TC-RCX-003 to TC-RCX-012, TC-RCX-014
- Group: unit
- Kind: unit
- Text: The reads, headings, graph texts, versions, step limits and record entries shall be compared exactly, as written in the scenarios.
- Rationale: the reads decide what a model is told; a tolerance would hide a wrong graph
- Credibility aspect: reference accuracy (known answers)
- Verified by: review of the scenarios (signed off as a group)
- Status: Draft

### TR-RCX-008 – Each check can fail
- Applies to: TC-RCX-003 to TC-RCX-014
- Group: setup
- Kind: setup
- Text: A list of planted defects shall show that each of these checks fails when its requirement is broken, among them: `other` not first, a proposed item read, a version named in the descriptor, the step limit not raised, a changed tools line, a changed old pipeline file, an answer step that reads a graph.
- Rationale: a check that cannot fail proves nothing (CLAUDE.md: plant_defects)
- Credibility aspect: detection power (defects planted)
- Verified by: `python tools/plant_defects.py specs/mia/goals/G-V4.REVIEWCTX/defects.json` reports 0 NOT CAUGHT
- Status: Draft

### TR-RCX-009 – The no-code check can fail
- Applies to: TC-RCX-013
- Group: setup
- Kind: setup
- Text: The script of TC-RCX-013 shall be run once on a copy with one product file changed and shall exit non-zero there, and zero on the branch (the branch part retired by A-343 after the merge).
- Rationale: a list of changed files that is always empty would pass
- Credibility aspect: detection power
- Verified by: the run in Verify with both outputs
- Status: Draft

### TR-RCX-010 – The owner's reading
- Applies to: INFO-RCX-001
- Group: setup
- Kind: setup
- Text: The reading shall use 3 to 5 real reviews and 10 questions of the owner, the same input on the previous and the new pipeline, and shall be recorded in the owner's words; it decides no requirement.
- Rationale: D-981 (4): informative, and the sample is too small to decide; VAL-017 to VAL-019 settle the provisional values
- Credibility aspect: measurement conditions (owner's judgement)
- Verified by: the notes of the owner in Validate
- Status: Draft
