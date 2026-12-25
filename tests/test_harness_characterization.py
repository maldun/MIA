"""
Characterization of the evaluation harness (G-V4.KOKORO.FOLDER T-19 step 2, REQ-KOK-046 to 049): the gate cleanup restructures mia_kokoro/harness.py; its
behaviour must stay byte for byte, the texts of its errors and reports included. Every function and target runs over a fixed corpus with fake models, runners
and platforms, and its result is compared with a digest taken from the code before the cleanup. A digest that differs names the function whose output changed.
No network, no model, no suite of the repository; temporary paths are replaced before the digest.
Run with the MIA virtualenv: python tests/test_harness_characterization.py       (print the digests: ... --print)
"""
import copy
import hashlib
import inspect
import json
import os
import shutil
import sys
import tempfile
import types
import unittest
from collections.abc import Mapping
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import harness as H                   # noqa: E402

TMP = []                              # the temporary roots of this run, replaced in every digest


def plain(value):
    """read-only tables and sets as the dicts and sorted lists they equal, everything else as its type"""
    if isinstance(value, Mapping):
        return dict(value)
    if isinstance(value, (set, frozenset)):
        return sorted(value, key=repr)
    return "<%s>" % type(value).__name__


def digest(value):
    text = json.dumps(value, default=plain, ensure_ascii=True)      # key order kept: records are written as they come
    for root in TMP:
        text = text.replace(root, "<tmp>")
    return hashlib.sha256(text.encode("utf8")).hexdigest()[:16]


def run(function, *args, **kwargs):
    """the result of a call, or the type and the text of the error it raises"""
    try:
        return ["ok", function(*args, **kwargs)]
    except Exception as exc:                                    # the corpus records every error as it is
        return ["error", type(exc).__name__, str(exc)]


def folder():
    path = tempfile.mkdtemp(prefix="harness-char-")
    TMP.append(path)
    return path


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fp:
        fp.write(text)
    return path


def sha(text, kind=hashlib.sha256):
    return kind(text.encode("utf8")).hexdigest()


def signatures():
    """the names, kinds and defaults of the parameters of the public callables"""
    names = ["Suite", "Suite.select", "load_suite", "list_suites", "read_reference", "CountingModel", "FixtureResponse", "FixtureWebSession", "FixtureWebSession.get", "fixture_tools",
             "fixture_checks", "Run", "Run.save", "load_run", "latest_run", "Harness", "Harness.run", "Harness._run_skill", "Harness._run_case", "format_report", "format_compare", "judge_counts",
             "mark_judge_verdicts", "load_calibrations", "require_same_cases", "suite_sha1", "sample_cases", "case_input"]
    out = []
    for name in names:
        found = H
        for part in name.split("."):
            found = getattr(found, part)
        out.append([name, [[p.name, int(p.kind), None if p.default is p.empty else getattr(p.default, "__name__", repr(p.default))] for p in inspect.signature(found).parameters.values()]])
    return out


# --- suites ------------------------------------------------------------------------------------------------------------------------

def case(n="a", **more):
    return dict({"id": n, "claim": "c " + n, "truth": True}, **more)


def suite_folder(root, name, meta, cases):
    path = os.path.join(root, name)
    os.makedirs(path, exist_ok=True)
    if meta is not None:
        write(os.path.join(path, "suite.json"), meta if isinstance(meta, str) else json.dumps(meta))
    if cases is not None:
        write(os.path.join(path, "cases.jsonl"), "".join((c if isinstance(c, str) else json.dumps(c)) + "\n" for c in cases) + "\n  \n")
    return path


def meta(name, kind="checks", **more):
    return dict({"name": name, "description": "d " + name, "target": dict({"kind": kind}, **more)})


BAD_CASES = ["{not json", "[1]", {"claim": "x"}, {"id": 5}, {"id": ""}, case("a"), case("a"), case("b", colour=1, size=2), {"id": "c", "expect": "pass"},
             {"id": "d", "claim": "x"}, case("e", truth="yes"), case("f", expect="maybe"), case("g", expect="Passed"), case("h", tags="t"), case("i", truth=None, expect=None)]
TEXT_RULES = [{"id": "a", "input": "x", "truth": True}, {"id": "b", "input": "x", "truth": True, "gold": {"rules": []}}, {"id": "c", "input": "x", "truth": True, "gold": {"rules": "r"}},
              {"id": "d", "input": "x", "truth": True, "gold": []}]
