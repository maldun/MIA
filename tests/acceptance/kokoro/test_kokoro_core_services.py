"""TC-KOK-001, 002, 007, 018: the core as a library one agent or two use in one process (G-V4.KOKORO, A-324).
The checks are red until SEAMS has built the set-up (T-02), the edit semantics (T-03) and the model access (T-04) and stay green after FOLDER.
Protected after the Plan gate. Run with: python tests/acceptance/kokoro/test_kokoro_core_services.py"""
import inspect
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

import kokoro_core as kc                              # noqa: E402
import mia_agent                                      # noqa: E402
from markers import mark                              # noqa: E402

STATE_MODULES = ("storage", "agent_registry", "common_operations", "pipeline_model", "core_tables")


def snapshot(modules):
    """every non-callable, non-module variable of the given modules, as text, so a changed value or an added entry shows"""
    return {m.__name__: {k: repr(v) for k, v in vars(m).items() if not k.startswith("__") and not callable(v) and not inspect.ismodule(v)} for m in modules}


class CoreServices(unittest.TestCase):
    @mark.req("REQ-KOK-005")
    def test_the_setup_changes_no_other_modules_state(self):
        """TC-KOK-001 (REQ-KOK-005, D-973): two builds in one process leave the variables of the core's modules as they were.
        Example: build "ping", build "pong"; the registry module has the same variables as before and each build sees only its function."""
        # Given: the variables of the core's modules, copied before anything is built
        registry = kc.need(self, kc.module("agent_registry"), "the registry of agent parts (agent_registry)", "SEAMS T-02")
        modules = [m for m in (kc.module(n) for n in STATE_MODULES) if m]
        before = snapshot(modules)
        work = tempfile.mkdtemp(prefix="kok-001-")
        # When: an agent builds the core twice, with the parts "ping" and "pong" (and a first build with a wrong setting fails between them)
        one = kc.build(self, os.path.join(work, "a"), parts=[registry.AgentParts("one", {"ping": len})])
        with self.assertRaises(ValueError):
            kc.build(self, os.path.join(work, "x"), store="tape")
        two = kc.build(self, os.path.join(work, "b"), parts=[registry.AgentParts("two", {"pong": len})])
        # Then: every copied variable has its first value again, and neither build sees the other's function
        self.assertEqual(snapshot(modules), before)
        self.assertEqual((sorted(one.registry.functions()), sorted(two.registry.functions())), (["ping"], ["pong"]))

    def two_agents_on_one_store(self, tag):
        """anna's and ben's services on one files store, ben with a listener on the core's graph records; returns (anna, ben, heard)"""
        layer = kc.need(self, kc.module("storage"), "the storage layer", "SEAMS T-01")
        registry = kc.need(self, kc.module("agent_registry"), "the registry of agent parts (agent_registry)", "SEAMS T-02")
        work = tempfile.mkdtemp(prefix="kok-002-")
        accept_all = lambda table, doc: None      # noqa: E731  (a validator that finds nothing wrong)
        anna = kc.build(self, work, tables=[layer.TableSet("anna", {"notes": {"versioned": True, "deletable": True}}, accept_all)], parts=[registry.AgentParts("anna", {})])
        ben = kc.build(self, work, tables=[layer.TableSet("ben", {"memory": {"versioned": True, "deletable": True}}, accept_all)], parts=[registry.AgentParts("ben", {})])
        heard = []
        ben.store.subscribe("graphs", heard.append)
        return anna, ben, heard

    DOCUMENT = {"id": "g", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "shared", "categories": [], "relations": [],
                "nodes": [], "edges": []}

    @mark.req("REQ-KOK-009")
    def test_two_agents_share_the_cores_records(self):
        """TC-KOK-002 (REQ-KOK-009): a graph one agent saves is the same record, version and document, for another agent on the same store.
        Example: anna saves the context graph "g" as version 1; ben reads version 1 with her document."""
        # Given: one files store and two sets of services, anna's and ben's
        anna, ben, _heard = self.two_agents_on_one_store("share")
        # When: anna saves the graph and ben reads it
        saved = anna.graphs.save_graph(self.DOCUMENT)
        read = ben.reader.read_graph("g")
        # Then: ben gets version 1 with her document
        self.assertEqual((saved.version, read["current"], read["graph"]["description"]), (1, 1, "shared"))

    @mark.req("REQ-KOK-009")
    def test_a_change_of_a_core_record_reaches_the_other_agents_listener(self):
        """TC-KOK-002 (REQ-KOK-009, REQ-KOK-014): the change notice of a core record reaches every agent on the store, also for a second set of services on a files store.
        Example: anna saves the graph "g"; ben's listener on the graph records heard one notice for "g"."""
        # Given: one files store and two sets of services, ben with a listener on the core's graph records
        anna, _ben, heard = self.two_agents_on_one_store("notice")
        # When: anna saves a graph
        anna.graphs.save_graph(self.DOCUMENT)
        # Then: ben's listener heard it once
        self.assertEqual([e.get("id") for e in heard], ["g"])

    @mark.req("REQ-KOK-034")
    def test_the_core_runs_as_one_package_in_the_same_process(self):
        """TC-KOK-007 (REQ-KOK-034): an agent imports the core, builds the services and runs a skill with a scripted model; no socket is opened.
        Example: the verdict of the scripted checker is "supported" and opening a socket would have failed the run."""
        # Given: a fresh interpreter in which opening a socket fails, and a scripted model
        script = ("import socket, sys, json, tempfile\n"
                  "def no_socket(*a, **k): raise AssertionError('a socket was opened')\n"
                  "socket.socket.__init__ = no_socket\n"
                  "sys.path.insert(0, %r)\n"
                  "import kokoro_core as kc\n"
                  "class T:\n    def fail(self, m): raise AssertionError(m)\n"
                  "s = kc.build(T(), tempfile.mkdtemp())\n"
                  "r = s.core.run('verify_claim', {'claim': 'x', 'evidence': ''}, started_by='command')\n"
                  "print(json.dumps({'verdict': r.answer['verdict']}))\n") % os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers")
        # When: an agent builds the services and runs the skill
        done = subprocess.run([sys.executable, "-I", "-c", script], capture_output=True, text=True, cwd=kc.REPO, timeout=120)
        # Then: the skill gives its scripted result and no socket was opened
        self.assertEqual(done.returncode, 0, done.stderr[-600:])
        self.assertEqual(json.loads(done.stdout.strip().splitlines()[-1]), {"verdict": "supported"})

    @mark.req("HR-016")
    def test_a_second_agent_runs_on_the_core_alone_beside_mia(self):
        """TC-KOK-018 (OC-2, HR-016): the hello agent's six steps give their results on the store MIA also uses; MIA's records stay as they were.
        Example: the note reads back, the verdict is "supported", one proposal is confirmed and read, a broken copy is refused, three cases are evaluated."""
        # Given: MIA's services and the hello agent's on one store, MIA with a graph of her own
        layer = kc.need(self, kc.module("storage"), "the storage layer", "SEAMS T-01")
        registry = kc.need(self, kc.module("agent_registry"), "the registry of agent parts (agent_registry)", "SEAMS T-02")
        work = tempfile.mkdtemp(prefix="kok-018-")
        mia_parts = mia_agent.parts()
        mia = kc.build(self, work, tables=mia_agent.tables(layer) or (), parts=[mia_parts] if mia_parts else [])
        mia.graphs.save_graph({"id": "mia.own", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "MIA's own", "categories": [],
                               "relations": [], "nodes": [], "edges": []})
        mia_before = mia.reader.read_graph("mia.own")
        hello = kc.build(self, work, tables=kc.hello_tables(), parts=[registry.AgentParts("hello", {})])
        # When: the hello agent runs its steps
        seen = kc.hello_steps(self, hello)
        # Then: each step gave its result and MIA's graph is the record it was
        self.assertEqual((seen["note"], seen["verdict"], seen["refused"], seen["evaluated"]), ("the agent's own table", "supported", "rules_broken", 3))
        self.assertEqual((seen["read_before"], seen["read_after"]), (0, 1))
        self.assertGreaterEqual(seen["proposed"], 1)
        self.assertEqual(mia.reader.read_graph("mia.own"), mia_before)
        self.assertNotIn("votes", hello.store.tables)


if __name__ == "__main__":
    unittest.main()
