"""TC-KOK-021: what the core's model client sends to the model server is what MIA's client sent before the separation (G-V4.KOKORO, A-396; HR-015).
TC-KOK-017 runs on a scripted model that stands where the client stands, so it cannot see the request on the wire; this check runs the real client
(TurnClient around ollama.Client) against a stand-in server on 127.0.0.1 and compares every request body, answer and token count with
client_requests.json, recorded with pipeline_model.py of the commit before the separation (tools/record_kokoro_client_requests.py). No model is needed.
An upgrade of the `ollama` library may change the bodies: then the file is recorded again, with the old client and the new library.
Run with: python tests/acceptance/kokoro/test_kokoro_client.py"""
import http.server
import json
import os
import sys
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

from markers import mark                              # noqa: E402

REFERENCE = os.path.join(HERE, "client_requests.json")
MESSAGES = [{"role": "system", "content": "Answer with the number only."}, {"role": "user", "content": "Ünicode: how many ß in „Straße“?\n"}]
SCHEMA = {"type": "object", "properties": {"n": {"type": "integer"}}, "required": ["n"]}
PROFILES = {"full": ("big:26b", {"num_ctx": 8192, "temperature": 0.2}), "light": ("small:12b", {"num_ctx": 4096}), "tiny": ("tiny:3b", None)}
CURRENT = "light"
# name: (arguments of the model, arguments of the call)
CASES = {
    "current profile": ({}, {}),
    "named profile with schema": ({}, {"schema": SCHEMA, "profile": "full"}),
    "profile current": ({}, {"profile": "current"}),
    "unknown profile": ({}, {"profile": "nobody"}),
    "profile without options": ({}, {"profile": "tiny"}),
    "model name of the current one": ({}, {"model": "small:12b"}),
    "another model name": ({}, {"model": "other:7b"}),
    "options over the profile": ({}, {"profile": "full", "options": {"temperature": 0.0, "seed": 7}}),
    "keep_alive and think": ({"keep_alive": "30m", "think": True}, {}),
}


class StandIn(http.server.BaseHTTPRequestHandler):
    """answers /api/chat with a fixed reply, streamed or not, and keeps every request"""

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.seen.append({"path": self.path, "body": body})
        reply = {"model": body["model"], "message": {"role": "assistant", "content": "2"}, "done": True, "prompt_eval_count": 11, "eval_count": 3}
        data = (json.dumps(reply) + "\n").encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_args):
        pass


def exchange(module):
    """{case: {"requests": what reached the server, "result": what the caller got}} of the client classes of `module`"""
    from ollama import Client
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), StandIn)
    server.seen = []
    threading.Thread(target=server.serve_forever, daemon=True).start()
    found = {}
    try:
        client = module.TurnClient(Client(host="http://127.0.0.1:%d" % server.server_address[1]), module.ModelTurns(), "background")
        for name, (made, called) in CASES.items():
            model = module.OllamaModel(client, PROFILES.get, lambda: PROFILES[CURRENT], **made)
            server.seen.clear()
            result = model.chat_with_usage(MESSAGES, **called)
            found[name] = {"requests": list(server.seen), "result": list(result)}
        server.seen.clear()
        parts = client.chat(model="small:12b", messages=MESSAGES, stream=True)    # the chat's way: a streamed answer through the turns
        text = "".join(part["message"]["content"] for part in parts)
        found["streamed chat"] = {"requests": list(server.seen), "result": [text]}
    finally:
        server.shutdown()
        server.server_close()
    return found


class Client(unittest.TestCase):
    maxDiff = None

    @mark.req("HR-015")
    def test_the_client_sends_what_it_sent_before_the_separation(self):
        """TC-KOK-021: every case gives the same request on the wire and the same answer as the client before the separation."""
        from mia_kokoro import pipeline_model
        with open(REFERENCE, encoding="utf-8") as handle:
            expected = json.load(handle)["cases"]
        found = exchange(pipeline_model)
        self.assertEqual(sorted(found), sorted(expected))
        for name, case in expected.items():
            with self.subTest(case=name):
                self.assertEqual(json.loads(json.dumps(found[name])), case)


if __name__ == "__main__":
    unittest.main()
