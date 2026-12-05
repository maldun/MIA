"""TC-CGB-054, step 1: run the shipped path of the builder on the 13 sample documents, MP-light, and log every run.
The path is the app's: Core over OllamaModel (the Python ollama client, as web_app.py builds it), the seam context_builder.core_build(core), the
stored workflow context.build through the skill context_build. Nothing here draws or marks anything.
usage (from the repo root, venv python): python specs/mia/goals/G-V4.BUILDER/sample-054/run_shipped_path.py OUTDIR
Writes OUTDIR/<document>.json (the IF-107 record plus seconds) and OUTDIR/run-info.json (commit, digest, host, options, start). Ollama is shared:
tell the running sessions before a long run (CLAUDE.md)."""
import datetime, json, os, subprocess, sys, tempfile, time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
import ollama
import context_builder as cb
from core import Core
from library import Library
from pipeline_model import OllamaModel, TurnClient
from run_store import LIBRARY, SKILLS

HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
LIGHT = "gemma4:12b-it-qat"
DOCS = os.path.join(REPO, "tests", "helpers", "builder_oracle", "docs")


class NoTurns:
    """the app queues model calls between its own users (model_turns); this offline run has one user"""
    def acquire(self, kind):
        pass

    def release(self, kind=None):
        pass


def main(out):
    os.makedirs(out, exist_ok=True)
    client = ollama.Client(host=HOST)
    held = {m["model"]: m["digest"] for m in client.list()["models"]}
    commit = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    info = {"commit": commit, "host": HOST, "pin": "MP-light", "model": LIGHT, "digest": held.get(LIGHT), "options": "as the skill context_build sets them (skills/context_build.md)",
            "client": "ollama python client through OllamaModel, as web_app.py", "started": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    json.dump(info, open(os.path.join(out, "run-info.json"), "w"), indent=1)
    model = OllamaModel(client, lambda profile: (LIGHT, None), lambda: (LIGHT, None))
    core = Core(SKILLS, Library(LIBRARY), tempfile.mkdtemp(prefix="sample054-runs-"), model=model)
    build = cb.core_build(core)
    for name in sorted(os.listdir(DOCS)):
        target = os.path.join(out, name.rsplit(".", 1)[0] + ".json")
        if os.path.exists(target):
            continue
        started = time.monotonic()
        record = build(name, open(os.path.join(DOCS, name), "rb").read(), [], "light")
        json.dump(dict(record, seconds=round(time.monotonic() - started, 1)), open(target, "w"), indent=1)
        print(name, len(record["proposals"]), "proposals", len(record["refused"]), "refused", round(time.monotonic() - started), "s", flush=True)
    json.dump(dict(info, ended=datetime.datetime.now(datetime.timezone.utc).isoformat()), open(os.path.join(out, "run-info.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
