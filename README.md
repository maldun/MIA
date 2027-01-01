MIA - MIA Is not an Assistant
==============================

    Copyright (C) 2024  Stefan Reiterer

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <http://www.gnu.org/licenses/>.

Attempt to create my own virtual assistant. This project can be seen as long term and evolving.
It is not the goal to make state of the art algorithms, but to deepen my understanding of machine learning, by trying out to automate everyday tasks, and machine communication. It's also fun
to have your own virtual waifu ....

Installation
==================

Prerequisites:
--------------

- Python 3.12 (the only version MIA runs on, D-63; kokoro-onnx needs below 3.14). Nothing needs `torch` any more: the voice is Kokoro on onnxruntime with a small voice effect, RVC voice conversion and Coqui TTS were removed in October 2026 (`git log` has them)
- rocm/cuda (works with CPU but slow....)
- docker/podman
- (Tested on Fedora 40; should work on other systems though)
- Some mp4 files for expression of feelings (set in expressions.json; can be extended shortened as needed)
- background .jpg file of your choice (into `templates/static/background.jpg`).
(I made my own with blender and collected other stuff, but I don't share due to copyright reasons. Private use is one thing, publishing another ..., but the internet is full of fun stuff so go ahead.)

### Create virtual environment (example)
- `python3.12 -m venv <venvfolder>/mia`
- `source <venvfolder>/mia/bin/activate`
- `python -m pip install --require-hashes -r requirements.lock` (web app, chat, research, the Kokoro voice with the effect and the PostgreSQL driver; no torch)
- The research core (graphs, pipelines, skills, run log) is the package `mia_kokoro` of its own repository, [MIA-Kokoro](https://github.com/maldun/MIA-Kokoro) (MPL-2.0). The lock install fetches the one commit that `requirements.txt` names; a move to another commit is recorded in `specs/mia/core-version.md`.

### GPU for Ollama (Fedora, AMD; Ollama brings its own GPU runtime in its container, the host needs the driver and the device access):
- `sudo usermod -a -G video $LOGNAME`
- `sudo dnf install rocminfo`
- `sudo dnf install rocm-opencl`
-  `sudo dnf install rocm-clinfo`
- `sudo dnf install rocm-hip`


### Kokoro TTS (the voice; the packages are in `requirements.txt`):
- `bash tools/fetch_kokoro.sh` downloads `kokoro-v1.0.onnx` and `voices-v1.0.bin` from https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 into `voice/models/kokoro/` and checks their SHA-256 (by hand: the same two files into that folder)
- Compare voices and effect presets with `python voice_lab.py` (writes samples to `voice/samples/lab/`)

### Clone
- `git clone https://github.com/maldun/MIA.git`
- Go into MIA folder
- Install the packages of `requirements.lock` (`python -m pip install --require-hashes -r requirements.lock`); `requirements.txt` names the direct ones

### Running as a service (podman compose)
MIA with Ollama, SearXNG, the graph page, an HTTPS front and PostgreSQL as containers with one command (`deploy/up.sh db`), including the zipped 3D character (`deploy/up.sh character <zip>`): see `deploy/README.md`.

### Looking at what MIA did
`python tools/run_explain.py list | show | explain | cost | problems | diff | export | call | reproduce` reads the run log (`data/runs`) and the content store (`data/store`): `show` prints a run as a graph within a token budget, `explain` leads a sentence of an answer back through claim, quote, page and search to the query, `diff` compares two runs, `reproduce` repeats a run offline from its recording and says whether it came out the same (a change of code, prompt or library that changes what a run does shows up as a divergence). Prompts, answers and pages are kept for the tasks but not for the chat (`store_chat_texts`).

### Scholarly sources (research, phase 1; no chat command yet)
`python tools/scholar_check.py "your query" --until 1999-12-31 --retraction` searches OpenAlex, Crossref, PubMed and arXiv (Semantic Scholar only with `semantic_scholar_key`, its free pool is rate-limited), merges duplicates, applies the date cut-off strictly, looks up retraction notices at Crossref and shows the trust class of every work. Only the query leaves the machine (no e-mail address unless you set `scholar_email`, which gives you the faster "polite" pools of OpenAlex and Crossref). The trust numbers are in `library/source_trust.json`; your own changes go in `data/source_trust.json`. Design and status: `ui/REQUIREMENTS_RESEARCH.md`, sources: `ui/RESEARCH_FINDINGS.md`.

### Bibliography
The papers, data sets and tools behind MIA's benchmarks and concepts are listed in [BIBLIOGRAPHY.md](BIBLIOGRAPHY.md), with the design note that discusses each of them.

### Known flaws in what MIA delivers
`python tools/flaw_check.py` asks the public service [OSV](https://osv.dev) about every delivered third-party part: the packages of `requirements.lock`, the pip of the image, the vendored web libraries and the libraries built into them. It sends only each part's name, version and ecosystem, runs only when you run it and needs nothing to install. It names each flaw with the version that removes it, and what it did not check (the parts inside vis-network, the Godot engine of the character page, the native libraries inside Python packages, the Python interpreter, the system packages of the images). Exit status: 1 a flaw was found, else 2 a part was not checked or a list cannot be read, else 0. `--json` prints the report as one object.

### Configuration
- The real configuration of a machine is `setup_cfg.json`. It is **not in version control** (a deployment on another machine would otherwise fight with the one in git at every commit). The tracked template is
  `setup_cfg.example.json`: it lists every option (108 at the moment; the values are those of the development machine, adjust paths, models and ports). On the first start `python -m MIA` copies the example to
  `setup_cfg.json` and says so; after that only your file is read. When a new version of MIA brings new options, they appear in the example; a test (`tests/test_config.py`) keeps the example complete.
  Two options mean something different when they are *present*, so they are not in the example: `editor_token` and `chat_token` (see below).
  After an update, MIA warns at start about the options of the example that neither your `setup_cfg.json` nor its local file `setup_cfg.local.json` has yet, and `python config.py` lists them too (both only report; the defaults apply until you add them).
- Configure setup_cfg.json to your liking (the list below describes the options; "optional" options are in the example with their default):

    - "name":"ollama", (docker name)
    - "docker":"docker", (docker executable e.g. podman as alernative; Fedora symlinks podman)
    - "port":11434, (ollama port)
    - "ollama_host":null, (optional: full URL of Ollama, e.g. "http://ollama:11434", instead of address/port; for a compose stack or another machine)
    - "ollama_pull":true, (false: do not pull missing models on an Ollama that MIA does not manage; the environment variable MIA_OLLAMA_HOST overrides ollama_host)
    - "ollama_managed":true, (false: MIA does not start the Ollama container; it waits for it ("ollama_wait" seconds) and pulls missing models through its API; see deploy/README.md)
    - "version":"gemma4:26b", (ollama model)
    - "llm_options":{"num_ctx":8192}, (ollama model options, e.g. context size)
    - "version_light":"gemma4:12b-it-qat", (optional: smaller model; switch with /light! and back with /full!, e.g. if the GPU is needed for other programs)
    - "llm_options_light":{"num_ctx":8192}, (options of the light model)
    - "version_tiny":null, (optional: a tiny model, e.g. "llama3.2", for times of low load; switch with /tiny! and back with /light! or /full!; null = none. Chat turns and memory_write then run on it, the other skills keep their pinned models)
    - "llm_options_tiny":{"num_ctx":8192}, (options of the tiny model; `{"num_gpu": 0}` keeps it off the GPU, it then runs on the CPU)
    - "keep_alive":"30m", (how long the model stays loaded after a request; avoids cold starts, e.g. for the hourly time check)
    - "think":false, (thinking mode of the model; leave out for model default)
    - "mode":"rocm", (gpu of Ollama: "rocm" (AMD), "nvidia" (needs nvidia-container-toolkit with CDI, see deploy/compose.nvidia.yaml) or "cpu")
    - "timeout":3, (pause in seconds before the character returns to the idle expression)
    - "character_dir":"ui/godot/build/web", (optional: folder with the web export of the 3D character, see ui/README.md)
    - "https_port":8586, (optional: `python -m MIA` starts an HTTPS proxy on this port in front of the web app, see "Access from other computers")
    - "host":"0.0.0.0", (optional: address the web app listens on; default all addresses, i.e. localhost and LAN)
    - "shutdown_pause":1.0, (optional: seconds between the shutdown steps, see "Stopping MIA")
    - "presets_dir":"data/presets", (optional: folder with the expression presets of the character, one json file per preset, shared by all devices; filled with the default presets on first use)
    - "gestures_dir":"data/gestures", (optional: gestures made with the gesture editor, one json file per gesture, shared by all devices like the presets; changing them needs the same token)
    - "editor_token":"a secret", (optional: the token that changing presets in the expression editor needs; reading is open. If the key is missing, a random token is created on the first start in `data/editor_token.txt` (not in version control) and printed when MIA starts; "" switches the token off)
    - "background_dir":"backgrounds", (optional: folder with background pictures for the character, see backgrounds/README.md)
    - "background_image":"room.jpg", (optional: picture shown at the start, default: the first one)
    - "web_port":8585, (port for web-app)
    - "address":"localhost", (adress)
    - "protocol":"http", (web protocol used for site)
    - "kokoro_opts":{"voice":"af_heart","speed":1.0,"lang":"en-us"}, (kokoro settings; "model" and "voices" paths can be set too)
    - "sentence_pause":0.3, (extra pause in seconds between spoken sentences)
    - "cpu_threads":4, (optional, off by default: at most this many CPU threads for the speech process (onnxruntime for Kokoro, numpy) and for Ollama's runner (`num_thread`); without it (or 0) every library uses all cores. A lower number puts less load on the CPU at the price of slower speech. An explicit "num_thread" in "llm_options" wins. After changing it the first request reloads the model once.)
    - "tts_warmup":true, (optional, on by default: renders a short sentence at the start, so that the first answer is not the slowest)
    - "voice_effect":"anime", (optional, off by default: a simple voice changer on the Kokoro audio (it replaced the RVC voice conversion): about 100 times faster than speaking and without the artifacts of a trained voice model. Presets: `anime` (pitch +5 semitones, formants +13%, a little sparkle), `anime_robot` (the same with flatter intonation, ring modulation and a metallic resonance), `robot` (monotone, ring modulation, lo-fi), `tiny` (+8 semitones, formants +22%), `off`. Single settings can be changed: `{"preset":"anime","pitch_semitones":7,"formant_shift":1.18}`; all settings are described in `voice_effects.py` (pitch_semitones, formant_shift, pitch_range 0 = monotone, ring_hz/ring_mix, comb_ms/comb_mix, bitcrush, sparkle_db). A typo stops the speech server with a message. Compare with `python tools/tts_benchmark.py --no-rvc --effect anime --save <folder>`; measured on a Ryzen 9 5900X: 0.84 s per sentence and real-time factor 0.28 (Kokoro alone) against 3.0 s and 1.03 with RVC)
    - "chat_log":"data/chat_log.jsonl", (optional: the conversation as the chat page shows it, one JSON object per line; separate from MIA's memory, so dreaming does not touch it. Stays on this machine; delete the file or use the "clear" API to remove the history)
    - "chat_log_max_messages":10000, (optional: the oldest messages are dropped above this number)
    - "behaviours_file":"library/behaviours.json", "persona_file":"data/persona.json", "reputable_trust":0.6, (optional: the list of behaviours users can vote on, the shared persona text of the chat, and the trust from which a source makes an answer a fact)
    - "structured_memory":false, "memory_budget_tokens":400, (optional: records of facts, preferences and commitments from what users write, kept in the memory table and added to the system message when they match the question; needs the light model, so keep it off when the chat runs on the full model on a 16 GB card)
    - "store":"files", (optional: where the Graph app reads and keeps graphs through IF-104 v2: "files" (default) is the data folder of the accounts (`accounts_dir`), "database" is PostgreSQL at `MIA_DATABASE_URL` (needs `requirements-db.txt`; the image has it); any other value stops the start)
    - "copy":"data/graph-copy", "autosync":false, (optional: a folder holding a copy of the live store named by "store"; MIA then reads the graphs from the copy, saves still go to the live store, and `GET /api/v2/store` says `shown: copy` and how far the copy lags. With "autosync":true MIA syncs the copy from the live store at its start and at an orderly stop; a live store that does not answer is one line "sync not run" in `mia.log`, and MIA goes on with the copy. A relative folder is taken from MIA's folder. A copy of a newer format than this MIA knows is not read: MIA reads the live store and says so in `mia.log`. By hand: `python -m MIA.migrate lag --data DIR --copy DIR`, the same with `sync`)
    - "chat_queue":1, (optional: how many messages may wait while MIA is answering; more are refused with a hint)
    - "chat_rate_per_minute":10, (optional: messages per minute and connection, 0 = no limit)
    - "chat_token":"a secret", (optional: token for deleting the conversation over the API; default is the editor token)
    - "moods_file":"moods.json", "mood_hold_minutes":10, (optional: the phrases of the mood line (edit them to match MIA's personality) and how long a mood stays after the last answer)
    - "expression_model":"gemma4:12b-it-qat", "expression_temperature":0.7, "feedback_log":"data/feedback_log.jsonl", (optional: expressions from a description in the expression editor. The model defaults to the one MIA is using right now (same options, so Ollama does not reload anything); the log keeps what you kept, edited or rejected, and is used as examples in later requests)
    - "tailscale":true, "public_hosts":["mia.example.ts.net"], (optional, off by default: publish MIA in your tailnet at start with `tailscale serve`; `public_hosts` are more host names pages may be loaded from. The tailnet name of this machine is found automatically if Tailscale is installed)
    - "gfx_version":null, (HSA_OVERRIDE_GFX_VERSION for the Ollama container; leave null: an RX 7000 card such as the RX 7800 XT runs natively, and the old 11.0.0 override caused GPU hangs on it)
    - "history_file":"memories.json" (MIA's memory)
    - "search_backends":["searxng","duckduckgo"], "searxng_port":8590, "searxng_url":null, "searxng_autostart":true, (the web search of the research: backends in order, the SearXNG port (the same key is read by `tools/searxng/run.sh`) or its full address for another machine, and whether MIA starts the existing container `mia-searxng` at launch when SearXNG does not answer; see ui/README.md "Core, phase 5j")
    - "search_results":8, "search_results_shown":5, "web_timeout":[5,15], "web_max_bytes":2000000, "web_max_chars":30000, (how many results a search keeps and `/search` shows; connect and read timeout in seconds; the largest page body and the longest page text the fetcher takes)
    - "reader_docling_seconds":120, (how many seconds Docling may take to read one PDF before pdftotext reads it; a whole number of at least 10, anything else stops the start)
    - "char_limit_ctx_name":50, "graph_id_max_chars":64, (the graph page: after how many characters a step label is shortened (answered by `/api/v2/me` as `limits.label_chars`), and the most characters of the ID of a graph created with "New graph"; each a whole number of at least 10, the second at most 80, anything else stops the start)
    - "research_pipeline":null, (the pipeline of the library that `/lookup` (formerly `/research`) runs; null = the one the skill `research` names, now `research.escalate@1`)
    - "scholar_backends":["openalex","crossref","pubmed","arxiv"], "scholar_results":10, "scholar_email":null, "semantic_scholar_key":null, "scholar_cache_dir":"data/cache/scholar", "scholar_cache_days":7, (scholarly sources for the literature review: which ones, results per source, an optional e-mail address for the polite pools of OpenAlex and Crossref (nothing is sent if null), a key for Semantic Scholar (its free pool is rate-limited, so it is off by default), where answers are cached and for how many days)
    - "source_trust_file":"data/source_trust.json", "review_budget":{"screen":40,"read":10,"calls":150,"tokens":400000,"seconds":60,"api_requests":80,"checkpoint_every":10}, ("review_domain_experts": how many experts of subfields take part in a literature review, 0 = none (the fixed roles planner, collector and source expert, with one generalist), 1 = the main field, k = plus the k-1 most relevant related fields; "review_role_models": a model of its own for a role, e.g. {"source_expert": "gemma4:26b"}, empty = all roles use the same model) (your changes to the trust table of sources; the limits of a literature review: it starts with one slice of `seconds` (60), stops when a limit is used up, gives an intermediate report with a recommendation and goes on only when you say continue, which adds another slice; it also stops for a report after `checkpoint_every` sources)
    - "sandbox_backend":"auto", "sandbox_degrade":false, "sandbox_image":"localhost/mia-sandbox:1", (where scripts of the checks run: bubblewrap or podman, chosen per operation when "auto"; "none" inside a container (no script sandbox, deploy/README.md); whether a weaker sandbox may be used when the strong one is missing; the image of the podman sandbox, `tools/sandbox/build_image.sh`)
    - "skills_dir":"skills", "library_dir":"library", "user_library_dir":"data/library", "library_index":"data/library.sqlite", "runs_dir":"data/runs", (the skills, the library of nodes and pipelines (shipped and your own), its index and the run log)
    - "chat_token", "editor_token": (not in the example, because their presence changes the behaviour: `editor_token` set to a text is the token for the expression editor, `""` switches the check off, missing = a random token in `editor_token_file`; `chat_token` defaults to the editor token)
    - "editor_token_file":"data/editor_token.txt", (the file with the random editor token that is made at the first start when "editor_token" is not set)
    - "files_dir":"data/files", "files_max_bytes":1073741824, "files_max_total_bytes":53687091200, (the files volume: the folder tasks put generated files into (a report as .md and .tex), the largest file in bytes (1 GiB) and the largest volume in bytes (50 GiB); MIA never deletes a file there)
    - "model_classes_file":"data/model_classes.json", (whether a model is local or paid, per model name; a model not in the file that does not run on this machine is asked about once)
    - "review_answer_seconds":1800, (how long a running review waits for your answer to its question; no answer in time counts as "no")
    - "skill_options":{}, (optional: other defaults for the options of a task, {task id: {option: value}}; `{}` keeps the defaults of the skills)
    - "workflow_speak":true, "workflow_speak_tasks":{}, (whether the tasks that run beside the chat (/lookup, /review, workflows) speak what they have to say; `workflow_speak_tasks` overrides it for single tasks, e.g. {"review": false}; the chat answers are always spoken)

- The character on the page is a 3D model (Godot web export, see `ui/README.md`). Build it once with `ui/tools/build_web.sh`; MIA serves it under `/character/` and shows it in the page. It replaces the old pre-rendered videos.
- Configure expressions.json: every expression has a `preset` (expression of the character, see `ui/godot/presets/library.json`; default: the expression key itself), the spoken `text` and the `voice` clip (`null` = no voice clip yet).
- Set the emotions and the expressions associated with it in emotion_map.json. When the AI provides an emotion the character makes the proper expression (face, arm gesture) and the voice clip is played. The mouth moves while MIA's voice plays. **Important** The example should be the minimal set of emotion. Don't remove one of them! Emotions can be added: the prompt for the AI is built from this file (new expressions need a preset with the same name or a `preset` entry).
- What MIA's voice says (`speech_text.py`): the text for the speech is filtered. Text in single asterisks (`*smiles*`) is an expression or action and is **not spoken**
  (MIA's prompt tells the model to use it only for that, and never for emphasis); `**bold**`, `_italic_`, headings, lists, quotes, code, tables and links lose their marks
  (link texts stay, URLs and images are dropped). MIA is told to write "times" for multiplication; as a safety net `2*3` and `2 * 3` between numbers are read as "2 times 3". While an answer is still streaming, an action that is not closed yet is held back as well. The chat page still shows the full
  text. The rule is part of the calibration message (`EMOTION_QUESTION` in `communicator.py`); it reaches the model at the next start (calibration runs at every start).
- Some configurations are found in `constants.py` which can be adjusted like textbox settings.
    - CFG_FILE = "setup_cfg.json" (cfg file to use)
    - LOG_FNAME = "mia.log" (log file)
    - TEXT_COLS = 60
- Generate expressions with `python -m python3.10 -i speak.py setup_cfg.json expressions.json --generate`
- Add Optional: add favicon.ico in templates/static, Add intro_sound (.wav). to setup_cfg.json.

    
- First time: go into the MIA folder and run `install_lama.py setup_cfg.json -f`. The docker will start. You can chat a little and then exit with `/bye`.

Usage:
===================

- Start: Activate virtual env and start: `python -m MIA`.
- Open Webbrowser on `localhost:<web_port>`
- *Hint*: KDE has a web browser plugin as desktop app ...

Expression editor:
===================

The link "Edit expressions" in MIA's page (or `/character/?editor`) opens the character with the slider editor: one slider per shape key
(eyes, brows, mouth, head, other), a filter, load / reset / save as new / overwrite / rename / delete. Presets are saved on MIA's server
(`presets_dir`), so a preset made on the phone is there on every other device a few seconds later. Presets that MIA's emotions use
(`expressions.json`) cannot be deleted or renamed by accident. Changing presets needs a token: MIA creates one on the first start (`data/editor_token.txt`, readable only by you) and prints it when it starts;
the editor asks for it once per device and remembers it in the browser. `"editor_token"` in `setup_cfg.json` sets your own token, `""` switches it off.
Without the server the character uses its bundled presets.

Stopping MIA:
===================

Ctrl+C in the terminal, the commands `/break!` and `/goodnight!` (the latter lets MIA dream first) and SIGTERM all lead to the same orderly shutdown:
MIA saves its history, closes the database, stops the HTTPS proxy and then the speech process, one step after the other with a pause of `shutdown_pause` seconds in between.
The helper processes run in their own session, so Ctrl+C reaches only MIA. Before, everything was signalled at the same instant and the commands killed the whole process group.
A helper that does not end within 10 seconds is killed. The Ollama container keeps running.

Access from other computers or phones (HTTPS):
===================

The 3D character only runs in a *secure context*: on `localhost` or over HTTPS. Opening `http://<lan address>:<web_port>` from another device
(or on this computer via the LAN address) fails with a message that HTTPS is needed.

- On this computer use `http://localhost:<web_port>`.
- For other devices set `"https_port":8586` in `setup_cfg.json` and install `openssl` and `socat` (`sudo dnf install openssl socat`).
  `python -m MIA` then starts an HTTPS proxy together with MIA (and stops it with MIA) and prints the addresses:
  `https://<lan address>:8586` (also `https://localhost:8586`). A self-signed certificate is created in `ui/certs` on the first start.
- Use the HTTPS port only with `https://`: `https://localhost:<web_port>` does not work, the web port speaks plain HTTP.
- The browser warns once about the certificate (Advanced > continue). Import `ui/certs/mia.crt` as trusted certificate to avoid that.
- Without MIA the proxy can be started by hand: `ui/tools/https_proxy.sh 8586 127.0.0.1:<web_port>`.
- From outside the home network (optional, not needed at home) use Tailscale, which gives a trusted HTTPS address inside your tailnet without opening any port:
  install it (`curl -fsSL https://tailscale.com/install.sh | sh`, `sudo tailscale up`), turn on MagicDNS and HTTPS Certificates in the Tailscale admin console
  (the machine name then appears in public certificate logs), and run `ui/tools/remote.sh up` (or set `"tailscale": true` in `setup_cfg.json` and MIA does it at start
  and stops it at the end). The address is `https://<machine>.<tailnet>.ts.net/`; `ui/tools/remote.sh status|down` show and stop it. Never use `tailscale funnel` (public).
  Everyone in your tailnet can then open the chat (there is no login); presets, expression generation and "clear history" still need the editor token.
  Set `"host":"127.0.0.1"` to listen on this computer only (then the LAN HTTPS proxy no longer works). Not tried against a real Tailscale here; the commands are from Tailscale's docs.
- Special Commands:
    - /dream! : MIA summarizes her memories and a new chat is started based on this summy.
    - /goodnight! : shuts down MIA and let her dream
    - /break! : shuts down MIA (service). Re-Start where you left of, so itś like she is on break.
    - /light! : switches to the light model (`version_light`) and unloads the full one, to free GPU memory for other programs.
    - /full! : switches back to the full model.
    - /tiny! : switches to the tiny model (`version_tiny`) and unloads the model before; /light! or /full! switch back.


Programm Structure
==================

- Ollama Container running as service.
- speaker Server: Handles TTS requests via socketserver.
- memories.json: Memory of MIA, shouldn't be too big even after longer time.
- webapp: Flask app to handle communication with Computer
- HTML Site: Web interface.
- media files for expressions and background.

```
MIA ..> LLM Server <---
 |         |          |
 |         v          |
  ...> Speak Server   | 
 |         |          |
 |         v          |
  ...> Web App <----------> media
  
( ...> : Starts; ---> communicates with)
``` 
Tasks
=====

- Communication: Communication with the user
- Expression of feelings
- Talking with the user (via TTS)

Notes
==================
- It may be necessary to reset before if docker makes problem ... e.g. with podman do `podman system reset`
- Options of the removed engines (`tts_engine`, `tts_model`, `tts_device`, `voice_model`, `voice_sample`, `rvc_*`) in an older `setup_cfg.json` are ignored; `"rvc_enabled": true` or a `tts_engine` other than `kokoro` stops the start with a message that says what to change.
- AMD cards: set `HSA_OVERRIDE_GFX_VERSION` (`gfx_version`) only if ROCm does not know your card; an override that names another chip can hang the GPU.
- Downloads of bark can be faulty re-download fine_2.pt manually if you want to use bark for tts.
- This is tested for my setup. When other test it and hare intall notes I am happy to share them.
- Check if browser allows autoplay of sound files.

ToDo 
=====

- improve performance of TTS
- Make Package
- Make better input field.
- zip memories or find another way (let the LLM extract for example)

### Voice clips: greeting at startup and "Hey, listen!"

The old "How can I help you?" intro is gone. In `setup_cfg.json`:
- `intro_sounds`: clips of which one is picked at random when a page loads (`Navi_Hello1`, `Navi_Hey1`). `intro_sound` is only the fallback when none of them exists.
- `attention_sounds` and `attention_chance` (0..1, 0 = never): before MIA starts talking on her own (the hourly time update) she calls out with one of these (`hey_listen`, `Navi_Hey1`) with that chance.
Missing files are skipped. Add your own clips to either list.
