"""Records tests/acceptance/kokoro/client_requests.json with MIA's model client of the commit before the separation (A-396, TC-KOK-021).
  python tools/record_kokoro_client_requests.py          writes the file; run it only with the owner's amendment (the file is protected)"""
import json
import os
import subprocess
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMIT = "23ba4011"      # the commit of the OC-1 references (A-351)
sys.path.insert(0, os.path.join(ROOT, "tests", "acceptance", "kokoro"))


def main():
    import test_kokoro_client as check
    source = subprocess.run(["git", "show", COMMIT + ":pipeline_model.py"], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    old = types.ModuleType("pipeline_model_before")
    exec(compile(source, "pipeline_model.py@" + COMMIT, "exec"), old.__dict__)
    import importlib.metadata
    record = {"commit": COMMIT, "ollama": importlib.metadata.version("ollama"), "cases": check.exchange(old)}
    with open(check.REFERENCE, "w", encoding="utf-8") as handle:
        json.dump(record, handle, ensure_ascii=False, indent=1, sort_keys=True)
        handle.write("\n")
    print("recorded", len(record["cases"]), "cases")


if __name__ == "__main__":
    main()
