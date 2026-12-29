# Test requirements of G-V4.TINY

Draft by the agent, 2026-11-29 (staged in A-280). Protected like the tests after the plan gate.

### TR-TINY-001 – Fake model server
- Applies to: TC-RUN-052 to TC-RUN-060
- Group: setup
- Kind: setup
- Text: The checks shall use a recording fake of the Ollama client (chat, generate, list, pull) and model names no real configuration uses (big:26b, small:12b, tiny:3b); no check shall reach a model server.
- Rationale: the checks decide which model is named, not what it answers; invented names make a wrong lookup fail instead of hitting a real model
- Credibility aspect: stand-in fidelity (the fake takes the same keyword arguments as `ollama.Client` (model, keep_alive, options, stream))
- Verified by: inspection in Verify
- Status: Approved

### TR-TINY-002 – Isolated checkout
- Applies to: TC-RUN-053 to TC-RUN-060
- Group: setup
- Kind: setup
- Text: The checks that import web_app shall import it from a temporary copy of the checkout (`checkout_copy.use()`, D-169) and restore the shared communicator and model client after each check.
- Rationale: web_app writes next to its own file; one check's switch must not leak into the next
- Credibility aspect: measurement conditions (independence of checks)
- Verified by: `tests/test_checkout_untouched.py`; inspection
- Status: Approved

### TR-TINY-003 – Exact values
- Applies to: TC-RUN-052 to TC-RUN-060
- Group: unit
- Kind: unit
- Text: The expected model names, notes, options and unload calls shall be compared exactly, as written in the scenarios.
- Rationale: the notes are what users read; the names decide where a model runs
- Credibility aspect: reference accuracy (known answers)
- Verified by: review of the scenarios (signed off as a group)
- Status: Approved

### TR-TINY-004 – Smoke on the owner's host
- Applies to: SMOKE-RUN-002
- Group: setup
- Kind: setup
- Text: The smoke check shall run on the owner's host (RX 7800 XT, Ollama 0.40.5 in podman) with MP-light and MP-tiny at their digests of `eval-spec.md`, after a `ListAgents` message to running sessions.
- Rationale: only the real server shows that the model before is unloaded and the tiny one loaded
- Credibility aspect: measurement conditions (reference environment)
- Verified by: the smoke record in Deploy
- Status: Approved

### TR-TINY-005 – Informative memory run
- Applies to: INFO-MEM-TINY
- Group: setup
- Kind: setup
- Text: The informative run shall use only the dev split of the memory sample, 3 repeats per case and pin, the skill's temperature (0.2), fresh seeds, and shall not read the holdout lines.
- Rationale: D-810 (5); the holdout of T-04 is used and must stay unread (`specs/mia/handover-t04-after-verify.md`); the result decides nothing
- Credibility aspect: repetitions and seeds (holdout separation; no decision from noise)
- Verified by: the run log (pins, digests, repeats) in the implementation log
- Status: Approved
