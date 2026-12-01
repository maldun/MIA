# Requirements of G-V4.TINY (node N-2.4.1 Pipeline runner)

**Moved at the merge 2026-11-29:** the node files of N-2.4.1 (`requirements.md`, `test-spec.md`) are the source from now on; this file is the goal's record (A-282 is applied only there).

Draft by the agent, 2026-11-29, from FB-10 and D-810. They sit beside REQ-RUN-002 and REQ-RUN-003 (`specs/mia/nodes/N-2-backend/nodes/N-2.4-workflow-execution/nodes/N-2.4.1-pipeline-runner/requirements.md`) and move there at the merge, as the earlier subgoals' did. All are `Binding: fixed`: each is observable by the owner (command, answer, header, which model runs) or by the run record.

## Groups of G-V4.TINY
| Order | Group | What it covers | Review | Requirements |
|---|---|---|---|---|
| 1 | TY | The tiny profile and the command: own keys, switch, back, not configured, listed with confirmation, header, pulled at start, named in the run record | discuss – the owner sees the command, its answer and the header | REQ-RUN-050, REQ-RUN-051, REQ-RUN-052, REQ-RUN-053, REQ-RUN-054, REQ-RUN-055, REQ-RUN-056, REQ-RUN-057 |
| 2 | TM | Which tasks follow tiny mode: chat-following tasks and memory_write use it, skills keep their pins | discuss – decides which model answers what | REQ-RUN-058, REQ-RUN-059, REQ-RUN-060 |

