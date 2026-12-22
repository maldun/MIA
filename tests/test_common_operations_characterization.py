"""
Characterization of common_operations, graph_service and pipeline_model (G-V4.KOKORO.FOLDER T-19 step 2, REQ-KOK-046 to 049). The gate cleanup
restructures them; the behaviour must stay byte for byte, the texts of the errors and the order of the events included. Every function runs over a
fixed corpus and its result is compared with a digest taken from the code before the cleanup. A digest that differs names the case that changed.
No network, no model.
Run with the MIA virtualenv: python tests/test_common_operations_characterization.py       (print the digests: ... --print)
"""
import contextvars
import hashlib
import inspect
import json
import os
import sys
import tempfile
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import common_operations as ops        # noqa: E402
import graph_service as gs             # noqa: E402
import pipeline_model as pm            # noqa: E402
from mia_kokoro import context_builder, control_flow, graph_model, storage, storage_files, toolbox      # noqa: E402


def digest(value):
    text = json.dumps(value, default=lambda v: "<%s>" % type(v).__name__, ensure_ascii=True)
    return hashlib.sha256(text.encode("utf8")).hexdigest()[:16]


def error(exc):
    out = [type(exc).__name__, str(exc)]
    for field in ("status", "code", "fields", "detail"):
        if field in vars(exc):
            out.append([field, getattr(exc, field)])
    cause = exc.__cause__
    out.append(None if cause is None else [type(cause).__name__, str(cause)])
    return out


def run(function, *args, **kwargs):
    try:
        return ["ok", function(*args, **kwargs)]
    except Exception as exc:                                    # the corpus records every error as it is
        return ["error"] + error(exc)


def fresh(function):
    """`function()` in a context of its own, so no state of another case shows"""
    def call():
        ops.reset()
        return function()
    return contextvars.copy_context().run(call)


def shape(function):
    return [[p.name, p.kind.name, None if p.default is p.empty else repr(p.default)] for p in inspect.signature(function).parameters.values()]


def public(module):
    out = {}
    for name, value in sorted(vars(module).items()):
        if name.startswith("_") or name in ("Any", "Callable", "Final", "TYPE_CHECKING", "Protocol", "TypedDict", "Json", "Mapping", "cast",
                                            "Iterator", "Generator", "dataclass", "annotations", "is_dict", "is_list"):
            continue
        if inspect.ismodule(value) or name.startswith("HTTP_"):
            continue
        if inspect.isclass(value) and value.__module__ == module.__name__:
            out[name] = [[c.__name__ for c in value.__mro__],
                         {n: shape(getattr(value, n)) for n in sorted(vars(value)) if not n.startswith("_") or n == "__init__"
                          if callable(getattr(value, n))}]
        elif inspect.isfunction(value) and value.__module__ == module.__name__:
            out[name] = shape(value)
    return out


# --- common_operations -------------------------------------------------------------------------------------------------------------

def surface():
    wanted = {"common_operations": public(ops), "graph_service": public(gs), "pipeline_model": public(pm)}
    # the core's own entries only: an agent that other tests import first (mia_registrations) adds its functions to the same table
    own = [n for n, f in ops.FUNCTIONS.items() if f.__module__.startswith("mia_kokoro.") and n != "converse"]      # MIA registers `converse`
    wanted["tables"] = [own, list(ops.APP_BUILT), type(ops.FUNCTIONS).__name__, list(pm.KINDS), pm.ModelServerUnreachableError.default_text]
    wanted["imports"] = [hasattr(ops, n) for n in ("checks", "context_builder", "extraction", "number_gate", "research", "verification", "web_tools",
                                                   "control_flow", "BudgetExceeded", "NodeError", "NOT_COUNTED", "render", "check_schema")]
    wanted["graph_imports"] = [hasattr(gs, n) for n in ("context_builder", "graph_model", "graph_profiles", "graph_rule_set", "HEADER_FIELDS", "KIND_HEADER_FIELDS",
                                                        "NotFound", "Refused", "derive", "editor_entries", "keep", "problems_of", "restore_version", "Storage",
                                                        "StorageError", "Toolbox", "ToolboxError", "WorkflowLibrary")]
    return wanted


