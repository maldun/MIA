"""The OC-1 corpus of G-V4.KOKORO (A-351; TR-KOKORO-008 to 010): what MIA does, recorded at the cut and compared after each stage.
One module for the recording tool (`tools/record_kokoro_references.py`) and the check (`tests/acceptance/kokoro/test_kokoro_references.py`), so
both run exactly the same scenarios. Every scenario runs on a scripted model; no model server, no network.

- `scenarios(conversion_dir)`: TC-KOK-017. Each skill on the old runner and on MIA's conversion records, two of MIA's chat requests (the
  Communicator, full and light profile), two evaluation runs of two dev cases each; per scenario the model requests, the tool calls and the result.
- `store_reading(root)`: TC-KOK-010. Every record of a files store read through the storage layer with MIA's tables: versions and sha256.
- `replay_outcomes(runs_dir, store_dir)`: TC-KOK-011. Every recorded run replayed offline (`reproduce`): reproduced, differs, or the error.
- `live_copy(dest)`: the read-only copy of MIA's living store (`~/mia-kokoro-ref/live-store.tar`, made at the cut; its sha256 is in the reference).

The core's modules are found through `kokoro_core.module`, MIA's through `mia_agent`, so the corpus runs on the flat layout and on `mia_kokoro`.
A change of how MIA builds her core (SEAMS T-05) changes `mia_core` here by amendment, and nothing else.
"""
import hashlib
import json
import os
import tarfile
import tempfile
import time
import unittest

import kokoro_core as kc
import mia_agent
from call_recording import Recording, RecordingModel, RecordingTool

HERE = os.path.dirname(os.path.abspath(__file__))
REFERENCES = os.path.join(HERE, "kokoro_refs")                       # protected, installed by the owner (A-351 at the cut)
LIVE_TAR = os.environ.get("MIA_KOKORO_LIVE_TAR", os.path.expanduser("~/mia-kokoro-ref/live-store.tar"))
VOLATILE = {"run_id", "new_run", "seconds", "started", "ended", "duration", "elapsed", "at", "time", "timestamp", "created", "stamp", "date"}

DOC = "The Rivertown Bridge opened in 1931. It was built by Tarn Steel. Tarn Steel was founded in 1890."
SHA = hashlib.sha256(DOC.encode()).hexdigest()
CRITERIA = "Studies of bridge construction published after 1900."
SKILL_INPUTS = {
    "chat": {"text": "Hello, how are you?"},
    "check_speech": {"text": "**Hi** 2*3"},
    "context_build": {"name": "d.md", "text": DOC, "sha256": SHA},
    "context_build_full": {"name": "d.md", "text": DOC, "sha256": SHA},
    "extract_claims": {"text": "Quick check of the budget: 12 * 1.5 + 3 = 21, so we stay within limits."},
    "extract_claims_rules": {"text": "Quick check of the budget: 12 * 1.5 + 3 = 21, so we stay within limits."},
    "memory_write": {"text": "My sister's name is Anna.", "known": []},
    "plan_question": {"question": "Which is older, the Tarn Museum or the company that built the Rivertown Bridge?"},
    "research": {"question": "When did the Rivertown Bridge open to traffic?"},
    "review_abstract": {"question": "How are bridges built?", "criteria": CRITERIA, "title": "Bridges of Rivertown", "abstract": DOC, "date": "1950"},
    "review_full": {"question": "How are bridges built?", "criteria": CRITERIA, "abstract_statement": DOC, "section_notes": ["Methods: steel."], "conclusion": "Steel works."},
    "review_keywords": {"question": "How to schedule the building of a bridge?"},
    "review_section": {"question": "How are bridges built?", "section": "Methods", "text": DOC},
    "review_summary": {"question": "How are bridges built?", "works": [{"title": "Bridges of Rivertown", "notes": "steel"}], "figures": [], "gap_keywords": ["cost"]},
    "summarize": {"text": DOC, "sentences": 2},
    "verify_claim": {"claim": "The Pacific is the largest ocean on Earth.", "evidence": "", "rounds": 3, "experts": []},
    "verify_computable": {"claim": "1628.89 euros is what 1000 euros grow to at 5 percent interest per year in 10 years", "data_description": "principal, rate, years, claimed",
                          "data": {"principal": 1000, "rate": 5, "years": 10, "claimed": 1628.89}},
}
CHAT = (("full", "Hello, MIA."), ("light", "And now briefly."))
EVALUATIONS = (("verdicts", ("true-boiling", "true-pacific")), ("behaviour", ("bold-word", "bold-label")))     # dev cases only, never a holdout