EXTRACTION = [{"id": "a", "input": {"text": "one two"}, "truth": True, "gold": [{"type": "t", "anchor": "one"}]}, {"id": "b", "input": {"text": "one"}, "truth": True, "gold": [{"type": "t", "anchor": "three"}]},
              {"id": "c", "input": "x", "truth": True, "gold": [{"type": "t", "anchor": "three"}]}, {"id": "d", "input": {}, "truth": True, "gold": [{"type": "t"}]},
              {"id": "e", "input": {}, "truth": True, "gold": ["x"]}, {"id": "f", "input": {}, "truth": True}, {"id": "g", "input": {}, "truth": True, "gold": []},
              {"id": "h", "input": {}, "truth": True, "gold": [{"type": "t", "anchor": "z"}]}]


def as_data(suite):
    if isinstance(suite, Exception):
        return [type(suite).__name__, str(suite)]
    return [suite.name, suite.description, suite.target, suite.cases, suite.path]


def load_cases():
    root = folder()
    specs = [("good", meta("good"), [case("a", tags=["x"]), case("b", note="n")]), ("nosuite", None, [case()]), ("badjson", "{", [case()]), ("nocases", meta("nocases"), None),
             ("empty", meta("empty"), []), ("wrongname", meta("other"), [case()]), ("notarget", {"name": "notarget", "target": "x"}, [{"id": "a", "truth": True}]),
             ("nokind", {"name": "nokind", "target": {}}, [{"id": "a", "truth": True}]), ("bad", meta("bad"), BAD_CASES), ("rules", meta("rules", "text_rules"), TEXT_RULES),
             ("extract", meta("extract", "extraction"), EXTRACTION), ("own", meta("own", "mine"), [{"id": "a", "truth": True}, {"id": "b", "input": 1, "truth": True}]),
             ("flow", meta("flow", "workflow"), [{"id": "a", "expect": "equal", "input": {}}]), ("z.holdout", meta("z.holdout"), [case()])]
    out = [run(lambda p=suite_folder(root, *s): as_data(H.load_suite(p))) for s in specs]
    write(os.path.join(root, "nodir", "readme"), "x")
    write(os.path.join(root, "loose"), "x")
    out.append(run(lambda: [as_data(s) for s in H.list_suites(root)]))
    out.append(run(lambda: [as_data(s) for s in H.list_suites(root, holdout=True)]))
    out.append(H.list_suites(os.path.join(root, "absent")))
    out.append(run(lambda: as_data(H.load_suite(os.path.join(root, "good") + os.sep))))
    return out


def select_cases():
    cases = [case("a", tags=["x", "y"]), case("b", tags=["retired", "x"]), case("c", tags=["split:holdout"]), case("d")]
    out = []
    for name in ("s", "s.holdout"):
        suite = H.Suite(name, "d", {"kind": "checks"}, cases)
        out.append(suite.path)
        for kwargs in ({}, {"tags": ["x"]}, {"tags": []}, {"only": ["a", "c"]}, {"only": []}, {"limit": 1}, {"limit": 0}, {"include_retired": True}, {"tags": ["x", "y"], "only": ["a"], "limit": 5}):
            out.append([c["id"] for c in suite.select(**kwargs)])
    return out


def reference_cases():
    root = folder()
    path = write(os.path.join(root, "in.txt"), "Gr\u00fc\u00dfe")
    here = "tests/helpers/__init__.py" if os.path.isfile(os.path.join(REPO, "tests", "helpers", "__init__.py")) else "requirements-core.txt"
    with open(os.path.join(REPO, here), "rb") as fp:
        good = hashlib.sha256(fp.read()).hexdigest()
    relative = H.read_reference({"path": here, "sha256": good}, "c1")
    with open(os.path.join(REPO, here), encoding="utf-8", newline="") as fp:
        same = relative == fp.read()
    return [run(H.read_reference, {"path": path, "sha256": sha("Gr\u00fc\u00dfe")}, "c1"), run(H.read_reference, {"path": path, "sha256": "0"}, "c2"),
            run(H.read_reference, {"path": os.path.join(root, "no"), "sha256": "0"}, "c3"), run(H.read_reference, {"path": "no/such/file"}, "c4")[:2], same,
            [c.__name__ for c in H.InputReferenceError.__mro__]]


