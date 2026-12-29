"""The hello agent (prototype/hello_agent.py, G-V4.KOKORO T-06, HR-016, REQ-KOK-044 beside TC-KOK-018): a second agent on the core alone. It runs as a script, does its six
things, and imports none of MIA's modules and no Flask. Run with: python tests/test_hello_agent.py"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SCRIPT = os.path.join(REPO, "prototype", "hello_agent.py")
MIA_ONLY = ("flask", "flask_socketio", "web_app", "communicator", "persona", "behaviour", "chat_service", "chat_api", "accounts", "accounts_api", "mia_registrations", "record_tables",
            "speak", "speech_service", "voice_effects", "graph_api_v2")
RUN = ("import json, runpy, sys\nrunpy.run_path(%r, run_name='__main__')\n"
       "print('LOADED ' + json.dumps(sorted(m for m in %r if m in sys.modules)))\n") % (SCRIPT, MIA_ONLY)


class HelloAgentOnTheCoreAlone(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run([sys.executable, "-I", "-c", RUN], capture_output=True, text=True, cwd=REPO, timeout=120)
        cls.done, cls.lines = done, done.stdout.splitlines()

    def test_it_runs_and_each_of_the_six_steps_reports(self):
        self.assertEqual(self.done.returncode, 0, self.done.stderr[-600:])
        self.assertEqual([line[:3] for line in self.lines if line.startswith("(")], ["(f)", "(a)", "(b)", "(c)", "(d)", "(e)"])

    def test_the_steps_give_their_results(self):
        text = "\n".join(self.lines)
        for shown in ("'notes' present", "MIA's 'votes' absent", "verdict 'supported'", "refused rules_broken", "every one marked proposed: True", "read after: 1 item",
                      "statuses ['pass', 'pass', 'pass']"):
            self.assertIn(shown, text)

    def test_none_of_mias_modules_and_no_flask_is_loaded(self):
        loaded = json.loads(next(l for l in self.lines if l.startswith("LOADED ")).split(" ", 1)[1])
        self.assertEqual(loaded, [])


if __name__ == "__main__":
    unittest.main()