def stable(value):
    """the value as JSON data without the keys that change from run to run (ids of runs, times)"""
    if isinstance(value, dict):
        return {k: stable(v) for k, v in value.items() if k not in VOLATILE}
    if isinstance(value, (list, tuple)):
        return [stable(v) for v in value]
    return json.loads(json.dumps(value, default=str))


def _plain(schema):
    """the plainest value that fits a JSON schema, with the minimum number of list items (the scripted reply)"""
    if "enum" in schema:
        return schema["enum"][0]
    kind = schema.get("type", "object")
    if isinstance(kind, list):
        kind = kind[0]
    if kind == "object":
        return {key: _plain(schema.get("properties", {}).get(key, {"type": "string"})) for key in schema.get("required", [])}
    if kind == "array":
        return [_plain(schema.get("items", {"type": "string"})) for _ in range(int(schema.get("minItems", 0)))]
    if kind == "string":
        return "plain text".ljust(int(schema.get("minLength", 0)), ".")
    if kind in ("number", "integer"):
        return schema.get("minimum", 0)
    return False if kind == "boolean" else None


class PlainModel:
    """the scripted model of the corpus: the plainest reply that fits the schema, "ok" without one"""

    def chat(self, messages, schema=None, model=None, profile=None, options=None, **more):
        return "ok" if schema is None else json.dumps(_plain(schema))


def mia_core(folder, model, tools=None, conversion_dir=None):
    """MIA's core as `run_explain` and the app build it today: her skills and library, a throw-away run log, the given conversion records"""
    library = kc.module("library").Library(os.path.join(kc.REPO, "library"), os.path.join(folder, "user_library"), os.path.join(folder, "library.sqlite"))
    return kc.module("core").Core(os.path.join(kc.REPO, "skills"), library, os.path.join(folder, "runs"), model=model, tools=tools, conversion_dir=conversion_dir, registry=kc.module("mia_registrations").registry())


def skill_scenario(skill, conversion_dir=None):
    rec = Recording()
    tools = {"web_search": RecordingTool("web_search", lambda **kw: [], rec), "fetch_page": RecordingTool("fetch_page", lambda **kw: {"text": ""}, rec)}
    with tempfile.TemporaryDirectory(prefix="kok-corpus-") as folder:
        core = mia_core(folder, RecordingModel(PlainModel(), rec), tools, conversion_dir)
        try:
            result = core.run(skill, SKILL_INPUTS[skill], started_by="command", functions={"converse": lambda text: "answer to " + text})
            outcome = {"status": result.status, "answer": result.answer, "error": result.error}
        except Exception as failed:                      # a skill that raises today must raise the same way later
            outcome = {"raised": type(failed).__name__, "message": str(failed)}
    return stable({"model_calls": rec.model_calls(), "tool_calls": rec.tool_calls(), "result": outcome})


class _ChatClient:
    """the model client of MIA's Communicator, writing down every request"""

    def __init__(self):
        self.calls = []

    def chat(self, **request):
        self.calls.append(request)
        return {"message": {"role": "assistant", "content": "hello"}}

    def generate(self, **request):
        self.calls.append({"generate": request})


def chat_scenario():
    communicator = mia_agent._module("communicator")
    with tempfile.TemporaryDirectory(prefix="kok-chat-") as folder:
        mia = communicator.Communicator(version="gemma4:26b", version_light="gemma4:12b-it-qat", llm_options={"num_ctx": 8192}, llm_options_light={"num_ctx": 8192},
                                        history_file=os.path.join(folder, "m.json"), long_time_history_file=os.path.join(folder, "l.json"),
                                        calibration_file=os.path.join(folder, "c.txt"))
        mia.client, mia.persona_provider = _ChatClient(), lambda: "You are MIA."
        for profile, message in CHAT:
            if profile != "full":
                mia.set_profile(profile)
            mia.chat(message, stream=False)
        return stable({"model_calls": mia.client.calls})


