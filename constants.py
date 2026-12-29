# the keys of the two models are the core's (mia_kokoro.constants): one definition, MIA reads them from there
from mia_kokoro.constants import MODEL_KEY, MODEL_LIGHT_KEY       # noqa: F401

CFG_FILE = "setup_cfg.json"
LOG_FNAME = "mia.log"

# time format
TIME_FORMAT = "%Y.%m.%d %H:%m:%S:"

# encoding
U8 = "utf-8"

# Textbox settings
TEXT_COLS = 75

# Important config keys for expressions
EXPRESSION_FILE = "expressions.json"
TEXT_KEY = "text"
PRESET_KEY = "preset"  # name of the character expression preset (default: the expression key itself)
VOICE_KEY = "voice"

# folder with the web export of the 3D character (ui/godot), relative to this folder or absolute
CHARACTER_DIR_KEY = "character_dir"
DEFAULT_CHARACTER_DIR = "ui/godot/build/web"
CHARACTER_ROUTE = "character"
EXPRESSION_EVENT = "expression"      # socket.io event MIA -> page -> character
CHARACTER_READY_EVENT = "character_ready"
# optional: port of an HTTPS proxy in front of the web app (ui/tools/https_proxy.sh). Browsers only run the
# character (and use audio worklets) in a secure context, i.e. on localhost or over HTTPS.
HTTPS_PORT_KEY = "https_port"
# custom background pictures behind the character: pictures (png, jpg, webp) in this folder (relative to this
# folder or absolute); "background_image" names the one shown at the start (default: the first one)
BACKGROUND_DIR_KEY = "background_dir"
DEFAULT_BACKGROUND_DIR = "backgrounds"
BACKGROUND_IMAGE_KEY = "background_image"
BACKGROUND_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")
# expression presets shared by all devices: one json file per preset in this folder (relative to this folder or absolute);
# "editor_token": optional secret that changing presets needs (header X-MIA-Token), see presets_api.py
PRESETS_DIR_KEY = "presets_dir"
SKILLS_DIR_KEY = "skills_dir"                   # skill files (ui/REQUIREMENTS_CORE.md 3)
DEFAULT_SKILLS_DIR = "skills"
CONVERSION_DIR_KEY = "conversion_dir"           # acceptance records of the skills that run as a graph (G-V2.CONVERT, D-256); a skill without a record runs on the old runner
DEFAULT_CONVERSION_DIR = "data/conversion"
LIBRARY_DIR_KEY = "library_dir"                 # the shipped nodes and pipelines (ui/REQUIREMENTS_CORE.md 4a)
DEFAULT_LIBRARY_DIR = "library"
USER_LIBRARY_DIR_KEY = "user_library_dir"       # the entries of the user and of models, plus the status decisions
DEFAULT_USER_LIBRARY_DIR = "data/library"
LIBRARY_INDEX_KEY = "library_index"             # the SQLite index (can be deleted, it is rebuilt)
DEFAULT_LIBRARY_INDEX = "data/library.sqlite"
RUNS_DIR_KEY = "runs_dir"                       # the log of the runs (data for evaluation and learning)
DEFAULT_RUNS_DIR = "data/runs"
RESEARCH_PIPELINE_KEY = "research_pipeline"     # the pipeline of the library that /research runs (None: the one the skill `research` names)
DEFAULT_RESEARCH_PIPELINE = None
READER_DOCLING_SECONDS_KEY = "reader_docling_seconds"   # the time Docling may take per paper before the reader falls back (default and lowest value: review_constants.py)
CHAR_LIMIT_CTX_NAME_KEY = "char_limit_ctx_name"   # the characters after which the graph page shortens a label (IF-104 v4 route 1 `limits.label_chars`, REQ-API-111)
DEFAULT_CHAR_LIMIT_CTX_NAME = 50
GRAPH_ID_MAX_CHARS_KEY = "graph_id_max_chars"     # the most characters of the ID of a created graph (IF-104 v4 route 15, REQ-API-107, 111)
DEFAULT_GRAPH_ID_MAX_CHARS = 64
GRAPH_LIMIT_MIN = 10                              # lowest sane value of the two options above; the loader refuses less at start (REQ-API-111)
SEARCH_RESULTS_SHOWN_KEY = "search_results_shown"   # how many results /search shows
DEFAULT_SEARCH_RESULTS_SHOWN = 5
GESTURES_DIR_KEY = "gestures_dir"
DEFAULT_GESTURES_DIR = "data/gestures"
DEFAULT_PRESETS_DIR = "data/presets"

