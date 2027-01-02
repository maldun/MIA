# Explore note: a second model server behind IF-103 (llama.cpp), 2026-12-29

Status: Draft, by the agent after the owner's request in chat; belongs to G-V4.CHATPIPE as a planned slice (owner 2026-12-29); no requirement, no ID allocated. Read-only research plus one throw-away measurement on the host; nothing was changed in the product.

## Question
Models that do not fit the 16 GB card (MP-full, gemma4:26b, 17.1 GB file) run in Ollama split by layer and are slow. llama.cpp can keep the attention on the GPU and the expert blocks of a mixture-of-experts model on the CPU. Does that pay off here, and what would it change in our interfaces?

## Measurement (host: RX 7800 XT 16 GB, Ryzen 9 5900X; throw-away, same prompt, context 4096, 200 tokens, temperature 0)
Scripts and raw log in this folder: `bench_llama.py`, `sweep_moe.sh`, `sweep.log`. llama.cpp = image `ghcr.io/ggml-org/llama.cpp:server-rocm` (new on the host, 23.5 GB), reading the GGUF files that Ollama already holds (no model pulled). One runtime at a time; Ollama had no model loaded.

| Model | Runtime | Generation | VRAM |
|---|---|---|---|
| gpt-oss:20b (13.8 GB, fits) | Ollama | about 90 tok/s | 12.7 GB |
| gpt-oss:20b | llama.cpp, all layers on the GPU | about 99 tok/s | – |
| gemma4:26b (17.1 GB) | Ollama (another session, loaded machine, 2026-12-29) | 10.5 tok/s, 80 % GPU / 20 % CPU | – |
| gemma4:26b | llama.cpp, all experts on the CPU (`--n-cpu-moe 30`) | 18.5 tok/s | 4.8 GB |
| gemma4:26b | `--n-cpu-moe 18` | 25.5 tok/s | 10.4 GB |
| gemma4:26b | `--n-cpu-moe 14` | 30 tok/s | 12.2 GB |
| gemma4:26b | `--n-cpu-moe 10` | 36 tok/s | 14.0 GB |
| gemma4:26b | `--n-cpu-moe 6` | not run: 15.8 GB, no room for the desktop (cap 14.8 GB) | 15.8 GB |

(VRAM includes about 0.8 GB used by the desktop.) Reading: for a model that fits, the gain is about 10 %; for gemma4:26b it is about 3.4 times at 14 GB of VRAM with the desktop left alone. Not measured: answer quality (same weights, same quantisation, so it should hold, but the chat templates differ), a like-for-like Ollama run of gemma4:26b on this exact prompt, long contexts, and the CPU load while it runs.

gemma4:26b in the GGUF header: 30 layers, 128 experts per layer, 8 used per token (Gemma 4 26B A4B). llama.cpp stores the experts of a layer as one stacked tensor, so the unit to place is the expert block of a whole layer (`--n-cpu-moe N`, `--cpu-moe`, or a regex with `--override-tensor`); single experts cannot be placed, and which experts are used changes with every token. Ollama has no switch for this.

## What the app depends on today
- **IF-103 (model server, v0):** one operation `chat(messages, schema, model, options)` returning message, model, tokens in and out; errors `unreachable`, `timeout`, `bad_output`. It names Ollama as provider (`ext:ollama`); mock and contract suite exist (`tests/helpers/mocks/if_103_model_server_http.py`, a fake of `/api/tags`, `/api/ps`, `/api/show`, `/api/pull`, `/api/chat`, `/api/generate`).
- **Ollama-specific calls in this repo:** `communicator.py:238` (`generate keep_alive=0` to unload), `communicator.py:257` and `web_app.py:207` (`chat` with `format=schema`, `options`, `think`, `keep_alive`), `ollama_remote.py` (`list`, `pull`, wait for the server), `deploy/preflight_agent.py` (P2 `/api/tags` for the pinned models, P4 `/api/ps`), `deploy/up.sh`, about ten `tools/*.sh` that check the pin digest through `/api/tags`, and about ten Python tools and tests with `ollama.Client`.
- **MIA-Kokoro (other repo):** `pipeline_model.py` wraps an Ollama client (`TurnClient`: `chat`, `generate`, one turn at a time). Not read in full.
- **Pins:** MP-light, MP-full, MP-tiny in `eval-spec.md` are Ollama names plus Ollama digests; REQ-EVAL-001 records the pin digest in every run header; the smoke and eval scripts compare it with what the server really holds.

