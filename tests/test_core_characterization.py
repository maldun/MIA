"""
Characterization of the core's run and set-up modules (G-V4.KOKORO.FOLDER T-19 step 2, REQ-KOK-046 to 049): core, kokoro_setup, converted_run and
agent_registry. The gate cleanup restructures them; the behaviour must stay the same, the calls between them and the texts of the errors included (OC-1).
Every scenario runs on scripted replies, what it saw (with temp folders, run ids and durations blanked) is compared with a digest taken from the code
before the cleanup. A digest that differs names the scenario whose behaviour changed. No network, no model.
Run with the MIA virtualenv: python tests/test_core_characterization.py       (print the digests: ... --print)
"""
import shutil
import atexit
import hashlib
import json
import os
import re
import sys
import tempfile
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
for path in (REPO, os.path.join(HERE, "helpers")):
    sys.path.insert(0, path)

from call_recording import ScriptedModel                                                    # noqa: E402
from mia_kokoro import agent_registry, common_operations, converted_run, core, kokoro_setup  # noqa: E402
from mia_kokoro.library import Library                                                      # noqa: E402
from mia_kokoro.pipeline import PipelineError, Tool                                         # noqa: E402
from mia_kokoro.storage import StorageError                                                 # noqa: E402
from mia_kokoro import library, library_entries, skill_store                          # noqa: E402
from mia_kokoro.library_constants import DEFAULT_LIBRARY_DIR                                # noqa: E402
from mia_kokoro.skill_store_constants import DEFAULT_SKILLS_DIR                             # noqa: E402



WHOLE = tempfile.mkdtemp(prefix="kok-whole-")
atexit.register(shutil.rmtree, WHOLE, True)


def _whole(name, core_dir):
    """one folder with MIA's files and the core's (D-1060): the recorded behaviour is that of the agent with all of them"""
    whole = os.path.join(WHOLE, name)
    shutil.copytree(core_dir, whole)
    shutil.copytree(os.path.join(REPO, name), whole, dirs_exist_ok=True)
    return whole


SKILLS, LIBRARY = _whole("skills", DEFAULT_SKILLS_DIR), _whole("library", DEFAULT_LIBRARY_DIR)
# the whole folders hold everything: the core's own defaults are not read a second time, so the order of the entries is the one recorded
DEFAULTS = ((skill_store, "DEFAULT_SKILLS_DIR"), (library, "DEFAULT_LIBRARY_DIR"), (library_entries, "DEFAULT_NODES_DIR"))


def setUpModule():
    """only while this module runs: the other modules of the same process need the core's defaults (no mock.patch, scenarios call its stopall)"""
    for module, name in DEFAULTS:
        unittest.addModuleCleanup(setattr, module, name, getattr(module, name))
        setattr(module, name, os.path.join(SKILLS, "no-defaults"))


TEXT = "Quick check of the budget: 12 * 1.5 + 3 = 21, so we stay within limits."
INPUTS = {"research": {"question": "When did the Rivertown Bridge open to traffic?"},
          "plan_question": {"question": "Which is older, the Tarn Museum or the company that built the Rivertown Bridge?"},
          "verify_claim": {"claim": "The Pacific is the largest ocean on Earth.", "evidence": "", "rounds": 3, "experts": []},
          "verify_computable": {"claim": "1628.89 euros is what 1000 euros grow to at 5 percent interest per year in 10 years", "data_description": "principal, rate, years, claimed",
                                "data": {"principal": 1000, "rate": 5, "years": 10, "claimed": 1628.89}},
          "extract_claims": {"text": TEXT}, "extract_claims_rules": {"text": TEXT}}
TIMES = {"seconds", "ms", "time", "ts", "started", "duration", "wall_seconds", "at", "created"}
WORK = tempfile.TemporaryDirectory(prefix="core-char-")


def folder():
    return tempfile.mkdtemp(dir=WORK.name)


