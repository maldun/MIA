"""
Characterization of the graph web part (G-V4.KOKORO.FOLDER T-17, REQ-KOK-046 to 049): the routes of IF-104 v1, v2 and v3 and of the build route. The move into
mia_kokoro/web and the gate cleanup restructure them; status codes and bodies must stay the same. It drives only calls that stay: graph_api_v2.create_app (MIA's
composition) and graph_api.create_graph_blueprint. Times and run ids are left out. A digest that differs names the scenario whose answers changed. No network,
no model. Run with the MIA virtualenv: python tests/test_graph_web_characterization.py       (print the digests: ... --print)
"""
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from flask import Flask, g, request          # noqa: E402

import accounts                              # noqa: E402
import graph_api                             # noqa: E402
import graph_api_v2                          # noqa: E402
import graph_model                           # noqa: E402
from mia_storage import Storage              # noqa: E402
from storage_files import FileBackend        # noqa: E402
from workflow_library import WorkflowLibrary  # noqa: E402

ORIGIN = "http://localhost"
TIMES = ("time", "since", "created", "started", "finished", "seconds")


def small(graph_id, **more):
    return dict({"id": graph_id, "context_graph_id": "ctx", "testbench_id": "tb", "description": "small",
                 "nodes": [{"id": "var.in", "data": {"type": "data", "value": "x"}}, {"id": "step.a", "data": {"type": "transform", "toolbox_id": "tool.a"}}],
                 "edges": [{"id": "e1", "from": "var.in", "to": "step.a", "data": {}}]}, **more)


def sent(graph, description):
    return {"description": description, "nodes": graph["nodes"], "edges": graph["edges"]}