def sample_and_input():
    cases = [case("a", tags=["pair:1"]), case("b"), case("c", tags=["pair:1"]), case("d", tags=["retired"]), case("e", tags=["x", "pair:2"]), case("f", tags=["pair:2"]), case("g"), case("h")]
    out = [[c["id"] for c in H.sample_cases(cases, n, seed)] for n in (0, 1, 2, 3, 5, 7, 20) for seed in (0, 7, "s")]
    pin = {"seed": 3, "temperature": 0.5, "name": "m"}
    out += [run(H.case_input, {"input": {"claim": "c"}}, pin), run(H.case_input, {"input": {"claim": "c", "evidence": "e", "x": 1}}, pin), run(H.case_input, {"input": {}}, pin)]
    root = folder()
    path = suite_folder(root, "s", meta("s"), [case()])
    out += [H.suite_sha1(path), H.suite_sha1(root), H.suite_sha1(None) if not os.path.isfile("suite.json") else {}, H.suite_sha1("")]
    return out


# --- the recorded web ----------------------------------------------------------------------------------------------------------------

PAGES = {"https://a.example/1": {"body": "<html><head><title>Tarn Museum</title></head><body><p>The Tarn Museum was founded in 1954 by Anna Berg.</p><p>{{PAD:200}}</p></body></html>"},
         "https://b.example/2": {"body": "<p>The Rivertown Bridge was designed by Hartmann for the museum city.</p>", "status": 404, "content_type": "text/plain", "headers": {"X-A": "1"}},
         "https://c.example/3": {"error": "timeout", "search_text": "Unreachable page about the Tarn Museum founded long ago"},
         "https://d.example/4": {"error": "unreachable"}, "https://e.example/5": {"body": ""}, "https://f.example/6": {"search_text": "", "body": "Museum {{PAD:5}} founded bridge"}}
FIX = {"pages": PAGES, "searches": {"exact": [{"url": "https://a.example/1", "title": "T", "snippet": "s"}, {"url": "u"}], "none": []}, "keyword_search": True}
QUERIES = ["exact", "none", "Tarn Museum founded", "who designed the Rivertown Bridge", "the and for", "", "zebra", None]


def response(r):
    return [r.status_code, r.headers, r.encoding, r.raw, r.text, [len(c) for c in r.iter_content()], b"".join(r.iter_content(7)).decode("utf8", "replace"), run(r.json), r.close()]


def web_cases():
    out = [response(H.FixtureResponse()), response(H.FixtureResponse(201, "\u00e4" * 70000, "text/plain", {"A": "b", "Content-Type": "x"}, {"k": 1}))]
    for fixtures in (FIX, dict(FIX, keyword_search=False), {}, {"searches": {"__down__": True}}):
        session = H.FixtureWebSession(fixtures)
        for query in QUERIES:
            out.append(run(lambda: response(session.get(H.SEARXNG_FIXTURE_URL + "/search", params={"q": query}))))
        out.append(run(lambda: response(session.get(H.SEARXNG_FIXTURE_URL))))
        for url in list(PAGES) + ["https://no.example/"]:
            out.append(run(lambda: response(session.get(url, timeout=3))))
        out.append(run(lambda: response(session.get("https://a.example/1", params={"q": "p"}))))
        out += [session.calls, session.pages is fixtures.get("pages", session.pages), session.keyword_search]
    out.append(H.FixtureWebSession._pad("a{{PAD:12}}b"))
    return out


def stable(value):
    """the answer of a tool without what depends on the clock"""
    if isinstance(value, Mapping):
        return {k: stable(v) for k, v in value.items() if k not in ("fetched_at", "retrieved_at", "time", "seconds", "at")}
    return [stable(v) for v in value] if isinstance(value, (list, tuple)) else value


def tool_cases():
    tools, session = H.fixture_tools(FIX)
    out = [sorted(tools), [tools[n].budget_key for n in sorted(tools)], type(session).__name__]
    for query in ("Tarn Museum founded", "exact"):
        out.append(stable(run(tools["web_search"].func, query, 3)))
    for url in ("https://a.example/1", "https://b.example/2", "https://c.example/3"):
        out.append(stable(run(tools["fetch_page"].func, url)))
    out.append(session.calls)
    core = types.SimpleNamespace(library="lib", sandbox="box", runner=types.SimpleNamespace(tools={"calc": 1, "web_search": 2}, functions={"mine": "m", "citation_check": "old"}))
    built = []
    with mock.patch.object(H.checks, "CheckRunner", lambda *a, **k: built.append((a, k)) or "runner"):
        runner, web = H.fixture_checks(core, FIX)
    (library, functions, names), options = built[0]
    found = functions()
    return out + [runner, type(web).__name__, library, names(), list(found), found["mine"], found["citation_check"] == "old", options]