def plain(value):
    """the value as JSON-like data without what a run or a machine chooses: durations, ids, temp folders, the place of the repository"""
    if isinstance(value, dict):
        return {str(k): ("<t>" if str(k) in TIMES and isinstance(v, (int, float, str)) else plain(v)) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted(plain(v) for v in value)
    if isinstance(value, str):
        value = value.replace(WHOLE, "<repo>").replace(REPO, "<repo>").replace(WORK.name, "<work>")
        value = re.sub(r"<work>/[\w-]+", "<work>/x", value)
        return re.sub(r"r-\d{8}[\w-]*-[0-9a-f]+", "<run>", value)
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return "<%s>" % type(value).__name__


def run(function, *args, **kwargs):
    try:
        return ["ok", function(*args, **kwargs)]
    except Exception as exc:                                    # every error is recorded as it is
        # a PipelineError of Core.graph names its LibraryError as the cause since the gate cleanup (ruff B904), the one difference not compared
        cause = None if isinstance(exc, PipelineError) else type(exc.__cause__).__name__
        return ["error", type(exc).__name__, str(exc), cause]


class Model(ScriptedModel):
    """the scripted model with what it was asked"""

    def __init__(self):
        super().__init__()
        self.calls = []

    def chat(self, messages, schema=None, model=None, profile=None, options=None, **more):
        self.calls.append([messages, schema, model, profile, options])
        return super().chat(messages, schema=schema, model=model, profile=profile, options=options)


def tools():
    return {"web_search": Tool(lambda **kw: [], "search_calls"), "fetch_page": Tool(lambda **kw: {"text": ""}, "fetch_calls")}


def shown(result):
    return {"status": result.status, "answer": result.answer, "error": result.error, "missing": result.missing, "events": [e.get("kind") for e in result.events],
            "cost": sorted(result.cost), "converted": result.cost.get("converted"), "ok": result.ok}


def records(built):
    return [{k: v for k, v in r.items() if k not in ("id", "nodes", "events")} for r in built.run_log.read()]


def make_core(**more):
    return core.Core(SKILLS, Library(LIBRARY), folder(), **{"model": Model(), "tools": tools(), **more})


# --- core ---------------------------------------------------------------------------------------------------------------------------

def core_wiring():
    """the names of the functions and tools, which source wins a name, the runner's settings and the hard checks"""
    mine = lambda name: (lambda *a, **k: name)
    claimed = ["apply_rules", "mine", "number_gate", "hard_checks_offline", "script_check", "read_context"]
    from mia_kokoro import checks, extraction, number_gate, research, verification
    claimed += [sorted(table)[0] for table in (checks.OFFLINE_FUNCTIONS, extraction.FUNCTIONS, verification.FUNCTIONS, number_gate.FUNCTIONS, research.FUNCTIONS)]
    part = {name: mine("registry " + name) for name in claimed}
    registry = agent_registry.registry([agent_registry.AgentParts("a", part)])
    out = []
    for given in ({}, {"registry": registry}, {"registry": registry, "functions": {name: mine("given " + name) for name in claimed}, "default_user": "zed", "sandbox": None}):
        built = make_core(**given)
        owner = {}
        for name in claimed:
            function = built.runner.functions.get(name)
            if function is not None and getattr(function, "__qualname__", "").startswith("core_wiring"):
                owner[name] = function()
        seen = []
        built.checks.run = lambda claim, **kw: seen.append([claim, kw]) or "checked"
        for name in ("hard_checks_offline", "hard_checks_web"):
            function = built.runner.functions[name]
            if name not in owner:
                function("c")
                function("d", False)
        out.append([sorted(built.runner.functions), list(built.runner.tools), owner, seen, built.runner.default_user, built.conversion_dir, built.graph_store, built.sandbox,
                    len(built.registry.parts), built.skills.folder, built.library.shipped_dir])
    given_select = lambda: 1
    own = make_core(tools={"library_select": Tool(given_select, None)})
    out.append([own.runner.tools["library_select"].func is given_select, list(own.runner.tools)])
    return out


def core_library():
    built = make_core()
    seen = []
    built.library = types.SimpleNamespace(select=lambda *a, **k: seen.append([a, sorted(k), k["tags"], k["sandbox"]]) or "picked",
                                          resolve=lambda *a, **k: seen.append([a, k]) or {"id": "x", "_path": "p", "version": 2})
    out = [built._select(), built._select("node", ("a",), "b", 3, "t")]
    built.sandbox = types.SimpleNamespace(available=True)
    out += [built.runner.tools["library_select"].func(), built._describe("x@1"), built.runner.tools["library_describe"].func("y", "node")]
    return out + [seen]


def core_graph():
    built = make_core()
    out = []
    for name in ("verify_claim", "research"):
        skill = built.skills.get(name)
        out.append(run(built.graph, skill))
        out.append(run(built.graph, dict(skill, max_safety={})))
        out.append(run(built.graph, dict(skill, max_safety=None)))
        out.append(run(built.graph, dict(skill, pipeline="no.such@1")))
    return out


def core_check():
    built = make_core()
    first = built.check()
    built.skills.skills["verify_claim"]["pipeline"] = "no.such@1"
    built.skills.reload = lambda: None
    built.skills.errors["bad.md"] = "broken"
    built.library.errors["worse.json"] = "broken too"
    built.runner.functions.pop("number_gate", None)
    second = built.check()
    third = built.check(functions={"code.extra": len})
    return [first, list(second), second, third]


class Store:
    """the stored graph of a skill: `versions` and `graph` may be an exception to raise"""

    def __init__(self, versions, graph=None):
        self.versions, self.graph, self.reads = versions, graph, []

    def graph_versions(self, graph_id):
        self.reads.append(["versions", graph_id])
        if isinstance(self.versions, Exception):
            raise self.versions
        return self.versions

    def read_graph(self, graph_id):
        self.reads.append(["read", graph_id])
        if isinstance(self.graph, Exception):
            raise self.graph
        return self.graph


def stored_graph(name="verify_claim"):
    skill = converted_run.load_skill(os.path.join(SKILLS, name + ".md"))
    pipeline = Library(LIBRARY).resolve(skill["pipeline"], "pipeline")
    nodes = converted_run._latest_nodes(os.path.join(LIBRARY, "nodes"))
    found = converted_run.pipeline_graph.convert({k: v for k, v in pipeline.items() if not k.startswith("_")}, nodes, 300)
    return converted_run.pipeline_graph.bind_skill(found["graph"], nodes, skill, None)


STORES = {
    "none": lambda: Store([]),
    "not_found": lambda: Store(StorageError("not_found")),
    "invalid": lambda: Store(StorageError("invalid")),
    "driver": lambda: Store(OSError("lost")),
    "read_fails": lambda: Store([{"version": 1}], StorageError("conflict")),
    "read_missing": lambda: Store([{"version": 1}], StorageError("not_found")),
    "graph": lambda: Store([{"version": 1}, {"version": 4}], stored_graph()),
    "no_answer_step": lambda: Store([{"version": 2}], {"id": "verify.single@1", "nodes": [], "edges": []}),
}


def core_stored():
    out = []
    for name, make in STORES.items():
        store = make()
        built = make_core(graph_store=store)
        with mock.patch.object(core.log, "warning") as warned:
            result = run(built.run, "verify_claim", INPUTS["verify_claim"], started_by="command")
        out.append([name, result[0], shown(result[1]) if result[0] == "ok" else result[1:], records(built), store.reads, [plain([str(a) for a in c.args]) for c in warned.call_args_list]])
    for more in ({"pipeline": "verify.single@1"}, {"should_stop": lambda: True}):
        store = STORES["graph"]()
        built = make_core(graph_store=store)
        out.append([sorted(more), shown(built.run("verify_claim", INPUTS["verify_claim"], started_by="command", **more)), records(built), store.reads])
    for answer in (None, converted_run.ConversionError("nope")):                      # REQ-RUN-064: the answer step, and a pipeline that no longer converts
        built = make_core(graph_store=STORES["graph"]())
        with mock.patch.object(converted_run, "answer_step", side_effect=answer, return_value="step.gone"):
            out.append([shown(built.run("verify_claim", INPUTS["verify_claim"], started_by="command")), records(built)])
    return out


def core_stored_paths():
    """the stored graph exists but the run takes another path (REQ-RUN-062); the lookup on its own"""
    out = []
    asking = {"nodes": [{"id": "q", "kind": "ask_user"}], "edges": []}
    for ask in (None, len):
        for graph in (asking, {"nodes": []}):
            for refusal in (None, converted_run.ConversionError("nope")):
                built = make_core(graph_store=STORES["graph"]())
                seen = []
                built.graph = lambda skill, g=graph: (g, [], {})
                built.runner.run = lambda *a, **k: seen.append([a[2], k]) or "old runner"
                fields = built.run_log.next_run_fields
                built.run_log.next_run_fields = lambda **k: seen.append(k) or fields(**k)      # why the run takes another path
                with mock.patch.object(core, "validate_pipeline", return_value=[]), mock.patch.object(converted_run, "run_converted", side_effect=refusal or ValueError("ran")):
                    out.append([ask is None, len(graph["nodes"]), refusal is None, run(built.run, "verify_claim", {"claim": "c"}, started_by="command", ask=ask), seen, records(built)])
    built = make_core()
    skill = built.skills.get("verify_claim")
    out.append([built._lookup(skill, None), built._lookup(skill, "p")])
    built.graph_store = STORES["invalid"]()
    out.append([built._lookup(skill, None), built._lookup(skill, "p")])
    return out


def ended(status, **more):
    return types.SimpleNamespace(**{"status": status, "answer": {"a": 1}, "events": [{"kind": "tool_call"}], "error": None, **more})


def core_converted():
    """what the graph path gets and how its end becomes a result, a record and events"""
    out = []
    ends = [ended("done"), ended("budget", error="budget: search_calls", answer=None), ended("budget"), ended("failed", error="boom"), ended("refused", error=None),
            None]
    for one in ends:
        for stop in (None, lambda: False, "late"):
            built = make_core(conversion_dir=folder())
            asked, events, calls = [], [], []
            if stop == "late":
                stop = lambda: asked.append(1) or len(asked) > 1

            def fake(*args, **kwargs):
                calls.append([args, sorted(kwargs), kwargs["model"] is built.runner.model, {n: [t.budget_key, t.func is None] for n, t in kwargs["tools"].items()},
                              kwargs["skills_dir"], kwargs["library_dir"], kwargs["graph"], sorted(kwargs["functions"]), kwargs["door_tools"]])
                return one

            with mock.patch.object(converted_run, "bound_checks", return_value={"verify_claim": {}}) as bound, mock.patch.object(converted_run, "run_converted", side_effect=fake):
                result = run(built.run, "verify_claim", INPUTS["verify_claim"], started_by="command", should_stop=stop, on_event=events.append,
                             tools={"extra": len, "web_search": Tool(None, "search_calls")}, user="unused")
            out.append([result[0], shown(result[1]) if result[0] == "ok" else result[1:], calls, events, records(built), plain(bound.call_args.args),
                        [e.get("run") == result[1].run_id for e in events]])
    built = make_core(conversion_dir=folder())
    skill = built.skills.get("verify_claim")
    graph = built.graph(skill)[0]
    for more in ({}, {"started_by": "command", "stored": ("g", 1, {"nodes": []}), "unused": {"reason": "x"}, "inputs_none": True}):
        more.pop("inputs_none", None)
        with mock.patch.object(converted_run, "run_converted", return_value=ended("done")):
            out.append([run(lambda: shown(built._run_converted("verify_claim", skill, graph, None if more else {}, **more))), records(built)])
    with mock.patch.object(core, "validate_pipeline", return_value=["one", "two"]):
        out.append(run(built._run_converted, "verify_claim", skill, graph, {}))
    out.append(run(built._run_converted, "research", built.skills.get("research"), graph, {}))
    return out


def core_run_plain():
    out = []
    for name in sorted(INPUTS):
        model = Model()
        built = make_core(model=model)
        result = built.run(name, INPUTS[name], started_by="command")
        out.append([name, shown(result), model.calls, records(built)])
    built = make_core(conversion_dir=folder())
    out.append(run(built.run, "nothing", {}))
    seen = []
    built.runner.run = lambda skill, graph, inputs, **kw: seen.append([skill["pipeline"], skill["name"], inputs, kw]) or "ran"
    out.append([run(built.run, "research", {"question": "q"}, pipeline="research.decompose@1", extra=1), seen, built.skills.get("research")["pipeline"]])
    out.append([core._missing_answer_text("s", "g", 3), core._refusal("g", 1, {"nodes": [], "edges": []}, None), run(core._refusal, "g", 1, stored_graph(), {"claim": 1})])
    with mock.patch.object(core.graph_rule_set, "run_check", return_value={"status": "refused", "broken": [{"rule": "R1", "parts": ["a", 2]}, {"rule": "R2", "parts": []}]}) as checked:
        out.append([core._refusal("g", 1, {}, {"claim": 1, "evidence": 2}), sorted(checked.call_args.args[1])])
    return out


# --- kokoro_setup -------------------------------------------------------------------------------------------------------------------

def setup_backend():
    out = []
    for settings in ({}, {"data_dir": "d", "store_name": "n", "store": "files"}, {"data_dir": "/abs"}, {"store": "database"}, {"store": "database", "database_url": ""},
                     {"store": "other", "database_url": "u"}, {"store": "database", "database_url": "postgres://x"}):
        fake = types.SimpleNamespace(PostgresBackend=lambda url: ["postgres", url])
        with mock.patch.dict(sys.modules, {"mia_kokoro.storage_postgres": fake}), mock.patch.object(kokoro_setup, "FileBackend", lambda *a: ["files", *a]):
            out.append(run(kokoro_setup.open_backend, settings, "/root"))
    return out


def setup_model():
    out = []
    for settings in ({}, {"ollama_host": "http://h", "unreachable_text": "gone", "keep_alive": "5m"}, {"address": "a", "port": 1}, {"ollama_host": ""}):
        seen = []
        fake = types.SimpleNamespace(Client=lambda host: seen.append(["client", host]) or "client")

        class Ollama:
            @classmethod
            def from_profiles(cls, client, profiles, **kw):
                seen.append([client.kind, client.unreachable_text, client._client, profiles, kw])
                return "model"

        with mock.patch.dict(sys.modules, {"ollama": fake}), mock.patch.object(kokoro_setup, "OllamaModel", Ollama):
            out.append([kokoro_setup.open_model(settings, "profiles"), seen])
    return out


class Access:
    def account_of(self, request):
        return request

    def is_owner(self, account):
        return account == "anna"


def recorder(seen, name, result):
    def made(*args, **kwargs):
        seen.append([name, args, kwargs, list(kwargs)])
        return result(*args, **kwargs) if callable(result) else result
    return made


def setup_services():
    out = [[kokoro_setup.NoAccess().account_of("x"), kokoro_setup.NoAccess().is_owner("x"), REPO]]
    built_core = types.SimpleNamespace(runner=types.SimpleNamespace(functions={"read_context": "rc"}))
    options = ({"settings": None}, {"settings": {"author": "a", "trusted_code": False, "shipped_author": "s", "shipped_evidence": "e", "reason_imported": "r", "default_user": "u"}},
               {"settings": {}, "graphs": "my graphs", "core_options": {"model": "other", "graph_store": "g2", "registry": "r2", "default_user": "d2", "more": 1},
                "workflow_options": {"is_owner": "mine", "pins": 1}, "toolbox_options": {"events": "ev", "trusted_code": "t", "shipped_author": "x"}})
    for given in options:
        seen, access = [], Access()
        patches = [mock.patch.object(kokoro_setup.graph_model, "GraphModel", recorder(seen, "graphs", "graphs")),
                   mock.patch.object(kokoro_setup.workflow_library, "WorkflowLibrary", recorder(seen, "workflows", "workflows")),
                   mock.patch.object(kokoro_setup, "Core", recorder(seen, "core", built_core)), mock.patch.object(kokoro_setup, "Toolbox", recorder(seen, "toolbox", "toolbox")),
                   mock.patch.object(kokoro_setup, "Harness", recorder(seen, "harness", "harness")),
                   mock.patch.object(kokoro_setup.graph_service, "GraphReader", recorder(seen, "reader", "reader")),
                   mock.patch.object(kokoro_setup.graph_service, "GraphWriter", recorder(seen, "writer", "writer")),
                   mock.patch.object(kokoro_setup.graph_service, "BuilderRuns", recorder(seen, "builder_runs", "builder_runs")),
                   mock.patch.object(kokoro_setup.context_builder, "core_build", recorder(seen, "core_build", "build"))]
        for patch in patches:
            patch.start()
        try:
            services = kokoro_setup.make_services(backend="backend", store="store", model="model", profiles="profiles", library="library", registry="registry",
                                                  access=access, runs_dir="runs", skills_dir="skills", **given)
        finally:
            mock.patch.stopall()
        same = services.settings is given["settings"]
        owners = [kw.get("is_owner") == access.is_owner for _n, _a, kw, _k in seen if "is_owner" in kw] + [a[1] == access.is_owner for n, a, _kw, _k in seen if n == "toolbox"]
        out.append([list(vars(services)), {k: v for k, v in vars(services).items() if k not in ("core", "access")}, same, owners,
                    [[n, a, {k: v for k, v in kw.items() if k != "is_owner"}, k] for n, a, kw, k in seen]])
    return out


def setup_build():
    out = []
    parts = [agent_registry.AgentParts("one", {"ping": len})]
    for settings, more in ((None, {}), ({"data_dir": "d", "runs_dir": "r", "skills_dir": "s", "library_dir": "l"}, {"model": "given", "tables": ("t",), "parts": parts, "access": "acc"}),
                           ({"root": "", "data_dir": "d"}, {"model": "m"}), ({"default_profile": "p"}, {"access": 0, "model": 0})):
        seen, root = [], folder()
        given = None if settings is None else dict(settings, root=root) if "root" not in settings else dict(settings)
        patches = [mock.patch.object(kokoro_setup.os, "getcwd", return_value=root), mock.patch.object(kokoro_setup, "open_backend", recorder(seen, "backend", "backend")),
                   mock.patch.object(kokoro_setup.storage, "Storage", recorder(seen, "store", "store")),
                   mock.patch.object(kokoro_setup.ModelProfiles, "from_settings", recorder(seen, "profiles", "profiles")),
                   mock.patch.object(kokoro_setup, "open_model", recorder(seen, "model", "opened")),
                   mock.patch.object(kokoro_setup.os, "makedirs", recorder(seen, "makedirs", None)),
                   mock.patch.object(kokoro_setup, "Library", recorder(seen, "library", "library")),
                   mock.patch.object(kokoro_setup, "make_services", recorder(seen, "services", "services"))]
        for patch in patches:
            patch.start()
        try:
            services = kokoro_setup.build(given, **more)
        finally:
            mock.patch.stopall()
        calls = []
        for name, args, kwargs, keys in seen:
            if name == "services":
                registry = kwargs.pop("registry")
                calls.append([sorted(registry.functions()), type(kwargs["access"]).__name__])
                keys = sorted(keys)
                kwargs = {k: v for k, v in kwargs.items()}
            calls.append([name, args, kwargs, keys])
        out.append([services, sorted(given or {}), calls])
    return out


# --- converted_run ------------------------------------------------------------------------------------------------------------------

def watched(seen):
    """the calls run_converted makes to set up the registries of the common operations"""
    def keep(name):
        real = getattr(common_operations, name)

        def call(*args, **kwargs):
            if name == "register_run":
                kwargs = dict(kwargs)
            seen.append([name, [a for a in args if isinstance(a, (str, int))], {k: (sorted(v) if k == "tool_keys" and not v else v) for k, v in kwargs.items()}])
            return real(*args, **kwargs)
        return mock.patch.object(common_operations, name, call)
    return [keep(n) for n in ("reset", "register_model", "register_tool", "register_run", "register_control", "bind")]


def one_run(name, inputs, **more):
    seen = []
    model = more.pop("model", Model())
    patches = watched(seen) + [mock.patch.object(converted_run.uuid, "uuid4", return_value=types.SimpleNamespace(hex="0123456789abcdef"))]
    for patch in patches:
        patch.start()
    try:
        result = run(converted_run.run_converted, name, inputs, model=model, skills_dir=SKILLS, library_dir=LIBRARY, **more)
    finally:
        mock.patch.stopall()
    if result[0] == "ok":
        done = result[1]
        result = ["ok", done.status, done.answer, done.values, done.named, done.error, done.events]
    return [result, seen, getattr(model, "calls", None)]


def converted_runs():
    given = {"web_search": Tool(lambda **kw: [], "search_calls"), "fetch_page": lambda **kw: {"text": ""}, "gone": Tool(None, "search_calls"), "none": None}
    out = [[name, one_run(name, INPUTS[name], tools=given)] for name in sorted(INPUTS)]
    out.append(one_run("verify_claim", None, model=None))
    out.append(one_run("verify_claim", INPUTS["verify_claim"], run_id="r1", door_tools={"web_search": "search_calls", "other": None}, tool_calls="door",
                       tools={"web_search": Tool(len, "ignored")}, skill_changes={"model": {"profile": "p2"}, "budget": {"steps": 1}}, should_stop=lambda: False,
                       functions={"read_context": len}))
    out.append(one_run("verify_claim", INPUTS["verify_claim"], graph=stored_graph()))
    changed = stored_graph()
    next(n for n in changed["nodes"] if n["id"] == "descriptor.model")["data"]["value"] = {"model": "other", "options": None}
    out.append(one_run("research", INPUTS["research"], tools=given, should_stop=lambda: True))
    out.append(one_run("verify_claim", INPUTS["verify_claim"], graph=changed))
    with mock.patch.object(converted_run.pipeline_graph, "convert", return_value={"graph": None, "refused": "why", "result": None}):
        out.append(one_run("verify_claim", {}))
        out.append(run(converted_run.answer_step, "verify_claim", SKILLS, LIBRARY))
    out.append([run(converted_run.answer_step, name, SKILLS, LIBRARY) for name in sorted(INPUTS) + ["nothing"]])
    return out


def converted_parts():
    out = []
    for status, budget_end, named in (("done", None, None), ("done", "seconds", ["a"]), ("failed", None, ["a"]), ("failed", "steps", None), ("refused", "steps", [])):
        result = types.SimpleNamespace(status=status, values={"v": 1}, named=named)
        made = converted_run.ConvertedRun(result, "answer", ({"kind": "x"},), budget_end)
        out.append([list(vars(made)), vars(made)])
    out.append(vars(converted_run.ConvertedRun(types.SimpleNamespace(status="stopped", values=None), None)))
    nodes = folder()
    for sub, name, version, mark in (("a", "1", 1, "one"), ("a", "2", 3, "three"), ("a", "3", 2, "two"), ("b", "1", 0, "zero"), ("b", "2", 3, "again")):
        os.makedirs(os.path.join(nodes, sub), exist_ok=True)
        with open(os.path.join(nodes, sub, name + ".json"), "w", encoding="utf-8") as fp:
            json.dump({"id": "n" if mark != "zero" else "z", "version": version, "mark": mark}, fp)
    out.append(converted_run._latest_nodes(nodes))
    out.append(converted_run.pipeline_ref({"id": "p", "version": 2}))

    seen = []

    class Box:
        def __init__(self, stage_error=None):
            self.stage_error = stage_error

        def run_stage(self, *args):
            seen.append(["run_stage", args])
            if self.stage_error:
                raise converted_run.ToolboxError(self.stage_error)
            return "staged"

        def run(self, *args, **kwargs):
            seen.append(["run", args, kwargs])
            return "ran"

        def look_up(self, tid):
            seen.append(["look_up", tid])
            return {"trust": "t:" + tid}

    nodes = {"m": {"kind": "model", "body": {}}, "t": {"kind": "tool", "body": {"tool": "web_search"}}, "c": {"body": {}}}
    for error in (None, "no_stage", "refused"):
        box = Box(error)
        call = converted_run._node_call(box, nodes, {"profile": "p"} if error else {"profile": "p", "options": {"x": 1}})
        out.append([run(call, use, {"a": 1}) for use in ("m@2", "t", "c@1", "missing")])
        graph = {"nodes": [{"id": "d", "data": {"type": "data"}}, {"id": "s", "data": {"type": "transform", "toolbox_id": "tb"}}, {"id": "u", "data": {"toolbox_id": "tc"}}]}
        stages, trust = converted_run.stages_from_toolbox(graph, box)
        out.append([sorted(stages), trust("s"), run(trust, "d"), run(stages["s"].function, {"i": 1}, ["o"], {"n": 1})])
    out.append([seen, converted_run._NoEvents().record({"e": 1})])
    return out


def converted_checks():
    records_dir, skills = folder(), folder()
    skill = converted_run.load_skill(os.path.join(SKILLS, "verify_claim.md"))
    ref = converted_run.pipeline_ref(Library(LIBRARY).resolve(skill["pipeline"], "pipeline"))
    run_file = os.path.join(records_dir, "run.jsonl")
    open(run_file, "w").close()
    good = {"verdict": "PASS", "suite": "s", "run": run_file, "pins": "p", "skill_version": skill["version"], "pipeline": skill["pipeline"], "pipeline_resolved": ref}
    out = []
    changes = [{}, {"verdict": "FAIL"}, {"suite": ""}, {"run": ""}, {"pins": None}, {"skill_version": -1}, {"pipeline": "x"}, {"pipeline_resolved": "x@9"}, {"pipeline_resolved": None},
               {"run": "gone.jsonl"}, {"run": "tools/eval.py"}]
    for change in changes + ["[1]", "{bad"]:
        with open(os.path.join(records_dir, "verify_claim.json"), "w", encoding="utf-8") as fp:
            fp.write(change if isinstance(change, str) else json.dumps(dict(good, **change)))
        with open(os.path.join(records_dir, "no_such_skill.json"), "w", encoding="utf-8") as fp:
            json.dump(good, fp)
        out.append([converted_run.load_checks(records_dir), converted_run.bound_checks(records_dir, SKILLS, LIBRARY), run(converted_run.bound_checks, records_dir, skills, LIBRARY)])
    out.append([converted_run.load_checks("/no/such"), converted_run.bound_checks("/no/such", SKILLS, LIBRARY)])
    return out


# --- agent_registry -----------------------------------------------------------------------------------------------------------------

def registry_parts():
    made = []
    one = agent_registry.AgentParts("one", {"f": len, "g": abs}, lambda harness: made.append(harness) or {"k": len, "j": abs})
    again = agent_registry.AgentParts("one", {"h": max})
    two = agent_registry.AgentParts("two", {"g": max}, lambda harness: {"k": max})
    bare = agent_registry.AgentParts("bare")
    out = []
    for parts in ((), [one, again, two, bare], [bare, two, one]):
        registry = agent_registry.registry(parts)
        out.append([[p.name for p in registry.parts], [(k, v.__name__) for k, v in registry.functions().items()], [(k, v.__name__) for k, v in registry.targets().items()],
                    [(k, v.__name__) for k, v in registry.targets("h").items()]])
    given = {"f": len}
    copied = agent_registry.AgentParts("c", given)
    return out + [made, [copied.functions == given, copied.functions is given, bare.functions, bare.targets], agent_registry.Registry().parts]


SCENARIOS = (core_wiring, core_library, core_graph, core_check, core_stored, core_stored_paths, core_converted, core_run_plain, setup_backend, setup_model, setup_services, setup_build,
             converted_runs, converted_parts, converted_checks, registry_parts)


def digest(scenario):
    text = json.dumps(plain(scenario()), ensure_ascii=True)      # key order kept: records are written as they come
    return hashlib.sha256(text.encode("utf8")).hexdigest()[:16]


DIGESTS = {
    "core_wiring": "2c7a730834e26757",
    "core_library": "d155f2004aa55d12",
    "core_graph": "61b2940110c285ed",
    "core_check": "5f59849d53f75c46",
    "core_stored": "99f5bb44dd5dd6b2",
    "core_stored_paths": "3c1bfb796ed7b429",
    "core_converted": "b89139bf72a688c4",
    "core_run_plain": "1a24854eb4762263",
    "setup_backend": "e50348ed69525cc9",
    "setup_model": "1c0643b0e2d80b00",
    "setup_services": "5ad3c13581d9a1dc",
    "setup_build": "05a5e06f1aa759f0",
    "converted_runs": "9f420bbd329a4a32",
    "converted_parts": "fb5b332317dd1d77",       # ConvertedRun has code_steps since G-V4.GRAPHAPI.CODE T-03; nothing else differs
    "converted_checks": "2e7fa2233c458c45",
    "registry_parts": "4515aba6e6791aeb",
}


class Characterization(unittest.TestCase):
    def test_every_scenario_behaves_as_before_the_cleanup(self):
        """REQ-KOK-046 to 049 (OC-1): each scenario gives the digest of the code before the gate cleanup. Example: registry_parts."""
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario.__name__):
                self.assertEqual(digest(scenario), DIGESTS.get(scenario.__name__))


if __name__ == "__main__":
    if "--print" in sys.argv:
        setUpModule()
        print("\n".join('    "%s": "%s",' % (s.__name__, digest(s)) for s in SCENARIOS))
    else:
        unittest.main()