def evaluation_scenario(suite, cases):
    harness = kc.module("harness")
    rec = Recording()
    with tempfile.TemporaryDirectory(prefix="kok-eval-") as folder:
        core = mia_core(folder, RecordingModel(PlainModel(), rec), {})
        run = mia_agent.Harness(core, clock=lambda: 0.0).run(harness.load_suite(os.path.join(kc.REPO, "eval", "suites", suite)), only=list(cases))
    return stable({"model_calls": rec.model_calls(), "records": run.records})


def scenarios(conversion_dir):
    """every scenario of TC-KOK-017 by name"""
    found = {"skill/old/" + s: skill_scenario(s) for s in SKILL_INPUTS}
    found.update({"skill/converted/" + s: skill_scenario(s, conversion_dir) for s in SKILL_INPUTS})
    found["chat/communicator"] = chat_scenario()
    found.update({"evaluation/" + suite: evaluation_scenario(suite, cases) for suite, cases in EVALUATIONS})
    return found


def store_reading(root):
    """{table: {record id: {"versions": n, "sha256": of the history as read}}} of a files store, read through the storage layer with MIA's tables"""
    backend = kc.module("storage_files").FileBackend(root)
    layer = mia_agent.Storage(backend)
    tables = sorted(name for name in os.listdir(root) if os.path.isdir(os.path.join(root, name)))
    reading = {}
    for table in tables:
        reading[table] = {}
        for record_id in sorted(layer.ids(table)):
            history = layer.history(table, record_id)
            reading[table][record_id] = {"versions": len(history), "sha256": hashlib.sha256(json.dumps(history, sort_keys=True, default=str).encode()).hexdigest()}
    return reading


def tree_digest(root):
    """sha256 over every file of a folder (path and bytes): a read that writes shows here"""
    digest = hashlib.sha256()
    for folder, _, files in sorted(os.walk(root)):
        for name in sorted(files):
            path = os.path.join(folder, name)
            digest.update(os.path.relpath(path, root).encode())
            with open(path, "rb") as fp:
                digest.update(fp.read())
    return digest.hexdigest()


def replay_outcomes(runs_dir, store_dir):
    """{run id: "reproduced" | "differs" | "raised <error>"} of every recorded run, replayed offline on MIA's core"""
    store = kc.module("content_store").ContentStore(store_dir, time.time)
    records = kc.module("run_log").RunLog(runs_dir, time.time).read()
    replay = kc.module("reproduce").reproduce
    outcomes = {}
    for record in records:
        with tempfile.TemporaryDirectory(prefix="kok-replay-") as folder:
            try:
                result = replay(record, store, lambda model, tools: mia_core(folder, model, tools))
                outcomes[record["id"]] = "reproduced" if result["reproduced"] else "differs"
            except Exception as failed:
                outcomes[record["id"]] = "raised " + type(failed).__name__
    return outcomes


def file_sha256(path):
    with open(path, "rb") as fp:
        return hashlib.sha256(fp.read()).hexdigest()


def live_copy(dest):
    """unpacks the living store's copy into `dest` (store `db`, runs, texts `store`, conversion records); None when this machine has no copy"""
    if not os.path.exists(LIVE_TAR):
        return None
    with tarfile.open(LIVE_TAR) as tar:
        tar.extractall(dest, members=[m for m in tar.getmembers() if m.name.split("/")[0] in ("db", "runs", "store", "conversion")], filter="data")
    return dest


def golden_store(dest):
    """builds the golden store of TR-REPLAY-004 (IF-104 v3 fixtures and cp2.multi versions 4 to 8) and copies its files into `dest`"""
    import shutil
    import replay_contract

    class Builder(unittest.TestCase):
        def runTest(self):
            """only a carrier for the clean-ups of the golden store"""

    builder = Builder()
    api, _ = replay_contract.golden(builder)
    shutil.copytree(api.raw.root, dest, dirs_exist_ok=True)
    builder.doCleanups()
    return dest