# --- the harness ---------------------------------------------------------------------------------------------------------------------

class Model:
    def chat(self, messages, schema=None, model=None, profile=None, options=None, **more):
        return [messages, schema, model, profile, options, more]


def result(status="done", answer=None, error=None, events=(1, 2), cost=None):
    return types.SimpleNamespace(status=status, answer=answer, error=error, events=list(events), cost=cost or {})


class Runner:
    def __init__(self, answers):
        self.answers, self.calls = answers, []
        self.model, self.broker_factory, self.tools, self.functions = Model(), "broker", {}, {}

    def run(self, skill, graph, inputs, **kwargs):
        if "tools" in kwargs:
            kwargs["tools"] = sorted(kwargs["tools"])
        self.calls.append([skill, graph, inputs, kwargs])
        self.model.chat([{"content": "1234"}, {}], schema="s")
        answer = self.answers[len(self.calls) % len(self.answers)]
        if isinstance(answer, Exception):
            raise answer
        return answer


SKILL = {"name": "sk", "version": 3, "pipeline": "p@1", "budget": {"steps": 2, "seconds": 9}, "model": {"profile": "light", "options": {"num_ctx": 8}}}


def core(answers, skills=None):
    table = dict({"sk": SKILL, "bare": {"name": "bare", "version": 1, "model": None, "budget": {}}} if skills is None else skills)
    store = types.SimpleNamespace(get=table.get, folder="skills_dir")
    return types.SimpleNamespace(runner=Runner(answers), skills=store, library=types.SimpleNamespace(shipped_dir="lib_dir"), sandbox="box",
                                 graph=lambda skill: ("graph of " + skill["name"], None), checks=types.SimpleNamespace(run=lambda claim, **k: {"status": "pass", "claim": claim, "k": k}))


def clock():
    ticks = iter(range(1000, 100000, 3))
    return lambda: next(ticks) + 0.12345


VARIANTS = [{}, {"name": "v", "skill": "bare"}, {"pipeline": "p@2", "model": "full", "budget": {"steps": 5}}, {"model": "gemma"}, {"skill": "missing"}, {"converted": True, "pipeline": "p@3"}]
PIN = {"id": "MP-1", "name": "m:1", "digest": "d", "seed": 4, "temperature": 0.25, "other": 1}
PINS = [None, PIN, dict(PIN, num_ctx=None), {"name": "m:2", "seed": 1, "temperature": 0}]

PLAN_GOLD = {"lookups": [1, 2]}
ANSWERS = {
    "pipeline": [result(answer={"status": "pass"}), result(answer={"verdict": "fail"}), result("failed", {"status": "pass"}, "boom"), result(answer="text"), result(answer={}), ValueError("broken")],
    "plan": [result(answer={"subquestions": [{"id": 1, "question": "a b", "query": "a b"}], "needs_calculation": False}), result("failed", None, "boom"), result(answer="x"), result(answer={}), KeyError("k")],
    "research": [result(answer={"answer": "1954", "status": "answered", "sources": [{"url": "https://a.example/1", "quote": "founded in 1954"}]}), result("budget", None, "over"), result(answer=None), RuntimeError("r")],
    "extraction": [result(answer={"claims": []}), result(answer={"claims": "x"}), result("failed", {}, "boom"), result(answer=7), result(answer={"claims": [{"type": "t", "anchor": "one", "data": {}}]}), OSError("o")],
}
CASES = {
    "pipeline": [{"id": "1", "input": {"q": 1}, "expect": "pass", "truth": True, "tags": ["x"]}, {"id": "2", "input": "i", "truth": False}],
    "plan": [{"id": "1", "input": {"question": "a b?"}, "gold": PLAN_GOLD, "expect": "pass"}, {"id": "2", "input": {"question": "c"}, "gold": {}}],
    "research": [{"id": "1", "input": {"question": "when"}, "gold": {"must_include": [["1954"]]}, "expect": "pass"}, {"id": "2", "input": {"question": "who"}, "gold": {"kind": "unknown"}}],
    "extraction": [{"id": "1", "input": {"text": "one two"}, "gold": [{"type": "t", "anchor": "one"}], "expect": "pass"}, {"id": "2", "input": {"text": "x"}, "gold": [], "truth": True}],
}