def picks():
    value = {"a": [{"b": 1}, {"b": None}], "": 2, "c": "text"}
    paths = ("", "a", "a.0.b", "a.1.b", "a.2", "a.x", "c.0", "c.d", "..a..1", "z", "a.0.b.c", 5)
    return [run(ops.pick_field, value, p) for p in paths] + [run(ops.pick_field, [1, 2], "-1"), run(ops.FUNCTIONS["pick_field"], value)]


def late_and_bind():
    def body():
        out = [run(ops.FUNCTIONS[n]) for n in ops.APP_BUILT]
        out.append(run(ops.bind, "nothing", len))
        out.append(run(ops.bind, "web_confirm", lambda **a: sorted(a)))
        out.append(run(ops.call, "web_confirm", {"b": 1, "a": 2}))
        out.append(run(ops.call, "absent", {}))
        ops.bind("read_context", lambda **a: {"event": {"graph": "g", "tokens": 3}, "args": a})
        out.append(run(ops.call, "read_context", {"q": 1}))
        out.append(ops.run_events())                                  # outside a run: nothing is kept
        ops.register_run()
        out.append(run(ops.call, "read_context", {"q": 2}))
        out.append(ops.run_events())
        made = ops.app_built("characterized")
        out.append(run(made))
        ops.bind("characterized", lambda: "made")
        out.append(run(made))
        ops.reset()
        out.append(run(made))
        ops.bind("characterized", lambda: "again")
        out.append(run(made))
        return out
    return fresh(body)


def quote_checked():
    def body():
        saved = context_builder.quote_check_event
        context_builder.quote_check_event = lambda record: {"kind": "quote_check", "of": record}
        try:
            wrapped = ops._quote_checked(lambda **a: a)
            out = [wrapped(x=1), ops.run_events()]
            ops.register_run()
            out += [wrapped(x=2), ops.run_events()]
        finally:
            context_builder.quote_check_event = saved
        return out
    return fresh(body)


def registries():
    def body():
        def tool(a=1, b=2):
            return [a, b]

        out = [run(ops.resolve_tool, d) for d in (None, {}, "x", {"tool": 3}, {"tool": ["t"]}, {"tool": "t"})]
        ops.register_tool("t", tool, settings=["a"])
        ops.register_tool("plain", tool)
        for d in ({"tool": "t"}, {"tool": "t", "settings": {"a": 5}}, {"tool": "t", "settings": {"z": 1, "b": 2, "a": 0}},
                  {"tool": "t", "settings": None}, {"tool": "plain", "settings": {"a": 1}}):
            found = run(ops.resolve_tool, d)
            out.append(["ok", found[1]()] if found[0] == "ok" else found)
        out += [run(ops.resolve_model, d) for d in (None, {}, {"model": 1}, {"model": "light"})]
        ops.register_model("light", "CHAT")
        out += [run(ops.resolve_model, d) for d in ({"model": "light"}, {"model": "light", "options": {}}, {"model": "light", "options": {"t": 0}})]
        ops.reset()
        out += [run(ops.resolve_tool, {"tool": "t"}), run(ops.resolve_model, {"model": "light"})]
        other = []
        ops.register_model("here", "X")
        thread = threading.Thread(target=lambda: other.append(run(ops.resolve_model, {"model": "here"})))
        thread.start()
        thread.join()
        return out + other
    return fresh(body)


