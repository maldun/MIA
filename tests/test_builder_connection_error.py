"""T-10 (A-313, V-15): a request of a builder run that ends in a connection error ends the run failed with the sentence of REQ-RUN-003 and saves no
version (TC-CGB-059, TC-CGB-060, REQ-CGB-050); a reply that does not fit the schema still gives `bad_reply`. The model client is a fake that raises
what the ollama library and httpx raise; the Core is wired as web_app.py wires it (OllamaModel over TurnClient).
Run with: python tests/test_builder_connection_error.py"""
import io
import json
import os
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "helpers")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import builder_fixtures as fx  # noqa: E402
import context_builder as cb  # noqa: E402
from markers import mark  # noqa: E402
from pipeline_model import ModelServerUnreachableError, ModelTurns, OllamaModel, TurnClient  # noqa: E402

UNREACHABLE = ModelServerUnreachableError.default_text

ORIGIN = "http://127.0.0.1:5999"
CONTEXT = {"id": "ctx.t", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "builder target", "nodes": [], "edges": []}


class RemoteProtocolError(Exception):
    """httpx's class of this name: "Server disconnected without sending a response" (matched by name, httpx is not imported)"""


class ReadError(Exception):
    """httpx's class of this name: the connection ends while the answer is read"""


class ReadTimeout(Exception):
    """httpx's class of this name: no byte came within the read timeout (A-316, D-951)"""


class Client:
    """a fake ollama client: raises `error` when given, else answers F-1's scripted reply, or `content` as the message when given"""

    def __init__(self, error=None, content=None):
        self.error, self.content = error, content

    def chat(self, **kwargs):
        if self.error is not None:
            raise self.error
        messages = kwargs["messages"]
        return {"message": {"content": self.content if self.content is not None else json.dumps(fx.f1_model(messages))}}


def core_over(client):
    from core import Core
    from library import Library
    from run_store import LIBRARY, SKILLS
    model = OllamaModel(TurnClient(client, ModelTurns(), "background"), lambda profile: None, lambda: ("gemma", {"num_ctx": 8192}))
    return Core(SKILLS, Library(LIBRARY), tempfile.mkdtemp(prefix="builder-conn-"), model=model)


class Build(unittest.TestCase):
    def build(self, client):
        core = core_over(client)
        return core, cb.core_build(core)("F-1.md", fx.f1_text().encode(), None)

    @mark.req("REQ-CGB-050")
    def test_a_connection_error_ends_the_run_failed_with_the_sentence(self):
        """TC-CGB-059: Example: refused, reset, dropped (RemoteProtocolError), the read ended (ReadError), the read timed out (ReadTimeout) -> build raises UNREACHABLE, run record status error with the sentence as its error."""
        for error in (ConnectionRefusedError("refused"), ConnectionResetError("reset"), RemoteProtocolError("Server disconnected without sending a response."),
                      ReadError("the read ended"), ReadTimeout("timed out")):
            with self.subTest(error=type(error).__name__):
                core = core_over(Client(error))
                with self.assertRaises(RuntimeError) as caught:
                    cb.core_build(core)("F-1.md", fx.f1_text().encode(), None)
                self.assertEqual(str(caught.exception), UNREACHABLE)
                # the run log's word for a run that did not end well is "error" (REQ-RUN-003: "as the error of a run"); the route's state says `failed`
                self.assertEqual([(r["status"], r["error"]) for r in core.run_log.read()], [("error", UNREACHABLE)])

    @mark.req("REQ-CGB-050")
    def test_a_bad_reply_is_still_bad_reply(self):
        """TC-CGB-059: Example: the model answers "no json" -> the run is done, every chunk refused bad_reply, no proposal."""
        core, record = self.build(Client(content="no json"))
        self.assertEqual(core.run_log.read()[0]["status"], "done")
        self.assertEqual(record["proposals"], [])
        self.assertEqual({r["reason"] for r in record["refused"]}, {"bad_reply"})

    @mark.req("REQ-CGB-050")
    def test_a_client_that_works_gives_the_record(self):
        """Control of the setup: F-1 over the same wiring gives proposals."""
        _, record = self.build(Client())
        self.assertEqual(len(record["proposals"]), 31)      # items and relations only: the measured pairs of today


class Route(unittest.TestCase):
    @mark.req("REQ-CGB-050")
    def test_a_dropped_connection_leaves_the_graph_at_its_version(self):
        """TC-CGB-060: Example: the client raises RemoteProtocolError -> the run's state is failed, error UNREACHABLE, ctx.t at version 1, no new version."""
        import accounts
        import core_stores
        import graph_api_v2
        from graph_model import GraphModel
        from mia_storage import Storage
        backend = core_stores.fresh_backend("files", self)
        graphs = GraphModel(Storage(backend), "owner")
        graphs.save_graph(dict(CONTEXT))
        people = Storage(core_stores.fresh_backend("files", self))
        with mock.patch("storage.utc_now", return_value="2026-11-28T10:00:00Z"):
            accounts.create(people, "owner", "pw-owner", "builder-tests")
        core = core_over(Client(RemoteProtocolError("Server disconnected without sending a response.")))
        client = graph_api_v2.create_app(backend, people, "files", allowed_origins=(ORIGIN,), build=cb.core_build(core)).test_client()
        headers = {"Origin": ORIGIN}
        self.assertEqual(client.post("/api/login", json={"user": "owner", "password": "pw-owner"}, headers=headers).status_code, 200)
        before = graphs.graph_versions("ctx.t")[-1]["version"]
        # When the owner builds
        run = client.post("/api/builder/runs", data={"file": (io.BytesIO(fx.f1_text().encode()), "F-1.md"), "graph": "ctx.t", "model": "light"},
                          content_type="multipart/form-data", headers=headers).get_json()["run"]
        for _ in range(200):
            state = client.get("/api/builder/runs/%s" % run, headers=headers).get_json()
            if state["state"] != "running":
                break
            time.sleep(0.05)
        # Then the run failed with the sentence and the graph keeps its version
        self.assertEqual((state["state"], state.get("error")), ("failed", UNREACHABLE))
        self.assertEqual(graphs.graph_versions("ctx.t")[-1]["version"], before)


if __name__ == "__main__":
    unittest.main()
