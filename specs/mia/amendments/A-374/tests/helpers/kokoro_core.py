"""The core of MIA as an agent sees it (G-V4.KOKORO, A-324): where its code is, the set-up call, a scripted model and the import scan.
The behaviour checks TC-KOK-001 to 018 use this module and nothing else to find the core, so they run on the flat layout of SEAMS and again, unchanged, on the
package `mia_kokoro` after FOLDER (D-978 (10)): `module("agent_registry")` is `mia_kokoro.agent_registry` if the package exists and `agent_registry` otherwise.
A missing part of the core is a failed check with the task that builds it (`need`), never an ImportError, so a red check names what is still to build.

    import kokoro_core as kc
    services = kc.build(self, work, parts=[...])      # IF-406 `build`, a scripted model by default
    kc.violations(kc.core_files())                    # the import scan of TC-KOK-006
"""
import ast
import importlib
import json
import importlib.util
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
if REPO not in sys.path:
    sys.path.insert(0, REPO)

# What the core may not import (HR-004): the modules of MIA's agent, accounts and process (the list of the import scan of round 01) and the web part
MIA_MODULES = {"behaviour", "persona", "skill_digest", "digest_score", "chat_log", "communicator", "chat_service", "chat_api", "chat_ops_api", "speak",
               "speech_service", "speech_stream", "speech_text", "voice_effects", "voice_lab", "voice_lines", "moods", "expressor", "expression_llm",
               "presets_api", "preset_store", "gesture_store", "memory_records", "record_tables", "skill_record", "skill_runs", "skill_run_observer",
               "workflow_voice", "play_media", "pose_model", "emotion_map", "accounts", "accounts_api", "api_sessions", "internal_auth", "first_account",
               "trust_persona_api", "items_api", "files_api", "audio_router", "tls_proxy", "tailscale_serve", "task_registry", "task_monitor",
               "extension_loader", "web_app"}
WEB_MODULES = {"graph_api", "graph_api_v2"}          # the graph web part: it may import Flask, no other part of the core may import it
# The core's modules that exist today (the closure of the set-up in the reuse map); the scan starts here while the package does not exist
SEEDS = ("core", "harness", "storage", "storage_files", "storage_postgres", "graph_model", "graph_run", "workflow_library", "library", "pipeline_model",
         "context_builder", "context_graph", "common_operations", "agent_registry", "kokoro_setup", "graph_service", "graph_edit", "toolbox", "checks",
         "extraction", "verification", "evidence", "metrics", "number_gate", "plans", "research", "research_score", "web_tools", "sandbox", "eval_platform")


def need(test, found, what, task):
    """fails the check, naming what is not built yet and the task that builds it (the right reason for a red check)"""
    if not found:
        test.fail("%s does not exist yet (%s)" % (what, task))
    return found


def package_dir():
    """the folder of the package where Python finds it: in the repository until KOKORO.REPO, installed from MIA-Kokoro after it (A-374)"""
    spec = importlib.util.find_spec("mia_kokoro")
    return os.path.dirname(spec.origin) if spec and spec.origin else None


def module(name, required_by=None):
    """the module of the core by its plain name: inside the package `mia_kokoro` if there is one, else at the root; None if neither exists"""
    candidates = (["mia_kokoro." + name] if package_dir() else []) + [name]
    for candidate in candidates:
        try:
            return importlib.import_module(candidate)
        except ImportError:
            continue
    return None


class ScriptedModel:
    """answers by the shape of the schema it is asked for, as a real model would; keeps every call (IF-409 chat)"""

    def __init__(self):
        self.calls = []

    def chat(self, messages, schema=None, model=None, profile=None, options=None, **more):
        self.calls.append({"profile": profile, "model": model, "schema": sorted((schema or {}).get("properties", {}))})
        props = (schema or {}).get("properties", {})
        if "entities" in props:
            return json.dumps({"entities": [{"name": "Hello Agent", "quote": "Hello Agent stores notes."}], "relations": []})
        if "definitions" in props:
            return json.dumps({"definitions": [], "facts": []})
        if "verdict" in props:
            return json.dumps({"verdict": "supported", "reason": "the scripted checker agrees", "confidence": 0.9})
        return "hello"


class Access:
    """an IF-410 v2 check for core-only tests: no request logs anybody in; `is_owner` as handed in"""
    def __init__(self, is_owner):
        self.is_owner = is_owner

    def account_of(self, request):
        return None