def outcome(harness, suite, **kwargs):
    seen = []
    made = run(harness.run, suite, progress=lambda done, total, record: seen.append([done, total, record["case"]]), **kwargs)
    if made[0] == "ok":
        made = ["ok", made[1].header, made[1].records]
    return [made, seen, harness.pin]


def skill_target_cases(kind):
    root = folder()
    path = suite_folder(root, "s", meta("s", kind), [case()])
    write(os.path.join(path, "web.json"), json.dumps(FIX))
    out = []

    def converted(name, inputs, **kwargs):
        model = kwargs.pop("model")
        kwargs["tools"] = sorted(kwargs.get("tools", {}))
        return result(answer={"status": "pass", "claims": [], "seen": [name, inputs, kwargs, model.chat(["m"], schema="s", model="x", profile="y", options={"seed": 9, "n": 1}, z=1)]})

    for variant in VARIANTS:
        for status_field in (None, "verdict"):
            target = dict({"kind": kind, "skill": "sk", "fixtures": "web.json"}, **({"status_field": status_field} if status_field else {}))
            suite = H.Suite("s", "d", target, CASES[kind], path)
            made = core(ANSWERS[kind])
            harness = H.Harness(made, clock=clock())
            for pin in PINS[:2] if status_field else PINS:
                if pin and variant.get("model"):
                    pin = None
                with mock.patch.object(H.converted_run, "run_converted", converted):
                    out.append([outcome(harness, suite, variant=variant, repeats=3, pin=pin), made.runner.calls, harness.counter.snapshot()])
                made.runner.calls = []
    out.append(made.skills.get("sk"))
    return out


def checks_target_cases():
    root = folder()
    path = suite_folder(root, "s", meta("s"), [case()])
    write(os.path.join(path, "web.json"), json.dumps(FIX))
    out, built = [], []

    def runner(library, functions, names, sandbox=None):
        built.append(sandbox)
        return types.SimpleNamespace(run=lambda claim, **k: {"status": "open", "claim": claim, "k": k, "names": names()})

    made = core([result()])
    harness = H.Harness(made, clock=clock())
    with mock.patch.object(H.checks, "CheckRunner", runner):
        for target in ({"kind": "checks"}, {"kind": "checks", "include_web": 1}, {"kind": "checks", "fixtures": "web.json"}, {"kind": "checks", "fixtures": "web.json", "include_web": True}):
            out.append(outcome(harness, H.Suite("s", "d", target, [case("a"), case("b"), {"id": "c"}], path)))
    return out + [built]