def runs_and_ends():
    def body():
        out = [ops.run_events(), ops.budget_end(), run(ops.note_budget_end, ops.BudgetExceeded("x")), ops.budget_end()]
        ops.register_run({"a": 1}, {"t": "a"}, None, None, "r1")
        state = ops._state().run
        out.append({k: v for k, v in state.items() if k != "lock"})
        out.append(list(state))
        ops.note_budget_end(ops.BudgetExceeded("seconds", 2))
        out.append(ops.budget_end())
        ops.note_budget_end(ops.BudgetExceeded("steps"))
        out.append(ops.budget_end())
        ops.register_run()
        ops.note_budget_end(ValueError())
        out.append([ops.budget_end(), list(ops._state().run), ops._state().run["run_id"]])
        events = ops.run_events()
        events.append("mine")
        out.append(ops.run_events())
        return out
    return fresh(body)


def control():
    def body():
        out = [run(ops.control_step, {}, [], {"node": 1})]
        saved = control_flow.run_construct

        def construct(node, inputs, outputs, call, limits):
            if node == "end":
                raise ops.BudgetExceeded("steps")
            if node == "bad":
                raise ValueError("bad construct")
            return {"node": node, "inputs": inputs, "outputs": outputs, "call": call, "limits": limits}

        control_flow.run_construct = construct
        try:
            ops.register_control("CALL")
            out.append(run(ops.control_step, {"a": 1}, ["o"], {"node": "n"}))
            ops.register_control("CALL2", "LIMITS")
            ops.register_run()
            out.append(run(ops.control_step, {}, [], {"node": "n"}))
            out.append(run(ops.control_step, {}, [], {"node": "bad"}))
            out.append(run(ops.control_step, {}, [], {"node": "end"}))
            out.append(ops.budget_end())
        finally:
            control_flow.run_construct = saved
        return out
    return fresh(body)


class Chat:
    def __init__(self, *replies):
        self.replies, self.calls = list(replies), []

    def chat(self, messages, **kwargs):
        self.calls.append([messages, kwargs])
        return self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]


SCHEMA = {"type": "object", "properties": {"n": {"type": "integer"}, "s": {"type": "string"}, "t": {"type": "string"}, "u": {"type": "string"},
                                            "v": {"type": "string"}, "w": {"type": "string"}}, "required": ["n", "s", "t", "u", "v", "w"]}
GOOD = '{"n": 1, "s": "a", "t": "a", "u": "a", "v": "a", "w": "a"}'
MODEL_CASES = (
    ("sys {{a}} {{zz}}", "say {{a}}", None, {"a": "x"}, 1, ("plain",)),
    ("", "say {{a}}", None, {"a": [1, 2]}, 1, ("plain",)),
    (None, "t", SCHEMA, {}, 1, (GOOD,)),
    ("s", "t", SCHEMA, {}, 1, ("```json\n" + GOOD + "\n```",)),
    ("s", "t", SCHEMA, {}, 1, ("not json", GOOD)),
    ("s", "t", SCHEMA, {}, "2", ("{}", "[1]", GOOD)),
    ("s", "t", SCHEMA, {}, 1, ("{}",)),
    ("s", "t", SCHEMA, {}, 0, ("nope",)),
    ("s", "t", SCHEMA, {}, -1, ("nope",)),
    ("s", "t", SCHEMA, {}, 1.9, ("{}",)),
    ("s", "{{missing}}", None, {}, 1, ("x",)),
    ("s", "t", SCHEMA, {}, "one", (GOOD,)),
    ("s", "t", SCHEMA, {}, 1, (None,)),
)


def model_steps():
    out = []
    for system, template, schema, variables, retries, replies in MODEL_CASES:
        def body():
            chat = Chat(*replies)
            ops.register_model("light", chat)
            found = run(ops.model_step, system, template, schema, dict(variables, model={"model": "light", "options": {"o": 1}}), retries)
            return [found, chat.calls]
        out.append(fresh(body))
    out.append(fresh(lambda: run(ops.model_step, "s", "t", None, {})))
    return out


class Refusal(Exception):
    def __init__(self, code):
        super().__init__("refused " + code)
        self.code = code


