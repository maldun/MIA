"""Real-run helpers for the S1a checks that need the owner's machine (TR-CTQ-017, TR-CTQ-018): the keyword step on MP-light through the
product's Core, and the HTTP layer with the owner's OpenAlex key. Used only by tests guarded by MIA_REAL_MODEL=1 or MIA_REAL_OPENALEX=1, which
the main session starts after telling the other sessions. The key is never printed."""
import json
import os
import tempfile

REPO = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
CFG_REAL = os.environ.get("MIA_CFG", "/home/maldun/prog/Python/MIA/setup_cfg.json")


def config():
    with open(os.path.join(REPO, "setup_cfg.example.json"), encoding="utf-8") as fp:
        cfg = json.load(fp)
    if os.path.exists(CFG_REAL):
        with open(CFG_REAL, encoding="utf-8") as fp:
            cfg.update(json.load(fp))
    return cfg


def keyword_runner():
    """-> (run_skill, {"model", "digest"}) on MP-light"""
    from ollama import Client
    from core import Core
    from library import Library
    from pipeline_model import OllamaModel
    cfg = config()
    client = Client(host="http://%s:%s" % (cfg.get("address", "localhost"), cfg.get("port", 11434)))
    light = cfg["version_light"]
    profiles = {"light": (light, cfg.get("llm_options_light"))}
    model = OllamaModel(client, lambda p: profiles.get(p), lambda: profiles["light"], keep_alive=cfg.get("keep_alive"))
    work = tempfile.mkdtemp()
    core = Core(os.path.join(REPO, "skills"), Library(os.path.join(REPO, "library"), os.path.join(work, "user"), os.path.join(work, "library.sqlite")),
                work, model=model)

    def run_skill(name, inputs):
        result = core.run(name, inputs, started_by="command")
        if result.status != "done":
            raise RuntimeError("%s: %s" % (name, result.error))
        return result.answer
    digest = next((m.get("digest") for m in client.list()["models"] if m.get("model") == light), None)
    return run_skill, {"model": light, "digest": digest}


def openalex_http():
    """-> (scholar.ApiHttp with a temporary cache and web log, the owner's key or None)"""
    import scholar
    import openalex_access
    from web_tools import WebLog
    key, message = openalex_access.read_key()
    if message:
        print(message)
    folder = tempfile.mkdtemp()
    return scholar.ApiHttp(log=WebLog(os.path.join(folder, "log")), cache=scholar.ResponseCache(os.path.join(folder, "cache"))), key