def run_cases():
    root = folder()
    path = suite_folder(root, "s", meta("s"), [case()])
    ref = write(os.path.join(root, "in.txt"), "text")
    good, bad = {"result_ref": {"path": ref, "sha256": sha("text")}}, {"result_ref": {"path": ref, "sha256": "0"}}
    out = []

    def target(one, variant, suite):
        if one["id"] == "boom":
            raise ZeroDivisionError("zero")
        if one["id"] == "ref":
            H.read_reference({"path": ref, "sha256": "1"}, "ref")
        if one["id"] == "cost":
            return "pass", {"cost": {"calls": 3, "tokens": 40}, "score": {"ok": True}}
        if one["id"] == "cost2":
            return "fail", {"cost": {"seconds": 1.5}, "score": "not a table"}
        if one["id"] == "long":
            return "open", {"text": "\u00e4" * 4000, "o": object.__name__}
        if one["id"] == "exact":
            return "open", "x" * 2998
        if one["id"] == "over":
            return "open", "x" * 2999
        return "pass", None

    platform = types.SimpleNamespace(run_case=lambda workflow, version, given, options: {"status": "done", "outputs": {"status": "pass"}, "run_id": "r", "cost": {"tokens": 2}, "events": [], "o": options})
    registry = types.SimpleNamespace(targets=lambda h: {"mine": target, "registered": lambda c, v, s: ("pass", type(h).__name__)})
    bare = H.Harness(clock=clock())
    out.append([list(bare.targets), bare.counter, bare.pin, bare.calibrations, bare.core])
    harness = H.Harness(clock=clock(), targets={"mine": target, "checks": target}, platform=platform, registry=registry)
    out.append([list(harness.targets), type(harness.targets["workflow"]).__name__])
    cases = [case("a", input=good), case("boom"), case("cost"), case("cost2"), case("long"), case("exact"), case("over"), case("r", tags=["retired"])]
    calibrations = {"j": {"kappa": 0.7}}
    harness.calibrations = calibrations
    mine = H.Suite("s", "d", {"kind": "mine"}, cases, path)
    out.append(outcome(harness, mine, repeats=2))
    out.append(outcome(harness, mine, variant={"name": "n", "model": "x"}, only=["a"], include_retired=True, limit=1, pin=None))
    out.append(outcome(harness, mine, variant={"model": "x"}, pin=PIN))
    out.append(outcome(harness, mine, variant={"model": "x"}, pin={}))
    out.append(outcome(harness, mine, repeats=0))
    out.append(outcome(harness, H.Suite("s", "d", {"kind": "mine"}, [case("ref")], path)))
    out.append(outcome(harness, H.Suite("s", "d", {"kind": "mine"}, [case("a", input=good), case("b", input=bad)], path), pin=PIN))
    out.append(outcome(harness, H.Suite("s", "d", {"kind": "nothing"}, cases, path), pin=PIN))
    flow = H.Suite("s", "d", {"kind": "workflow", "workflow": "w", "version": 2}, [case("a", input={"q": 1})], path)
    out.append(outcome(harness, flow))
    out.append(outcome(harness, flow, pin=PIN))
    made = core([result()], skills={"sk": SKILL, "nopipe": {"name": "nopipe", "version": 2}})
    made.runner.model = None
    plain_core = H.Harness(made, clock=clock(), targets={"mine": target})
    out.append(plain_core.counter)
    for extra, variant in (({}, {}), ({"skill": "sk"}, {}), ({"skill": "sk"}, {"skill": "nopipe"}), ({"skill": "nopipe"}, {"pipeline": "v"}), ({"skill": "no"}, {})):
        out.append(outcome(plain_core, H.Suite("s", "d", dict({"kind": "mine"}, **extra), [case("a")], path), variant=variant))
    own = types.SimpleNamespace(runner=types.SimpleNamespace(model=None), skills={}, registry=registry)
    out.append(list(H.Harness(own, targets={"checks": None}).targets))
    pinned = H.Harness()
    skill = {"model": {"name": "z", "options": {"a": 1, "seed": 0}}}
    out.append([pinned._pinned(dict(skill)) == skill, pinned._pinned({"model": None})])
    pinned.pin = PIN
    out.append([pinned._pinned(copy.deepcopy(skill)), pinned._pinned({})])
    return out


def counting_cases():
    model = H.CountingModel(types.SimpleNamespace(chat=lambda messages, **k: ["reply", k]))
    first = model.snapshot()
    out = [first, model.chat([{"content": "abc"}, {"content": 12}, {}], temperature=1), model.chat([]), model.snapshot()]
    pinned = H._PinnedChat(Model(), PIN)
    return out + [pinned.chat("m"), pinned.chat("m", "s", "other", "light", {"seed": 1, "k": 2}, extra=3)]


# --- saved runs, judges, comparison -------------------------------------------------------------------------------------------------