class Door:
    def __init__(self, outcome):
        self.outcome, self.calls = outcome, []

    def call(self, context, name, args):
        self.calls.append([context, name, args])
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return self.outcome


def failing(exc, cause=None):
    def tool(**args):
        raise exc from cause
    return tool


def tool_case(function, budget=None, keys=None, door=None, door_tools=None, name="t", times=1, register=True, run_id="r"):
    def body():
        if register:
            ops.register_tool("t", function, settings=("k",))
            ops.register_run(budget, keys, door, door_tools, run_id)
        else:
            ops.register_tool("t", function, settings=("k",))
        out = [run(ops.tool_step, {"tool": {"tool": name}, "x": 1}) for _ in range(times)]
        state = ops._state().run
        return out + [ops.run_events(), ops.budget_end(), state.get("calls"), door.calls if door else None]
    return fresh(body)


def tool_steps():
    echo = lambda **a: a
    return [
        tool_case(echo, register=False), tool_case(echo), tool_case(echo, name="nope"), tool_case(echo, keys={"t": "k1"}, times=2),
        tool_case(echo, {"k1": 1}, {"t": "k1"}, times=3), tool_case(echo, {"k1": 0}, {"t": "k1"}),
        tool_case(failing(ValueError("boom")), {"k1": 5}, {"t": "k1"}, times=2),
        tool_case(failing(Refusal("bad_arguments")), {"k1": 5}, {"t": "k1"}),
        tool_case(failing(Refusal("other")), {"k1": 5}, {"t": "k1"}),
        tool_case(failing(ops.BudgetExceeded("z"), Refusal("budget")), {"k1": 5}, {"t": "k1"}),
        tool_case(failing(ops.BudgetExceeded("z")), {"k1": 5}, {"t": "k1"}),
        tool_case(failing(Refusal("unknown_tool"))),
        tool_case(echo, {"n": 3, "m": 4}, door=Door({"output": "o", "trust": "untrusted"}), door_tools={"t": "n", "u": "m", "v": "absent"}),
        tool_case(echo, {"n": 1}, {"t": "n"}, door=Door({"output": "o", "trust": "trusted"}), door_tools={"t": "n"}, times=2),
        tool_case(echo, {"n": 3}, {"t": "n"}, door=Door(Refusal("budget")), door_tools={"t": "n"}),
        tool_case(echo, door=Door(Refusal("budget")), door_tools={"t": ""}),
        tool_case(echo, {"n": 3}, {"t": "n"}, door=Door(Refusal("unknown_tool")), door_tools={"t": "n"}),
        tool_case(echo, {"n": 3}, {"t": "n"}, door=Door(KeyError("k")), door_tools={"t": "n"}),
        tool_case(echo, {"n": 3}, {"t": "n"}, door=Door({"output": "o"}), door_tools={"t": "n"}),
        tool_case(echo, door=Door({"output": 1, "trust": 2}), door_tools={"other": "n"}),
        tool_case(echo, door=Door({"output": 1, "trust": 2}), door_tools={"nope": "n"}, name="nope"),
        fresh(lambda: run(ops.tool_step, {})),
    ]


# --- pipeline_model ----------------------------------------------------------------------------------------------------------------

def turns():
    held = pm.ModelTurns()
    order = []
    out = [held.waiting(), held._next()]
    held.acquire("chat")
    held.acquire("background")                       # the holder calls again: no wait
    held.release()

    def take(kind, name):
        held.acquire(kind)
        order.append(name)
        held.release()

    threads = []
    for n, (kind, name) in enumerate((("background", "b1"), ("background", "b2"), ("chat", "c1"), ("chat", "c2"))):
        threads.append(threading.Thread(target=take, args=(kind, name), daemon=True))
        threads[-1].start()
        while sum(held.waiting().values()) <= n:
            time.sleep(0.001)
    out.append(held.waiting())
    held.release()
    for thread in threads:
        thread.join(10)
    out += [order, held.waiting(), run(held.acquire, "other"), run(pm.ModelTurns().release)]
    return out