def scrub(value):
    if isinstance(value, dict):
        return {k: ("T" if k in TIMES and v is not None else scrub(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [scrub(v) for v in value]
    return value


def told(answer):
    """the status and the scrubbed body of an answer"""
    body = answer.get_json(silent=True)
    return [answer.status_code, scrub(body) if body is not None else answer.data[:40].decode("utf8", "replace")]


def fake_build(name, data, graph_items, model):
    if name == "boom.txt":
        raise RuntimeError("no")
    return {"status": "failed", "reason": "fake", "detail": "%s %d %s" % (name, len(data), model)}


class Down:
    def ids(self, table):
        raise OSError("down")


class World:
    """a fresh store with the graphs g.one and ctx.a, the accounts anna (owner) and ben"""

    def __init__(self):
        self.root = tempfile.mkdtemp(prefix="webchar-")
        self.people = Storage(FileBackend(os.path.join(self.root, "accounts")))
        for name in ("anna", "ben"):
            accounts.create(self.people, name, "pw-" + name + "-x", "test")
        self.backend = FileBackend(os.path.join(self.root, "graphs"))
        model = graph_model.GraphModel(Storage(self.backend), author="anna")
        model.save_graph(small("g.one"))
        model.save_graph(small("ctx.a", kind="context", nodes=[], edges=[]))

    def client(self, user, backend=None, **more):
        app = graph_api_v2.create_app(backend or self.backend, self.people, "files", (ORIGIN,), **more)
        web = app.test_client()
        if user:
            web.post("/api/login", json={"user": user, "password": "pw-" + user + "-x"}, headers={"Origin": ORIGIN})
        return web


READS = ("/api/v2/me", "/api/v2/store", "/api/v2/kinds", "/api/v2/toolbox", "/api/v2/graphs", "/api/v2/graphs/g.one", "/api/v2/graphs/g.one?version=1",
         "/api/v2/graphs/g.one?version=9", "/api/v2/graphs/g.one?version=x", "/api/v2/graphs/nope", "/api/v2/graphs/g.one/versions",
         "/api/v2/graphs/g.one/arrangement", "/api/v2/graphs/g.one/changes", "/api/v2/graphs/nope/changes")
WRITE_PATHS = (("put", "/api/v2/graphs/g.one"), ("post", "/api/v2/graphs/g.one/check"), ("post", "/api/v2/graphs/g.one/restore"),
               ("put", "/api/v2/graphs/g.one/arrangement"), ("post", "/api/v2/graphs/g.one/copy-step"))


def everyone_reads(world):
    return {str(user): [told(world.client(user).get(path)) for path in READS] for user in ("anna", "ben", None)}


def refused_writes(world):
    out = {}
    for user in ("anna", "ben", None):
        web = world.client(user)
        out[str(user)] = [told(web.open(path, method=method, json={}, headers=headers))
                          for method, path in WRITE_PATHS for headers in ({}, {"Origin": "http://evil"}, {"Origin": ORIGIN})]
    return out


def owner_edits(world):
    web = world.client("anna")
    graph = small("g.one")
    calls = [("post", "/g.one/check", {"graph": sent(graph, "changed"), "expected_version": 1}),
             ("put", "/g.one", {"graph": sent(graph, "changed"), "expected_version": 1}),
             ("put", "/g.one", {"graph": sent(graph, "again"), "expected_version": 1}),
             ("post", "/g.one/restore", {"version": 1, "expected_version": 2}),
             ("put", "/g.one/arrangement", {"positions": {"step.a": [1.24, 2.0]}}),
             ("post", "/g.one/copy-step", {"step": "step.a", "name": "step.b", "expected_version": 3}),
             ("put", "/nope", {"graph": sent(graph, "no"), "expected_version": 1})]
    out = [told(web.open("/api/v2/graphs" + path, method=method, json=body, headers={"Origin": ORIGIN})) for method, path, body in calls]
    return out + [told(web.get(path)) for path in READS]


def store_down(world):
    web = world.client("anna", backend=Down())
    return [told(web.get(path)) for path in READS] + [told(web.put("/api/v2/graphs/g.one", json={}, headers={"Origin": ORIGIN}))]


def gone_away():
    raise OSError("away")


def with_a_copy(world):
    live = os.path.join(world.root, "live")
    shutil.copytree(world.backend.root, live)
    web = world.client("anna", live=lambda: FileBackend(live), log=lambda line: None)
    body = {"graph": sent(small("g.one"), "live"), "expected_version": 1}
    out = [told(web.get("/api/v2/store")), told(web.put("/api/v2/graphs/g.one", json=body, headers={"Origin": ORIGIN}))]
    out += [told(web.get("/api/v2/store")), told(web.get("/api/v2/graphs/g.one/versions"))]
    gone = world.client("anna", live=gone_away)
    return out + [told(gone.get("/api/v2/store")), told(gone.put("/api/v2/graphs/g.one", json=body, headers={"Origin": ORIGIN}))]


def builder(world):
    out = []
    for user in ("ben", None):
        web = world.client(user, build=fake_build)
        out += [told(web.post("/api/builder/runs", data={}, headers={"Origin": ORIGIN})), told(web.get("/api/builder/runs/x"))]
    web = world.client("anna", build=fake_build)

    def start(name, graph="ctx.a", model="light", content=b"abc"):
        data = {"graph": graph, "model": model}
        if name:
            data["file"] = (io.BytesIO(content), name)
        return web.post("/api/builder/runs", data=data, headers={"Origin": ORIGIN})

    out += [told(web.post("/api/builder/runs", data={})), told(web.get("/api/builder/runs/unknown"))]
    out += [told(start("")), told(start("a.txt", model="huge")), told(start("a.txt", graph="nope")), told(start("a.txt", graph="g.one"))]
    answer = start("a.txt")
    run = answer.get_json().get("run")
    out.append([answer.status_code, sorted(answer.get_json())])
    for _ in range(200):
        state = web.get("/api/builder/runs/%s" % run)
        if state.get_json().get("state") != "running":
            break
        time.sleep(0.02)
    return out + [told(state)]


def v1_routes(world):
    app = Flask("v1")

    @app.before_request
    def who():
        g.account = request.headers.get("X-Account")

    app.register_blueprint(graph_api.create_graph_blueprint(WorkflowLibrary(Storage(world.backend))))
    web = app.test_client()
    doc = {"nodes": [], "edges": []}
    calls = [("get", "/api/workflows", None), ("get", "/api/nothing", None), ("put", "/api/workflows/w1", {"doc": doc}),
             ("put", "/api/workflows/w1", {"doc": doc, "expected_version": 9}), ("put", "/api/workflows/w2", [1]),
             ("put", "/api/workflows/w3", {"doc": {"nodes": "x"}}), ("get", "/api/workflows/w1", None), ("get", "/api/workflows/w1?version=x", None),
             ("get", "/api/workflows/w1?version=1", None), ("get", "/api/workflows/none", None), ("get", "/api/workflows/w1/history", None),
             ("get", "/api/workflows/w1/diff?a=1&b=1", None), ("get", "/api/workflows/w1/diff", None), ("post", "/api/workflows/w1/restore", {"version": 1}),
             ("post", "/api/workflows/w1/restore", {}), ("get", "/api/workflows/a%2Fb", None), ("get", "/api/context_graphs", None)]
    out = [told(web.open(path, method=method, json=body)) for method, path, body in calls]
    out.append(told(web.put("/api/workflows/w4", json={"doc": doc}, headers={"X-Account": "ben"})))
    return out + [told(web.get("/api/workflows/w4/history"))]


SCENARIOS = {f.__name__: f for f in (everyone_reads, refused_writes, owner_edits, store_down, with_a_copy, builder, v1_routes)}

# taken from the code of commit 3610444c, before the move; route 1 gained the key `limits` (A-409), which changes the three digests that read it
EXPECTED = {
    "everyone_reads": "2936325865a53bde",
    "refused_writes": "f30b2cfb20d1a968",
    "owner_edits": "75fbc84689d14ffb",
    "store_down": "cd646514e6ecca12",
    "with_a_copy": "43c0034c333b2ad5",
    "builder": "7bc8bbc8203d9139",
    "v1_routes": "048bdb7e80503e46",
}


def digest_of(name):
    world = World()
    try:
        out = SCENARIOS[name](world)
        text = json.dumps(out, sort_keys=True).replace(world.root, "ROOT")
        return hashlib.sha256(text.encode("utf8")).hexdigest()[:16]
    finally:
        shutil.rmtree(world.root, True)


class Characterization(unittest.TestCase):
    def test_every_scenario_answers_as_before(self):
        self.assertEqual({name: digest_of(name) for name in SCENARIOS}, EXPECTED)


if __name__ == "__main__":
    if "--print" in sys.argv:
        print(json.dumps({name: digest_of(name) for name in SCENARIOS}, indent=4))
    elif "--show" in sys.argv:
        world = World()
        print(json.dumps(SCENARIOS[sys.argv[-1]](world), sort_keys=True)[:4000])
    else:
        unittest.main()