def saved_cases():
    root = folder()
    header = {"suite": "s", "variant": {"name": "v"}, "started": 86400.5, "repeats": 1, "u": "\u00e4"}
    made = H.Run(header, [{"case": "a", "x": {1, 2} and "set"}, {"case": "b", "y": "\u00e4", "kind": "other"}])
    path = made.save(os.path.join(root, "results"))
    with open(path, encoding="utf-8") as fp:
        text = fp.read()
    loaded = H.load_run(path)
    out = [os.path.basename(path), text, loaded.header, loaded.records]
    out.append(run(H.load_run, write(os.path.join(root, "bare.jsonl"), '{"case": "a"}\n')))
    for name in ("s__v__2", "s__v__1", "s__w__9", "s2__v__5", "s__v__3"):
        write(os.path.join(root, "runs", name + (".jsonl" if name != "s__v__3" else ".txt")), "")
    runs = os.path.join(root, "runs")
    out += [H.latest_run(runs, "s"), H.latest_run(runs, "s", "v"), H.latest_run(runs, "s", ""), H.latest_run(runs, "t"), H.latest_run(os.path.join(root, "no"), "s")]
    records = [{"judge": "a"}, {"judge": "b"}, {"judge": "c"}, {"judge": None}, {}, {"judge": "d"}]
    calibrations = {"a": {"kappa": 0.6}, "b": {"kappa": 0.59}, "c": {"kappa": "1"}}
    out += [H.mark_judge_verdicts(records, calibrations) is records, records, [H.judge_counts(c) for c in (None, {}, {"kappa": 1}, {"kappa": True}, {"kappa": None}, {"kappa": 0.6})], H.JUDGE_KAPPA_MIN]
    write(os.path.join(root, "cal", "b.json"), '{"judge": "x", "kappa": 1}')
    write(os.path.join(root, "cal", "c.json"), '{"judge": "x", "kappa": 2}')
    write(os.path.join(root, "cal", "a.txt"), "no")
    out += [H.load_calibrations(os.path.join(root, "cal")), H.load_calibrations(os.path.join(root, "no"))]

    def pair(ids, repeats=1, **more):
        return H.Run(dict({"suite": "s", "variant": {"name": "n"}, "repeats": repeats}, **more), [{"case": i} for i in ids])

    many = [str(i) for i in range(14)]
    for a, b in ((pair("ab"), pair("ab")), (pair("ab"), pair("bc")), (pair(many), pair("")), (pair("a"), pair("a", 2)), (pair("a", suite_sha1={"x": "1"}), pair("a", suite_sha1={"x": "1"})),
                 (pair("a", suite_sha1={"x": "1", "y": "1"}), pair("a", benchmark_version={"x": "2", "z": "1"})), (pair("a"), pair("a", suite_sha1={"x": "1"}))):
        out.append(run(H.require_same_cases, a, b))
    return out


# --- reports ----------------------------------------------------------------------------------------------------------------------

def rec(n, status="pass", **more):
    return dict({"case": n, "repeat": 0, "tags": [], "status": status, "expect": None, "truth": None, "seconds": 1.5, "calls": 1, "chars_in": 10, "chars_out": 5}, **more)


def extraction_score(ok=False, **more):
    base = {"ok": ok, "gold": 2, "predicted": 2, "matched": 1, "missed": [], "wrong_data": [], "wrong_type": [], "spurious": [], "duplicates": [], "unanchored": []}
    return dict(base, **more)


def research_records():
    base = {"ok": True, "kind": "answer", "status": "answered", "status_ok": True, "facts_ok": True, "unanchored": [], "forbidden_ok": True, "searches": 2, "fetches": 3}
    return [rec("q1", score=dict(base)), rec("q2", "fail", score=dict(base, ok=False, kind="unknown", status="unknown", facts_ok=None)),
            rec("q3", "fail", score=dict(base, ok=False, status="unknown", status_ok=False, unanchored=["u"], forbidden_ok=False))]


def plan_records():
    base = {"ok": True, "lookups": 2, "n_ok": True, "coverage_ok": True, "drift_ok": False, "redundancy_ok": True, "verbatim_ok": True, "calculation_ok": True, "structure_ok": False,
            "dependent_ok": True, "ops_ok": True}
    return [rec("p1", score=dict(base)), rec("p2", "fail", score=dict(base, ok=False, lookups=3, n_ok=False, verbatim_ok=None, ops_ok=None))]


def rule_records():
    base = {"ok": True, "expected": ["r1"], "found": ["r1"], "repair_ok": None, "remaining_ok": True, "idempotent": True}
    return [rec("t1", score=dict(base)), rec("t2", "fail", score=dict(base, ok=False, expected=["r3"], found=["r2"], repair_ok=False)),
            rec("t3", score=dict(base, expected=[], found=[], repair_ok=True))]