class Spy(pm.ModelTurns):
    def __init__(self):
        super().__init__()
        self.log = []

    def acquire(self, kind):
        self.log.append(["acquire", kind])

    def release(self):
        self.log.append(["release"])


class ConnectError(Exception):
    pass


class ReadTimeout(Exception):
    pass


class Client:
    other = "attribute"

    def __init__(self, outcome=None):
        self.outcome = outcome

    def chat(self, *args, **kwargs):
        if kwargs.get("stream"):
            return self._stream()
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return ["chat", list(args), kwargs]

    def generate(self, *args, **kwargs):
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return ["generate", list(args), kwargs]

    def _stream(self):
        yield "one"
        if isinstance(self.outcome, Exception):
            raise self.outcome
        yield "two"


def turn_client():
    out = []
    outcomes = (None, ConnectionError("c"), ConnectError("e"), ReadTimeout("r"), ValueError("v"),
                type("ConnectTimeout", (Exception,), {})("t"), type("RemoteProtocolError", (Exception,), {})("p"),
                type("ReadError", (Exception,), {})("q"))
    for outcome in outcomes:
        for text in (None, "gone"):
            spy = Spy()
            client = pm.TurnClient(Client(outcome), spy, "chat", text)
            row = [run(client.chat, 1, model="m"), run(client.generate, "g"), client.other, client.kind, client.unreachable_text]
            row.append(run(lambda: list(client.chat(stream=True))))
            stream = client.chat(stream=True)
            row.append(len(spy.log))
            row += [next(stream), len(spy.log)]
            stream.close()
            out.append(row + [spy.log])
    out.append(run(pm.ModelServerUnreachable))
    out.append(run(lambda: str(pm.ModelServerUnreachable(""))))
    return out


class Reply:
    def __init__(self):
        self.calls = []
        self.counts = {}

    def chat(self, **kwargs):
        self.calls.append(kwargs)
        return dict({"message": {"content": "answer"}}, **self.counts)


def profiles():
    cfgs = ({}, {"version": "v", "llm_options": {"a": 1}}, {"version_light": "l", "default_profile": "light"},
            {"version_tiny": "t", "llm_options_tiny": {"b": 2}, "version_light": "l", "default_profile": "nope"})
    out = []
    for cfg in cfgs:
        made = pm.ModelProfiles.from_settings(cfg)
        out.append([made.profiles, made.profile, made.current(), made.lookup("light"), made.lookup("zz"),
                    run(made.switch, "light"), made.profile, run(made.switch, "zz"), made.profile])
    out += [run(pm.ModelProfiles, {}), pm.ModelProfiles({"b": ["m", None], "a": ("n", {})}, "a").profiles,
            [pm.ModelProfiles.FULL, pm.ModelProfiles.LIGHT, pm.ModelProfiles.TINY]]
    return out


def ollama():
    client = Reply()
    table = pm.ModelProfiles({"full": ("big", {"t": 1, "u": 2}), "light": ("small", None)})
    model = pm.OllamaModel.from_profiles(client, table, keep_alive="5m", think=True)
    out = [[model.keep_alive, model.think, model.client is client]]
    for args in ((None, None), ("big", None), ("other", None), (None, "current"), (None, "light"), (None, "zz"), ("small", "light"), ("", "")):
        out.append(model.resolve(*args))
    for counts in ({}, {"prompt_eval_count": 3, "eval_count": 4}, {"prompt_eval_count": 3}, {"prompt_eval_count": 3, "eval_count": "4"}):
        client.counts = counts
        out.append(model.chat_with_usage([{"role": "user", "content": "q"}], {"s": 1}, options={"u": 9}))
        out.append(model.chat([], profile="light"))
    plain = pm.OllamaModel(client, table.lookup, table.current)
    out.append(plain.chat([], model="m"))
    return out + client.calls


