# Test spec of G-V4.TINY

**Moved at the merge 2026-11-29:** the node files of N-2.4.1 (`requirements.md`, `test-spec.md`) are the source from now on; this file is the goal's record (A-282 is applied only there).

Draft by the agent, 2026-11-29. Test file: `tests/acceptance/test_tiny_profile.py` (staged as `specs/mia/amendments/A-280/`, installed by `tools/apply_amendment_a280.sh --do`). Test requirements: `test-requirements.md` of this folder. Moves into the test spec of N-2.4.1 at the merge.

## Test cases
| Check | Requirement | Level | Stage | Method |
|---|---|---|---|---|
| TC-RUN-052 | REQ-RUN-050 | unit | 1 | test, fake client |
| TC-RUN-053 | REQ-RUN-051, REQ-RUN-052 | component (web_app) | 1 | test, fake client |
| TC-RUN-054 | REQ-RUN-053 | component | 1 | test |
| TC-RUN-055 | REQ-RUN-054 | unit | 1 | test |
| TC-RUN-056 | REQ-RUN-055 | component | 1 | test |
| TC-RUN-057 | REQ-RUN-056, REQ-RUN-057 | unit, component | 1 | test, fake client |
| TC-RUN-058 | REQ-RUN-058 | component | 1 | test, fake client; inspection of the expression and time-update call sites in Verify |
| TC-RUN-059 | REQ-RUN-059 | component | 1 | test, fake model client |
| TC-RUN-060 | REQ-RUN-060 | component | 1 | test, fake model client |
| SMOKE-RUN-002 | REQ-RUN-050, REQ-RUN-051, REQ-RUN-058, REQ-RUN-059 | smoke | 2 | Deploy, owner's host, real Ollama |
| INFO-MEM-TINY | – (no criterion, D-810 (3), (5)) | informative eval | 3 | `tools/memory_dev_run.py`, 21 dev cases, MP-light and MP-tiny |

## Edge inputs
- no `version_tiny` (TC-RUN-054, TC-RUN-057 pull part); `/tiny!` while already on tiny: same model, no unload (covered by `set_profile`, which unloads only on a change; a unit test of the agent in T-01); `llm_options_tiny` missing: the profile has no options apart from `num_thread` (agent's unit test in T-01).

## Scenarios

### TC-RUN-052 – The tiny profile from its own keys
- Verifies: REQ-RUN-050
- Given: a configuration with `version` big:26b, `version_light` small:12b, `version_tiny` tiny:3b, `llm_options_tiny` {num_ctx 4096, num_gpu 0}, `cpu_threads` 4
- When: MIA builds its model profiles
- Then: the profile `tiny` is tiny:3b with num_ctx 4096, num_gpu 0 and num_thread 4
- And: the profile `light` is small:12b with num_ctx 8192 and num_thread 4, as before

### TC-RUN-053 – To tiny and back
- Verifies: REQ-RUN-051, REQ-RUN-052
- Given: MIA on the full model, all three models configured, a fake model server that records unloads
- When: a user sends `/tiny!` (confirmed)
- Then: the note says `Switched to tiny model (tiny:3b).`, the shared model is tiny:3b, and the full model was unloaded once
- And: from tiny, `/light!` makes small:12b current and `/full!` makes big:26b current, each unloading only tiny:3b, once

### TC-RUN-054 – No tiny model configured
- Verifies: REQ-RUN-053
- Given: MIA on the full model, no `version_tiny`
- When: a user sends `/tiny!`
- Then: the note says `No tiny model configured!`, the model stays big:26b, nothing is unloaded

### TC-RUN-055 – Listed and confirmed
- Verifies: REQ-RUN-054
- Given: the command list of the chat service
- When: the `/tiny!` entries are counted
- Then: there is exactly one, it needs a confirmation, and it has a description

### TC-RUN-056 – The header names the tiny model
- Verifies: REQ-RUN-055
- Given: MIA switched to tiny
- When: the page asks for the chat status
- Then: `model` is tiny:3b and `profile` is tiny

### TC-RUN-057 – Pulled at start, named in the run record
- Verifies: REQ-RUN-056, REQ-RUN-057
- Given: a model server holding only big:26b
- When: MIA starts with all three models configured
- Then: small:12b and tiny:3b are pulled, in this order; without `version_tiny` only small:12b
- And: the environment of a run asks digests for big:26b, small:12b, tiny:3b, in this order, each once

### TC-RUN-058 – A chat turn in tiny mode
- Verifies: REQ-RUN-058
- Given: MIA switched to tiny
- When: a chat turn is sent
- Then: the model server receives model tiny:3b with num_gpu 0 in its options

### TC-RUN-059 – memory_write follows tiny mode
- Verifies: REQ-RUN-059
- Given: MIA switched by `/tiny!`, then `/light!`, then `/full!`
- When: the memory of the message "I live in Graz." is written each time
- Then: the model call names tiny:3b in tiny mode and small:12b in light and in full mode
- And: in tiny mode its options carry num_gpu 0 (D-811 (1): memory_write must not load the tiny model onto the GPU when the owner keeps it on the CPU)

### TC-RUN-060 – Skills keep their pinned model
- Verifies: REQ-RUN-060
- Given: MIA switched to tiny
- When: the skill summarize (profile light) runs
- Then: its first model call names small:12b

### SMOKE-RUN-002 – `/tiny!` on the owner's host
- Verifies: REQ-RUN-051, REQ-RUN-058, REQ-RUN-059
- Given: the deployed stack with `version_tiny` llama3.2 and `structured_memory` on, gemma4:12b-it-qat loaded
- When: the owner sends `/tiny!`, confirms, and writes "I live in Graz."
- Then: `ollama ps` shows llama3.2 and no gemma4 model, the header shows llama3.2, the answer comes, and the Memory tab gets at most the record "lives in Graz"
- And: after `/light!`, `ollama ps` shows gemma4:12b-it-qat and no llama3.2
- And (CPU step, D-811 (2)): with `"num_gpu": 0` in `llm_options_tiny` of `deploy/setup_cfg.local.json` and MIA restarted, `/tiny!` and one message with `structured_memory` on leave `ollama ps` showing llama3.2 at `100% CPU` and no gemma4 model; the local setting is removed afterwards

### INFO-MEM-TINY – memory_write on MP-tiny beside MP-light (informative)
- Verifies: – (feedback for the owner, D-810 (5); no pass or fail)
- Given: the 21 dev cases of `specs/mia/eval-drafts/memory_sample.jsonl` (owner-labelled, T-04), 3 repeats, MP-light and MP-tiny
- When: `tools/memory_dev_run.py` runs once per pin
- Then: both per-case tables and totals are written beside each other into the implementation log; the holdout is not read