### REQ-RUN-050 – The tiny model from its own keys
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: Where `version_tiny` is configured, the Pipeline runner shall offer a model profile `tiny` with the model `version_tiny` and the options `llm_options_tiny`.
- Rationale: FB-10 decision (3); `version_light` is the pin MP-light and must not be reused (handover 2026-11-29). The options go to the model server as written (plus `num_thread` from `cpu_threads`, as for the other profiles), so `"num_gpu": 0` keeps the model on the CPU.
- Parent: REQ-WFX-003, FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: with `version_tiny="tiny:3b"`, `llm_options_tiny={"num_ctx": 4096, "num_gpu": 0}` and `cpu_threads=4`, the profile `tiny` is (`tiny:3b`, {`num_ctx`: 4096, `num_gpu`: 0, `num_thread`: 4}) and the profile `light` is unchanged (exact)
- Verified by: TC-RUN-052
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### REQ-RUN-051 – Switch to the tiny model
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: When a user sends `/tiny!` and confirms, the Pipeline runner shall switch the model of all users to the tiny model and unload the model used before.
- Rationale: FB-10 decision (1); same behaviour as `/light!` (REQ-RUN-002, D-118 (2))
- Parent: REQ-RUN-002, FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: from the full profile, `/tiny!` gives the answer `Switched to tiny model (tiny:3b).`, the current model is `tiny:3b`, and exactly one unload (`generate(model="big:26b", keep_alive=0)`) was sent (exact)
- Verified by: TC-RUN-053
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### REQ-RUN-052 – Back from the tiny model
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: When the tiny model is active and a user sends `/light!` or `/full!` and confirms, the Pipeline runner shall switch to that model and unload the tiny model.
- Rationale: FB-10 OC-2; the owner asked for `/light!` or `/full!` as the way back
- Parent: REQ-RUN-002, FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: from tiny, `/light!` makes `small:12b` current and sends one unload of `tiny:3b`; from tiny, `/full!` makes `big:26b` current and sends one unload of `tiny:3b` (exact)
- Verified by: TC-RUN-053
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### REQ-RUN-053 – No tiny model configured
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: If a user sends `/tiny!` and no `version_tiny` is configured, then the Pipeline runner shall keep the current model and answer that no tiny model is configured.
- Rationale: the keys are optional (D-810 (4)); same answer form as `/light!` without `version_light`
- Parent: REQ-RUN-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: answer `No tiny model configured!`, the current model unchanged, no unload sent (exact)
- Verified by: TC-RUN-054
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### REQ-RUN-054 – `/tiny!` listed and confirmed
- Level: low-2   Subject: ConversationCore
- Group: TY
- Text: The ConversationCore shall list `/tiny!` among its commands with a description and with confirmation required.
- Rationale: D-810 (4): confirmation as for `/light!` (REQ-RUN-002, D-128 F5); the page's confirmation is generic over the list (`sendConfirmed`, `tests/js/confirm.test.mjs`)
- Parent: REQ-RUN-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the command list holds exactly one `/tiny!` entry, `confirm` true, a description of at least one word (exact)
- Verified by: TC-RUN-055
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### REQ-RUN-055 – The header names the tiny model
- Level: low-2   Subject: ConversationCore
- Group: TY
- Text: While the tiny model is active, the ConversationCore shall name the tiny model and the profile `tiny` in the chat status.
- Rationale: D-810 (4); the header shows `model` of the chat status (`ui/REQUIREMENTS_CHAT.md` line 75, 179)
- Parent: FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: after `/tiny!`, `chat_status` has `model` = `version_tiny` and `profile` = `tiny` (exact)
- Verified by: TC-RUN-056
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### REQ-RUN-056 – Pulled at start
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: When MIA starts with `ollama_pull` on and `version_tiny` configured, the Pipeline runner shall pull the tiny model if the model server does not have it.
- Rationale: D-810 (4), pulled at start like `version` and `version_light`
- Parent: FB-10
- Priority: Should
- Verification method: Test
- Acceptance criterion: with a fake server holding only `big:26b`, start pulls `small:12b` and `tiny:3b`; without `version_tiny` it pulls only `small:12b` (exact)
- Verified by: TC-RUN-057
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### REQ-RUN-057 – The run record names the tiny model
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: Where `version_tiny` is configured, the Pipeline runner shall list the tiny model with its digest in the environment of every run record.
- Rationale: a run on the tiny model must be traceable to its pin (13d run environment, `web_app._run_environment`, today `version` and `version_light`)
- Parent: FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: the model names asked for digests are `version`, `version_light` and `version_tiny`, in this order, each once (exact)
- Verified by: TC-RUN-057
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### REQ-RUN-058 – Chat-following tasks use the tiny model
- Level: low-2   Subject: TaskRuntime
- Group: TM
- Text: While the tiny model is active, the Pipeline runner shall run the chat turns, the time update and the spoken expression lines without their own `expression_model` on the tiny model with its options.
- Rationale: D-810 (2); these follow the current model today (`comm.version`, `comm.llm_options`)
- Parent: FB-10
- Priority: Must
- Verification method: Test, Inspection
- Acceptance criterion: after `/tiny!`, a chat turn is sent with model `tiny:3b` and the `tiny` options (exact); the expression and time-update call sites read the current model (inspection in Verify)
- Verified by: TC-RUN-058
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### REQ-RUN-059 – memory_write follows tiny mode
- Level: low-2   Subject: TaskRuntime
- Group: TM
- Text: While the tiny model is active, the Pipeline runner shall run the skill memory_write on the tiny model with its options.
- Rationale: D-810 (2): memory_write runs after every chat turn; on its pinned light model it would load gemma4:12b back onto the GPU after each message. Its quality on MP-tiny is informative only (D-810 (5)).
- Parent: FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: in tiny mode the model call of memory_write names `tiny:3b` and its options carry `num_gpu` 0 of `llm_options_tiny`; in light and in full mode it names `small:12b` as before (exact) (D-811 (1))
- Verified by: TC-RUN-059
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### REQ-RUN-060 – Skills keep their pinned models
- Level: low-2   Subject: TaskRuntime
- Group: TM
- Text: While the tiny model is active, the Pipeline runner shall run every skill other than memory_write on the model of the profile the skill names.
- Rationale: FB-10 "the skills keep their pinned models"; their eval criteria are measured on MP-light. Includes the digest of a skill run (`skill_digest.py`, profile light).
- Parent: FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: in tiny mode the first model call of the skill summarize (profile light) names `small:12b` (exact)
- Verified by: TC-RUN-060
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29
