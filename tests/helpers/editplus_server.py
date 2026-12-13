"""The test server of G-V4.EDITPLUS's browser checks (protected once amendment A-270 is installed; TR-EDITPLUS-005, 007).

As VIEW's tests/helpers/graph_view_server.py (which stays unchanged and is used where VIEW's fixture graphs suffice): one origin on 127.0.0.1 at
a free port, the real provider `graph_api_v2.create_app` with the account routes and IF-104 under /api/ and the page `graph_app/` at /graph/,
a throw-away accounts store with anna (made first, the owner) and ben. Two differences: the check fills the graph store itself, and the backend
may read a copy while its writes go to a live store (`live=`, the blueprint web_app.py uses with `copy` set):

    server = editplus_server.start(fill)                     # fill(backend): the one files store the backend reads and writes
    server = editplus_server.start(copy=(live, copy))        # two filled folders: the backend reads `copy`, writes to `live`
    ... server.url, server.origin, server.backend ...
    server.stop()

The live store is opened anew for each request (`FileBackend(live)`), so renaming its folder away and back is a live store that stops and
starts answering (TR-EDITPLUS-005).
"""
import os
import shutil
import socket
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
for path in (REPO, HERE):
    if path not in sys.path:
        sys.path.insert(0, path)

PASSWORDS = {"anna": "pw-anna", "ben": "pw-ben"}


class Server:
    def __init__(self, url, http, thread, folders, backend):
        self.url, self.origin, self.backend, self._http, self._thread, self._folders = url, url, backend, http, thread, folders

    def stop(self):
        self._http.shutdown()
        self._thread.join(5)
        for folder in self._folders:
            shutil.rmtree(folder, True)


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start(fill=None, copy=None):
    """the server on a new store filled by `fill(backend)`, or on the two folders `copy=(live, copy)` (the backend reads the copy)"""
    try:
        import graph_api_v2
    except ImportError as err:
        raise RuntimeError("the real provider graph_api_v2.create_app (N-2.1) cannot be imported: %s" % err)
    import accounts
    from flask import send_from_directory
    from mia_agent import Storage
    from storage_files import FileBackend
    from werkzeug.serving import make_server

    people = tempfile.mkdtemp(prefix="editplus-accounts-")
    folders = [people]
    if copy is None:
        graphs = tempfile.mkdtemp(prefix="editplus-graphs-")
        folders.append(graphs)
        backend, live = FileBackend(graphs), None
        if fill is not None:
            fill(backend)
    else:
        live_folder, copy_folder = copy
        backend, live = FileBackend(copy_folder), (lambda: FileBackend(live_folder))
    accounts_store = Storage(FileBackend(people))
    for name in ("anna", "ben"):
        accounts.create(accounts_store, name, PASSWORDS[name], "editplus-tests")
    port = _free_port()
    url = "http://127.0.0.1:%d" % port
    app = graph_api_v2.create_app(backend, accounts_store, "files", allowed_origins=(url,), live=live)
    page = os.path.join(REPO, "graph_app")
    app.add_url_rule("/graph/", "graph_view_index", lambda: send_from_directory(page, "index.html"))
    app.add_url_rule("/graph/<path:name>", "graph_view_file", lambda name: send_from_directory(page, name))
    http = make_server("127.0.0.1", port, app, threaded=True)
    thread = threading.Thread(target=http.serve_forever, daemon=True)
    thread.start()
    return Server(url, http, thread, folders, backend)