# The hello agent's own library (A-360, REQ-KOK-038): the pipelines its six steps run and the nodes they use, copied from the shared `library/` by the ids
# below and what they use; MIA's entries (code.converse, chat, rule.speech.*, check.script_web, the voice lines) are not among them, so its records hold no word of MIA.
NEUTRAL_PIPELINES = ("verify.single", "context.build", "extract.llm")
_neutral_library = []


def neutral_library():
    """the path of a folder with the entries of NEUTRAL_PIPELINES and the nodes they use (made once per process in the temp dir, outside every `work` folder)"""
    if not _neutral_library:
        source, folder = os.path.join(REPO, "library"), tempfile.mkdtemp(prefix="kok-library-")
        todo, seen = list(NEUTRAL_PIPELINES), set()
        while todo:
            entry = todo.pop()
            name, _at, version = entry.partition("@")
            for kind in ("pipelines", "nodes"):
                folder_of = os.path.join(source, kind, name)
                for file in ([version + ".json"] if version else sorted(os.listdir(folder_of))) if os.path.isdir(folder_of) else []:
                    if (kind, name, file) in seen:
                        continue
                    seen.add((kind, name, file))
                    os.makedirs(os.path.join(folder, kind, name), exist_ok=True)
                    shutil.copy(os.path.join(folder_of, file), os.path.join(folder, kind, name, file))
                    with open(os.path.join(folder_of, file), encoding="utf-8") as handle:
                        todo += re.findall(r'"use":\s*"([^"]+@\d+)"', handle.read())
        _neutral_library.append(folder)
    return _neutral_library[0]


def build(test, work, *, tables=(), parts=(), model=None, is_owner=None, access=None, **settings):
    """IF-406 v2 `build` with the core's own skills folder and the neutral library of the hello agent; the check fails with its task while the set-up is missing.
    `is_owner` alone is wrapped into an `Access` (IF-410 v2), so the checks that only name the owner stay as written"""
    setup = need(test, module("kokoro_setup"), "the set-up of the core (kokoro_setup.build)", "SEAMS T-02")
    settings = dict({"data_dir": work, "root": work, "skills_dir": os.path.join(REPO, "skills"), "library_dir": neutral_library()}, **settings)
    return setup.build(settings, model=model or ScriptedModel(), tables=list(tables), parts=list(parts),
                       access=access if access is not None or is_owner is None else Access(is_owner))


# ---- the import scan (TC-KOK-006) -------------------------------------------------------------------------------------------------------------------

def core_files():
    """(module name, path) of every file the scan reads: all files of the package `mia_kokoro`, else the closure of the core's modules at the root"""
    pkg = package_dir()
    if pkg:
        found = []
        for folder, _dirs, files in os.walk(pkg):
            found += [(os.path.splitext(f)[0], os.path.join(folder, f)) for f in files if f.endswith(".py")]
        return sorted(found)
    root = {f[:-3] for f in os.listdir(REPO) if f.endswith(".py")}
    seen, stack = set(), [s for s in SEEDS if s in root]
    while stack:
        name = stack.pop()
        if name in seen:
            continue
        seen.add(name)
        # the scan reports the import of an agent or web module and does not follow it: the violations are the core's, not that module's own imports
        stack += [n for n in imports_of(os.path.join(REPO, name + ".py")) if n in root and n not in seen and n not in MIA_MODULES | WEB_MODULES]
    return sorted((n, os.path.join(REPO, n + ".py")) for n in seen)


def imports_of(path):
    """the top-level names a file imports: statements anywhere (also inside functions) and string arguments of `import_module` and `__import__`"""
    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read())
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.module is None:
                names |= {a.name for a in node.names}
            elif node.module:
                names.add(node.module.split(".")[0])
        elif isinstance(node, ast.Call):
            func = node.func
            called = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            if called in ("import_module", "__import__") and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                names.add(node.args[0].value.split(".")[0])
    return names


def web_part_imports(path):
    """the imports of the subpackage `mia_kokoro.web` in a file (A-365): the graph web part lives there, and `imports_of` gives only top-level names"""
    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read())
    named = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            named += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = ("mia_kokoro." if node.level else "") + (node.module or "")
            named += [(base.rstrip(".") + "." + a.name) for a in node.names]
        elif isinstance(node, ast.Call):
            func = node.func
            called = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            if called in ("import_module", "__import__") and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                text = node.args[0].value
                named.append("mia_kokoro." + text.lstrip(".") if text.startswith(".") else text)
    return sorted({name for name in named if (name + ".").startswith("mia_kokoro.web.")})


