# IF-409 – Model access, v1

Owner (provider): the core (K-core)   Consumers: every agent (the runner inside the core, MIA's `Communicator`)   Decided by: N-0 (G-V4.KOKORO)   Mock complexity: 3 (the scripted model of the test suite)   Suite: `tests/acceptance/contract/test_if_409_model_access.py`   Status: Draft (A-321, step 4)

The one way to the model for everything that calls one: the runner's model steps and MIA's chat (owner, 2026-12-13, HLS Q-4: both use this port; the chat behaves as before). The provider behind it (Ollama today, IF-103) is not a dependency of the core: any object that meets `chat` below can be handed to the set-up. Shapes from the prototype (`pipeline_model.py`).

## Operations
| Name | Input | Output | Notes |
|---|---|---|---|
| `model.chat(messages, schema=None, model=None, profile=None, options=None)` | the messages, an optional JSON schema, an optional model name or profile name, call options | the answer text | `model` wins over `profile`; `profile` `current` or none means the current profile; `options` override the profile's |
| `model.chat_with_usage(…)` | as `chat` | `(text, {"tokens_in", "tokens_out"} or None)` | the counts as the server gave them; the runner counts them against the budget (REQ-RUN-008) |
| `profiles.lookup(profile)` | a profile name | `(model name, options)` or `None` | |
| `profiles.current()` | – | `(model name, options)` | |
| `profiles.switch(profile)` | a profile name | – | the model switch as an operation (the profiles come from the settings: `version`, `version_light`, `version_tiny` with their options) |
| `turns.acquire(kind)`, `turns.release()` | `kind` `chat` or `background` | – | one model call at a time: a chat call before a background call, the oldest first; the holder calling again does not wait for itself |
| `turns.waiting()` | – | `{kind: number waiting}` | |

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| the model server does not answer | `ModelServerUnreachable`, its message the plain sentence the user reads (REQ-RUN-003) | the turn is released |
| an unknown profile on `switch` | `ValueError` | the current profile is unchanged |

## Golden examples
1. Typical: a scripted model returns its text for `chat`; `chat_with_usage` returns the counts.
2. Failure: an unreachable server raises `ModelServerUnreachable` and the next call gets its turn.
3. Edge: a chat call that arrives while two background calls wait is served before them; a background call is never served before an older chat call.