## What would change with llama.cpp
| Today (Ollama) | llama-server | Consequence |
|---|---|---|
| `/api/chat`, `format=schema` | `/v1/chat/completions`, `response_format` with a JSON schema | one adapter for the chat call; bad_output stays the consumer's check |
| `options.num_ctx` per call | `--ctx-size` at server start | context becomes a property of the running server, not of a call |
| `think`, `keep_alive`, `generate keep_alive=0` | none | unloading means stopping the process; the model stays loaded otherwise |
| `list`, `pull`, `/api/tags` digest | none; the model is a GGUF file given at start | the pin needs another identity (file hash) and `prepare` another meaning |
| several models, loaded on demand | one model per process | two models at once = two servers or a swap proxy; the existing turn lock (one request at a time, CON-2) still holds |
| layer split chosen by Ollama | `--n-cpu-moe`, `-ngl` at start | the best value depends on the card (14 GB of 16 GB here); it is a setting of the deployment, not of the app |

## Options
1. **Stay on Ollama.** No change; gemma4:26b stays at about 10 tok/s and keeps spilling onto the CPU. Models of 14 GB or less (gpt-oss:20b, gemma4:12b) are unaffected.
2. **Seam with two backends** behind IF-103 (v1): the same `chat` and a presence-and-identity check, Ollama and llama.cpp adapters, a setting names the backend and its server address. The three call sites and `ollama_remote.py` move behind it; Kokoro's `TurnClient` needs the same. MP-full gets a llama.cpp pin.
3. **Replace Ollama by llama.cpp** everywhere. Largest change (pins, digest checks, scripts, container, the Open WebUI side); not recommended before option 2 has run.

## Open questions for the owner
1. Is the gain for MP-full worth a new part (container image of 23.5 GB, a second runtime, a swap or second server)? MP-full is not used for criteria today (eval-spec: "does not fit").
2. Pin identity: keep the Ollama digest for Ollama pins and add the GGUF file SHA-256 for llama.cpp pins, or one scheme for both?
3. Context: Ollama takes `num_ctx` per call; llama-server fixes it at start. Is a fixed 8192 per server acceptable (REQ-BE-062 bounds the input to half of it)?
4. One server per model, or a swap proxy? OLLAMA_MAX_LOADED_MODELS=1 already reloads on every switch (130 to 220 s cold).
5. Scope: Kokoro's `pipeline_model.py` belongs to the other repo; the seam is a joint change there.
6. IF-103 is a frozen contract with protected mock and contract suites: v1 needs an amendment (and the preflight and smoke checks that read `/api/tags`).

## Before any plan
Quality check on a small eval set (same prompts on both runtimes, MP-light as control), a long-context run (4096 to 8192 tokens, where the CPU experts matter most), CPU load and temperature during a run, and a read of `pipeline_model.py`. Per CLAUDE.md this note is the report; a new runtime, image and interface version are not started without your decision.

## Owner's answers (chat, 2026-12-29); not yet logged as D-numbers (no block for this topic)
- Option 2 chosen: a seam with two backends (Ollama, llama.cpp) behind IF-103 v1. Question 1: yes, the gain for MP-full is worth a new part. Question 5: the work belongs mostly in MIA-Kokoro (`pipeline_model.py` and the model-server client), with small changes here (setup, preflight, pins). Question 6: go, an IF-103 v1 amendment is to be drafted.
- Questions 2 to 4 were asked back; the agent's answers below are proposals for the owner to confirm.
  - **Pin identity (simplest):** a pin keeps its name and gets two fields, `backend` and `digest`; the digest is whatever that backend reports (Ollama: the digest of `/api/tags`; llama.cpp: the SHA-256 of the GGUF file, computed once at start). Each adapter answers one question, "does the server hold the pinned model", so scripts stop reading `/api/tags` themselves. Existing pins stay valid unchanged.
  - **What a fixed context loses:** a different `num_ctx` per call (today every call uses 8192, so nothing in use); a larger window for one call would need a restart or a second server; the KV cache is allocated up front; no `keep_alive` / unload, so the card stays occupied until the server stops (relevant for the desktop and the GPU hang noted before); `think=False` has no direct switch and needs the chat-template setting checked; Open WebUI keeps using Ollama only.
  - **Swap:** not hard, but both backends share one 16 GB card, so a hand-over is needed in any case (unload on the Ollama side, stop or start `llama-server`). Own code: a small process manager in Kokoro (start, wait for health, stop the previous one, one request at a time as now), about 150 to 250 lines plus tests; loading 17 GB costs about the same as Ollama's cold load (1 to 3 min). Ready-made: the `llama-swap` proxy does this, but it is a new dependency (needs approval). Proposal: first version without swap, one `llama-server` for MP-full started by the setup, the other pins stay on Ollama, and the owner or the setup hands the card over; add swap only if the hand-over hurts.