# --- graph_service -----------------------------------------------------------------------------------------------------------------

def untimed(value):
    if isinstance(value, dict):
        return {k: ("<time>" if k == "time" else untimed(v)) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [untimed(v) for v in value]
    return value


def step(i, kind="transform", toolbox_id=None, **data):
    return {"id": i, "data": dict({"type": kind}, **({"toolbox_id": toolbox_id} if toolbox_id else {}), **data)}


def steps_and_places():
    class Box:
        def look_up(self, tid):
            if tid != "known":
                raise toolbox.ToolboxError("unknown", tid)
            return {"trust": "trusted", "lifecycle": "released", "reason": None}

    graph = {"nodes": [step("a", toolbox_id="known"), step("b", "master", "gone"), step("c", "data"), {"id": "d"}, step("e", toolbox_id="known")],
             "edges": [{"from": "c", "to": "a", "data": {"role": "code"}}, {"from": "c", "to": "b"}, {"from": "a", "to": "e", "data": None}]}
    out = [gs.steps_of(graph, Box()), gs.steps_of(dict(graph, kind="context"), None)]
    places = ({"x": 1, "y": 2.5}, {"x": True, "y": 1}, {"x": 1, "y": False}, {"x": float("nan"), "y": 1}, {"x": 1, "y": float("inf")},
              {"x": "1", "y": 1}, {"x": 1}, {}, None, [1, 2], {"x": -3, "y": 0, "z": "?"})
    return out + [run(gs.a_place, p) for p in places]


def context(graph_id, **more):
    return dict({"id": graph_id, "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "d", "categories": [],
                 "relations": [], "nodes": [], "edges": []}, **more)


def workflow(graph_id):
    return {"id": graph_id, "kind": "workflow", "context_graph_id": "", "testbench_id": "", "description": "w",
            "nodes": [step("in", "data")], "edges": []}


def proposals(name, data, items, model):
    lines = [x for x in data.decode().splitlines() if x]
    return {"workflow": "context.build", "model": model, "items": [list(i) for i in items], "document": {"name": name, "sha256": None},
            "proposals": [{"id": "p%d" % n, "kind": "item", "name": line, "passages": [line], "passage_match": [None], "matches": None}
                          for n, line in enumerate(lines, 1)]}


def wait(runs, run_id):
    for _ in range(1000):
        if runs.result(run_id)["state"] != "running":
            break
        time.sleep(0.01)
    return runs.result(run_id)


def services():
    with tempfile.TemporaryDirectory() as folder:
        backend = storage_files.FileBackend(folder)
        reader = gs.GraphReader(backend)
        writer = gs.GraphWriter(backend, reader)
        models = graph_model.GraphModel(storage.Storage(backend), "owner")
        out = [models.save_graph(context("ctx")).saved, models.save_graph(context("ctx2", budget=9)).saved, models.save_graph(workflow("wf")).saved]
        out += [reader.list_graphs(), run(reader.read_graph, "ctx"), run(reader.read_graph, "ctx", 1), run(reader.read_graph, "ctx", 0),
                run(reader.read_graph, "ctx", 2), run(reader.read_graph, "nowhere"), run(reader.versions, "ctx"), run(reader.versions, "nowhere"),
                run(reader.read_arrangement, "ctx"), run(reader.read_arrangement, "nowhere"), run(reader.changes, "ctx"), run(reader.toolbox_entries)]
        reader.toolbox.seed_controls()
        out.append(run(reader.toolbox_entries))
        bodies = (None, {}, {"graph": 1}, {"graph": {"nodes": 1, "edges": []}}, {"graph": {"nodes": [], "edges": 1}},
                  {"graph": {"nodes": [], "edges": [{"id": 1}]}}, {"graph": {"nodes": [], "edges": [1]}},
                  {"graph": {"nodes": [], "edges": []}}, {"graph": {"nodes": [], "edges": [], "description": "new", "budget": 5, "id": "other"}})
        for graph_id in ("ctx", "wf"):
            for body in bodies:
                out.append(run(reader.sent_graph, graph_id, body))
                out.append(run(writer.check, graph_id, body))
        out.append(run(writer.check, "ctx", {"graph": {"nodes": [step("x", "nonsense")], "edges": []}}))
        item = {"id": "i", "data": {"type": "item", "name": "n", "source": "f.md: n"}}
        fields = [{"name": "name", "input": "text", "required": True}, {"name": "source", "input": "text", "required": True}]
        with_item = {"graph": {"nodes": [item], "edges": [], "categories": [{"id": "item", "fields": fields}]}}
        out += [run(writer.check, "ctx", with_item), run(writer.editable, "ctx"), run(writer.editable, "wf"), run(writer.editable, "nowhere"),
                run(writer.save, "ctx", {"graph": {"nodes": [], "edges": []}, "expected_version": 7}, "anna"),
                run(writer.save, "ctx", {"graph": {"nodes": [], "edges": []}}, "anna"),
                run(writer.save, "ctx", dict(with_item, expected_version=1), "anna"),
                run(writer.save, "ctx", dict(with_item, changes=[{"op": "nope"}]), "anna"),
                run(writer.save, "ctx", {"graph": dict(with_item["graph"], description="e"), "changes": [{"op": "nope"}]}, "anna"),
                run(reader.changes, "ctx"), run(reader.read_graph, "ctx")]
        for body in (None, {}, {"version": "1"}, {"version": True}, {"version": 9}, {"version": 1, "reason": "  why "}, {"version": 1, "reason": 3}):
            out.append(run(writer.restore, "ctx", body, "ben"))
        writer.save("ctx", with_item, "anna")
        for body in (None, {}, {"positions": 1}, {"positions": {"i": 1}}, {"positions": {"zz": 1}}, {"positions": {"i": {"x": 1.5, "y": 2.5}, "zz": None}}):
            out.append(run(writer.save_arrangement, "ctx", body, "ben"))
        out += [run(reader.read_arrangement, "ctx"), run(writer.save_arrangement, "nowhere", {}, "ben")]
        writer.save("ctx2", {"graph": {"nodes": [], "edges": [], "categories": with_item["graph"]["categories"]}}, "anna")
        copies = (None, {}, {"step": "i"}, {"step": "i", "target": 1}, {"step": "i", "target": "ctx2", "version": "1"},
                  {"step": "i", "target": "ctx2", "version": True}, {"step": "i", "target": "nowhere"}, {"step": "i", "target": "wf", "name": ""},
                  {"step": "i", "target": "ctx2", "name": ""}, {"step": "i", "target": "ctx2", "name": "a/b"}, {"step": "i", "target": "ctx2", "name": 3},
                  {"step": "i", "target": "ctx"}, {"step": "zz", "target": "ctx2"}, {"step": "i", "target": "ctx2", "version": 1},
                  {"step": "i", "target": "ctx2", "version": 99}, {"step": "i", "target": "ctx2"}, {"step": "i", "target": "ctx2"},
                  {"step": "i", "target": "ctx2", "name": "j"})
        out += [run(writer.copy_step, "ctx", body, "cara") for body in copies]
        out += [run(writer.copy_step, "nowhere", {"step": "i", "target": "ctx2"}, "cara"), run(reader.read_graph, "ctx2"), run(reader.changes, "ctx2"),
                run(reader.list_graphs)]
        return untimed(out)


def builds():
    with tempfile.TemporaryDirectory() as folder:
        backend = storage_files.FileBackend(folder)
        models = graph_model.GraphModel(storage.Storage(backend), "owner")
        models.save_graph(context("ctx"))
        models.save_graph(workflow("wf"))
        runs = gs.BuilderRuns(backend)
        out = [runs.build, runs.result("none"), runs.runs]
        for name, data, graph, model in (("a.docx", b"x", "ctx", "light"), ("a.md", b"  ", "ctx", "light"), ("a.md", b"\xff", "ctx", "light"),
                                         ("a.md", b"x", "nowhere", "light"), ("a.md", b"x", "wf", "light"), ("a.md", b"x", "ctx", "tiny")):
            out.append(run(runs.start, name, data, graph, model, "anna"))
        out.append(dict(runs.runs))
        seen = []

        def done(found):
            seen.append(None if found is None else found)
            return found

        ids = []

        def one(build, data=b"One.\nTwo.\n"):
            runs.build = build
            run_id = runs.start("a.md", data, "ctx", "full", "anna")
            ids.append(run_id)
            result = done(wait(runs, run_id))
            return json.loads(json.dumps(result).replace(run_id, "<run>"))

        out.append(one(None))
        out.append(one(failing_build(ValueError("broken"))))
        out.append(one(failing_build(KeyError())))
        out.append(one(failing_build(RuntimeError())))
        out.append(one(proposals))
        out.append(one(proposals, b"Three.\n"))
        out.append([len(i) for i in ids])
        out.append(gs.GraphReader(backend).read_graph("ctx"))
        out.append(gs.GraphReader(backend).versions("ctx"))
        saved = graph_model.GraphModel.save_graph
        graph_model.GraphModel.save_graph = lambda self, graph: graph_model.SaveResult(False, None, None, "some_rule")
        try:
            out.append(one(proposals, b"Four.\n"))
        finally:
            graph_model.GraphModel.save_graph = saved
        text = json.dumps(untimed(out), default=repr)
        for run_id in ids:
            text = text.replace(run_id, "<run>")
        return json.loads(text)


def failing_build(exc):
    def build(name, data, items, model):
        raise exc
    return build


def refused_error():
    return [run(lambda: (_ for _ in ()).throw(gs.BuilderRefused(1, "c"))), run(lambda: (_ for _ in ()).throw(gs.BuilderRefused(2, "d", "e"))),
            [c.__name__ for c in (ops.ToolMissing, ops.ModelMissing) if issubclass(c, ops.DescriptorRefused)]]


CASES = {f.__name__: f for f in (surface, picks, late_and_bind, quote_checked, registries, runs_and_ends, control, model_steps, tool_steps, turns,
                                 turn_client, profiles, ollama, steps_and_places, services, builds, refused_error)}


EXPECTED = {
    'surface': 'ab9714b39761254e',
    'picks': '19a4bae4e4cf4e42',
    'late_and_bind': '34550f95cf43bfae',
    'quote_checked': 'a5f9a4c88e4f0d34',
    'registries': 'aa5b2606d2a1995d',
    'runs_and_ends': 'c42d974dea5cf541',
    'control': '0d716fe10d23b0bd',
    'model_steps': 'a3d73e8914d11dc6',
    'tool_steps': '7ecfdde962a1c026',
    'turns': 'f0c349cc390831f8',
    'turn_client': 'fdf24328cd97e517',
    'profiles': '578aa1f7847072e0',
    'ollama': 'c1634d1a4c902bb2',
    'steps_and_places': '443b19aa3faf1968',
    'services': '01b4371367e4b92d',
    'builds': '1b3c09b749a38099',
    'refused_error': '7ee402eb66bf6a7e',
}


class Characterization(unittest.TestCase):
    def test_every_case_gives_the_recorded_result(self):
        """REQ-KOK-046 to 049: the outputs of the three modules are those of the code before the cleanup."""
        for name, case in CASES.items():
            with self.subTest(case=name):
                self.assertEqual(digest(case()), EXPECTED.get(name))


if __name__ == "__main__":
    if "--print" in sys.argv:
        for name, case in CASES.items():
            print("    %r: %r," % (name, digest(case())))
    elif "--dump" in sys.argv:
        for name, case in CASES.items():
            print(name, json.dumps(case(), default=lambda v: "<%s>" % type(v).__name__))
    else:
        unittest.main()