def report_cases():
    wrong = [rec("case-%02d" % i, "pass" if i % 2 else "fail", expect="fail" if i % 2 else "pass", truth=not i % 2, error="E" if i == 1 else "") for i in range(12)]
    wrong += [rec("m", "open", truth=True, expect="open"), rec("n", "error:X", truth=False, expect="pass")]
    missed = [{"anchor": "a" * 60}, {"anchor": "b"}]
    extracted = [rec("e1", score=extraction_score(missed=missed, wrong_data=[{"keys": ["k"]}], wrong_type=[{"wanted": "w", "got": "g"}], spurious=[1], duplicates=[1, 2], unanchored=[1])),
                 rec("e2", score=extraction_score(True, matched=2)), rec("e3", score=extraction_score(missed=[])), rec("e4", "error:no", score="x")]
    clean = [rec("e5", score=extraction_score(True, gold=0, predicted=0, matched=0))]
    sets = {"none": [], "plain": [rec("a")], "wrong": wrong, "few": wrong[:3], "extraction": extracted, "clean": clean, "rules": rule_records(), "plans": plan_records(), "research": research_records(),
            "tags": [rec("a", tags=["x", "y"], expect="pass"), rec("b", "fail", tags=["y"], expect="pass")],
            "repeats": [rec("a", repeat=0, expect="pass"), rec("a", "fail", repeat=1, expect="pass"), rec("b", tokens=7, repeat=0), rec("b", tokens=1, repeat=1)]}
    out = []
    for name, records in sets.items():
        for header in ({"suite": "s", "variant": {"name": "v"}, "cases": 3, "repeats": 1, "started": 0},
                       {"suite": "s", "variant": {"name": "v", "model": "m", "budget": {"a": 1}}, "cases": 3, "repeats": 2, "started": 1700000000.9, "pipeline": "p@1"}):
            out.append([name, run(H.format_report, H.Run(header, records))])
            out.append([name, run(H.format_report, H.Run(header, records), 1)])
            out.append([name, run(H.format_report, H.Run(header, records), worst=0)])
    return out


def compare_cases():
    def make(name, records):
        return H.Run({"suite": "s", "variant": {"name": name}}, records)

    good = [rec("c%02d" % i, truth=True, expect="pass") for i in range(20)]
    bad = [rec("c%02d" % i, "fail", truth=True, expect="pass") for i in range(20)]
    sets = [good, bad, good[:10] + bad[10:], good[:3], [rec("zz")], [], [rec("c00", "open", truth=False, expect="fail")]]
    return [run(H.format_compare, make("a", a), make("b", b)) for a in sets for b in sets]


def all_digests():
    cases = {"constants": lambda: [dict(H.INPUT_KEY), sorted(H.CASE_KEYS), list(H.STATUSES), list(H.EXPECTATIONS), H.MAX_OUTPUT_CHARS, H.SEARXNG_FIXTURE_URL, H.FILLER, H.JUDGE_KAPPA_MIN],
             "load": load_cases, "select": select_cases, "reference": reference_cases, "sample": sample_and_input, "web": web_cases, "tools": tool_cases,
             "pipeline": lambda: skill_target_cases("pipeline"), "plan": lambda: skill_target_cases("plan"), "research": lambda: skill_target_cases("research"),
             "extraction": lambda: skill_target_cases("extraction"), "checks": checks_target_cases, "run": run_cases, "counting": counting_cases, "saved": saved_cases,
             "report": report_cases, "compare": compare_cases, "signatures": signatures}
    try:
        return {name: digest(make()) for name, make in cases.items()}
    finally:
        for root in TMP:
            shutil.rmtree(root, ignore_errors=True)


EXPECTED = {
    "constants": "8eeb43d274972571",
    "load": "73147b45556b1069",
    "select": "1561e27cf4914f24",
    "reference": "3f83a28c3a0e2d89",
    "sample": "33f42a6b80461748",
    "web": "8ba50250924354c4",
    "tools": "bddde9b261a13ca9",
    "pipeline": "24e94be7133085e5",
    "plan": "f1b3ed37dab1f893",
    "research": "fa1f95cab3363eb9",
    "extraction": "30c1ea75c5955a88",
    "checks": "0dff0f01ce4778a9",
    "run": "b865009d47b55c12",
    "counting": "c994eddfcbf594dd",
    "saved": "8791b779726d0a39",
    "report": "4ba0ae654dabab59",
    "compare": "5d2766479e779260",
    "signatures": "36ac765bab2679b6",
}


class Characterization(unittest.TestCase):
    maxDiff = None

    def test_outputs_are_unchanged(self):
        """every function of the harness gives the output it gave before the cleanup (REQ-KOK-046 to 049, OC-1)"""
        self.assertEqual(all_digests(), EXPECTED)


if __name__ == "__main__":
    if "--print" in sys.argv:
        for key, value in all_digests().items():
            print('    "%s": "%s",' % (key, value))
    else:
        unittest.main()
