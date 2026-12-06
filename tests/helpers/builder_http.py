"""The IF-106 mock served over HTTP on 127.0.0.1 for the command's checks (G-V4.BUILDER, A-292, protected after the plan gate; TR-BUILDER-007).

Routes as IF-106 v0: POST /api/login {user, password} sets the cookie mia_session; POST /api/builder/runs (multipart: file, graph, model)
answers 202 {"run"}; GET /api/builder/runs/<run> answers the state. `refuse` names file names the server refuses with 422 `no_text`
(to make one file of a folder fail). `served()` is a context manager giving (base url, the mock, the list of posts)."""
import contextlib
import email.parser
import email.policy
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mocks"))
from errors import ApiError                          # noqa: E402
from if_106_builder_routes import BuilderRoutesMock  # noqa: E402


def _parts(content_type, body):
    msg = email.parser.BytesParser(policy=email.policy.HTTP).parsebytes(b"Content-Type: " + content_type.encode() + b"\r\n\r\n" + body)
    out = {}
    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        out[name] = (part.get_filename(), part.get_payload(decode=True))
    return out


@contextlib.contextmanager
def served(refuse=()):
    api = BuilderRoutesMock()
    posts = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, status, body, cookie=None):
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            if cookie:
                self.send_header("Set-Cookie", "mia_session=%s; HttpOnly; Path=/" % cookie)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _session(self):
            for c in (self.headers.get("Cookie") or "").split(";"):
                k, _, v = c.strip().partition("=")
                if k == "mia_session":
                    return v
            return None

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            try:
                if self.path == "/api/login":
                    d = json.loads(body)
                    return self._send(200, {"user": d["user"]}, cookie=api.login(d["user"], d["password"]))
                if self.path == "/api/builder/runs":
                    parts = _parts(self.headers["Content-Type"], body)
                    name, data = parts["file"]
                    graph = parts["graph"][1].decode()
                    model = parts["model"][1].decode() if "model" in parts else "light"
                    posts.append({"name": name, "graph": graph, "model": model})
                    if name in refuse:
                        raise ApiError(422, "no_text")
                    return self._send(202, api.start(self._session(), name, data, graph, model))
                self._send(404, {"error": "not_found"})
            except ApiError as e:
                self._send(e.status, {"error": e.code, "detail": e.detail})

        def do_GET(self):
            try:
                if self.path.startswith("/api/builder/runs/"):
                    return self._send(200, api.result(self._session(), self.path.rsplit("/", 1)[1]))
                self._send(404, {"error": "not_found"})
            except ApiError as e:
                self._send(e.status, {"error": e.code})

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield "http://127.0.0.1:%d" % server.server_address[1], api, posts
    finally:
        server.shutdown()
        server.server_close()
