"""TC-KOK-004, 005: the edit semantics and the library's restore belong to the core, not to the web module (G-V4.KOKORO, A-324).
Red until SEAMS T-03 (graph_edit, graph_service, the restore without graph_api_v2). Protected after the Plan gate.
Run with: python tests/acceptance/kokoro/test_kokoro_edit.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HELPERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers")
sys.path.insert(0, HELPERS)

import kokoro_core as kc                              # noqa: E402
import mia_agent                                      # noqa: E402
import transfer_stores                                # noqa: E402
from markers import mark                              # noqa: E402

ORIGIN = "http://localhost"
GID = "cp2.multi"


def seeded(test, name):
    """services on a files store that holds the golden graph cp2.multi with its four versions (version 4 is current)"""
    from storage_files import FileBackend
    work = tempfile.mkdtemp(prefix="kok-%s-" % name)
    transfer_stores.small_store(FileBackend(os.path.join(work, "db")))
    return kc.build(test, work)


def comparable(reader, graph_id):
    """what must be equal after the same change by either way: the graph, its current version and the record of changes without timestamps"""
    read = reader.read_graph(graph_id)
    changes = [{k: c[k] for k in ("version", "kind", "from_version", "entries")} for c in reader.changes(graph_id) if c["kind"] != "before_the_record"]
    return {"graph": read["graph"], "current": read["current"], "changes": changes}


class EditSemantics(unittest.TestCase):
    @mark.req("REQ-KOK-031", "REQ-KOK-032")
    def test_the_same_change_gives_the_same_result_as_a_route_and_as_a_core_call(self):
        """TC-KOK-004 (REQ-KOK-031, REQ-KOK-032): one change of cp2.multi, once as a request to IF-104's route and once as a call of the core, gives one result.
        Example: a changed description on version 4 is version 5 both ways; a stale expected_version 3 is `conflict` with current 4 both ways;
        a data step connected to a data step is `rules_broken` naming the same rule both ways."""
        # Given: the golden store twice (a copy for each way), and MIA's route on the second
        edit = kc.need(self, kc.module("graph_edit"), "the edit semantics of the core (graph_edit)", "SEAMS T-03")
        import accounts
        import graph_api_v2
        from storage_files import FileBackend
        via_core, via_route = seeded(self, "core"), seeded(self, "route")
        people = mia_agent.Storage(FileBackend(tempfile.mkdtemp(prefix="kok-004-accounts-")))
        accounts.create(people, "anna", "pw-anna-xx", "test")
        web = graph_api_v2.create_app(via_route.backend, people, "files", (ORIGIN,)).test_client()
        self.assertEqual(web.post("/api/login", json={"user": "anna", "password": "pw-anna-xx"}, headers={"Origin": ORIGIN}).status_code, 200)
        base = via_core.reader.read_graph(GID)["graph"]
        good = dict(base, description="changed the same way")
        data_to_data = dict(good, edges=good["edges"] + [{"id": "e3", "from": "var.in", "to": "var.out", "data": {}}])

        def by_core(body):
            try:
                return ("ok", via_core.writer.save(GID, body, "anna"))
            except edit.Refused as err:
                return ("refused", (err.status, err.code, err.fields))

        def by_route(body):
            answer = web.put("/api/v2/graphs/" + GID, json=body, headers={"Origin": ORIGIN})
            data = answer.get_json()
            if answer.status_code == 200:
                return ("ok", data)
            return ("refused", (answer.status_code, data["error"], {k: v for k, v in data.items() if k != "error"}))

        # When: the same change, then a stale version, then a broken graph, each sent both ways
        steps = [{"graph": good, "expected_version": 4}, {"graph": good, "expected_version": 3}, {"graph": data_to_data, "expected_version": 5}]
        results = [(by_core(body), by_route(body)) for body in steps]
        # Then: the same new version and the same refusals, with the same codes and fields, and equal stores
        for (core_answer, route_answer), expected in zip(results, ("ok", "refused", "refused")):
            self.assertEqual(core_answer[0], expected)
            self.assertEqual(core_answer, route_answer)
        self.assertEqual(results[0][0][1]["version"], 5)
        self.assertEqual((results[1][0][1][1], results[2][0][1][1]), ("conflict", "rules_broken"))
        self.assertEqual(comparable(via_core.reader, GID), comparable(via_route.reader, GID))

    @mark.req("REQ-KOK-033")
    def test_the_library_restores_a_graph_without_the_web_module(self):
        """TC-KOK-005 (REQ-KOK-033, IF-203 v5): restore_snapshot gives a stored graph back as a new version while importing no web module and no Flask.
        Example: g1 has versions 1 and 2, snapshot "s" names 2, g1 is saved once more (3), the restore gives version 4 with the content of version 2."""
        # Given: a snapshot that names a stored graph, and an import hook that fails on any web module
        script = ("import json, sys, tempfile\n"
                  "sys.path.insert(0, %r)\n"
                  "class Hook:\n"
                  "    hits = []\n"
                  "    def find_spec(self, name, path=None, target=None):\n"
                  "        if {name.split('.')[0], name.split('.')[-1]} & set(%r) or (name + '.').startswith('mia_kokoro.web.'):\n"
                  "            Hook.hits.append(name)\n            raise ImportError('blocked: ' + name)\n"
                  "sys.meta_path.insert(0, Hook())\n"
                  "import kokoro_core as kc\n"
                  "class T:\n    def fail(self, m): raise AssertionError(m)\n"
                  "s = kc.build(T(), tempfile.mkdtemp(), is_owner=lambda a: a == 'owner')\n"
                  "doc = lambda n: {'id': 'g1', 'kind': 'context', 'context_graph_id': '', 'testbench_id': '', 'description': 'v%%d' %% n, 'categories': [], 'relations': [], 'nodes': [], 'edges': []}\n"
                  "s.graphs.save_graph(doc(1)); s.graphs.save_graph(doc(2))\n"
                  "s.workflows.snapshot('s', 'owner')\n"
                  "s.graphs.save_graph(doc(3))\n"
                  "s.workflows.restore_snapshot('s', 'owner')\n"
                  "read = s.reader.read_graph('g1')\n"
                  "print(json.dumps({'current': read['current'], 'description': read['graph']['description'], 'blocked': Hook.hits}))\n"
                  ) % (HELPERS, sorted(kc.WEB_MODULES | {"flask"}))
        # When: the snapshot is restored on the core alone
        done = subprocess.run([sys.executable, "-I", "-c", script], capture_output=True, text=True, cwd=kc.REPO, timeout=120)
        # Then: the graph is a new version with the snapshot's content, and the hook saw no import
        self.assertEqual(done.returncode, 0, done.stderr[-600:])
        self.assertEqual(json.loads(done.stdout.strip().splitlines()[-1]), {"current": 4, "description": "v2", "blocked": []})


if __name__ == "__main__":
    unittest.main()