def violations(files):
    """[(file, what)]: an import of MIA's agent, accounts or process, an import of the graph web part, and Flask outside the graph web part"""
    found = []
    for name, path in files:
        if os.path.basename(os.path.dirname(path)) != "web" and web_part_imports(path):
            found.append((name, "imports %s (the graph web part)" % ", ".join(web_part_imports(path))))
        for imported in sorted(imports_of(path)):
            if imported in MIA_MODULES:
                found.append((name, "imports %s (a module of MIA's agent or process)" % imported))
            elif imported in WEB_MODULES and name not in WEB_MODULES:
                found.append((name, "imports %s (the graph web part)" % imported))
            elif imported == "flask" and name not in WEB_MODULES:
                found.append((name, "imports flask outside the graph web part"))
    return found


# ---- the hello agent: the six things a second agent does on the core (TC-KOK-002, 007, 018) -------------------------------------------------------------

DOC = b"Hello Agent stores notes. Hello Agent is built on the core."
NOTES = {"notes": {"versioned": True, "deletable": True}}


def hello_tables():
    """the agent's own table set: "notes" in the name space "hello" (IF-407)"""
    layer = module("storage")
    return [layer.TableSet("hello", NOTES, lambda table, doc: None if "text" in doc else {"rule": "schema", "detail": "text"})]


def hello_steps(test, services, graph="ctx.hello"):
    """runs the six steps of the hello agent on `services` and returns what each one gave:
    store (a note put and read back), run (the skill `verify_claim`), save (a changed graph, then a broken one that is refused), context (built, proposals
    only, one confirmed and read), evaluate (the harness on three cases)"""
    edit = need(test, module("graph_edit"), "the edit semantics of the core (graph_edit)", "SEAMS T-03")
    harness = need(test, module("harness"), "the harness", "SEAMS T-04")
    seen = {}
    services.store.put("notes", "n1", {"text": "the agent's own table"}, "hello")
    seen["note"] = services.store.get("notes", "n1")["doc"]["text"]
    result = services.core.run("verify_claim", {"claim": "Hello Agent runs stored graphs.", "evidence": ""}, started_by="command")
    seen["verdict"] = result.answer["verdict"]
    services.graphs.save_graph({"id": graph, "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "what Hello Agent knows",
                                "categories": [], "relations": [], "nodes": [], "edges": []})
    run = services.builder_runs.start("hello.txt", DOC, graph, "light", "hello")
    for _ in range(200):
        state = services.builder_runs.result(run)
        if state["state"] != "running":
            break
        import time
        time.sleep(0.05)
    stored = services.reader.read_graph(graph)
    items = [n for n in stored["graph"]["nodes"] if n["data"].get("type") == "item"]
    seen["proposed"] = len(items)
    seen["read_before"] = services.read_context({"graph": graph}, "what does Hello Agent store?")["event"]["items"]
    body = dict(stored["graph"], nodes=[dict(n, data={k: v for k, v in n["data"].items() if k != "proposed"}) if n is items[0] else n for n in stored["graph"]["nodes"]])
    confirmed = services.writer.save(graph, {"graph": body, "expected_version": stored["current"]}, "hello")
    seen["read_after"] = services.read_context({"graph": graph}, "what does Hello Agent store?")["event"]["items"]
    broken = dict(body, edges=body["edges"] + [{"id": "bad", "from": "nowhere", "to": body["nodes"][0]["id"], "data": {}}])
    try:
        services.writer.save(graph, {"graph": broken, "expected_version": confirmed["version"]}, "hello")
        seen["refused"] = None
    except edit.Refused as err:
        seen["refused"] = err.code
    seen["versions"] = len(services.reader.versions(graph))
    cases = [{"id": "c%d" % i, "tags": [], "input": {"claim": "Hello Agent claim number %d." % i, "evidence": ""}, "expect": "pass"} for i in (1, 2, 3)]
    suite = harness.Suite("hello_dev", "verdicts on three dev cases", {"kind": "pipeline", "skill": "verify_claim"}, cases)
    seen["evaluated"] = len(services.harness.run(suite, variant={"name": "default"}, repeats=1).records)
    return seen
