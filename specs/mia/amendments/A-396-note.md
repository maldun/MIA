# A-396 (G-V4.KOKORO): TC-KOK-021, what the core's model client sends

Proposed by the agent 2026-12-26. Status: proposed (the owner installs it).

**Why.** Of the planted defects of Verify F-2 (`goals/G-V4.KOKORO/defects/`), one was not caught: a change of the messages inside `mia_kokoro/pipeline_model.py` left TC-KOK-017 green. That check runs on a scripted model that stands where the model client stands, so nothing watched what goes to the model server.

**Change.**
| File | What |
|---|---|
| `tests/acceptance/kokoro/test_kokoro_client.py` | new check TC-KOK-021: the real client (`TurnClient` around `ollama.Client`) against a stand-in server on 127.0.0.1; nine calls and one streamed answer |
| `tests/acceptance/kokoro/client_requests.json` | the reference, recorded with `pipeline_model.py` of `23ba4011` (before the separation), `ollama` 0.6.3 |
| `tools/record_kokoro_client_requests.py` | the recording tool |
| `nodes/N-7-kokoro-core/test-spec.md` | TC-KOK-021 |
| `specs/mia/test-requirements.md` | TR-KOKORO-014 applies to TC-KOK-021 |
| `goals/G-V4.KOKORO/defects/` | the plant runs TC-KOK-021 too; the result table says 15 of 15 caught |

**Tried in a scratch clone.** The core at `7cf20eb` sends what the old client sent in all 10 cases. The check fails on the missed plant and on a fixed `think`, a dropped `keep_alive` and a dropped schema. `trace_check.py` 620, `goal_check.py` 544 and `decomp_check.py` 649 errors, as without the patch; `check_sysml_model.py` OK. One new warning (`scenario has no 'Verifies:' line`), as for the other KOK scenarios.

**Limits.** The check covers the core's client, not the arguments MIA's own code gives it (`web_app.py`: `keep_alive`, profiles), and no real model. An upgrade of the `ollama` library that changes the request bodies turns it red: then the reference is recorded again with the old client, by an amendment.