# chat (ui/REQUIREMENTS_CHAT.md 6)
CHAT_LOG_KEY = "chat_log"                      # append-only conversation log (not MIA's memory)
DEFAULT_CHAT_LOG = "data/chat_log.jsonl"
CHAT_LOG_MAX_KEY = "chat_log_max_messages"
CHAT_QUEUE_KEY = "chat_queue"                  # how many messages may wait while MIA answers
CHAT_RATE_KEY = "chat_rate_per_minute"         # messages per 60 s of an account (of a connection without accounts), 0 = no limit; 10 by REQ-API-007 (D-149)
CHAT_TOKEN_KEY = "chat_token"                  # token for deleting the conversation (default: the editor token)
ACCOUNTS_KEY = "accounts_enabled"              # login, session and logout (N-2.1); off until the other routes are protected too (T-02)
MODEL_TINY_KEY = "version_tiny"              # the tiny model (pin MP-tiny), optional (REQ-RUN-050)
OWNER_ACCOUNT_KEY = "owner_account"          # the account that creates accounts and so the only one that takes, lists and restores snapshots (REQ-WFM-066)
ACCOUNTS_DIR_KEY = "accounts_dir"              # the folder of the file storage that holds the accounts
BEHAVIOURS_FILE_KEY = "behaviours_file"          # the behaviours users can vote on (REQ-CHA-017), default library/behaviours.json
STRUCTURED_MEMORY_KEY = "structured_memory"    # the structured memory (REQ-CHA-011): off by default; it asks the LIGHT model once after every plain chat turn, so with the full model as chat both would unload each other
MEMORY_BUDGET_KEY = "memory_budget_tokens"     # tokens of the memory block in the system message (default 400 of num_ctx 8192)
REPUTABLE_TRUST_KEY = "reputable_trust"        # a source with at least this trust (0..1) makes an answer a fact (REQ-CHA-016)
PERSONA_FILE_KEY = "persona_file"              # the persona of the chat as a shared JSON file (IF-101 persona)
CHANGES_LOG_KEY = "changes_log"                # who changed what (REQ-API-009), one JSON line per change
MOODS_FILE_KEY = "moods_file"
DEFAULT_MOODS_FILE = "moods.json"
MOOD_HOLD_KEY = "mood_hold_minutes"

# expressions from a description (ui/REQUIREMENTS.md 4.6)
EXPRESSION_MODEL_KEY = "expression_model"              # default: the model MIA is using right now
EXPRESSION_TEMPERATURE_KEY = "expression_temperature"
DEFAULT_EXPRESSION_TEMPERATURE = 0.7
FEEDBACK_LOG_KEY = "feedback_log"

# remote access (ui/REQUIREMENTS.md 4.8)
TAILSCALE_KEY = "tailscale"                    # true: MIA publishes itself in your tailnet with `tailscale serve` at start
PUBLIC_HOSTS_KEY = "public_hosts"              # more host names pages may be loaded from (e.g. a reverse proxy), besides the tailnet name
DEFAULT_FEEDBACK_LOG = "data/feedback_log.jsonl"
EDITOR_TOKEN_KEY = "editor_token"            # "" or false: no token; missing: a token is generated on first start
EDITOR_TOKEN_FILE_KEY = "editor_token_file"
DEFAULT_EDITOR_TOKEN_FILE = "data/editor_token.txt"
TOKEN_HEADER = "X-MIA-Token"
BACKGROUND_LIST_ROUTE = "character-backgrounds.json"
BACKGROUND_ROUTE = "character-backgrounds"

# Important Config Keys for URL
ADDRESS_KEY = "address"
PROTOCOL_KEY = 'protocol'
WEB_PORT_KEY = "web_port"
SOUND_PORT_KEY = "sound_port"
URL_KEY = "url"
UPLOAD_ROUTE = "upload"
AUDIO_ROUTE = "audio"
TIME_ROUTE = "time"

# Request_types:
SPEECH_REQ = "SPEECH"
SOUND_REQ = "SOUND"
# a stream request sends sentences line by line (json) over one connection
STREAM_REQ = "STREAM" # flag in the first line of a stream
STREAM_END_REQ = "STREAM_END" # last line of a stream
TIME_REQ = "TIME"
MESSAGE_SIZE=2**12

# Keys for scheduler
TIME_INTERVAL_KEY = "clock_interval"
TIME_BEFORE_KEY = "time_before"
SIGNAL_EMOTION_KEY = "signal_emotion"
NEUTRAL_EMOTION_KEY = "neutral_emotion"

# Other
AUDIO_MIME_TYPE="audio/wav"
TASK_KEY="task"
UPDATE_TIME_TASK = "update_time"
LOCALHOST = "localhot"

# special commands
SHUTDOWN_COMMAND = "/break!"
SLEEP_COMMAND = "/goodnight!"
DREAM_COMMAND = "/dream!"
UPDATE_COMMAND = "/time!"
LIGHT_COMMAND = "/light!" # switch to the light model (saves GPU memory)
FULL_COMMAND = "/full!" # switch back to the full model
TINY_COMMAND = "/tiny!" # switch to the tiny model (REQ-RUN-051)

MAIN_THREAD_ID_KEY = "MAIN_THREAD_ID"

ALLOWED_ORIGIN_FILE="allowed_origins.txt"

# MIA's values of the settings that replace the core's neutral defaults (REQ-KOK-037): her stored records carry the names, so she hands them to the core's set-up
MIA_CORE_SETTINGS = {
    "shipped_author": "MIA",
    "shipped_evidence": "shipped with MIA",
    "reason_imported": "It came from outside MIA and was not reviewed.",
    "default_user": "mia",
    "unreachable_text": "Can't reach my brain right now beep",
    "sandbox_image": "localhost/mia-sandbox:1",       # tools/sandbox/build_image.sh builds it
}
